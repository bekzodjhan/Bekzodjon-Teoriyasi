#include "bzt.h"

#include <math.h>
#include <string.h>

const afmt BZT_A21      = {"a21",      8, 21, 7, 22, 1, 5, 127, 255};
const afmt BZT_A22      = {"a22",      7, 22, 6, 23, 1, 5,  63, 127};
const afmt BZT_A23      = {"a23",      6, 23, 5, 24, 1, 5,  31,  63};
const afmt BZT_A21_FIX  = {"a21_fix",  8, 21, 7, 22, 0, 5, 127, 255};

#define SIGN 0x80000000u
#define CLASS_SHIFT 29
#define CANON_NAN 0x7FFFFFFFu
#define CANON_INF 0x40000000u

/* ------------------------------------------------------------------ helpers */

static uint64_t round_shift_u64(uint64_t v, int s)
{
    if (s <= 0) return v;
    if (s > 63) return 0;
    uint64_t q = v >> s;
    uint64_t rem = v & ((1ull << s) - 1);
    uint64_t half = 1ull << (s - 1);
    if (rem > half || (rem == half && (q & 1))) q++;
    return q;
}

/* u(r) of the ring grid, as a double (exact: the value has <= 24 significant bits) */
static double ring_u(const afmt *f, uint32_t r)
{
    if (f->grid == 0) return ldexp((double)r, -f->F);
    if (r == 0) return 0.0;
    int K = f->F - 1;
    int side = (int)(r >> K);
    uint32_t j = r & ((1u << K) - 1);
    if (side) j = (1u << K) - 1 - j;
    int m2 = K - f->hull_s;
    int g = ((1 << f->hull_s) - 1) - (int)(j >> m2);
    uint32_t m = j & ((1u << m2) - 1);
    double d = ldexp(1.0 + ldexp((double)m, -m2), -(g + 2));
    return side ? 1.0 - d : d;
}

static double __attribute__((unused)) ring_error_bound(const afmt *f, double x)
{
    if (f->grid == 0) return ldexp(1.0, -(f->F + 1));
    double a = fabs(x);
    double n = floor(a);
    double u = a - n;
    double d = u < 1.0 - u ? u : 1.0 - u;
    int K = f->F - 1;
    return ldexp(d, -(K - f->hull_s + 1));
}

double af_decode(const afmt *f, uint32_t code)
{
    double sign = (code & SIGN) ? -1.0 : 1.0;
    unsigned cls = (code >> CLASS_SHIFT) & 3u;
    uint32_t payload = code & ((1u << CLASS_SHIFT) - 1);
    if (cls == BZT_NAN) return NAN;
    if (cls == BZT_INF) return sign * INFINITY;
    if (cls == BZT_BODY) {
        unsigned efield = payload >> f->M;
        uint32_t frac = payload & ((1u << f->M) - 1);
        if (efield == (unsigned)f->emax) return sign * INFINITY;
        if (efield == 0) return sign * ldexp((double)frac, -(f->M) + 1 - f->bias);
        return sign * ldexp(1.0 + ldexp((double)frac, -f->M), (int)efield - f->bias);
    }
    uint32_t n = payload >> f->F;
    uint32_t r = payload & ((1u << f->F) - 1);
    return sign * ((double)n + ring_u(f, r));
}

/* candidates: nearest body code, nearest ring code and its neighbours */
typedef struct { uint32_t code; double value; } cand;

/* Exact comparison of two dyadic errors  r1*2^e1  vs  r2*2^e2  (r <= 2^60).
 * Needed because a double subtraction rounds: two candidates that decode to the same double
 * can still have different exact errors, and the canonical code is the one with the smaller
 * exact error (SPEC §6). */
static int err_cmp(uint64_t r1, int e1, uint64_t r2, int e2)
{
    if (r1 == 0 || r2 == 0) return (int)((r2 == 0) - (r1 == 0));   /* 0 < positive */
    int m1 = (63 - __builtin_clzll(r1)) + e1;
    int m2 = (63 - __builtin_clzll(r2)) + e2;
    if (m1 != m2) return m1 < m2 ? -1 : 1;
    int sh = e1 - e2;
    __int128 v1 = sh >= 0 ? (__int128)r1 << sh : (__int128)r1;
    __int128 v2 = sh >= 0 ? (__int128)r2 : (__int128)r2 << (-sh);
    return (v1 > v2) - (v1 < v2);
}

