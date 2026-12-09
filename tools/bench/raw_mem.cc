// raw_mem: the bandwidth of the host's memory, with nothing between the loop and the bus. Rung 0 of the ladder of raw limits
// (docs/raw-programs.md). A thread owns a source pool and a destination pool of --pool bytes each, much larger than the last
// level cache; a *block* of --size bytes is copied (copy), summed (read) or filled (write); the block index walks the pool in
// order (seq) or in a fixed pseudo-random order (random). It counts blocks and bytes and prints one JSON document. A copy is by
// memcpy, by `rep movsb`, or by a loop of 32-byte vector moves (--impl); --nt stores around the cache; --ahead fetches the next
// blocks of both pools before the block in hand is done.

#include "raw_common.h"

#include <CLI/CLI.hpp>

#include <emmintrin.h>
#include <immintrin.h>
#include <sys/mman.h>

#include <algorithm>
#include <cstring>
#include <memory>
#include <numeric>
#include <random>
#include <thread>

namespace {

using raw::bump;
using raw::get;

struct flags
{
    std::string mode = "copy";
    uint64_t size = 1024;
    uint64_t pool = 256ull << 20;
    int threads = 1;
    std::string cpus;
    std::string access = "seq";
    bool nt = false;
    bool huge = false;
    std::string impl = "memcpy";
    uint64_t ahead = 0;
    uint64_t count = 0;
    std::string duration = "3s", warmup = "500ms";
    bool verify = false;
    std::string json;
};

struct alignas(64) worker
{
    std::atomic<uint64_t> blocks{ 0 };
    std::atomic<int64_t> end_ns{ 0 };
    std::atomic<int> tid{ 0 };
    std::atomic<bool> verified{ true };
    uint64_t sink = 0; // the sum of the read mode: kept, so that the loads are not removed
};

struct shared
{
    std::atomic<int> ready{ 0 };
    std::atomic<bool> go{ false }, stop{ false };
    int64_t start_ns = 0;
};

constexpr unsigned char fill_byte = 0x5A;

void copy_nt(char* d, const char* s, size_t n)
{
    for (size_t i = 0; i < n; i += 16) {
        _mm_stream_si128(reinterpret_cast<__m128i*>(d + i), _mm_load_si128(reinterpret_cast<const __m128i*>(s + i)));
    }
}

void copy_movsb(char* d, const char* s, size_t n)
{
    asm volatile("rep movsb" : "+D"(d), "+S"(s), "+c"(n) : : "memory");
}

__attribute__((target("avx2"))) void copy_avx2(char* d, const char* s, size_t n)
{
    size_t i = 0;
    for (; i + 32 <= n; i += 32) {
        _mm256_storeu_si256(reinterpret_cast<__m256i*>(d + i), _mm256_loadu_si256(reinterpret_cast<const __m256i*>(s + i)));
    }
    if (i < n) {
        memcpy(d + i, s + i, n - i);
    }
}

void prefetch_block(const char* p, size_t n)
{
    for (size_t i = 0; i < n; i += 64) {
        __builtin_prefetch(p + i, 1, 3);
    }
}

// The pages of this process that sit in transparent huge pages, in kB, as the kernel counts them (0 where it does not say).
uint64_t huge_page_kb()
{
    FILE* f = fopen("/proc/self/smaps_rollup", "r");
    uint64_t kb = 0;
    char line[256];
    while (f && fgets(line, sizeof line, f)) {
        if (sscanf(line, "AnonHugePages: %lu kB", &kb) == 1) {
            break;
        }
    }
    if (f) {
        fclose(f);
    }
    return kb;
}

void fill_nt(char* d, size_t n)
{
    const __m128i v = _mm_set1_epi8(static_cast<char>(fill_byte));
    for (size_t i = 0; i < n; i += 16) {
        _mm_stream_si128(reinterpret_cast<__m128i*>(d + i), v);
    }
}

uint64_t sum_block(const char* s, size_t n)
{
    uint64_t acc = 0;
    const auto* w = reinterpret_cast<const uint64_t*>(s);
    for (size_t i = 0; i < n / 8; i++) {
        acc += w[i];
    }
    return acc;
}

struct free_deleter
{
    void operator()(char* p) const { free(p); }
};
using pool_ptr = std::unique_ptr<char, free_deleter>;

pool_ptr make_pool(size_t bytes, bool pattern, bool huge)
{
    constexpr size_t huge_page = 2u << 20;
    pool_ptr p(static_cast<char*>(
        aligned_alloc(huge ? huge_page : 4096, huge ? (bytes + huge_page - 1) / huge_page * huge_page : bytes)));
    if (!p) {
        throw std::runtime_error("cannot allocate the pool");
    }
    if (huge) { // asks for transparent huge pages before the first touch: no privilege needed where the kernel's `defrag`
                // setting honours madvise
        madvise(p.get(), (bytes + huge_page - 1) / huge_page * huge_page, MADV_HUGEPAGE);
    }
    if (pattern) {
        for (size_t i = 0; i < bytes; i++) { // every byte distinct enough to see a block copied to the wrong place
            p.get()[i] = static_cast<char>((i * 2654435761u) >> 24);
        }
    } else {
        memset(p.get(), 0, bytes);
    }
    return p;
}

void run_worker(const flags& f, const std::vector<int>& cpus, int index, shared& sh, worker& w)
{
    try {
        if (!cpus.empty()) {
            raw::pin_this_thread(cpus[static_cast<size_t>(index) % cpus.size()]);
        }
        w.tid.store(raw::this_tid());
        const size_t size = static_cast<size_t>(f.size);
        const size_t nblocks = static_cast<size_t>(f.pool) / size;
        const size_t bytes = nblocks * size;
        pool_ptr src = make_pool(bytes, true, f.huge);
        pool_ptr dst = make_pool(bytes, false, f.huge);
        std::vector<uint32_t> order;
        if (f.access == "random") {
            order.resize(nblocks);
            std::iota(order.begin(), order.end(), 0u);
            std::mt19937 rng(static_cast<uint32_t>(index) + 1);
            std::shuffle(order.begin(), order.end(), rng);
        }
        sh.ready.fetch_add(1);
        while (!sh.go.load(std::memory_order_acquire)) {
            std::this_thread::yield();
        }
        const char mode = f.mode[0];
        const bool nt = f.nt;
        const bool movsb = f.impl == "movsb", avx2 = f.impl == "avx2";
        const size_t ahead = static_cast<size_t>(f.ahead);
        uint64_t done = 0, acc = 0;
        size_t idx = 0;
        const bool random = !order.empty();
        constexpr uint64_t chunk = 256;
        while (!sh.stop.load(std::memory_order_relaxed) && (f.count == 0 || done < f.count)) {
            const uint64_t n = f.count == 0 ? chunk : std::min<uint64_t>(chunk, f.count - done);
            for (uint64_t k = 0; k < n; k++) {
                const size_t off = (random ? order[idx] : idx) * size;
                if (ahead != 0) {
                    const size_t next = idx + ahead >= nblocks ? idx + ahead - nblocks : idx + ahead;
                    const size_t noff = (random ? order[next] : next) * size;
                    prefetch_block(src.get() + noff, size);
                    prefetch_block(dst.get() + noff, size);
                }
                if (mode == 'c') {
                    if (nt) {
                        copy_nt(dst.get() + off, src.get() + off, size);
                    } else if (movsb) {
                        copy_movsb(dst.get() + off, src.get() + off, size);
                    } else if (avx2) {
                        copy_avx2(dst.get() + off, src.get() + off, size);
                    } else {
                        memcpy(dst.get() + off, src.get() + off, size);
                    }
                } else if (mode == 'r') {
                    acc += sum_block(src.get() + off, size);
                } else if (nt) {
                    fill_nt(dst.get() + off, size);
                } else {
                    memset(dst.get() + off, fill_byte, size);
                }
                if (++idx == nblocks) {
                    idx = 0;
                }
            }
            done += n;
            bump(w.blocks, n);
        }
        w.sink = acc;
        w.end_ns.store(raw::now_ns());
        if (f.verify && mode != 'r') { // outside the timed loop: the first min(done, nblocks) blocks of the walk are in place
            bool ok = true;
            for (size_t i = 0; i < std::min<uint64_t>(done, nblocks) && ok; i++) {
                const size_t off = (random ? order[i] : i) * size;
                ok = mode == 'c' ? memcmp(dst.get() + off, src.get() + off, size) == 0
                                 : std::all_of(dst.get() + off, dst.get() + off + size, [](char c) {
                                       return static_cast<unsigned char>(c) == fill_byte;
                                   });
            }
            w.verified.store(ok);
        }
    } catch (const std::exception& e) {
        fprintf(stderr, "raw_mem: %s\n", e.what());
        w.end_ns.store(-1);
        sh.ready.fetch_add(1);
    }
}

uint64_t total_blocks(const std::vector<worker>& ws)
{
    uint64_t t = 0;
    for (const worker& w : ws) {
        t += get(w.blocks);
    }
    return t;
}

int run(const flags& f)
{
    const std::vector<int> cpus = raw::parse_cpu_list(f.cpus);
    const int64_t duration = raw::parse_duration_ns(f.duration), warmup = raw::parse_duration_ns(f.warmup);
    if (f.mode != "copy" && f.mode != "read" && f.mode != "write") {
        throw std::invalid_argument("MODE is copy, read or write");
    }
    if (f.access != "seq" && f.access != "random") {
        throw std::invalid_argument("--access is seq or random");
    }
    if (f.size < 8 || f.size % 8 != 0 || f.size > f.pool || f.threads < 1) {
        throw std::invalid_argument("--size a multiple of 8, at most --pool; --threads from 1");
    }
    if (f.impl != "memcpy" && f.impl != "movsb" && f.impl != "avx2") {
        throw std::invalid_argument("--impl is memcpy, movsb or avx2");
    }
    if (f.impl != "memcpy" && (f.mode != "copy" || f.nt)) {
        throw std::invalid_argument("--impl other than memcpy is for a copy without --nt");
    }
    if (f.impl == "avx2" && !__builtin_cpu_supports("avx2")) {
        throw std::invalid_argument("this CPU has no AVX2");
    }
    if (f.ahead >= f.pool / f.size) {
        throw std::invalid_argument("--ahead is fewer blocks than the pool has");
    }
    if (f.nt && f.size % 16 != 0) {
        throw std::invalid_argument("--nt needs a --size that is a multiple of 16");
    }
    if (f.count == 0 && duration == 0) {
        throw std::invalid_argument("--count or --duration");
    }
    const size_t n = static_cast<size_t>(f.threads);
    std::vector<worker> ws(n);
    shared sh;
    std::vector<std::thread> threads;
    for (size_t i = 0; i < n; i++) {
        threads.emplace_back(run_worker, std::cref(f), std::cref(cpus), static_cast<int>(i), std::ref(sh), std::ref(ws[i]));
    }
    while (sh.ready.load() < f.threads) {
        std::this_thread::sleep_for(std::chrono::milliseconds(1));
    }
    const uint64_t huge_kb = huge_page_kb(); // the pools are all there, and not yet freed
    sh.start_ns = raw::now_ns();
    sh.go.store(true, std::memory_order_release);
    int64_t t0 = sh.start_ns, t1 = 0;
    uint64_t b0 = 0, b1 = 0;
    if (f.count == 0) { // a window of --duration after --warmup
        std::this_thread::sleep_for(std::chrono::nanoseconds(warmup));
        t0 = raw::now_ns();
        b0 = total_blocks(ws);
        std::this_thread::sleep_for(std::chrono::nanoseconds(duration));
        t1 = raw::now_ns();
        b1 = total_blocks(ws);
        sh.stop.store(true);
    }
    for (std::thread& t : threads) {
        t.join();
    }
    if (f.count != 0) { // the window is the run: from the start to the last thread's end
        for (const worker& w : ws) {
            t1 = std::max(t1, w.end_ns.load());
        }
        b1 = total_blocks(ws);
    }
    bool verified = true;
    for (const worker& w : ws) {
        if (w.end_ns.load() < 0) {
            return 1;
        }
        verified = verified && w.verified.load();
    }
    const double window_s = static_cast<double>(t1 - t0) / 1e9;
    const uint64_t in_window = b1 - b0;
    const double bytes_s = window_s > 0 ? static_cast<double>(in_window) * static_cast<double>(f.size) / window_s : 0;
    // The bus traffic per byte of a block: a copy reads and writes (2; 3 when a store reads its line first), a read reads (1),
    // a write writes (1; 2 with write-allocate). Non-temporal stores do not read the line.
    const double wa_factor = f.mode == "copy" ? 3 : (f.mode == "write" ? 2 : 1);
    const double factor = f.mode == "copy" ? 2 : 1;
    const double bus_factor = f.nt ? factor : (f.mode == "copy" ? 3 : factor);
    raw::json j;
    j.begin();
    j.kv("program", "raw_mem").kv("mode", f.mode).kv("size", f.size).kv("pool", f.pool).kv("threads", f.threads);
    j.kv("access", f.access)
        .kv("nt", f.nt)
        .kv("huge", f.huge)
        .kv("impl", f.impl)
        .kv("ahead", f.ahead)
        .kv("cpus", f.cpus)
        .kv("count_per_thread", f.count);
    j.kv("anon_huge_kb", huge_kb);
    j.kv("window_s", window_s).kv("blocks_in_window", in_window);
    j.begin_array("per_thread");
    uint64_t total = 0;
    for (const worker& w : ws) {
        j.begin().kv("blocks", get(w.blocks)).kv("bytes", get(w.blocks) * f.size).end();
        total += get(w.blocks);
    }
    j.end_array();
    j.kv("blocks", total).kv("bytes", total * f.size);
    j.kv("blocks_per_s", window_s > 0 ? static_cast<double>(in_window) / window_s : 0.0);
    j.kv("payload_gbytes_per_s", bytes_s / 1e9);
    j.kv("bus_traffic_per_byte", bus_factor).kv("bus_gbytes_per_s", bytes_s * bus_factor / 1e9);
    j.kv("bus_gbytes_per_s_write_allocate", bytes_s * (f.nt ? factor : wa_factor) / 1e9);
    j.kv("verified", f.verify ? (verified ? "yes" : "NO") : "not asked");
    uint64_t sink = 0;
    for (const worker& w : ws) {
        sink += w.sink;
    }
    j.kv("read_sink", sink);
    j.end();
    raw::write_document(f.json, j.text());
    return verified ? 0 : 1;
}

} // namespace

