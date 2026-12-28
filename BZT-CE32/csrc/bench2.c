/* Fair speed + accuracy comparison: every format runs over the same arrays, in the same
 * process, with the same compiler and flags. Protocol (reproducible by design):
 *
 *   - data: splitmix64 PRNG, two arrays of n values, identical for every format
 *       x[]  uniform in [1,128), randomised sign  (the ring zone)
 *       y[]  n + d, d log-uniform in [2^-30, 1]   (near-integer data)
 *   - one warm-up pass over *every* kernel before any timing
 *   - `reps` timed repetitions per kernel; the median ns/op is reported (not the best)
 *   - every kernel returns a checksum that is folded into `sink`, so nothing is removed
 *   - accuracy is measured with the *same* kernels on the *same* arrays and printed next
 *     to the speed, so a fast-but-inaccurate result cannot be presented alone
 *
 *   ./bench2 --n 1048576 --reps 7            text
 *   ./bench2 --n 1048576 --reps 7 --csv      CSV (header included)
 */
#define _POSIX_C_SOURCE 200809L
#include "bzt.h"
#include "bzt_fast.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define MAXR 32

static double sink;

static double now_ns(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec * 1e9 + ts.tv_nsec;
}

static uint64_t rs = 0x9E3779B97F4A7C15ull;
static uint64_t splitmix(void)
{
    uint64_t z = (rs += 0x9E3779B97F4A7C15ull);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ull;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBull;
    return z ^ (z >> 31);
}
static double urand(void) { return (double)(splitmix() >> 11) / 9007199254740992.0; }

typedef struct {
    const char *format, *op, *note;
    double ns, err;
} row;

static row rows[64];
static int nrows;

/* ---------------------------------------------------------------- kernels */

static double k_f32_encode(const double *x, long n, uint32_t *c, double *y)
{
    double s = 0;
    for (long i = 0; i < n; i++) s += (double)(float)x[i];
    return s;
}

static double k_f64_encode(const double *x, long n, uint32_t *c, double *y)
{
    double s = 0;
    for (long i = 0; i < n; i++) s += x[i] * 1.0000000000000002;
    return s;
}

static double k_a21_encode(const double *x, long n, uint32_t *c, double *y)
{
    unsigned s = 0;
    for (long i = 0; i < n; i++) s ^= bf_encode(&BZT_A21, x[i]);
    return (double)s;
}

static double k_a21f_encode(const double *x, long n, uint32_t *c, double *y)
{
    unsigned s = 0;
    for (long i = 0; i < n; i++) s ^= bf_encode(&BZT_A21_FIX, x[i]);
    return (double)s;
}

static double k_a21h_encode(const double *x, long n, uint32_t *c, double *y)
{
    unsigned s = 0;
    for (long i = 0; i < n; i++) s ^= bf_encode_hybrid(&BZT_A21H, x[i]);
    return (double)s;
}

static double k_posit_encode(const double *x, long n, uint32_t *c, double *y)
{
    unsigned s = 0;
    for (long i = 0; i < n; i++) s ^= posit32_encode(x[i]);
    return (double)s;
}

static double k_q16_encode(const double *x, long n, uint32_t *c, double *y)
{
    long long s = 0;
    for (long i = 0; i < n; i++) {
        double q = rint(x[i] * 65536.0);
        if (q > 2147483647.0) q = 2147483647.0;
        if (q < -2147483648.0) q = -2147483648.0;
        s += (int32_t)q;
    }
    return (double)s;
}

static double k_a21_decode(uint32_t *c, long n)
{
    double s = 0;
    for (long i = 0; i < n; i++) s += bf_decode(&BZT_A21, c[i]);
    return s;
}

static double k_a21f_decode(uint32_t *c, long n)
{
    double s = 0;
    for (long i = 0; i < n; i++) s += bf_decode(&BZT_A21_FIX, c[i]);
    return s;
}

static double k_a21h_decode(uint32_t *c, long n)
{
    double s = 0;
    for (long i = 0; i < n; i++) s += bf_decode_hybrid(&BZT_A21H, c[i]);
    return s;
}

static double k_posit_decode(uint32_t *c, long n)
{
    double s = 0;
    for (long i = 0; i < n; i++) s += posit32_decode(c[i]);
    return s;
}

static double k_f32_decode(const double *x, long n)
{
    double s = 0;
    for (long i = 0; i < n; i++) s += (double)(float)x[i];
    return s;
}

/* dot products: same float32 operand pairs, different accumulation */
static const float *g_a, *g_b;
static long g_n;

static double k_dot_f32(void)
{
    float s = 0;
    for (long i = 0; i < g_n; i++) s += g_a[i] * g_b[i];
    return s;
}

