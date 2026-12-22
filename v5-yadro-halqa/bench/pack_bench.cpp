// BZT-30 packer benchmark: naive vs 128-bit vs 32-bit-buffer packing,
// plus random access latency. All buffers are preallocated so the timing
// measures packing work only, not allocator or page-fault cost.
// Build: g++ -O3 -march=native -std=c++17 -fopenmp pack_bench.cpp -o pack_bench
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <random>
#include <vector>
#include <omp.h>

static constexpr uint32_t MAXV = 999999999u;
static constexpr uint32_t MASK30 = (1u << 30) - 1;

// ---------- naive: byte-wise OR, one value at a time (the v4.0 codec) ----------
static void pack_naive(const uint32_t* in, size_t n, uint8_t* out) {
    std::memset(out, 0, n * 30 / 8);
    for (size_t i = 0; i < n; ++i) {
        uint64_t p = uint64_t(i) * 30;
        size_t byte = size_t(p / 8);
        unsigned shift = unsigned(p % 8);
        uint64_t w = uint64_t(in[i]) << shift;
        for (unsigned b = 0; b < 5; ++b) out[byte + b] |= uint8_t((w >> (8 * b)) & 0xff);
    }
}

static void unpack_naive(const uint8_t* in, size_t n, uint32_t* out) {
    for (size_t i = 0; i < n; ++i) {
        uint64_t p = uint64_t(i) * 30;
        size_t byte = size_t(p / 8);
        unsigned shift = unsigned(p % 8);
        uint64_t word = 0;
        for (unsigned b = 0; b < 5; ++b) word |= uint64_t(in[byte + b]) << (8 * b);
        out[i] = uint32_t((word >> shift) & MASK30);
    }
}

// ---------- u128: 4 values -> 120 bits -> 15 bytes ----------
static inline void put15(uint8_t* dst, unsigned __int128 v) {
    uint8_t tmp[16];
    std::memcpy(tmp, &v, 16);
    std::memcpy(dst, tmp, 15);
}
static inline unsigned __int128 get15(const uint8_t* src) {
    uint8_t tmp[16] = {0};
    std::memcpy(tmp, src, 15);
    unsigned __int128 v;
    std::memcpy(&v, tmp, 16);
    return v;
}
static void pack_u128(const uint32_t* in, size_t n, uint8_t* out, int threads) {
    const size_t groups = n / 4;
    #pragma omp parallel for schedule(static) num_threads(threads)
    for (long long g = 0; g < (long long)groups; ++g) {
        const uint32_t* p = in + size_t(g) * 4;
        unsigned __int128 acc = (unsigned __int128)p[0]
                              | ((unsigned __int128)p[1] << 30)
                              | ((unsigned __int128)p[2] << 60)
                              | ((unsigned __int128)p[3] << 90);
        put15(out + size_t(g) * 15, acc);
    }
}
static void unpack_u128(const uint8_t* in, size_t n, uint32_t* out, int threads) {
    const size_t groups = n / 4;
    #pragma omp parallel for schedule(static) num_threads(threads)
    for (long long g = 0; g < (long long)groups; ++g) {
        unsigned __int128 acc = get15(in + size_t(g) * 15);
        uint32_t* q = out + size_t(g) * 4;
        q[0] = uint32_t(acc & MASK30);
        q[1] = uint32_t((acc >> 30) & MASK30);
        q[2] = uint32_t((acc >> 60) & MASK30);
        q[3] = uint32_t((acc >> 90) & MASK30);
    }
}

// ---------- buf: 16 values -> 480 bits -> 15 uint32 words ----------
// 30 and 32 share a factor of 2, so 16 values fill exactly 15 words: no
// padding, no unaligned tail, and the inner loop is a 64-bit shift buffer.
static void pack_buf(const uint32_t* in, size_t n, uint8_t* out, int threads) {
    const size_t groups = n / 16;
    #pragma omp parallel for schedule(static) num_threads(threads)
    for (long long g = 0; g < (long long)groups; ++g) {
        const uint32_t* p = in + size_t(g) * 16;
        uint32_t* w = reinterpret_cast<uint32_t*>(out + size_t(g) * 60);
        uint64_t buf = 0;
        unsigned nb = 0;
        for (unsigned j = 0; j < 16; ++j) {
            buf |= uint64_t(p[j]) << nb;
            nb += 30;
            if (nb >= 32) {
                *w++ = uint32_t(buf);
                buf >>= 32;
                nb -= 32;
            }
        }
    }
}
static void unpack_buf(const uint8_t* in, size_t n, uint32_t* out, int threads) {
    const size_t groups = n / 16;
    #pragma omp parallel for schedule(static) num_threads(threads)
    for (long long g = 0; g < (long long)groups; ++g) {
        const uint32_t* w = reinterpret_cast<const uint32_t*>(in + size_t(g) * 60);
        uint32_t* q = out + size_t(g) * 16;
        uint64_t buf = 0;
        unsigned nb = 0;
        for (unsigned j = 0; j < 16; ++j) {
            while (nb < 30) {
                buf |= uint64_t(*w++) << nb;
                nb += 32;
            }
            q[j] = uint32_t(buf & MASK30);
            buf >>= 30;
            nb -= 30;
        }
    }
}