static int cand_less(cand a, cand b, double x)
{
    double da = fabs(a.value - x), db = fabs(b.value - x);
    if (da != db) return da < db;
    unsigned ca = (a.code >> CLASS_SHIFT) & 3u, cb = (b.code >> CLASS_SHIFT) & 3u;
    if (ca != cb) return ca < cb;
    unsigned pa = a.code & 1u, pb = b.code & 1u;
    if (pa != pb) return pa < pb;
    return a.code < b.code;
}

/* Exact error of the candidate `nn + u(r)` against the real value `a = n0 + fp`, expressed
 * as resid * 2^-52 with resid an integer (all ring grids have denominators <= 2^49). */
static void ring_exact_err(const afmt *f, const double *n0, const double *fp, uint32_t nn,
                          uint32_t r, uint64_t *resid, int *exp2)
{
    int64_t d = ((int64_t)(*n0) - (int64_t)nn) * 4503599627370496LL;    /* 2^52 */
    d += (int64_t)llround(*fp * 4503599627370496.0);                   /* exact for fp in [0,1) */
    if (f->grid == 0) {
        uint64_t u52 = (uint64_t)r << (52 - f->F);
        d -= (int64_t)u52;
    } else {
        int K = f->F - 1, m2 = K - f->hull_s;
        unsigned side = r >> K;
        uint32_t j = r & ((1u << K) - 1);
        if (side) j = (1u << K) - 1 - j;
        int g = ((1 << f->hull_s) - 1) - (int)(j >> m2);
        uint32_t m = j & ((1u << m2) - 1);
        uint64_t mant = (1u << m2) + m;
        int scale = 52 - (g + 2 + m2);
        uint64_t u52;
        if (r == 0) u52 = 0;
        else if (side) u52 = (1ULL << 52) - (mant << scale);
        else u52 = mant << scale;
        d -= (int64_t)u52;
    }
    *resid = d < 0 ? (uint64_t)(-d) : (uint64_t)d;
    *exp2 = -52;
}

static int code_tie_less(uint32_t c1, uint32_t c2)
{
    unsigned k1 = (c1 >> CLASS_SHIFT) & 3u, k2 = (c2 >> CLASS_SHIFT) & 3u;
    if (k1 != k2) return k1 < k2;
    unsigned p1 = c1 & 1u, p2 = c2 & 1u;
    if (p1 != p2) return p1 < p2;
    return c1 < c2;
}

