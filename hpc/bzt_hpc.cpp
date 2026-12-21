// bzt_hpc.cpp — BZT-30 HPC benchmark (audited, race-free, byte-exact).
//
// Fixes vs the original package (src/bzt_hpc.cpp):
//   * pack30 grouped 4 values = 120 bit = 15 byte, but the 4th value wrote
//     5 bytes starting at byte 11 -> byte 15 belongs to the NEXT group.
//     Non-atomic `out[dst] |= ...` on a shared byte is a data race (TSan
//     confirms it at bzt_hpc.cpp:41). Groups are now 8 values = 240 bit =
//     30 byte and each value writes only the bytes it owns.
//   * Baseline was a vector copy; now both memcpy and scalar uint32 writes.
//   * Added delta+varint (the strong baseline for sequential/clustered data).
//   * Added header accounting, peak RSS, min/median/max, CSV output.
//   * Added --dump-dir so the Python reference can verify byte-exactness.
//
// Build: g++ -O3 -march=native -std=c++17 -fopenmp bzt_hpc.cpp -o bzt_hpc
// Run:   ./bzt_hpc --n 10000000 --reps 5 --dataset uniform --threads 8

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iostream>
#include <random>
#include <string>
#include <unordered_map>
#include <vector>

#include <sys/resource.h>
#ifdef _OPENMP
#include <omp.h>
#endif