template <class F> static double median_ms(F&& f, int reps) {
    std::vector<double> t;
    for (int r = 0; r < reps; ++r) {
        auto a = std::chrono::steady_clock::now();
        f();
        auto b = std::chrono::steady_clock::now();
        t.push_back(std::chrono::duration<double, std::milli>(b - a).count());
    }
    std::sort(t.begin(), t.end());
    return t[t.size() / 2];
}

int main(int argc, char** argv) {
    size_t n = (argc > 1) ? std::stoull(argv[1]) : 50000000ull;
    int reps = (argc > 2) ? std::stoi(argv[2]) : 7;
    int threads = (argc > 3) ? std::stoi(argv[3]) : omp_get_max_threads();
    n -= n % 16;

    std::mt19937_64 rng(20261222);
    std::uniform_int_distribution<uint32_t> dist(0, MAXV);
    std::vector<uint32_t> in(n), back(n), u128_out(n), buf_out(n);
    for (auto& x : in) x = dist(rng);
    std::vector<uint8_t> pn(n * 30 / 8 + 16, 0), pu(n * 30 / 8 + 16, 0), pb(n * 30 / 8 + 16, 0);

    // correctness
    pack_naive(in.data(), n, pn.data());
    pack_u128(in.data(), n, pu.data(), threads);
    pack_buf(in.data(), n, pb.data(), threads);
    unpack_u128(pu.data(), n, u128_out.data(), threads);
    unpack_buf(pb.data(), n, buf_out.data(), threads);
    bool ok = (u128_out == in) && (buf_out == in);
    bool same = std::memcmp(pn.data(), pb.data(), n * 30 / 8) == 0 &&
                std::memcmp(pu.data(), pb.data(), n * 30 / 8) == 0;

    double t_copy = median_ms([&] { std::memcpy(back.data(), in.data(), n * 4); }, reps);
    double t_naive = median_ms([&] { pack_naive(in.data(), n, pn.data()); }, reps);
    double t_u128 = median_ms([&] { pack_u128(in.data(), n, pu.data(), threads); }, reps);
    double t_buf = median_ms([&] { pack_buf(in.data(), n, pb.data(), threads); }, reps);
    double t_uu128 = median_ms([&] { unpack_u128(pu.data(), n, u128_out.data(), threads); }, reps);
    double t_ubuf = median_ms([&] { unpack_buf(pb.data(), n, buf_out.data(), threads); }, reps);
    double t_unaive = median_ms([&] { unpack_naive(pb.data(), n, back.data()); }, reps);

    auto rate = [n](double ms) { return double(n) / (ms * 1e-3) / 1e9; };

    // Random access: 1M independent lookups, single thread (latency bound).
    std::mt19937_64 r2(7);
    std::uniform_int_distribution<size_t> idx(0, n - 1);
    std::vector<size_t> asks(1000000);
    for (auto& a : asks) a = idx(r2);
    volatile uint64_t sink = 0;
    double t_ra_aligned = median_ms([&] {
        uint64_t s = 0;
        for (size_t a : asks) s += in[a];
        sink = s;
    }, reps);
    double t_ra_packed = median_ms([&] {
        uint64_t s = 0;
        for (size_t a : asks) {
            uint64_t bit = uint64_t(a) * 30;
            uint64_t word;
            std::memcpy(&word, pb.data() + size_t(bit / 8), 8);
            s += (word >> (bit % 8)) & MASK30;
        }
        sink = s;
    }, reps);

    std::printf("{\n");
    std::printf("  \"n\": %zu,\n  \"reps\": %d,\n  \"threads\": %d,\n", n, reps, threads);
    std::printf("  \"roundtrip_ok\": %s,\n  \"packers_agree\": %s,\n",
                ok ? "true" : "false", same ? "true" : "false");
    std::printf("  \"bytes_uint32\": %zu,\n  \"bytes_packed\": %zu,\n", n * 4, n * 30 / 8);
    std::printf("  \"ms_copy\": %.4f,\n  \"ms_pack_naive\": %.4f,\n  \"ms_pack_u128\": %.4f,\n"
                "  \"ms_pack_buf\": %.4f,\n  \"ms_unpack_naive\": %.4f,\n  \"ms_unpack_u128\": %.4f,\n  \"ms_unpack_buf\": %.4f,\n",
                t_copy, t_naive, t_u128, t_buf, t_unaive, t_uu128, t_ubuf);
    std::printf("  \"gval_copy\": %.3f,\n  \"gval_pack_naive\": %.3f,\n  \"gval_pack_u128\": %.3f,\n"
                "  \"gval_pack_buf\": %.3f,\n  \"gval_unpack_naive\": %.3f,\n  \"gval_unpack_u128\": %.3f,\n  \"gval_unpack_buf\": %.3f,\n",
                rate(t_copy), rate(t_naive), rate(t_u128), rate(t_buf), rate(t_unaive), rate(t_uu128), rate(t_ubuf));
    std::printf("  \"speedup_pack_buf\": %.2f,\n  \"speedup_unpack_buf\": %.2f,\n",
                t_naive / t_buf, t_unaive / t_ubuf);
    std::printf("  \"ra_ns_aligned\": %.2f,\n  \"ra_ns_packed\": %.2f,\n  \"ra_slowdown\": %.2f\n",
                t_ra_aligned * 1e6 / asks.size(), t_ra_packed * 1e6 / asks.size(),
                t_ra_packed / t_ra_aligned);
    std::printf("}\n");
    return (ok && same) ? 0 : 1;
}