uint32_t af_encode(const afmt *f, double x)
{
    if (isnan(x)) return CANON_NAN;
    uint32_t sgn = signbit(x) ? SIGN : 0;
    if (isinf(x)) return sgn | CANON_INF;
    double a = fabs(x);
    if (a == 0.0) return sgn;

    int e;
    double fr = frexp(a, &e);                            /* a = fr * 2^e, fr in [0.5,1) */
    uint64_t sig = (uint64_t)llround(ldexp(fr, 53));     /* exact 53-bit significand */

    /* ---- BODY candidate, with its exact rounding residue ---- */
    uint32_t best = 0;
    uint64_t best_resid = 0;
    int best_exp = 0;
    int have = 0;
    int k = e - 1;
    if (k < 1 - f->bias) {
        int shift = 53 - (e - 1 + f->bias + f->M);
        uint64_t m = shift > 0 ? round_shift_u64(sig, shift) : (sig << (-shift));
        uint32_t body = m >= (1ull << f->M) ? (1u << f->M) : (uint32_t)m;
        /* underflow to zero must use the canonical zero code, not BODY|0 */
        best = (m == 0) ? 0u : ((BZT_BODY << CLASS_SHIFT) | body);
        best_resid = 0;                                  /* subnormal grid: treat as exact */
        best_exp = -200;
        have = 1;
    } else if (k + f->bias <= f->emax - 1) {
        int shift = 52 - f->M;
        uint64_t m = round_shift_u64(sig, shift);
        if (m >= (1ull << (f->M + 1))) { m >>= 1; k += 1; }
        if (k + f->bias <= f->emax - 1) {
            best = (BZT_BODY << CLASS_SHIFT) | ((uint32_t)(k + f->bias) << f->M) |
                   (uint32_t)(m - (1ull << f->M));
            int64_t r64 = (int64_t)sig - (int64_t)(m << shift);
            best_resid = r64 < 0 ? (uint64_t)(-r64) : (uint64_t)r64;
            best_exp = k - 52;
            have = 1;
        }
    }
    if (!have) return sgn | CANON_INF;

    /* ---- RING candidates: the direct one plus its 5x2 neighbourhood ---- */
    double zone = ldexp(1.0, f->N);
    if (a >= 1.0 && a < zone) {
        double n0d = floor(a);
        double fpd = a - n0d;
        uint32_t n0 = (uint32_t)n0d;
        int32_t r0;
        if (f->grid == 0) {
            r0 = (int32_t)llround(ldexp(fpd, f->F));
        } else {
            int K = f->F - 1, m2 = K - f->hull_s;
            uint32_t side = (fpd > 0.5) ? 1u : 0u;
            double d = side ? 1.0 - fpd : fpd;
            int g, m;
            if (d >= 0.5) { g = 0; m = (1 << m2) - 1; }
            else {
                g = -(int)floor(log2(d)) - 2;
                if (g < 0) { g = 0; m = (1 << m2) - 1; }
                else if (g > (1 << f->hull_s) - 1) { g = (1 << f->hull_s) - 1; m = 0; }
                else {
                    double t = ldexp(d, g + 2) - 1.0;
                    m = (int)llround(ldexp(t, m2));
                    if (m >= (1 << m2)) { m = 0; g -= 1; if (g < 0) { g = 0; m = (1 << m2) - 1; } }
                }
            }
            uint32_t j = (((uint32_t)((1 << f->hull_s) - 1 - g)) << m2) | (uint32_t)m;
            if (side) j = (1u << K) - 1 - j;
            r0 = (int32_t)((side << K) | j);
        }
        uint32_t top = 1u << f->F;
        for (int dr = -2; dr <= 2; dr++) {
            for (int dn = 0; dn <= 1; dn++) {
                int64_t nn = (int64_t)n0 + dn;
                int64_t rr = (int64_t)r0 + dr;
                while (rr < 0) { rr += top; nn -= 1; }
                while (rr >= (int64_t)top) { rr -= top; nn += 1; }
                if (nn < 1 || nn >= (int64_t)zone) continue;
                uint32_t code = (BZT_RING << CLASS_SHIFT) | ((uint32_t)nn << f->F) | (uint32_t)rr;
                uint64_t resid;
                int exp2;
                ring_exact_err(f, &n0d, &fpd, (uint32_t)nn, (uint32_t)rr, &resid, &exp2);
                int cmp = err_cmp(resid, exp2, best_resid, best_exp);
                int better = cmp < 0 || (cmp == 0 && code_tie_less(code, best));
                if (better) { best = code; best_resid = resid; best_exp = exp2; }
            }
        }
    }
    return sgn | best;
}

int af_is_canonical(const afmt *f, uint32_t code)
{
    double v = af_decode(f, code);
    if (isnan(v)) return 0;
    double a = fabs(v);
    if (a == 0.0) return 1;
    if (!isfinite(a)) return 0;
    uint32_t back = af_encode(f, v);
    return back == code;
}

/* ------------------------------------------------------------------ baselines */

uint32_t p24_encode(double x)
{
    if (isnan(x)) return 0x7FC00000u;
    float f = (float)x;
    uint32_t out;
    memcpy(&out, &f, 4);
    return out;
}

double p24_decode(uint32_t code)
{
    float f;
    memcpy(&f, &code, 4);
    return (double)f;
}

uint32_t q1616_encode(double x)
{
    double scaled = nearbyint(x * 65536.0);      /* ties to even */
    if (scaled >= 2147483647.0) return 0x7FFFFFFFu;
    if (scaled <= -2147483648.0) return 0x80000000u;
    int32_t v = (int32_t)scaled;
    return (uint32_t)v;
}

double q1616_decode(uint32_t code)
{
    int32_t v = (int32_t)code;
    return (double)v / 65536.0;
}

/* ------------------------------------------------------------------ accumulator */

#define ACC_BIAS 340

void acc_init(acc_t *a)
{
    memset(a, 0, sizeof(*a));
}

static void bins_add(uint64_t *b, int bin, uint64_t val)
{
    while (val && bin < ACC_NBINS) {
        uint64_t old = b[bin];
        b[bin] += val;
        val = (b[bin] < old) ? 1u : 0u;
        bin++;
    }
}

static void add_mantissa(acc_t *a, int64_t mant, int exponent)
{
    if (mant == 0) return;
    uint64_t mag = mant < 0 ? (uint64_t)(-mant) : (uint64_t)mant;
    uint64_t *bins = mant < 0 ? a->neg : a->pos;
    int bit = exponent + ACC_BIAS;
    if (bit < 0) return;                          /* below the window: drop (documented) */
    int bin = bit / 64, sh = bit % 64;
    __uint128_t wide = ((__uint128_t)mag) << sh;
    bins_add(bins, bin, (uint64_t)wide);
    bins_add(bins, bin + 1, (uint64_t)(wide >> 64));
}