namespace {

constexpr uint32_t MAX_OFFSET = 999999999u;   // 2^29 < 1e9 <= 2^30
constexpr uint64_t BASE = 10000000000ull;
constexpr unsigned BITS = 30;
constexpr uint32_t MASK30 = (1u << 30) - 1u;
constexpr size_t GROUP = 8;                   // 8 * 30 = 240 bit = 30 byte
constexpr size_t GROUP_BYTES = 30;
constexpr size_t HEADER_BYTES = 32;           // magic, version, base, count, bits, crc

inline void pack_group(const uint32_t* in, uint8_t* out, size_t count) {
    // LSB-first bit order, identical to bzt_reference.pack30.
    for (size_t j = 0; j < count; ++j) {
        const size_t bitpos = j * BITS;
        const size_t byte = bitpos >> 3;
        const unsigned sh = static_cast<unsigned>(bitpos & 7);
        const uint64_t w = static_cast<uint64_t>(in[j]) << sh;
        const int nb = static_cast<int>((sh + BITS + 7) / 8);
        for (int b = 0; b < nb; ++b) {
            out[byte + b] |= static_cast<uint8_t>((w >> (8 * b)) & 0xFF);
        }
    }
}

inline void unpack_group(const uint8_t* in, size_t in_size, uint32_t* out, size_t count) {
    for (size_t j = 0; j < count; ++j) {
        const size_t bitpos = j * BITS;
        const size_t byte = bitpos >> 3;
        const unsigned sh = static_cast<unsigned>(bitpos & 7);
        const int nb = static_cast<int>((sh + BITS + 7) / 8);
        uint64_t w = 0;
        for (int b = 0; b < nb; ++b) {
            const size_t idx = byte + static_cast<size_t>(b);
            if (idx < in_size) w |= static_cast<uint64_t>(in[idx]) << (8 * b);
        }
        out[j] = static_cast<uint32_t>((w >> sh) & MASK30);
    }
}

std::vector<uint8_t> pack30(const std::vector<uint32_t>& in, int threads) {
    const size_t n = in.size();
    const size_t groups = (n + GROUP - 1) / GROUP;
    std::vector<uint8_t> padded(groups * GROUP_BYTES, 0);
#ifdef _OPENMP
#pragma omp parallel for schedule(static) num_threads(threads)
#endif
    for (long long gg = 0; gg < static_cast<long long>(groups); ++gg) {
        const size_t g = static_cast<size_t>(gg);
        const size_t idx = g * GROUP;
        const size_t cnt = std::min(GROUP, n - idx);
        pack_group(&in[idx], &padded[g * GROUP_BYTES], cnt);
    }
    padded.resize((n * BITS + 7) / 8);
    return padded;
}

std::vector<uint32_t> unpack30(const std::vector<uint8_t>& in, size_t n, int threads) {
    std::vector<uint32_t> out(n);
    const size_t groups = (n + GROUP - 1) / GROUP;
#ifdef _OPENMP
#pragma omp parallel for schedule(static) num_threads(threads)
#endif
    for (long long gg = 0; gg < static_cast<long long>(groups); ++gg) {
        const size_t g = static_cast<size_t>(gg);
        const size_t idx = g * GROUP;
        const size_t cnt = std::min(GROUP, n - idx);
        const size_t offset = g * GROUP_BYTES;
        unpack_group(&in[offset], in.size() - offset, &out[idx], cnt);
    }
    return out;
}

// 8 qiymat = 240 bit = 30 bayt, to'liq ochilgan (branchsiz) variant.
inline void pack8(const uint32_t* v, uint8_t* dst) {
    const uint64_t v0 = v[0] & MASK30, v1 = v[1] & MASK30;
    const uint64_t v2 = v[2] & MASK30, v3 = v[3] & MASK30;
    const uint64_t v4 = v[4] & MASK30, v5 = v[5] & MASK30;
    const uint64_t v6 = v[6] & MASK30, v7 = v[7] & MASK30;
    const uint64_t w0 = v0 | (v1 << 30) | ((v2 & 0xF) << 60);
    const uint64_t w1 = (v2 >> 4) | (v3 << 26) | ((v4 & 0xFF) << 56);
    const uint64_t w2 = (v4 >> 8) | (v5 << 22) | ((v6 & 0xFFF) << 52);
    const uint64_t w3 = (v6 >> 12) | (v7 << 18);
    std::memcpy(dst, &w0, 8);
    std::memcpy(dst + 8, &w1, 8);
    std::memcpy(dst + 16, &w2, 8);
    std::memcpy(dst + 24, &w3, 6);
}

inline void unpack8(const uint8_t* src, uint32_t* out) {
    uint64_t w0 = 0, w1 = 0, w2 = 0, w3 = 0;
    std::memcpy(&w0, src, 8);
    std::memcpy(&w1, src + 8, 8);
    std::memcpy(&w2, src + 16, 8);
    std::memcpy(&w3, src + 24, 6);
    out[0] = static_cast<uint32_t>(w0 & MASK30);
    out[1] = static_cast<uint32_t>((w0 >> 30) & MASK30);
    out[2] = static_cast<uint32_t>(((w0 >> 60) | (w1 << 4)) & MASK30);
    out[3] = static_cast<uint32_t>((w1 >> 26) & MASK30);
    out[4] = static_cast<uint32_t>(((w1 >> 56) | (w2 << 8)) & MASK30);
    out[5] = static_cast<uint32_t>((w2 >> 22) & MASK30);
    out[6] = static_cast<uint32_t>(((w2 >> 52) | (w3 << 12)) & MASK30);
    out[7] = static_cast<uint32_t>((w3 >> 18) & MASK30);
}

std::vector<uint8_t> pack30_fast(const std::vector<uint32_t>& in, int threads) {
    const size_t n = in.size();
    const size_t groups = (n + GROUP - 1) / GROUP;
    std::vector<uint8_t> out(groups * GROUP_BYTES, 0);
#ifdef _OPENMP
#pragma omp parallel for schedule(static) num_threads(threads)
#endif
    for (long long gg = 0; gg < static_cast<long long>(groups); ++gg) {
        const size_t g = static_cast<size_t>(gg);
        const size_t idx = g * GROUP;
        if (idx + GROUP <= n) {
            pack8(&in[idx], &out[g * GROUP_BYTES]);
        } else {
            pack_group(&in[idx], &out[g * GROUP_BYTES], n - idx);
        }
    }
    out.resize((n * BITS + 7) / 8);
    return out;
}

std::vector<uint32_t> unpack30_fast(const std::vector<uint8_t>& in, size_t n, int threads) {
    std::vector<uint32_t> out(n);
    const size_t groups = (n + GROUP - 1) / GROUP;
#ifdef _OPENMP
#pragma omp parallel for schedule(static) num_threads(threads)
#endif
    for (long long gg = 0; gg < static_cast<long long>(groups); ++gg) {
        const size_t g = static_cast<size_t>(gg);
        const size_t idx = g * GROUP;
        if (idx + GROUP <= n) {
            unpack8(&in[g * GROUP_BYTES], &out[idx]);
        } else {
            unpack_group(&in[g * GROUP_BYTES], in.size() - g * GROUP_BYTES, &out[idx], n - idx);
        }
    }
    return out;
}


// ── adaptiv blok kodek: const / FOR / delta / BZT-30 / raw32 ─────────────
constexpr size_t ABLOCK = 256;
constexpr size_t AHDR = 18;   // blen u32, mode u8, bits u8, base u32, min_d u64

static inline unsigned bitlen64(uint64_t x) {
    return x ? 64u - static_cast<unsigned>(__builtin_clzll(x)) : 0u;
}
static inline uint64_t zigzag(int64_t v) {
    return (static_cast<uint64_t>(v) << 1) ^ static_cast<uint64_t>(v >> 63);
}
static inline int64_t unzigzag(uint64_t v) {
    return static_cast<int64_t>(v >> 1) ^ -static_cast<int64_t>(v & 1);
}

struct BitOut {
    uint8_t* p;
    size_t o = 0;
    unsigned __int128 acc = 0;
    unsigned bits = 0;
    void put(uint64_t v, unsigned n) {
        if (n == 0) return;
        acc |= static_cast<unsigned __int128>(v) << bits;
        bits += n;
        while (bits >= 64) {
            const uint64_t w = static_cast<uint64_t>(acc);
            std::memcpy(p + o, &w, 8);
            o += 8;
            acc >>= 64;
            bits -= 64;
        }
    }
    void flush() {
        if (bits == 0) return;
        const uint64_t w = static_cast<uint64_t>(acc);
        const size_t nb = (bits + 7) / 8;
        std::memcpy(p + o, &w, nb);
        o += nb;
        bits = 0;
        acc = 0;
    }
};

struct BitIn {
    const uint8_t* p;
    size_t size;
    size_t o = 0;
    unsigned __int128 acc = 0;
    unsigned bits = 0;
    uint64_t get(unsigned n) {
        if (n == 0) return 0;
        while (bits < n) {
            uint64_t w = 0;
            const size_t take = o < size ? std::min<size_t>(8, size - o) : 0;
            std::memcpy(&w, p + o, take);
            o += 8;
            acc |= static_cast<unsigned __int128>(w) << bits;
            bits += 64;
        }
        const uint64_t mask = (n >= 64) ? ~0ULL : ((1ULL << n) - 1);
        const uint64_t v = static_cast<uint64_t>(acc) & mask;
        acc >>= n;
        bits -= n;
        return v;
    }
};

// Blokni kodlaydi, umumiy uzunlikni (18 bayt sarlavha bilan) qaytaradi.
static size_t encode_block(const uint32_t* v, size_t cnt, uint8_t* dst) {
    uint32_t mn = v[0], mx = v[0];
    for (size_t i = 1; i < cnt; ++i) {
        mn = std::min(mn, v[i]);
        mx = std::max(mx, v[i]);
    }

    size_t best = AHDR + 4 * cnt;      // raw32
    uint8_t mode = 4, bits = 0;
    uint32_t base = 0;
    uint64_t min_d = 0;

    if (mn == mx) {
        best = AHDR; mode = 0; base = mn;
    } else {
        const unsigned fb = bitlen64(static_cast<uint64_t>(mx - mn));
        const size_t for_len = AHDR + (static_cast<size_t>(fb) * cnt + 7) / 8;
        if (for_len < best) { best = for_len; mode = 1; bits = static_cast<uint8_t>(fb); base = mn; }

        if (cnt >= 2) {
            uint64_t dmn = zigzag(static_cast<int64_t>(v[1]) - static_cast<int64_t>(v[0]));
            uint64_t dmx = dmn;
            for (size_t i = 2; i < cnt; ++i) {
                const uint64_t d = zigzag(static_cast<int64_t>(v[i]) - static_cast<int64_t>(v[i - 1]));
                dmn = std::min(dmn, d);
                dmx = std::max(dmx, d);
            }
            const unsigned db = bitlen64(dmx - dmn);
            const size_t dl = AHDR + (static_cast<size_t>(db) * (cnt - 1) + 7) / 8;
            if (dl < best) { best = dl; mode = 2; bits = static_cast<uint8_t>(db); base = v[0]; min_d = dmn; }
        }

        if (mx < (1u << 30)) {
            const size_t bl = AHDR + (30 * cnt + 7) / 8;
            if (bl < best) { best = bl; mode = 3; bits = 30; base = 0; }
        }
    }

    const uint32_t len32 = static_cast<uint32_t>(best);
    std::memcpy(dst, &len32, 4);
    dst[4] = mode;
    dst[5] = bits;
    std::memcpy(dst + 6, &base, 4);
    std::memcpy(dst + 10, &min_d, 8);

    uint8_t* payload = dst + AHDR;
    switch (mode) {
        case 0:
            break;
        case 1: {
            BitOut bw{payload};
            for (size_t i = 0; i < cnt; ++i) bw.put(v[i] - base, bits);
            bw.flush();
            break;
        }
        case 2: {
            BitOut bw{payload};
            for (size_t i = 1; i < cnt; ++i) {
                const uint64_t d = zigzag(static_cast<int64_t>(v[i]) - static_cast<int64_t>(v[i - 1]));
                bw.put(d - min_d, bits);
            }
            bw.flush();
            break;
        }
        case 3: {
            BitOut bw{payload};
            for (size_t i = 0; i < cnt; ++i) bw.put(v[i], 30);
            bw.flush();
            break;
        }
        default:
            std::memcpy(payload, v, cnt * 4);
            break;
    }
    return best;
}

// Blokni ochadi; `avail` — shu blokdan boshlab mavjud baytlar soni.
static void decode_block(const uint8_t* src, size_t avail, size_t cnt, uint32_t* out) {
    uint32_t blen = 0, base = 0;
    uint64_t min_d = 0;
    std::memcpy(&blen, src, 4);
    const uint8_t mode = src[4];
    const uint8_t bits = src[5];
    std::memcpy(&base, src + 6, 4);
    std::memcpy(&min_d, src + 10, 8);
    const size_t plen = blen > AHDR ? std::min(blen - AHDR, avail > AHDR ? avail - AHDR : 0) : 0;
    BitIn br{src + AHDR, plen};
    switch (mode) {
        case 0:
            for (size_t i = 0; i < cnt; ++i) out[i] = base;
            break;
        case 1:
            for (size_t i = 0; i < cnt; ++i) out[i] = base + static_cast<uint32_t>(br.get(bits));
            break;
        case 2: {
            uint32_t prev = base;
            out[0] = prev;
            for (size_t i = 1; i < cnt; ++i) {
                prev = static_cast<uint32_t>(static_cast<int64_t>(prev) +
                                             unzigzag(min_d + br.get(bits)));
                out[i] = prev;
            }
            break;
        }
        case 3:
            for (size_t i = 0; i < cnt; ++i) out[i] = static_cast<uint32_t>(br.get(30));
            break;
        default:
            std::memcpy(out, src + AHDR, cnt * 4);
            break;
    }
}

std::vector<uint8_t> pack_adaptive(const std::vector<uint32_t>& in, int threads) {
    const size_t n = in.size();
    const size_t blocks = (n + ABLOCK - 1) / ABLOCK;
    std::vector<size_t> lens(blocks, 0);
#ifdef _OPENMP
#pragma omp parallel for schedule(static) num_threads(threads)
#endif
    for (long long b = 0; b < static_cast<long long>(blocks); ++b) {
        const size_t i = static_cast<size_t>(b) * ABLOCK;
        const size_t cnt = std::min(ABLOCK, n - i);
        uint8_t tmp[AHDR + ABLOCK * 8 + 16];
        lens[static_cast<size_t>(b)] = encode_block(&in[i], cnt, tmp);
    }
    std::vector<size_t> off(blocks + 1, 0);
    for (size_t b = 0; b < blocks; ++b) off[b + 1] = off[b] + lens[b];
    std::vector<uint8_t> out(off[blocks]);
#ifdef _OPENMP
#pragma omp parallel for schedule(static) num_threads(threads)
#endif
    for (long long b = 0; b < static_cast<long long>(blocks); ++b) {
        const size_t i = static_cast<size_t>(b) * ABLOCK;
        const size_t cnt = std::min(ABLOCK, n - i);
        uint8_t tmp[AHDR + ABLOCK * 8 + 16];
        const size_t len = encode_block(&in[i], cnt, tmp);
        std::memcpy(&out[off[static_cast<size_t>(b)]], tmp, len);
    }
    return out;
}

std::vector<uint32_t> unpack_adaptive(const std::vector<uint8_t>& in, size_t n, int threads) {
    std::vector<uint32_t> out(n);
    const size_t blocks = (n + ABLOCK - 1) / ABLOCK;
    std::vector<size_t> off(blocks + 1, 0);
    for (size_t b = 0; b < blocks; ++b) {
        uint32_t blen = 0;
        std::memcpy(&blen, &in[off[b]], 4);
        off[b + 1] = off[b] + blen;
    }
#ifdef _OPENMP
#pragma omp parallel for schedule(static) num_threads(threads)
#endif
    for (long long b = 0; b < static_cast<long long>(blocks); ++b) {
        const size_t i = static_cast<size_t>(b) * ABLOCK;
        const size_t cnt = std::min(ABLOCK, n - i);
        const size_t o = off[static_cast<size_t>(b)];
        decode_block(&in[o], in.size() - o, cnt, &out[i]);
    }
    return out;
}


// ── global lug'at kodegi: qiymatlar kam bo'lsa, indekslar bit bilan ─────
std::vector<uint8_t> pack_dict(const std::vector<uint32_t>& in, int threads) {
    (void)threads;
    const size_t n = in.size();
    std::unordered_map<uint32_t, uint32_t> pos;
    std::vector<uint32_t> dict;
    pos.reserve(4096);
    bool overflow = false;
    for (uint32_t v : in) {
        auto it = pos.find(v);
        if (it == pos.end()) {
            if (dict.size() >= 65536) { overflow = true; break; }
            pos.emplace(v, static_cast<uint32_t>(dict.size()));
            dict.push_back(v);
        }
    }
    if (overflow || (dict.empty() && n > 0)) {
        std::vector<uint8_t> out(4 + 4 * n + 8, 0);
        const uint32_t raw = 0xFFFFFFFFu;
        std::memcpy(out.data(), &raw, 4);
        std::memcpy(out.data() + 4, in.data(), 4 * n);
        out.resize(4 + 4 * n);
        return out;
    }
    const unsigned bits = bitlen64(dict.size() > 1 ? dict.size() - 1 : 0);
    const size_t payload = (static_cast<size_t>(bits) * n + 7) / 8;
    std::vector<uint8_t> out(5 + dict.size() * 4 + payload + 8, 0);
    const uint32_t dsz = static_cast<uint32_t>(dict.size());
    std::memcpy(out.data(), &dsz, 4);
    out[4] = static_cast<uint8_t>(bits);
    std::memcpy(out.data() + 5, dict.data(), dict.size() * 4);
    BitOut bw{out.data() + 5 + dict.size() * 4};
    for (uint32_t v : in) bw.put(pos[v], bits);
    bw.flush();
    out.resize(5 + dict.size() * 4 + payload);
    return out;
}

std::vector<uint32_t> unpack_dict(const std::vector<uint8_t>& in, size_t n, int threads) {
    uint32_t dsz = 0;
    std::memcpy(&dsz, in.data(), 4);
    if (dsz == 0xFFFFFFFFu) {
        std::vector<uint32_t> out(n);
        std::memcpy(out.data(), in.data() + 4, 4 * n);
        return out;
    }
    const unsigned bits = in[4];
    std::vector<uint32_t> dict(dsz);
    std::memcpy(dict.data(), in.data() + 5, static_cast<size_t>(dsz) * 4);
    const size_t payload = in.size() - 5 - static_cast<size_t>(dsz) * 4;
    std::vector<uint32_t> out(n);
#ifdef _OPENMP
#pragma omp parallel for schedule(static) num_threads(threads)
#endif
    for (long long b = 0; b < static_cast<long long>(n); b += 4096) {
        const size_t i = static_cast<size_t>(b);
        const size_t cnt = std::min<size_t>(4096, n - i);
        BitIn br{in.data() + 5 + static_cast<size_t>(dsz) * 4 + (i / 4096) * 4096 * bits / 8,
                 payload - (i / 4096) * 4096 * bits / 8};
        for (size_t j = 0; j < cnt; ++j) out[i + j] = dict[static_cast<size_t>(br.get(bits))];
    }
    return out;
}

void put_varint(std::vector<uint8_t>& out, uint64_t v) {
    while (v >= 0x80) {
        out.push_back(static_cast<uint8_t>((v & 0x7F) | 0x80));
        v >>= 7;
    }
    out.push_back(static_cast<uint8_t>(v));
}

std::vector<uint8_t> pack_delta(const std::vector<uint32_t>& in) {
    std::vector<uint8_t> out;
    out.reserve(in.size() + 16);
    int64_t prev = 0;
    for (uint32_t v : in) {
        const int64_t d = static_cast<int64_t>(v) - prev;
        prev = v;
        const uint64_t z = (static_cast<uint64_t>(d) << 1) ^ static_cast<uint64_t>(d >> 63);
        put_varint(out, z);
    }
    return out;
}

std::vector<uint32_t> unpack_delta(const std::vector<uint8_t>& in, size_t n) {
    std::vector<uint32_t> out;
    out.reserve(n);
    size_t pos = 0;
    int64_t prev = 0;
    for (size_t i = 0; i < n; ++i) {
        uint64_t z = 0;
        int shift = 0;
        while (true) {
            const uint8_t b = in[pos++];
            z |= static_cast<uint64_t>(b & 0x7F) << shift;
            if ((b & 0x80) == 0) break;
            shift += 7;
        }
        const int64_t d = static_cast<int64_t>((z >> 1) ^ (~(z & 1) + 1));
        prev += d;
        out.push_back(static_cast<uint32_t>(prev));
    }
    return out;
}

std::vector<uint8_t> pack_uint32_bytes(const std::vector<uint32_t>& in, bool use_memcpy) {
    std::vector<uint8_t> out(in.size() * 4);
    if (use_memcpy) {
        std::memcpy(out.data(), in.data(), out.size());
    } else {
        for (size_t i = 0; i < in.size(); ++i) {
            const uint32_t v = in[i];
            out[4 * i + 0] = static_cast<uint8_t>(v & 0xFF);
            out[4 * i + 1] = static_cast<uint8_t>((v >> 8) & 0xFF);
            out[4 * i + 2] = static_cast<uint8_t>((v >> 16) & 0xFF);
            out[4 * i + 3] = static_cast<uint8_t>((v >> 24) & 0xFF);
        }
    }
    return out;
}

std::vector<uint32_t> unpack_uint32_bytes(const std::vector<uint8_t>& in, bool use_memcpy) {
    std::vector<uint32_t> out(in.size() / 4);
    if (use_memcpy) {
        std::memcpy(out.data(), in.data(), out.size() * 4);
    } else {
        for (size_t i = 0; i < out.size(); ++i) {
            out[i] = static_cast<uint32_t>(in[4 * i]) |
                     (static_cast<uint32_t>(in[4 * i + 1]) << 8) |
                     (static_cast<uint32_t>(in[4 * i + 2]) << 16) |
                     (static_cast<uint32_t>(in[4 * i + 3]) << 24);
        }
    }
    return out;
}

double peak_rss_mb() {
    rusage ru{};
    getrusage(RUSAGE_SELF, &ru);
#ifdef __APPLE__
    return static_cast<double>(ru.ru_maxrss) / (1024.0 * 1024.0);
#else
    return static_cast<double>(ru.ru_maxrss) / 1024.0;
#endif
}

template <class F>
double timed(F&& f) {
    const auto a = std::chrono::steady_clock::now();
    f();
    const auto b = std::chrono::steady_clock::now();
    return std::chrono::duration<double>(b - a).count();
}

struct Stats {
    double min = 0, med = 0, max = 0;
};

Stats summarize(std::vector<double> v) {
    Stats s;
    if (v.empty()) return s;
    std::sort(v.begin(), v.end());
    s.min = v.front();
    s.max = v.back();
    s.med = v[v.size() / 2];
    return s;
}

std::vector<uint32_t> make_dataset(const std::string& name, size_t n, uint64_t seed) {
    std::vector<uint32_t> v(n);
    std::mt19937_64 rng(seed);
    if (name == "uniform") {
        std::uniform_int_distribution<uint32_t> d(0, MAX_OFFSET);
        for (auto& x : v) x = d(rng);
    } else if (name == "sequential") {
        for (size_t i = 0; i < n; ++i) v[i] = static_cast<uint32_t>(i % 1000000000ull);
    } else if (name == "clustered") {
        std::uniform_int_distribution<uint32_t> anchor(0, 15);
        std::uniform_int_distribution<uint32_t> delta(0, 999);
        for (auto& x : v) x = anchor(rng) * 62500000u + delta(rng);
    } else if (name == "lowcard") {
        std::uniform_int_distribution<uint32_t> d(0, 999);
        for (auto& x : v) x = d(rng) * 1000000u;
    } else if (name == "timestamps") {
        for (size_t i = 0; i < n; ++i)
            v[i] = 1000000000u + static_cast<uint32_t>((i * 60) % 3000000000u);
    } else if (name == "ids") {
        for (size_t i = 0; i < n; ++i) v[i] = static_cast<uint32_t>(i);
    } else if (name == "categorical") {
        for (size_t i = 0; i < n; ++i) v[i] = static_cast<uint32_t>(i % 8);
    } else if (name == "sparse") {
        std::uniform_int_distribution<uint32_t> d(0, MAX_OFFSET);
        for (auto& x : v) x = (rng() % 100 == 0) ? d(rng) : 0;
    } else {
        std::cerr << "unknown dataset: " << name << "\n";
        std::exit(2);
    }
    return v;
}

struct Row {
    std::string dataset, method;
    int threads;
    size_t n, payload, total;
    double enc_med, dec_med;
    double peak_mb;
    bool exact;
};

void print_csv_header(std::ostream& os) {
    os << "dataset,method,threads,n,payload_bytes,total_bytes,"
          "enc_med_s,dec_med_s,enc_Mvals_s,dec_Mvals_s,peak_rss_mb,exact\n";
}

void print_csv_row(std::ostream& os, const Row& r) {
    const double enc_rate = r.enc_med > 0 ? double(r.n) / r.enc_med / 1e6 : 0;
    const double dec_rate = r.dec_med > 0 ? double(r.n) / r.dec_med / 1e6 : 0;
    os << r.dataset << ',' << r.method << ',' << r.threads << ',' << r.n << ','
       << r.payload << ',' << r.total << ',' << r.enc_med << ',' << r.dec_med << ','
       << enc_rate << ',' << dec_rate << ',' << r.peak_mb << ','
       << (r.exact ? "yes" : "no") << '\n';
}

}  // namespace

