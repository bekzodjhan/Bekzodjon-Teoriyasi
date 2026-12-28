/* Exhaustive verification over all 2^32 codes of the adaptive formats.
 *
 * Full range, every code: decodes without a trap, obeys its class contract, and is monotone
 * in code order inside its class (the only ordering claim the format makes, see SPEC §8).
 * Canonicality (`encode(decode(c)) == c`) is checked on every `--stride`-th code, because it
 * needs the encoder, which is the expensive side.
 *
 *   ./exhaustive --format a21 --shard 0 4 --stride 61      (one shard, CSV on stdout)
 *   python3 ../benchmarks/exhaustive.py                    (driver, all shards in parallel)
 */
#include "bzt.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    unsigned long long codes, canonical, noncanonical, ring_zero, body_in_zone,
                       reserved_body, inf_payload, nan_codes, checked_canonical,
                       below_double_resolution;
} counters;

static const afmt *by_name(const char *n)
{
    if (!strcmp(n, "a21")) return &BZT_A21;
    if (!strcmp(n, "a21_fix")) return &BZT_A21_FIX;
    if (!strcmp(n, "a22")) return &BZT_A22;
    if (!strcmp(n, "a23")) return &BZT_A23;
    return NULL;
}

static void scan(const afmt *f, uint64_t lo, uint64_t hi, uint64_t stride, counters *c)
{
    memset(c, 0, sizeof(*c));
    /* Ordering claim (SPEC §8): for the sign-magnitude key `sign ? ~code : code | 2^31`
     * the decoded value is non-decreasing. Sweeping raw codes therefore means: ascending
     * on the positive half, descending on the negative half, and restarting per class. */
    double prev[2][4];
    int have_prev[2][4] = {{0}};
    for (int sgn = 0; sgn < 2; sgn++)
        for (int cls = 0; cls < 4; cls++) prev[sgn][cls] = 0.0;
    for (uint64_t code = lo; code < hi; code++) {
        double v = af_decode(f, (uint32_t)code);
        c->codes++;
        unsigned cls = (unsigned)(code >> 29) & 3u;
        unsigned sgn = (unsigned)(code >> 31) & 1u;
        uint32_t payload = (uint32_t)code & ((1u << 29) - 1);
        if (cls == BZT_NAN) {
            c->nan_codes++;
            if (!isnan(v)) {
                fprintf(stderr, "NaN class decoded non-NaN: %08llx\n", (unsigned long long)code);
                exit(1);
            }
            continue;
        }
        if (cls == BZT_INF) {
            if (!isinf(v)) {
                fprintf(stderr, "INF class decoded finite: %08llx\n", (unsigned long long)code);
                exit(1);
            }
            if (payload) c->inf_payload++;
            continue;
        }
        if (!isfinite(v)) {
            if (cls != BZT_BODY || (payload >> f->M) != (unsigned)f->emax) {
                fprintf(stderr, "%s: unexpected infinity at %08llx\n", f->name,
                        (unsigned long long)code);
                exit(1);
            }
            c->reserved_body++;
            have_prev[sgn][cls] = 0;             /* infinity closes the ordered run */
            continue;
        }
        if (have_prev[sgn][cls]) {
            int bad = sgn ? (v > prev[sgn][cls]) : (v < prev[sgn][cls]);
            if (bad) {
                fprintf(stderr, "%s: monotonicity violated at %08llx (%.17g vs previous %.17g)\n",
                        f->name, (unsigned long long)code, v, prev[sgn][cls]);
                exit(1);
            }
        }
        prev[sgn][cls] = v;
        have_prev[sgn][cls] = 1;
        if (cls == BZT_RING && (payload >> f->F) == 0) { c->ring_zero++; continue; }
        if (cls == BZT_RING) {
            /* The finest hull binades of the residual are below binary64 resolution once
             * the nucleus is large (results/README.md, limitation L-3): such codes are
             * canonical in exact arithmetic but not representable as a double. */
            double n = floor(fabs(v));
            double gap = fabs(v) - n;
            double d = gap < 1.0 - gap ? gap : 1.0 - gap;
            /* need ulp(n) <= d * 2^-17 ; ulp(n) = 2^(ilogb(n)-52) */
            int e = ilogb(n > 0 ? n : 1.0);
            if (n > 0.0 && d > 0.0 && d < ldexp(1.0, e - 34)) {
                c->below_double_resolution++;
                continue;
            }
        }
        if (cls == BZT_BODY) {
            double a = fabs(v);
            if (a >= 1.0 && a < ldexp(1.0, f->N)) { c->body_in_zone++; continue; }
        }
        if (stride > 1 && ((code - lo) % stride) != 0) continue;
        c->checked_canonical++;
        if (af_encode(f, v) == (uint32_t)code) c->canonical++;
        else {
            if (c->noncanonical < 3)
                fprintf(stderr, "%s: non-canonical code %08llx (value %.17g -> %08x)\n",
                        f->name, (unsigned long long)code, v, af_encode(f, v));
            c->noncanonical++;
        }
    }
}

int main(int argc, char **argv)
{
    const char *name = "a21";
    int shard = 0, shards = 1;
    uint64_t stride = 1;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--format") && i + 1 < argc) name = argv[++i];
        else if (!strcmp(argv[i], "--shard") && i + 2 < argc) { shard = atoi(argv[++i]); shards = atoi(argv[++i]); }
        else if (!strcmp(argv[i], "--stride") && i + 1 < argc) stride = strtoull(argv[++i], NULL, 10);
    }
    const afmt *f = by_name(name);
    if (!f) { fprintf(stderr, "unknown format %s\n", name); return 2; }
    uint64_t per = (1ull << 32) / (uint64_t)shards;
    uint64_t lo = (uint64_t)shard * per;
    uint64_t hi = (shard == shards - 1) ? (1ull << 32) : lo + per;
    counters c;
    scan(f, lo, hi, stride, &c);
    printf("format,shard,shards,stride,codes,canonical,noncanonical,checked_canonical,"
           "below_double_resolution,ring_zero,body_in_zone,reserved_body,inf_payload,"
           "nan_codes\n");
    printf("%s,%d,%d,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu\n", f->name,
           shard, shards, (unsigned long long)stride, c.codes, c.canonical, c.noncanonical,
           c.checked_canonical, c.below_double_resolution, c.ring_zero, c.body_in_zone,
           c.reserved_body, c.inf_payload, c.nan_codes);
    return 0;
}
