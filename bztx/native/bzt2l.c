/* BZT-2L native kernel.
 *
 * Byte-identical to bztx/twolayer.py: same header, same tapered hull code, same
 * bit-plane packing, same CRC32. The Python module stays the reference; this
 * file only exists so the speed comparison against ZFP is fair.
 *
 * Build:  cc -O3 -march=native -shared -fPIC -o libbzt2l.so bzt2l.c
 * API:    bzt2l_encode(x, n, bits, block, planes, residual, rel_tol, out, cap)
 *         bzt2l_decode(blob, len, out, n_out) -> 0 ok, <0 error
 */
#ifdef _OPENMP
#include <omp.h>
#endif
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define EBITS 5
#define MAX_K ((1 << EBITS) - 1)
#define HEAD 42
#define VERSION 1
static const char MAGIC[4] = {'B', 'Z', '2', 'L'};

/* ---------------------------------------------------------------- CRC32 */
static uint32_t crc_table[256];
static int crc_ready = 0;

static void crc_init(void) {
    for (uint32_t i = 0; i < 256; i++) {
        uint32_t c = i;
        for (int k = 0; k < 8; k++) c = (c & 1) ? 0xEDB88320u ^ (c >> 1) : c >> 1;
        crc_table[i] = c;
    }
    crc_ready = 1;
}

static uint32_t crc32_buf(const uint8_t *p, size_t n) {
    if (!crc_ready) crc_init();
    uint32_t c = 0xFFFFFFFFu;
    for (size_t i = 0; i < n; i++) c = crc_table[(c ^ p[i]) & 0xFF] ^ (c >> 8);
    return c ^ 0xFFFFFFFFu;
}

/* ---------------------------------------------------------------- helpers */
static void put_be(uint8_t *p, uint64_t v, int nbytes) {
    for (int i = nbytes - 1; i >= 0; i--) {
        p[i] = (uint8_t)(v & 0xFF);
        v >>= 8;
    }
}

static uint64_t get_be(const uint8_t *p, int nbytes) {
    uint64_t v = 0;
    for (int i = 0; i < nbytes; i++) v = (v << 8) | p[i];
    return v;
}

static int varint_len(uint64_t v) {
    int n = 1;
    while (v >= 0x80) { v >>= 7; n++; }
    return n;
}

static int put_varint(uint8_t *p, uint64_t v) {
    int n = 0;
    for (;;) {
        uint8_t b = (uint8_t)(v & 0x7F);
        v >>= 7;
        p[n++] = (uint8_t)(b | (v ? 0x80 : 0));
        if (!v) return n;
    }
}

/* tapered hull code of d in (0, 0.5]: (k-1) << mbits | q */
static int64_t enc_d(double d, int mbits) {
    /* d == 0 is the block minimum or maximum; code it at the top of the taper so it
       decodes to 2^-(MAX_K+1) instead of 0.5. */
    if (!(d > 0.0)) return ((int64_t)MAX_K << mbits);
    /* k = ceil(-log2(d)) is exactly 1 - E for d = f * 2^E, f in [0.5, 1).
       frexp avoids log2 so the stream matches the NumPy reference on any libm. */
    int E = 0;
    frexp(d, &E);
    int k = 1 - E;
    if (k < 1) k = 1;
    if (k > MAX_K + 1) k = MAX_K + 1;
    double scale = ldexp(1.0, k);
    double f = d * scale - 1.0;
    if (f < 0.0) f = 0.0;
    if (f >= 1.0) f = nextafter(1.0, 0.0);
    double qd = f * (double)((int64_t)1 << mbits);
    int64_t q = (int64_t)floor(qd + 0.5);
    /* carry: f rounded up to 1.0 -> next representable d is q = 0 at k - 1. */
    if (q >= ((int64_t)1 << mbits)) { q = 0; k -= 1; if (k < 1) k = 1; }
    return ((int64_t)(k - 1) << mbits) | q;
}

static double dec_d(int64_t code, int mbits) {
    int k = (int)((code >> mbits) & MAX_K) + 1;
    int64_t q = code & (((int64_t)1 << mbits) - 1);
    return ldexp(1.0, -k) * (1.0 + (double)q / (double)((int64_t)1 << mbits));
}


/* ---------------------------------------------------------------- bit planes */
/* Byte-oriented: 8 codes -> 1 byte per plane. Bit (7-k) of the byte is bit p of
   code[i+k], which is exactly the order the reference uses, so the stream stays
   identical. Planes are independent when n is a multiple of 8, so they run in
   parallel without touching the same byte. */
