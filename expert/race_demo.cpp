// race_demo.cpp — deterministic proof of the cross-group write in the
// original BZT package (src/bzt_hpc.cpp, pack30).
//
// The original parallelises groups of 4 values = 120 bit = 15 byte.
// For j = 3: bitpos = 90, byte = 11, shift = 2, and the loop writes
// 5 bytes (b = 0..4) -> bytes 11,12,13,14,15. Bytes 0..14 belong to the
// group, so byte 15 is the FIRST byte of the next group. `out[dst] |= ...`
// is a non-atomic read-modify-write, therefore two threads touch the same
// byte without synchronisation: a data race (latent corruption).
//
// Build: g++ -O2 -std=c++17 race_demo.cpp -o race_demo
// Run:   ./race_demo

#include <cstdint>
#include <cstdio>
#include <vector>

int main() {
    const size_t n = 64;                          // 16 groups of 4
    const size_t groups = (n + 3) / 4;
    const size_t bytes = (n * 30 + 7) / 8;
    std::vector<int> owner(bytes, -1);
    std::vector<int> owner_j(bytes, -1);
    bool bad = false;
    int crossings = 0;

    for (size_t g = 0; g < groups; ++g) {
        const uint64_t bitpos = uint64_t(g) * 120;
        for (size_t j = 0; j < 4; ++j) {
            const size_t idx = g * 4 + j;
            if (idx >= n) break;
            const uint64_t v = 123456789ull + idx;
            const uint64_t p = bitpos + j * 30;
            const size_t byte = size_t(p / 8);
            const unsigned shift = unsigned(p % 8);
            const uint64_t w = v << shift;
            for (unsigned b = 0; b < 5; ++b) {
                const size_t dst = byte + b;
                if (dst >= bytes) continue;
                if (owner[dst] != -1 && owner[dst] != int(g)) {
                    std::printf(
                        "CROSS-GROUP WRITE: group %d value j=%d wrote byte %zu, "
                        "then group %zu value j=%zu writes it again\n",
                        owner[dst], owner_j[dst], dst, g, j);
                    bad = true;
                    ++crossings;
                }
                owner[dst] = int(g);
                owner_j[dst] = int(j);
            }
        }
    }

    std::printf("groups=%zu bytes=%zu crossings=%d\n", groups, bytes, crossings);
    std::printf("%s\n", bad ? "BUG REPRODUCED: pack30 writes outside its group"
                            : "no cross-group writes");
    return bad ? 1 : 0;
}