int main(int argc, char** argv) {
    size_t n = 10000000;
    int reps = 5;
    int threads = 0;
    std::string dataset = "uniform";
    std::string csv_path;
    std::string dump_dir;
    std::string dump_raw;
    uint64_t seed = 20261221;

    for (int i = 1; i < argc; ++i) {
        const std::string a = argv[i];
        auto next = [&](const char* what) -> std::string {
            if (i + 1 >= argc) {
                std::cerr << "missing value for " << what << "\n";
                std::exit(2);
            }
            return argv[++i];
        };
        if (a == "--n") n = std::stoull(next("--n"));
        else if (a == "--reps") reps = std::stoi(next("--reps"));
        else if (a == "--threads") threads = std::stoi(next("--threads"));
        else if (a == "--dataset") dataset = next("--dataset");
        else if (a == "--seed") seed = std::stoull(next("--seed"));
        else if (a == "--csv") csv_path = next("--csv");
        else if (a == "--dump-dir") dump_dir = next("--dump-dir");
        else if (a == "--dump-raw") dump_raw = next("--dump-raw");
        else {
            std::cerr << "unknown argument: " << a << "\n";
            return 2;
        }
    }
    if (n == 0 || reps < 1) {
        std::cerr << "n must be > 0 and reps >= 1\n";
        return 2;
    }
    if (threads <= 0) {
#ifdef _OPENMP
        threads = omp_get_max_threads();
#else
        threads = 1;
#endif
    }

    const std::vector<uint32_t> input = make_dataset(dataset, n, seed);

    if (!dump_raw.empty()) {
        std::ofstream f(dump_raw, std::ios::binary);
        f.write(reinterpret_cast<const char*>(input.data()),
                static_cast<std::streamsize>(n * 4));
        std::cout << "raw dumped: " << dump_raw << " (" << n * 4 << " bayt)\n";
    }

    // ── optional byte-exact dump for the Python cross-check ──────────────
    if (!dump_dir.empty()) {
        const std::vector<uint8_t> packed = pack30(input, threads);
        if (pack30_fast(input, threads) != packed) {
            std::cerr << "pack30_fast layout mismatch\n";
            return 3;
        }
        const std::vector<uint32_t> decoded = unpack30(packed, n, threads);
        std::ofstream(dump_dir + "/input.bin", std::ios::binary)
            .write(reinterpret_cast<const char*>(input.data()), n * 4);
        std::ofstream(dump_dir + "/packed.bin", std::ios::binary)
            .write(reinterpret_cast<const char*>(packed.data()), packed.size());
        std::ofstream(dump_dir + "/unpacked.bin", std::ios::binary)
            .write(reinterpret_cast<const char*>(decoded.data()), n * 4);
        std::cout << "dumped " << n << " values to " << dump_dir << "\n";
    }

    std::vector<Row> rows;
    const size_t payload_bzt = (n * BITS + 7) / 8;

    auto run = [&](const std::string& method, int t,
                   std::vector<uint8_t> (*enc)(const std::vector<uint32_t>&, int),
                   std::vector<uint32_t> (*dec)(const std::vector<uint8_t>&, size_t, int),
                   size_t payload) {
        std::vector<uint8_t> blob = enc(input, t);       // warmup
        std::vector<uint32_t> out = dec(blob, n, t);
        bool exact = (out == input);
        std::vector<double> e, d;
        for (int r = 0; r < reps; ++r) {
            e.push_back(timed([&] { blob = enc(input, t); }));
            d.push_back(timed([&] { out = dec(blob, n, t); }));
            exact = exact && (out == input);
        }
        const Stats es = summarize(e), ds = summarize(d);
        rows.push_back(Row{dataset, method, t, n, payload, payload + HEADER_BYTES,
                           es.med, ds.med, peak_rss_mb(), exact});
    };

    // uint32 baselines (memcpy is the lower bound for raw storage).
    run("uint32_memcpy", threads,
        [](const std::vector<uint32_t>& v, int) { return pack_uint32_bytes(v, true); },
        [](const std::vector<uint8_t>& b, size_t, int) { return unpack_uint32_bytes(b, true); },
        n * 4);
    run("uint32_scalar", threads,
        [](const std::vector<uint32_t>& v, int) { return pack_uint32_bytes(v, false); },
        [](const std::vector<uint8_t>& b, size_t, int) { return unpack_uint32_bytes(b, false); },
        n * 4);

    // BZT-30: single thread and OpenMP.
    run("bzt30_scalar", 1, pack30, unpack30, payload_bzt);
    if (threads > 1) run("bzt30_omp", threads, pack30, unpack30, payload_bzt);
    run("bzt30_fast", 1, pack30_fast, unpack30_fast, payload_bzt);
    if (threads > 1) run("bzt30_fast_omp", threads, pack30_fast, unpack30_fast, payload_bzt);

    // Global lug'at: kam qiymatli ustunlar uchun.
    {
        const size_t payload_dict = pack_dict(input, threads).size();
        run("dict", threads, pack_dict, unpack_dict, payload_dict);
    }

    // Adaptiv kodek: har blok uchun eng kichik formatni tanlaydi.
    {
        const size_t payload_ad = pack_adaptive(input, threads).size();
        run("adaptive", threads, pack_adaptive, unpack_adaptive, payload_ad);
    }

    // Delta + varint: strong baseline for structured data.
    {
        std::vector<uint8_t> blob = pack_delta(input);
        std::vector<uint32_t> out = unpack_delta(blob, n);
        const bool exact = (out == input);
        std::vector<double> e, d;
        for (int r = 0; r < reps; ++r) {
            e.push_back(timed([&] { blob = pack_delta(input); }));
            d.push_back(timed([&] { out = unpack_delta(blob, n); }));
        }
        const Stats es = summarize(e), ds = summarize(d);
        rows.push_back(Row{dataset, "delta_varint", 1, n, blob.size(),
                           blob.size() + HEADER_BYTES, es.med, ds.med,
                           peak_rss_mb(), exact});
    }

    print_csv_header(std::cout);
    for (const Row& r : rows) print_csv_row(std::cout, r);

    if (!csv_path.empty()) {
        std::ofstream f(csv_path);
        print_csv_header(f);
        for (const Row& r : rows) print_csv_row(f, r);
    }
    return 0;
}
