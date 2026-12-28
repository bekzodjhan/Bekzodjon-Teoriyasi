/* Fast path: integer-only encode/decode for the adaptive formats, the hybrid A21H,
 * posit32 es=2 (for a fair comparison) and the exact 2^-23 integer accumulator.
 *
 * Everything here must agree bit for bit with `bzt.c` (the readable reference) and with the
 * Python package. `selftest_fast` checks that over random doubles and over all vectors.
 */
#ifndef BZT_FAST_H
#define BZT_FAST_H

#include <stdint.h>
#include <stddef.h>

#include "bzt.h"

#define BF_SIGN 0x80000000u
#define BF_CLASS_SHIFT 29
#define BF_CANON_NAN 0x7FFFFFFFu
#define BF_CANON_INF 0x40000000u

/* hybrid: 00 = hull ring, 01 = BODY, 10 = uniform ring, 11 = inf (payload 0) / NaN */
extern const afmt BZT_A21H;

static inline double bf_pow2i(int e)
{
    union { uint64_t u; double d; } v;
    v.u = ((uint64_t)(e + 1023)) << 52;
    return v.d;
}

uint32_t bf_encode(const afmt *f, double x);
uint32_t bf_encode_hybrid(const afmt *f, double x);   /* A21H: hull or uniform, whichever is nearer */
double   bf_decode(const afmt *f, uint32_t code);
double   bf_decode_hybrid(const afmt *f, uint32_t code);

/* posit32 es = 2 (Posit Standard 2022), independent implementation */
uint32_t posit32_encode(double x);
double   posit32_decode(uint32_t code);

/* exact accumulation in units of 2^-23 (A21 zone values, +-2^39) */
typedef struct { int64_t v; int overflow; } acc23;
void     acc23_init(acc23 *a);
void     acc23_add(acc23 *a, double x);              /* rounds to 2^-23 */
void     acc23_add_code(acc23 *a, uint32_t code);    /* exact for |x| >= 0.5 */
void     acc23_add_code_hybrid(acc23 *a, uint32_t code);

/* exact dot product of two A21-fix code arrays: products live on the 2^-46 grid and are
 * accumulated in __int128, so the result is the exact sum of the *stored* values. */
typedef struct { __int128 v; int overflow; } acc46;
void     acc46_init(acc46 *a);
void     acc46_add_product(acc46 *a, uint32_t ca, uint32_t cb);
double   acc46_result(const acc46 *a);               /* rounds once, to binary64 */

#endif
