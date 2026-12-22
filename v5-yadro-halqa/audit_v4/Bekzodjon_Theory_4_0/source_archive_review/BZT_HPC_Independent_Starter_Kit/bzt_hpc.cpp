#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <random>
#include <string>
#include <vector>
#include <omp.h>

static constexpr uint64_t BASE = 10000000000ULL;
static constexpr uint64_t RANGE = 1000000000ULL;
static constexpr int BITS = 30;

struct Result {
    double encode_s = 0, decode_s = 0;
    uint64_t bytes = 0;
    bool correct = false;
};

// Conventional fixed-width baseline: one uint32 per offset.
Result run_uint32(const std::vector<uint32_t>& offsets, int threads) {
    Result r;
    std::vector<uint32_t> stored(offsets.size());
    auto t0 = std::chrono::steady_clock::now();

    #pragma omp parallel for schedule(static) num_threads(threads)
    for (long long i = 0; i < (long long)offsets.size(); ++i)
        stored[(size_t)i] = offsets[(size_t)i];

    auto t1 = std::chrono::steady_clock::now();
    std::vector<uint32_t> decoded(offsets.size());

    #pragma omp parallel for schedule(static) num_threads(threads)
    for (long long i = 0; i < (long long)offsets.size(); ++i)
        decoded[(size_t)i] = stored[(size_t)i];

    auto t2 = std::chrono::steady_clock::now();
    r.encode_s = std::chrono::duration<double>(t1-t0).count();
    r.decode_s = std::chrono::duration<double>(t2-t1).count();
    r.bytes = stored.size() * sizeof(uint32_t);
    r.correct = (decoded == offsets);
    return r;
}

// BZT-30: each independent chunk is bit-packed to 30 bits/value.
// Chunks are byte-aligned independently to allow safe OpenMP parallelism.
// This adds at most 7 padding bits per chunk.
Result run_bzt30(const std::vector<uint32_t>& offsets, int threads, size_t chunk_items) {
    Result r;
    const size_t n = offsets.size();
    const size_t chunks = (n + chunk_items - 1) / chunk_items;
    std::vector<std::vector<uint8_t>> packed(chunks);

    auto t0 = std::chrono::steady_clock::now();

    #pragma omp parallel for schedule(static) num_threads(threads)
    for (long long ci = 0; ci < (long long)chunks; ++ci) {
        size_t begin = (size_t)ci * chunk_items;
        size_t end = std::min(n, begin + chunk_items);
        size_t count = end - begin;
        size_t out_bytes = (count * BITS + 7) / 8;
        auto &out = packed[(size_t)ci];
        out.assign(out_bytes, 0);

        uint64_t acc = 0;
        int bit_count = 0;
        size_t pos = 0;
        for (size_t i = begin; i < end; ++i) {
            uint32_t v = offsets[i];
            acc = (acc << BITS) | (uint64_t)v;
            bit_count += BITS;
            while (bit_count >= 8) {
                bit_count -= 8;
                out[pos++] = (uint8_t)((acc >> bit_count) & 0xFF);
                if (bit_count == 0) acc = 0;
                else acc &= ((1ULL << bit_count) - 1);
            }
        }
        if (bit_count > 0)
            out[pos++] = (uint8_t)((acc << (8 - bit_count)) & 0xFF);
    }

    auto t1 = std::chrono::steady_clock::now();
    std::vector<uint32_t> decoded(n);

    #pragma omp parallel for schedule(static) num_threads(threads)
    for (long long ci = 0; ci < (long long)chunks; ++ci) {
        size_t begin = (size_t)ci * chunk_items;
        size_t end = std::min(n, begin + chunk_items);
        const auto &in = packed[(size_t)ci];
        uint64_t acc = 0;
        int bit_count = 0;
        size_t pos = 0;

        for (size_t i = begin; i < end; ++i) {
            while (bit_count < BITS) {
                acc = (acc << 8) | in[pos++];
                bit_count += 8;
            }
            bit_count -= BITS;
            uint32_t v = (uint32_t)((acc >> bit_count) & ((1ULL << BITS) - 1));
            if (bit_count == 0) acc = 0;
            else acc &= ((1ULL << bit_count) - 1);
            decoded[i] = v;
        }
    }

    auto t2 = std::chrono::steady_clock::now();
    r.encode_s = std::chrono::duration<double>(t1-t0).count();
    r.decode_s = std::chrono::duration<double>(t2-t1).count();
    for (const auto &v : packed) r.bytes += v.size();
    r.correct = (decoded == offsets);
    return r;
}

int main(int argc, char** argv) {
    uint64_t n = (argc > 1) ? std::stoull(argv[1]) : 100000000ULL;
    int threads = (argc > 2) ? std::stoi(argv[2]) : omp_get_max_threads();
    size_t chunk = (argc > 3) ? std::stoull(argv[3]) : 1ULL << 20;

    if (n == 0 || threads <= 0 || chunk == 0) {
        std::cerr << "Usage: ./bzt_hpc [items] [threads] [chunk_items]\n";
        return 2;
    }

    std::cout << "BZT HPC BENCHMARK\n"
              << "items=" << n << " threads=" << threads
              << " chunk_items=" << chunk << "\n"
              << "Generating deterministic random 30-bit offsets...\n";

    std::vector<uint32_t> offsets((size_t)n);
    std::mt19937_64 rng(20261221);
    std::uniform_int_distribution<uint32_t> dist(0, (uint32_t)RANGE - 1);
    for (auto &v : offsets) v = dist(rng);

    auto base = run_uint32(offsets, threads);
    auto bzt = run_bzt30(offsets, threads, chunk);

    auto print = [n](const char* name, const Result& r) {
        std::cout << "\n" << name
                  << "\n encoded_bytes=" << r.bytes
                  << "\n encode_seconds=" << std::setprecision(6) << r.encode_s
                  << "\n decode_seconds=" << r.decode_s
                  << "\n encode_values_per_sec=" << (r.encode_s ? (double)n / r.encode_s : 0.0)
                  << "\n decode_values_per_sec=" << (r.decode_s ? (double)n / r.decode_s : 0.0);
        std::cout << "\n exact_round_trip=" << (r.correct ? "PASS" : "FAIL") << "\n";
    };
    print("UINT32", base);
    print("BZT30_PARALLEL_CHUNKED", bzt);

    double saved = 100.0 * (1.0 - (double)bzt.bytes / (double)base.bytes);
    std::cout << "\nsize_reduction_percent=" << std::setprecision(4) << saved << "\n";
    std::cout << "Note: timings include the encoding/decoding loops only; "
                 "allocation and input generation are excluded.\n";
    std::cout << "BZT packed stream needs external metadata for chunk sizes/count "
                 "in a production format.\n";

    return (base.correct && bzt.correct) ? 0 : 1;
}