int main(int argc, char** argv)
{
    CLI::App app{ "raw_mem: copy, read and write bandwidth of the host's memory (rung 0 of the ladder of raw limits)" };
    flags f;
    app.add_option("mode", f.mode, "copy, read or write")->required();
    app.add_option("--size", f.size, "Bytes of a block (a multiple of 8; of 16 with --nt)")
        ->transform(CLI::AsSizeValue(false))
        ->capture_default_str();
    app.add_option("--pool", f.pool, "Bytes of each pool of a thread (source, destination)")
        ->transform(CLI::AsSizeValue(false))
        ->capture_default_str();
    app.add_option("--threads", f.threads, "Threads")->capture_default_str();
    app.add_option("--cpus", f.cpus, "CPU list, thread i on the i-th (cyclic); empty: not pinned");
    app.add_option("--access", f.access, "Order of the blocks: seq or random")->capture_default_str();
    app.add_flag("--nt", f.nt, "Non-temporal stores (copy, write)");
    app.add_flag("--huge",
                 f.huge,
                 "madvise(MADV_HUGEPAGE) on the pools, 2 MiB aligned, before they are touched (the document says how much "
                 "became huge pages)");
    app.add_option("--impl", f.impl, "How a copy is made: memcpy, movsb (rep movsb) or avx2 (a loop of 32-byte moves)")
        ->capture_default_str();
    app.add_option("--ahead", f.ahead, "Blocks ahead of the one in hand whose lines of both pools are prefetched (0: none)")
        ->capture_default_str();
    app.add_option("--count", f.count, "Blocks per thread, then stop (0: a window of --duration)");
    app.add_option("--duration", f.duration, "The window, when --count is 0")->capture_default_str();
    app.add_option("--warmup", f.warmup, "Before the window")->capture_default_str();
    app.add_flag("--verify", f.verify, "After the run, check the blocks done (not timed)");
    app.add_option("--json", f.json, "The document goes to this file (default: the standard output)");
    CLI11_PARSE(app, argc, argv);
    try {
        return run(f);
    } catch (const std::exception& e) {
        fprintf(stderr, "raw_mem: %s\n", e.what());
        return 2;
    }
}