static void pack_planes(const int64_t *code, long n, int width, uint8_t *out) {
    if (n % 8 == 0) {
        long per = n / 8;
#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
        for (int p = 0; p < width; p++) {
            uint8_t *dst = out + (long)p * per;
            for (long i = 0; i < n; i += 8) {
                uint8_t byte = 0;
                for (int k = 0; k < 8; k++)
                    byte = (uint8_t)((byte << 1) | (uint8_t)((code[i + k] >> p) & 1));
                dst[i >> 3] = byte;
            }
        }
    } else {
        long bitpos = 0;
        for (int p = 0; p < width; p++) {
            for (long i = 0; i < n; i++) {
                if ((code[i] >> p) & 1) out[bitpos >> 3] |= (uint8_t)(1u << (7 - (bitpos & 7)));
                bitpos++;
            }
        }
    }
}

static void unpack_planes(const uint8_t *in, long n, int width, int64_t *code) {
    if (n % 8 == 0) {
        long per = n / 8;
        /* Parallel over value ranges, not over planes: every plane ORs into the
           same code[i], so planes in parallel would race (that bug showed up as
           a 600x error the first time this loop was threaded). */
        const long chunk = 32768;
#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
        for (long i0 = 0; i0 < n; i0 += chunk) {
            long i1 = i0 + chunk < n ? i0 + chunk : n;
            for (int p = 0; p < width; p++) {
                const uint8_t *src = in + (long)p * per;
                for (long i = i0; i < i1; i += 8) {
                    uint8_t byte = src[i >> 3];
                    for (int k = 0; k < 8; k++)
                        code[i + k] |= (int64_t)((byte >> (7 - k)) & 1) << p;
                }
            }
        }
    } else {
        long bitpos = 0;
        for (int p = 0; p < width; p++) {
            for (long i = 0; i < n; i++) {
                int bit = (in[bitpos >> 3] >> (7 - (bitpos & 7))) & 1;
                if (bit) code[i] |= ((int64_t)1 << p);
                bitpos++;
            }
        }
    }
}

/* threads: 0 restores the default the process started with */
static int g_default_threads = 0;

int bzt2l_threads(int nthreads) {
#ifdef _OPENMP
    if (g_default_threads == 0) g_default_threads = omp_get_max_threads();
    omp_set_num_threads(nthreads > 0 ? nthreads : g_default_threads);
    return nthreads > 0 ? nthreads : g_default_threads;
#else
    (void)nthreads;
    return 1;
#endif
}

int bzt2l_max_threads(void) {
#ifdef _OPENMP
    return g_default_threads ? g_default_threads : omp_get_max_threads();
#else
    return 1;
#endif
}

