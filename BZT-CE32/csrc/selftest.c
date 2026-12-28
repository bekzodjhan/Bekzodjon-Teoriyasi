/* Compare the C encoder/decoder against vectors produced by the Python implementation.
 * stdin: lines of "<format> <hex bits of float64> <expected code as 8 hex digits>"
 */
#include "bzt.h"

#include <math.h>
#include <stdio.h>
#include <string.h>

static const afmt *by_name(const char *n)
{
    if (!strcmp(n, "a21")) return &BZT_A21;
    if (!strcmp(n, "a21_fix")) return &BZT_A21_FIX;
    if (!strcmp(n, "a22")) return &BZT_A22;
    if (!strcmp(n, "a23")) return &BZT_A23;
    return NULL;
}

int main(void)
{
    char name[32];
    unsigned long long bits;
    unsigned code;
    long n = 0, bad = 0;
    while (scanf("%31s %llx %x", name, &bits, &code) == 3) {
        double x;
        memcpy(&x, &bits, 8);
        const afmt *f = by_name(name);
        if (!f) { fprintf(stderr, "bad format %s\n", name); return 2; }
        unsigned got = af_encode(f, x);
        double back = af_decode(f, got);
        double want = af_decode(f, code);
        if (got != code) {
            if (bad < 10)
                fprintf(stderr, "%s x=%.17g expected %08x got %08x (decoded %.17g vs %.17g)\n",
                        name, x, code, got, back, want);
            bad++;
        }
        n++;
    }
    printf("vectors=%ld mismatches=%ld\n", n, bad);
    return bad ? 1 : 0;
}
