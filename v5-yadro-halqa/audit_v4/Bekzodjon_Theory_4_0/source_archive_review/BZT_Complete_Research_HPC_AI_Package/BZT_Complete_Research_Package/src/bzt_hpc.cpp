#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <limits>
#include <random>
#include <string>
#include <vector>
#include <omp.h>

// Experimental microbenchmark: UINT32 storage vs packed 30-bit offsets.
// Input domain: [0, 999,999,999]. Payload only; no file header/index included.
static constexpr uint32_t MAXV = 999999999u;
static constexpr uint64_t BITS = 30;

static std::vector<uint8_t> pack30(const std::vector<uint32_t>& in) {
    const uint64_t total_bits = uint64_t(in.size()) * BITS;
    std::vector<uint8_t> out((total_bits + 7) / 8, 0);
    // Parallelize by independent groups of 4 values = 120 bits = 15 bytes.
    // Group boundaries are byte aligned, avoiding write races.
    const size_t groups = (in.size() + 3) / 4;
    #pragma omp parallel for schedule(static)
    for (long long gg = 0; gg < static_cast<long long>(groups); ++gg) {
        size_t g = static_cast<size_t>(gg);
        uint64_t bitpos = uint64_t(g) * 120;
        uint64_t acc_lo = 0, acc_hi = 0;
        // Generic bit writer per value. Since each group owns 15 bytes,
        // this loop cannot overlap another group's output.
        for (size_t j = 0; j < 4; ++j) {
            size_t idx = g * 4 + j;
            if (idx >= in.size()) break;
            uint64_t v = in[idx];
            uint64_t p = bitpos + j * 30;
            size_t byte = static_cast<size_t>(p / 8);
            unsigned shift = static_cast<unsigned>(p % 8);
            uint64_t w = v << shift;
            for (unsigned b = 0; b < 5; ++b) {
                size_t dst = byte + b;
                if (dst < out.size()) out[dst] |= static_cast<uint8_t>((w >> (8*b)) & 0xff);
            }
        }
        (void)acc_lo; (void)acc_hi;
    }
    return out;
}

static std::vector<uint32_t> unpack30(const std::vector<uint8_t>& in, size_t count) {
    std::vector<uint32_t> out(count);
    #pragma omp parallel for schedule(static)
    for (long long ii = 0; ii < static_cast<long long>(count); ++ii) {
        uint64_t p = uint64_t(ii) * BITS;
        size_t byte = static_cast<size_t>(p / 8);
        unsigned shift = static_cast<unsigned>(p % 8);
        uint64_t word = 0;
        for (unsigned b = 0; b < 5; ++b) {
            size_t src = byte + b;
            if (src < in.size()) word |= uint64_t(in[src]) << (8*b);
        }
        out[static_cast<size_t>(ii)] = static_cast<uint32_t>((word >> shift) & ((1ull << 30) - 1));
    }
    return out;
}

template<class F> static double timed(F&& f) {
    auto a = std::chrono::steady_clock::now();
    f();
    auto b = std::chrono::steady_clock::now();
    return std::chrono::duration<double>(b-a).count();
}

int main(int argc, char** argv) {
    size_t n = (argc > 1) ? std::stoull(argv[1]) : 10000000ull;
    int reps = (argc > 2) ? std::stoi(argv[2]) : 5;
    if (n == 0 || reps < 1) {
        std::cerr << "Usage: " << argv[0] << " [N>0] [repetitions>=1]\n";
        return 2;
    }
    const int threads = omp_get_max_threads();
    std::mt19937_64 rng(20261221);
    std::uniform_int_distribution<uint32_t> dist(0, MAXV);
    std::vector<uint32_t> input(n);
    for (auto& x : input) x = dist(rng);

    std::vector<uint32_t> baseline;
    std::vector<uint8_t> packed;
    std::vector<uint32_t> decoded;

    // Warmup.
    baseline = input;
    packed = pack30(input);
    decoded = unpack30(packed, n);
    if (decoded != input) {
        std::cerr << "Correctness failure during warmup\n";
        return 3;
    }

    std::vector<double> base_enc, base_dec, bzt_enc, bzt_dec;
    for (int r = 0; r < reps; ++r) {
        base_enc.push_back(timed([&]{ baseline = input; }));
        base_dec.push_back(timed([&]{ decoded = baseline; }));
        bzt_enc.push_back(timed([&]{ packed = pack30(input); }));
        bzt_dec.push_back(timed([&]{ decoded = unpack30(packed, n); }));
        if (decoded != input) {
            std::cerr << "Correctness failure at repetition " << r << "\n";
            return 4;
        }
    }
    auto med = [](std::vector<double> v) {
        std::sort(v.begin(), v.end());
        return v[v.size()/2];
    };
    double be = med(base_enc), bd = med(base_dec), pe = med(bzt_enc), pd = med(bzt_dec);
    double base_bytes = double(n) * 4.0;
    double bzt_bytes = double(packed.size());
    auto rate = [n](double s) { return double(n)/s/1e6; };

    std::cout << "BZT-30 experimental benchmark\n"
              << "N=" << n << " repetitions=" << reps << " threads=" << threads << "\n"
              << "OpenMP max threads=" << threads << "\n"
              << "UINT32 payload bytes=" << std::fixed << std::setprecision(0) << base_bytes << "\n"
              << "BZT30 payload bytes=" << bzt_bytes << "\n"
              << "Payload reduction vs UINT32 (%)=" << std::setprecision(3)
              << (1.0 - bzt_bytes/base_bytes)*100.0 << "\n"
              << "UINT32 copy encode Mvalues/s=" << rate(be) << "\n"
              << "UINT32 copy decode Mvalues/s=" << rate(bd) << "\n"
              << "BZT30 encode Mvalues/s=" << rate(pe) << "\n"
              << "BZT30 decode Mvalues/s=" << rate(pd) << "\n"
              << "Median seconds: base_encode=" << be << " base_decode=" << bd
              << " bzt_encode=" << pe << " bzt_decode=" << pd << "\n"
              << "NOTE: payload-only microbenchmark; header/index/file I/O excluded.\n";
    return 0;
}