/* ---------------------------------------------------------------- encode */
/* Returns bytes written, or -1 on error. */
long bzt2l_encode(const double *x, long n, int bits, long block, int planes,
                  int residual, double rel_tol, uint8_t *out, long cap) {
    if (!x || n <= 0 || bits < 8 || bits > 40 || block < 1) return -1;
    int mbits = bits - 1 - EBITS;
    if (mbits < 1) return -1;
    int width = 1 + EBITS + mbits;
    long nblocks = (n + block - 1) / block;
    long nbase = (n * (long)width + 7) / 8;
    long head = HEAD + 16 * nblocks;

    /* first pass: block ranges, base codes, residual flags */
    int64_t *code = NULL;
    uint8_t *flag = NULL;
    code = (int64_t *)malloc((size_t)n * sizeof(int64_t));
    flag = (uint8_t *)calloc((size_t)n, 1);
    if (!code || !flag) { free(code); free(flag); return -1; }

    double *lo = (double *)malloc((size_t)nblocks * sizeof(double));
    double *hi = (double *)malloc((size_t)nblocks * sizeof(double));
    if (!lo || !hi) { free(code); free(flag); free(lo); free(hi); return -1; }

    long nres = 0;
#ifdef _OPENMP
#pragma omp parallel for schedule(static) reduction(+ : nres)
#endif
    for (long b = 0; b < nblocks; b++) {
        long i0 = b * block;
        long i1 = i0 + block;
        if (i1 > n) i1 = n;
        double mn = x[i0], mx = x[i0];
        for (long i = i0 + 1; i < i1; i++) {
            if (x[i] < mn) mn = x[i];
            if (x[i] > mx) mx = x[i];
        }
        lo[b] = mn;
        hi[b] = mx;
        double rng = (mx > mn) ? (mx - mn) : 1.0;
        for (long i = i0; i < i1; i++) {
            double u = (x[i] - mn) / rng;
            int side = u > 0.5;
            double d = side ? 1.0 - u : u;
            int64_t c = (enc_d(d, mbits) << 1) | (int64_t)side;
            code[i] = c;
            double rec = dec_d(c >> 1, mbits);
            double uh = side ? 1.0 - rec : rec;
            double err = fabs(uh - u);
            if (residual && err > rel_tol) { flag[i] = 1; nres++; }
        }
    }

    long res_bytes = nres ? (4 + (long)nres * 4) : 0;
    for (long i = 0; i < n; i++) if (flag[i]) res_bytes += varint_len((uint64_t)i);
    long total = head + 4 + nbase + res_bytes;
    if (total > cap) { free(code); free(flag); free(lo); free(hi); return -1; }

    memset(out, 0, (size_t)total);
    memcpy(out, MAGIC, 4);
    out[4] = VERSION;
    put_be(out + 5, (uint64_t)n, 8);
    put_be(out + 13, (uint64_t)block, 8);
    put_be(out + 21, (uint64_t)nblocks, 8);
    put_be(out + 29, (uint64_t)bits, 4);
    put_be(out + 33, (uint64_t)nres, 4);
    put_be(out + 37, (uint64_t)planes, 4);   /* Python packs planes as I */
    out[41] = 1;                             /* flags */
    for (long b = 0; b < nblocks; b++) {
        memcpy(out + HEAD + 8 * b, &lo[b], 8);              /* little-endian f8 */
        memcpy(out + HEAD + 8 * nblocks + 8 * b, &hi[b], 8);
    }
    uint8_t *base = out + head + 4;
    uint8_t *res = base + nbase;

    pack_planes(code, n, width, base);

    if (nres) {
        uint8_t *rp = res;
        put_be(rp, (uint64_t)nres, 4);
        rp += 4;
        for (long i = 0; i < n; i++) if (flag[i]) rp += put_varint(rp, (uint64_t)i);
        for (long i = 0; i < n; i++) {
            if (!flag[i]) continue;
            long b = i / block;
            double rng = (hi[b] > lo[b]) ? (hi[b] - lo[b]) : 1.0;
            /* Python stores bzt32_encode(u_hat + (u - u_hat)) = bzt32_encode(u) */
            double u = (x[i] - lo[b]) / rng;
            if (u < 0.0) u = 0.0;
            if (u > 1.0) u = 1.0;
            int side = u > 0.5;
            double d = side ? 1.0 - u : u;
            float f = (float)d;
            uint32_t fb;
            memcpy(&fb, &f, 4);
            uint32_t c = ((uint32_t)side << 31) | (fb & 0x7FFFFFFFu);
            uint8_t tmp[4] = {(uint8_t)(c & 0xFF), (uint8_t)((c >> 8) & 0xFF),
                              (uint8_t)((c >> 16) & 0xFF), (uint8_t)((c >> 24) & 0xFF)};
            memcpy(rp, tmp, 4);                 /* little-endian u4 */
            rp += 4;
        }
    }
    uint32_t crc = crc32_buf(base, (size_t)(nbase + res_bytes));
    put_be(out + head, (uint64_t)crc, 4);

    free(code);
    free(flag);
    free(lo);
    free(hi);
    return total;
}