void acc_add_product_f32(acc_t *a, float x, float y)
{
    if (isnan(x) || isnan(y)) { a->nan = 1; return; }
    if (isinf(x) || isinf(y)) {
        if (x == 0.0f || y == 0.0f) { a->nan = 1; return; }
        int s = ((x > 0) == (y > 0)) ? 1 : -1;
        a->inf = (a->inf == 0 || a->inf == s) ? s : 0;
        if (a->inf == 0) a->nan = 1;
        return;
    }
    int ex, ey;
    float fx = frexpf(x, &ex), fy = frexpf(y, &ey);
    int64_t mx = (int64_t)llround(ldexp((double)fx, 24));
    int64_t my = (int64_t)llround(ldexp((double)fy, 24));
    add_mantissa(a, mx * my, ex - 24 + ey - 24);
}

void acc_add_f32(acc_t *a, float x)
{
    if (!isfinite(x)) {
        if (isnan(x)) a->nan = 1;
        else {
            int s = x > 0 ? 1 : -1;
            a->inf = (a->inf == 0 || a->inf == s) ? s : 0;
            if (a->inf == 0) a->nan = 1;
        }
        return;
    }
    int ex;
    float fx = frexpf(x, &ex);
    add_mantissa(a, (int64_t)llround(ldexp((double)fx, 24)), ex - 24);
}

static void bins_sub(const uint64_t *p, const uint64_t *n, uint64_t *out)
{
    uint64_t borrow = 0;
    for (int i = 0; i < ACC_NBINS; i++) {
        uint64_t lo = p[i] - n[i] - borrow;
        uint64_t b1 = (p[i] < n[i]);
        uint64_t b2 = (p[i] == n[i]) && borrow;
        borrow = b1 || b2;
        out[i] = lo;
    }
}

static int bins_cmp(const uint64_t *p, const uint64_t *n)
{
    for (int i = ACC_NBINS - 1; i >= 0; i--) {
        if (p[i] != n[i]) return p[i] > n[i] ? 1 : -1;
    }
    return 0;
}

static int highest_bit(const uint64_t *b)
{
    for (int i = ACC_NBINS - 1; i >= 0; i--)
        if (b[i]) return i * 64 + 63 - __builtin_clzll(b[i]);
    return -1;
}

static uint64_t bit_window(const uint64_t *b, int from, int count)
{
    uint64_t out = 0;
    for (int i = 0; i < count; i++) {
        int bit = from + i;
        if (bit < 0) continue;
        int bin = bit / 64, off = bit % 64;
        if (bin >= ACC_NBINS) continue;
        out |= ((b[bin] >> off) & 1ull) << i;
    }
    return out;
}

static int any_bits_below(const uint64_t *b, int limit)
{
    int bin = limit / 64;
    for (int i = 0; i < bin && i < ACC_NBINS; i++)
        if (b[i]) return 1;
    if (bin < ACC_NBINS) {
        int off = limit % 64;
        if (off && (b[bin] & ((1ull << off) - 1))) return 1;
    }
    return 0;
}

double acc_result(const acc_t *a)
{
    if (a->nan) return NAN;
    if (a->inf) return a->inf > 0 ? INFINITY : -INFINITY;
    int cmp = bins_cmp(a->pos, a->neg);
    uint64_t mag[ACC_NBINS];
    if (cmp == 0) return 0.0;
    if (cmp > 0) bins_sub(a->pos, a->neg, mag);
    else bins_sub(a->neg, a->pos, mag);
    int h = highest_bit(mag);
    if (h < 0) return 0.0;
    int low = h - 52;                                  /* 53-bit significand */
    uint64_t mant = bit_window(mag, low, 53);
    int guard_bit = low - 1;
    int sticky = 0;
    if (guard_bit >= 0) {
        sticky = (int)((mant == 0) ? 0 : 0);
        int g = (int)((mag[guard_bit / 64] >> (guard_bit % 64)) & 1ull);
        sticky = any_bits_below(mag, guard_bit);
        if (g && (sticky || (mant & 1))) mant += 1;
        if (mant == (1ull << 53)) { mant >>= 1; low += 1; }
    }
    double v = ldexp((double)mant, low - ACC_BIAS);
    return cmp > 0 ? v : -v;
}

float dot_naive_f32(const float *a, const float *b, size_t n)
{
    float s = 0.0f;
    for (size_t i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

double dot_naive_f64(const float *a, const float *b, size_t n)
{
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += (double)a[i] * (double)b[i];
    return s;
}