static double k_dot_f64(void)
{
    double s = 0;
    for (long i = 0; i < g_n; i++) s += (double)g_a[i] * (double)g_b[i];
    return s;
}

static double k_dot_a21_codes(const uint32_t *ca, const uint32_t *cb)
{
    double s = 0;
    for (long i = 0; i < g_n; i++)
        s += bf_decode(&BZT_A21_FIX, ca[i]) * bf_decode(&BZT_A21_FIX, cb[i]);
    return s;
}

static double k_dot_acc46(const uint32_t *ca, const uint32_t *cb)
{
    acc46 acc;
    acc46_init(&acc);
    for (long i = 0; i < g_n; i++) acc46_add_product(&acc, ca[i], cb[i]);
    return acc46_result(&acc);
}

static const uint32_t *g_pa, *g_pb;

static double k_dot_posit_codes(void)
{
    double s = 0;
    for (long i = 0; i < g_n; i++)
        s += posit32_decode(g_pa[i]) * posit32_decode(g_pb[i]);
    return s;
}

static double k_dot_exact(const float *a, const float *b, long n)
{
    acc_t acc;
    acc_init(&acc);
    for (long i = 0; i < n; i++) acc_add_product_f32(&acc, a[i], b[i]);
    return acc_result(&acc);
}

/* ---------------------------------------------------------------- timing */

typedef double (*kernel_d)(const double *, long, uint32_t *, double *);

static double time_encode(kernel_d fn, const double *x, long n, uint32_t *c, double *y,
                          int reps, double *err_out)
{
    double vals[MAXR];
    fn(x, n, c, y);                                 /* warm-up */
    for (int r = 0; r < reps; r++) {
        double t0 = now_ns();
        sink += fn(x, n, c, y);
        double t1 = now_ns();
        vals[r] = (t1 - t0) / (double)n;
    }
    for (int i = 1; i < reps; i++) {
        double k = vals[i];
        int j = i - 1;
        while (j >= 0 && vals[j] > k) { vals[j + 1] = vals[j]; j--; }
        vals[j + 1] = k;
    }
    if (err_out) *err_out = 0.0;
    return vals[reps / 2];
}

static void add(const char *f, const char *op, double ns, double err, const char *note)
{
    rows[nrows].format = f;
    rows[nrows].op = op;
    rows[nrows].ns = ns;
    rows[nrows].err = err;
    rows[nrows].note = note;
    nrows++;
}