/* ---------------------------------------------------------------- decode */
long bzt2l_decode(const uint8_t *blob, long len, double *out, long n_out) {
    if (!blob || len < HEAD + 4) return -1;
    if (memcmp(blob, MAGIC, 4) != 0) return -2;
    if (blob[4] != VERSION) return -3;
    long n = (long)get_be(blob + 5, 8);
    long block = (long)get_be(blob + 13, 8);
    long nblocks = (long)get_be(blob + 21, 8);
    int bits = (int)get_be(blob + 29, 4);
    long nres = (long)get_be(blob + 33, 4);
    int planes = (int)get_be(blob + 37, 4);
    (void)planes;
    if (n <= 0 || n > n_out || block <= 0 || bits < 8 || bits > 40) return -4;
    if (nblocks != (n + block - 1) / block) return -5;
    int mbits = bits - 1 - EBITS;
    int width = 1 + EBITS + mbits;
    long nbase = (n * (long)width + 7) / 8;
    long head = HEAD + 16 * nblocks;
    if (len < head + 4 + nbase) return -6;
    uint32_t crc_stored = (uint32_t)get_be(blob + head, 4);
    const uint8_t *base = blob + head + 4;
    const uint8_t *res = base + nbase;
    long res_len = len - head - 4 - nbase;
    if (crc32_buf(base, (size_t)(nbase + res_len)) != crc_stored) return -7;

    const double *lo = (const double *)(blob + HEAD);
    const double *hi = (const double *)(blob + HEAD + 8 * nblocks);

    int64_t *code = (int64_t *)calloc((size_t)n, sizeof(int64_t));
    if (!code) return -8;
    unpack_planes(base, n, width, code);
#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
    for (long i = 0; i < n; i++) {
        int side = (int)(code[i] & 1);
        double rec = dec_d(code[i] >> 1, mbits);
        double u = side ? 1.0 - rec : rec;
        long b = i / block;
        double rng = (hi[b] > lo[b]) ? (hi[b] - lo[b]) : 1.0;
        out[i] = u * rng + lo[b];
    }

    if (nres) {
        if (res_len < 4) { free(code); return -9; }
        long count = (long)get_be(res, 4);
        if (count != nres) { free(code); return -10; }
        const uint8_t *rp = res + 4;
        const uint8_t *rend = res + res_len;
        long *idx = (long *)malloc((size_t)count * sizeof(long));
        if (!idx) { free(code); return -11; }
        for (long j = 0; j < count; j++) {
            uint64_t v = 0;
            int s = 0;
            for (;;) {
                if (rp >= rend) { free(idx); free(code); return -12; }
                uint8_t b = *rp++;
                v |= (uint64_t)(b & 0x7F) << s;
                if (!(b & 0x80)) break;
                s += 7;
                if (s > 63) { free(idx); free(code); return -13; }
            }
            if ((long)v >= n) { free(idx); free(code); return -14; }
            idx[j] = (long)v;
        }
        if ((long)(rend - rp) != count * 4) { free(idx); free(code); return -15; }
        for (long j = 0; j < count; j++) {
            uint32_t c;
            memcpy(&c, rp + 4 * j, 4);
            int side = (int)(c >> 31);
            float f;
            uint32_t fb = c & 0x7FFFFFFFu;
            memcpy(&f, &fb, 4);
            double d = (double)f;
            double u = side ? 1.0 - d : d;
            long i = idx[j];
            long b = i / block;
            double rng = (hi[b] > lo[b]) ? (hi[b] - lo[b]) : 1.0;
            out[i] = u * rng + lo[b];
        }
        free(idx);
    }
    free(code);
    return n;
}

/* ---------------------------------------------------------------- bench CLI */
#ifdef BZT2L_MAIN
#include <stdlib.h>
#include <time.h>

static double now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + 1e-9 * (double)ts.tv_nsec;
}

int main(int argc, char **argv) {
    long n = (argc > 1) ? atol(argv[1]) : 1000000;
    int bits = (argc > 2) ? atoi(argv[2]) : 14;
    long block = (argc > 3) ? atol(argv[3]) : 1024;
    double *x = malloc((size_t)n * sizeof(double));
    double *y = malloc((size_t)n * sizeof(double));
    if (!x || !y) return 1;
    for (long i = 0; i < n; i++) x[i] = 7000.0 + 300.0 * sin(0.01 * (double)i) + 0.05 * sin(3.7 * (double)i);
    long cap = (long)n * 8 + 1024 * 1024;
    uint8_t *buf = malloc((size_t)cap);
    if (!buf) return 1;

    double t0 = now();
    long wrote = bzt2l_encode(x, n, bits, block, 1, 1, 1e-4, buf, cap);
    double t1 = now();
    long got = bzt2l_decode(buf, wrote, y, n);
    double t2 = now();
    double err = 0.0;
    for (long i = 0; i < n; i++) {
        double e = fabs(y[i] - x[i]);
        if (e > err) err = e;
    }
    printf("n=%ld bits=%d block=%ld bytes=%ld ratio=%.2fx\n", n, bits, block, wrote,
           (double)(n * 8) / (double)wrote);
    printf("encode %.1f MB/s  decode %.1f MB/s  max_err %.3e  rc=%ld\n",
           (double)n * 8.0 / 1e6 / (t1 - t0), (double)n * 8.0 / 1e6 / (t2 - t1), err, got);
    free(x); free(y); free(buf);
    return 0;
}
#endif
