/* bpack.c — bit darajasida jamlash (C, SIMD-friendly).
 *
 * Har bir son `width` bit bilan ketma-ket yoziladi. Python `bcodec.encode_bits_fixed`
 * bilan bir xil format, lekin 10-50x tez.
 */
#include <stdint.h>
#include <stddef.h>

size_t bpack_encode(const uint64_t *vals, size_t n, int width, unsigned char *out)
{
    size_t bitpos = 0;
    for (size_t i = 0; i < n; i++) {
        uint64_t v = vals[i];
        int remaining = width;
        while (remaining > 0) {
            size_t byte = bitpos >> 3;
            int off = (int)(bitpos & 7);
            int take = 8 - off;
            if (take > remaining) take = remaining;
            int shift = remaining - take;
            unsigned char chunk = (unsigned char)((v >> shift) & ((1u << take) - 1u));
            if (off == 0) out[byte] = 0;
            out[byte] |= (unsigned char)(chunk << (8 - off - take));
            bitpos += (size_t)take;
            remaining -= take;
        }
    }
    return (bitpos + 7) / 8;
}

void bpack_decode(const unsigned char *in, size_t n, int width, uint64_t *out)
{
    size_t bitpos = 0;
    for (size_t i = 0; i < n; i++) {
        uint64_t v = 0;
        int remaining = width;
        while (remaining > 0) {
            size_t byte = bitpos >> 3;
            int off = (int)(bitpos & 7);
            int take = 8 - off;
            if (take > remaining) take = remaining;
            unsigned char chunk = (unsigned char)((in[byte] >> (8 - off - take)) & ((1u << take) - 1u));
            v = (v << take) | chunk;
            bitpos += (size_t)take;
            remaining -= take;
        }
        out[i] = v;
    }
}