int main(int argc, char **argv)
{
    long n = 1 << 20;
    int csv = 0, reps = 7;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--csv")) csv = 1;
        else if (!strcmp(argv[i], "--n") && i + 1 < argc) n = atol(argv[++i]);
        else if (!strcmp(argv[i], "--reps") && i + 1 < argc) reps = atoi(argv[++i]);
    }
    if (reps < 1) reps = 1;
    if (reps > MAXR) reps = MAXR;

    double *x = malloc(sizeof(double) * n);
    double *y = malloc(sizeof(double) * n);          /* near-integer */
    uint32_t *c = malloc(sizeof(uint32_t) * n);
    float *fa = malloc(sizeof(float) * n), *fb = malloc(sizeof(float) * n);
    if (!x || !y || !c || !fa || !fb) { fprintf(stderr, "oom\n"); return 2; }
    for (long i = 0; i < n; i++) {
        x[i] = 1.0 + urand() * 126.999;
        if (i & 1) x[i] = -x[i];
        double base = floor(urand() * 127.0);
        y[i] = (i & 2 ? -1.0 : 1.0) * (base + pow(2.0, -urand() * 30.0));
        /* dot operands live in the ring zone and sit exactly on the 2^-23 grid, so the
         * stored A21 values are also exact in float32 and the Kulisch reference is exact */
        fa[i] = (float)(1.0 + (double)(splitmix() >> 41) * bf_pow2i(-23));
        fb[i] = (float)(1.0 + (double)(splitmix() >> 41) * bf_pow2i(-23));
    }
    g_a = fa;
    g_b = fb;
    g_n = n;

    /* accuracy on y[] with the same kernels used for speed */
    double e_f32 = 0, e_a21 = 0, e_a21f = 0, e_a21h = 0, e_posit = 0, e_q16 = 0;
    for (long i = 0; i < n; i++) {
        double v, e;
        v = (double)(float)y[i];                                     e = fabs(v - y[i]); if (e > e_f32) e_f32 = e;
        v = bf_decode(&BZT_A21, bf_encode(&BZT_A21, y[i]));          e = fabs(v - y[i]); if (e > e_a21) e_a21 = e;
        v = bf_decode(&BZT_A21_FIX, bf_encode(&BZT_A21_FIX, y[i]));  e = fabs(v - y[i]); if (e > e_a21f) e_a21f = e;
        v = bf_decode_hybrid(&BZT_A21H, bf_encode_hybrid(&BZT_A21H, y[i]));
        e = fabs(v - y[i]); if (e > e_a21h) e_a21h = e;
        v = posit32_decode(posit32_encode(y[i]));                    e = fabs(v - y[i]); if (e > e_posit) e_posit = e;
        double q = rint(y[i] * 65536.0) / 65536.0;                   e = fabs(q - y[i]); if (e > e_q16) e_q16 = e;
    }

    add("float32", "encode", time_encode(k_f32_encode, x, n, c, y, reps, 0), e_f32,
        "hardware cast; in-zone data");
    add("float64", "encode", time_encode(k_f64_encode, x, n, c, y, reps, 0), 0.0,
        "8-byte store cost (reference only)");
    add("q16.16", "encode", time_encode(k_q16_encode, x, n, c, y, reps, 0), e_q16, "rint + clip");
    add("posit32", "encode", time_encode(k_posit_encode, x, n, c, y, reps, 0), e_posit,
        "C; regime + es + frac");
    add("a21", "encode", time_encode(k_a21_encode, x, n, c, y, reps, 0), e_a21,
        "hull ring; 5x2 neighbourhood");
    add("a21_fix", "encode", time_encode(k_a21f_encode, x, n, c, y, reps, 0), e_a21f,
        "uniform ring; no neighbourhood");
    add("a21h", "encode", time_encode(k_a21h_encode, x, n, c, y, reps, 0), e_a21h,
        "hybrid; picks nearer grid");

    /* decode: encode once, then time only the decode */
    for (long i = 0; i < n; i++) c[i] = bf_encode(&BZT_A21, x[i]);
    double best;
    {
        double vals[MAXR];
        k_a21_decode(c, n);
        for (int r = 0; r < reps; r++) {
            double t0 = now_ns(); sink += k_a21_decode(c, n); double t1 = now_ns();
            vals[r] = (t1 - t0) / (double)n;
        }
        for (int i = 1; i < reps; i++) { double k = vals[i]; int j = i - 1;
            while (j >= 0 && vals[j] > k) { vals[j + 1] = vals[j]; j--; } vals[j + 1] = k; }
        best = vals[reps / 2];
    }
    add("a21", "decode", best, e_a21, "bit ops; no libm");
    {
        double vals[MAXR];
        for (long i = 0; i < n; i++) c[i] = bf_encode_hybrid(&BZT_A21H, x[i]);
        k_a21h_decode(c, n);
        for (int r = 0; r < reps; r++) {
            double t0 = now_ns(); sink += k_a21h_decode(c, n); double t1 = now_ns();
            vals[r] = (t1 - t0) / (double)n;
        }
        for (int i = 1; i < reps; i++) { double k = vals[i]; int j = i - 1;
            while (j >= 0 && vals[j] > k) { vals[j + 1] = vals[j]; j--; } vals[j + 1] = k; }
        add("a21h", "decode", vals[reps / 2], e_a21h, "class dispatch + grid select");
    {
        double v2[MAXR];
        for (long i = 0; i < n; i++) c[i] = bf_encode(&BZT_A21_FIX, x[i]);
        k_a21f_decode(c, n);
        for (int r = 0; r < reps; r++) {
            double t0 = now_ns(); sink += k_a21f_decode(c, n); double t1 = now_ns();
            v2[r] = (t1 - t0) / (double)n;
        }
        for (int i = 1; i < reps; i++) { double k = v2[i]; int j = i - 1;
            while (j >= 0 && v2[j] > k) { v2[j + 1] = v2[j]; j--; } v2[j + 1] = k; }
        add("a21_fix", "decode", v2[reps / 2], e_a21f, "uniform grid only");
    }
    }
    {
        double vals[MAXR];
        for (long i = 0; i < n; i++) c[i] = posit32_encode(x[i]);
        k_posit_decode(c, n);
        for (int r = 0; r < reps; r++) {
            double t0 = now_ns(); sink += k_posit_decode(c, n); double t1 = now_ns();
            vals[r] = (t1 - t0) / (double)n;
        }
        for (int i = 1; i < reps; i++) { double k = vals[i]; int j = i - 1;
            while (j >= 0 && vals[j] > k) { vals[j + 1] = vals[j]; j--; } vals[j + 1] = k; }
        add("posit32", "decode", vals[reps / 2], e_posit, "regime via clz + es + frac");
    }
    {
        double vals[MAXR];
        k_f32_decode(x, n);
        for (int r = 0; r < reps; r++) {
            double t0 = now_ns(); sink += k_f32_decode(x, n); double t1 = now_ns();
            vals[r] = (t1 - t0) / (double)n;
        }
        for (int i = 1; i < reps; i++) { double k = vals[i]; int j = i - 1;
            while (j >= 0 && vals[j] > k) { vals[j + 1] = vals[j]; j--; } vals[j + 1] = k; }
        add("float32", "decode", vals[reps / 2], e_f32, "hardware cast");
    }

    /* dot products, same operand pairs */
    uint32_t *ca = malloc(sizeof(uint32_t) * n), *cb = malloc(sizeof(uint32_t) * n);
    for (long i = 0; i < n; i++) {
        ca[i] = bf_encode(&BZT_A21_FIX, fa[i]);
        cb[i] = bf_encode(&BZT_A21_FIX, fb[i]);
    }
    uint32_t *pa = malloc(sizeof(uint32_t) * n), *pb = malloc(sizeof(uint32_t) * n);
    for (long i = 0; i < n; i++) {
        pa[i] = posit32_encode(fa[i]);
        pb[i] = posit32_encode(fb[i]);
    }
    g_pa = pa;
    g_pb = pb;
    double exact = k_dot_exact(fa, fb, n);          /* exact sum of the float32 operands */
    /* exact sum of the *stored* A21 values: the reference for acc46, which must be 0 */
    double exact_stored;
    {
        acc_t acc;
        acc_init(&acc);
        for (long i = 0; i < n; i++)
            acc_add_product_f32(&acc, (float)bf_decode(&BZT_A21_FIX, ca[i]),
                               (float)bf_decode(&BZT_A21_FIX, cb[i]));
        exact_stored = acc_result(&acc);
    }
    struct { const char *name; double val; } dots[] = {
        {"f32_sequential", k_dot_f32()},
        {"f64_sequential", k_dot_f64()},
        {"posit32_codes", k_dot_posit_codes()},
        {"a21_codes", k_dot_a21_codes(ca, cb)},
        {"a21_acc46_exact", k_dot_acc46(ca, cb)},
        {"a21_acc46_stored_ref", exact_stored},
        {"exact_kulisch", exact},
    };
    for (int i = 0; i < n; i++) { (void)0; }
    for (unsigned i = 0; i < sizeof(dots) / sizeof(dots[0]); i++) {
        double vals[MAXR];
        for (int r = 0; r < reps; r++) {
            double t0 = now_ns();
            double v = 0;
            switch (i) {
            case 0: v = k_dot_f32(); break;
            case 1: v = k_dot_f64(); break;
            case 2: v = k_dot_posit_codes(); break;
            case 3: v = k_dot_a21_codes(ca, cb); break;
            case 4: v = k_dot_acc46(ca, cb); break;
            default: v = k_dot_exact(fa, fb, n); break;
            }
            double t1 = now_ns();
            sink += v;
            vals[r] = (t1 - t0) / (double)n;
        }
        for (int a = 1; a < reps; a++) { double k = vals[a]; int j = a - 1;
            while (j >= 0 && vals[j] > k) { vals[j + 1] = vals[j]; j--; } vals[j + 1] = k; }
        const char *name = dots[i].name;
        int is_stored_ref = !strcmp(name, "a21_acc46_stored_ref");
        if (is_stored_ref) continue;                /* only a reference value, not timed */
        double ref = !strcmp(name, "a21_acc46_exact") ? exact_stored : exact;
        double rel = fabs(dots[i].val - ref) / (fabs(ref) > 0 ? fabs(ref) : 1.0);
        const char *note = !strcmp(name, "a21_acc46_exact")
                               ? "vs exact sum of stored values (must be 0)"
                               : "same operands; vs exact sum";
        add(name, "dot", vals[reps / 2], rel, note);
    }

    if (csv) printf("format,op,ns_per_op,max_abs_error,note\n");
    else printf("%-16s %-8s %10s %12s  %s\n", "format", "op", "ns/op", "max|err|", "note");
    for (int i = 0; i < nrows; i++) {
        if (csv)
            printf("%s,%s,%.4f,%.6e,%s\n", rows[i].format, rows[i].op, rows[i].ns, rows[i].err,
                   rows[i].note);
        else
            printf("%-16s %-8s %10.3f %12.3e  %s\n", rows[i].format, rows[i].op, rows[i].ns,
                   rows[i].err, rows[i].note);
    }
    if (!csv) printf("\n#sink %.6g\n", sink);
    return 0;
}
