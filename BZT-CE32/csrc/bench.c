/* Native benchmark: encode/decode per format, plus the dot-product comparison that
 * quantifies the exact-accumulator mechanism. Emits CSV on stdout with --csv. */
#define _POSIX_C_SOURCE 200809L

#include "bzt.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static double now_ns(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec * 1e9 + ts.tv_nsec;
}

#define N 1000000

static double data[N], data2[N];
static float fa[N], fb[N];

static void fill(void)
{
    unsigned long long s = 88172645463325252ull;
    for (int i = 0; i < N; i++) {
        s ^= s << 13; s ^= s >> 7; s ^= s << 17;
        double u = (double)(s >> 11) / 9007199254740992.0;      /* [0,1) */
        double sign = (i & 1) ? -1.0 : 1.0;
        data[i] = sign * (1.0 + u * 127.0);                      /* inside the RING zone */
        data2[i] = sign * ldexp(1.0 + u, (int)(i % 40) - 20);
        fa[i] = (float)data2[i];
        fb[i] = (float)(u - 0.5);
    }
}

static void emit(const char *format, const char *op, double ns, long n, const char *note)
{
    printf("%s,%s,%.4f,%ld,%s\n", format, op, ns, n, note);
}

int main(int argc, char **argv)
{
    int csv = argc > 1 && !strcmp(argv[1], "--csv");
    printf("format,op,ns_per_op,n,note\n");
    fill();
    uint32_t *codes = malloc(sizeof(uint32_t) * N);
    double sink = 0;

    /* P24 (hardware binary32) */
    double t0 = now_ns();
    for (int i = 0; i < N; i++) codes[i] = p24_encode(data2[i]);
    double t1 = now_ns();
    emit("p24", "encode", (t1 - t0) / N, N, "float cast");
    t0 = now_ns();
    for (int i = 0; i < N; i++) sink += p24_decode(codes[i]);
    t1 = now_ns();
    emit("p24", "decode", (t1 - t0) / N, N, "float cast");

    /* Q16.16 */
    t0 = now_ns();
    for (int i = 0; i < N; i++) codes[i] = q1616_encode(data2[i]);
    t1 = now_ns();
    emit("q16.16", "encode", (t1 - t0) / N, N, "rint + clip");
    t0 = now_ns();
    for (int i = 0; i < N; i++) sink += q1616_decode(codes[i]);
    t1 = now_ns();
    emit("q16.16", "decode", (t1 - t0) / N, N, "int to double");

    /* adaptive formats */
    const afmt *fm[4] = {&BZT_A21, &BZT_A21_FIX, &BZT_A22, &BZT_A23};
    for (int k = 0; k < 4; k++) {
        const afmt *f = fm[k];
        t0 = now_ns();
        for (int i = 0; i < N; i++) codes[i] = af_encode(f, data2[i]);
        t1 = now_ns();
        emit(f->name, "encode", (t1 - t0) / N, N,
             f->grid ? "hull grid, integer path" : "uniform grid, integer path");
        t0 = now_ns();
        for (int i = 0; i < N; i++) sink += af_decode(f, codes[i]);
        t1 = now_ns();
        emit(f->name, "decode", (t1 - t0) / N, N, "branchless class dispatch");

        /* addition in-format: decode, add, encode (correctly rounded) */
        t0 = now_ns();
        for (int i = 0; i + 1 < N; i += 2)
            codes[i] = af_encode(f, af_decode(f, codes[i]) + af_decode(f, codes[i + 1]));
        t1 = now_ns();
        emit(f->name, "add(via double)+encode", (t1 - t0) / (N / 2), N / 2,
             "exact operand values, one rounding");
    }

    /* dot product: the exact-accumulator mechanism */
    acc_t acc;
    t0 = now_ns();
    acc_init(&acc);
    for (int i = 0; i < N; i++) acc_add_product_f32(&acc, fa[i], fb[i]);
    double exact = acc_result(&acc);
    t1 = now_ns();
    emit("p24", "dot_exact_accumulate", (t1 - t0) / N, N, "Kulisch bins, exact");
    t0 = now_ns();
    float naive = dot_naive_f32((const float *)fa, (const float *)fb, N);
    t1 = now_ns();
    emit("p24", "dot_sequential_f32", (t1 - t0) / N, N, "hardware float, sequential");
    t0 = now_ns();
    double d64 = dot_naive_f64((const float *)fa, (const float *)fb, N);
    t1 = now_ns();
    emit("float64", "dot_sequential_f64", (t1 - t0) / N, N, "hardware double, sequential");

    if (!csv) {
        printf("\n# dot product of %d float32 pairs\n", N);
        printf("# sequential f32 : %.17g  (rel err vs exact: %.3e)\n", (double)naive,
               fabs((double)naive - exact) / fabs(exact));
        printf("# sequential f64 : %.17g  (rel err vs exact: %.3e)\n", d64,
               fabs(d64 - exact) / fabs(exact));
        printf("# exact kulisch  : %.17g  (correctly rounded)\n", exact);
    }
    if (!csv) printf("#sink %g\n", sink);
    free(codes);
    return 0;
}
