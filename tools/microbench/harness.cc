// See harness.h. This file also replaces the global operator new with a counting one: the allocations per operation of a
// candidate are exact, and the same in every run.
#include "harness.h"

#include <sched.h>

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <format>
#include <fstream>
#include <new>
#include <set>
#include <sstream>

namespace {
std::atomic<uint64_t> allocation_count{ 0 };

void* counted(size_t size, size_t align)
{
    allocation_count.fetch_add(1, std::memory_order_relaxed);
    if (size == 0) {
        size = 1;
    }
    void* p =
        align > alignof(std::max_align_t) ? std::aligned_alloc(align, (size + align - 1) / align * align) : std::malloc(size);
    if (p == nullptr) {
        throw std::bad_alloc();
    }
    return p;
}
} // namespace

void* operator new(size_t size)
{
    return counted(size, 0);
}
void* operator new[](size_t size)
{
    return counted(size, 0);
}
void* operator new(size_t size, std::align_val_t align)
{
    return counted(size, static_cast<size_t>(align));
}
void* operator new[](size_t size, std::align_val_t align)
{
    return counted(size, static_cast<size_t>(align));
}
void operator delete(void* p) noexcept
{
    std::free(p);
}
void operator delete[](void* p) noexcept
{
    std::free(p);
}
void operator delete(void* p, size_t) noexcept
{
    std::free(p);
}
void operator delete[](void* p, size_t) noexcept
{
    std::free(p);
}
void operator delete(void* p, std::align_val_t) noexcept
{
    std::free(p);
}
void operator delete[](void* p, std::align_val_t) noexcept
{
    std::free(p);
}
void operator delete(void* p, size_t, std::align_val_t) noexcept
{
    std::free(p);
}
void operator delete[](void* p, size_t, std::align_val_t) noexcept
{
    std::free(p);
}

namespace microbench {

namespace fs = std::filesystem;

constexpr uint64_t min_operations_per_repeat = 200000;

uint64_t trace::blocks(uint64_t size) const
{
    return block_size == 0 || size <= block_size ? 1 : (size + block_size - 1) / block_size;
}

uint64_t trace::payload(uint64_t size, uint64_t block) const
{
    if (block_size == 0 || size <= block_size) {
        return size;
    }
    const uint64_t off = block * block_size;
    return off >= size ? 0 : std::min(block_size, size - off);
}

std::optional<trace> read_trace(const std::string& path, std::string& error)
{
    std::ifstream f(path);
    if (!f) {
        error = path + ": cannot be read";
        return std::nullopt;
    }
    trace t;
    t.file = fs::path(path).filename().string();
    std::string line;
    if (!std::getline(f, line) || line != "# microbench-trace 1") {
        error = path + ": does not start with `# microbench-trace 1`";
        return std::nullopt;
    }
    for (size_t number = 2; std::getline(f, line); number++) {
        std::istringstream in(line);
        std::string head;
        if (!(in >> head)) {
            continue;
        }
        if (head == "#") {
            std::string key, word;
            while (in >> key) {
                if (key == "sweep" || key == "value" || key == "role") {
                    in >> word;
                    (key == "sweep" ? t.sweep : key == "value" ? t.value : t.role) = word;
                } else if (key == "block_size") {
                    in >> t.block_size;
                }
            }
            continue;
        }
        record r;
        bool ok = head.size() == 1 && std::strchr("src", head[0]) != nullptr;
        if (ok) {
            r.kind = head[0];
            ok = static_cast<bool>(in >> r.peer >> r.id);
            if (ok && r.kind == 'c') {
                unsigned entry = 0;
                ok = static_cast<bool>(in >> entry) && entry < 256;
                r.entry = static_cast<uint8_t>(entry);
            } else if (ok) {
                ok = static_cast<bool>(in >> r.size >> r.block) && r.size > 0;
            }
        }
        std::string rest;
        if (!ok || (in >> rest) || r.peer == 0 || r.id == 0) {
            error = std::format("{}:{}: not a trace line: {}", path, number, line);
            return std::nullopt;
        }
        t.peers = std::max(t.peers, r.peer);
        t.records.push_back(r);
    }
    for (const record& r : t.records) {
        if (r.kind != 'c' && r.block >= t.blocks(r.size)) {
            error =
                std::format("{}: block {} of a message of {} bytes with block size {}", path, r.block, r.size, t.block_size);
            return std::nullopt;
        }
    }
    return t;
}

namespace {

struct options
{
    bool list = false, check = false;
    std::string name, input, json, inputs = MICROBENCH_INPUTS;
    uint64_t repeats = 5;
};

std::string read_file(const std::string& path)
{
    std::ifstream f(path);
    std::string s;
    std::getline(f, s);
    return s;
}

// The power state, read like the benchmark runner does (MDP_ENV_SYS stands for /sys in tests).
std::string host_json()
{
    const char* root_env = std::getenv("MDP_ENV_SYS");
    const std::string root = root_env != nullptr ? root_env : "/sys";
    std::error_code ec;
    bool mains = false, mains_online = false;
    for (const auto& e : fs::directory_iterator(root + "/class/power_supply", ec)) {
        if (read_file(e.path().string() + "/type") == "Mains") {
            mains = true;
            mains_online = mains_online || read_file(e.path().string() + "/online") == "1";
        }
    }
    const std::string profile = read_file(root + "/firmware/acpi/platform_profile");
    std::set<std::string> governors;
    cpu_set_t set;
    CPU_ZERO(&set);
    if (sched_getaffinity(0, sizeof(set), &set) == 0) {
        for (int cpu = 0; cpu < CPU_SETSIZE; cpu++) {
            if (CPU_ISSET(cpu, &set)) {
                const std::string g = read_file(std::format("{}/devices/system/cpu/cpu{}/cpufreq/scaling_governor", root, cpu));
                if (!g.empty()) {
                    governors.insert(g);
                }
            }
        }
    }
    std::string governor;
    for (const std::string& g : governors) {
        governor += (governor.empty() ? "" : ",") + g;
    }
    const bool result = (!mains || mains_online) && profile == "performance" && governor == "performance";
    return std::format(R"({{"ac_online": {}, "platform_profile": "{}", "governor": "{}", "label": "{}"}})",
                       !mains || mains_online,
                       profile,
                       governor,
                       result ? "result" : "orientation only");
}

std::string quoted(const std::string& s)
{
    std::string r = "\"";
    for (const char c : s) {
        if (c == '"' || c == '\\') {
            r += '\\';
        }
        if (static_cast<unsigned char>(c) >= 0x20) {
            r += c;
        }
    }
    return r + "\"";
}

struct answer
{
    uint64_t value = 0, operations = 0, allocations = 0;
};

answer replay_once(const candidate& c, const trace& t)
{
    digest d;
    const uint64_t before = allocation_count.load(std::memory_order_relaxed);
    const uint64_t operations = c.replay(t, d);
    const uint64_t after = allocation_count.load(std::memory_order_relaxed);
    return { .value = d.value(), .operations = operations, .allocations = after - before };
}

bool same(const answer& a, const answer& b)
{
    return a.value == b.value && a.operations == b.operations;
}

// One input of one candidate: the JSON line, or nothing when the answer differs.
std::optional<std::string> measure(const char* area,
                                   const candidate& reference,
                                   const candidate& c,
                                   const trace& t,
                                   uint64_t repeats)
{
    const answer expected = replay_once(reference, t);
    const answer got = replay_once(c, t);
    if (!same(expected, got)) {
        std::fprintf(stderr,
                     "%s: candidate %s on %s: answer %016llx over %llu operations, the reference %s gives %016llx over %llu: "
                     "no number\n",
                     area,
                     c.name,
                     t.file.c_str(),
                     static_cast<unsigned long long>(got.value),
                     static_cast<unsigned long long>(got.operations),
                     reference.name,
                     static_cast<unsigned long long>(expected.value),
                     static_cast<unsigned long long>(expected.operations));
        return std::nullopt;
    }
    const uint64_t passes = (min_operations_per_repeat + got.operations - 1) / got.operations;
    std::vector<uint64_t> ns;
    for (uint64_t r = 0; r < repeats; r++) {
        bool equal = true;
        const auto t0 = std::chrono::steady_clock::now();
        for (uint64_t p = 0; p < passes; p++) {
            equal = same(expected, replay_once(c, t)) && equal;
        }
        const auto elapsed = std::chrono::steady_clock::now() - t0;
        if (!equal) {
            std::fprintf(
                stderr, "%s: candidate %s on %s: the answer changes between passes: no number\n", area, c.name, t.file.c_str());
            return std::nullopt;
        }
        ns.push_back(static_cast<uint64_t>(std::chrono::duration_cast<std::chrono::nanoseconds>(elapsed).count()) / passes);
    }
    std::vector<uint64_t> sorted = ns;
    std::ranges::sort(sorted);
    const size_t n = sorted.size();
    const double median =
        n % 2 == 1 ? static_cast<double>(sorted[n / 2]) : static_cast<double>(sorted[n / 2 - 1] + sorted[n / 2]) / 2;
    const auto ops = static_cast<double>(got.operations);
    std::string list;
    for (const uint64_t v : ns) {
        list += (list.empty() ? "" : ", ") + std::to_string(v);
    }
    return std::format(
        R"({{"schema": "microbench/1", "area": "{}", "candidate": "{}", "reference": "{}", "input": {{"file": {}, "records": {}, "sweep": {}, "value": {}, "role": {}}}, )"
        R"("operations": {}, "passes": {}, "repeats_ns": [{}], "ns_per_operation": {{"median": {:.2f}, "min": {:.2f}, "max": {:.2f}}}, )"
        R"("spread_range_over_median": {:.3f}, "allocations_per_operation": {:.4f}, "answer": "{:016x}", "answer_matches": true, "host": {}, )"
        R"("note": "a microbenchmark number is not an end-to-end effect"}})",
        area,
        c.name,
        reference.name,
        quoted(t.file),
        t.records.size(),
        quoted(t.sweep),
        quoted(t.value),
        quoted(t.role),
        got.operations,
        passes,
        list,
        median / ops,
        static_cast<double>(sorted.front()) / ops,
        static_cast<double>(sorted.back()) / ops,
        median > 0 ? static_cast<double>(sorted.back() - sorted.front()) / median : 0.0,
        static_cast<double>(got.allocations) / ops,
        got.value,
        host_json());
}

int usage(const char* area)
{
    std::fprintf(stderr,
                 "usage: %s --list | --candidate NAME [--input FILE] [--repeat N] [--json OUT] [--inputs DIR] | --check "
                 "[--inputs DIR]\n",
                 area);
    return 2;
}

std::optional<options> parse(int argc, const char* const* argv)
{
    options o;
    for (int i = 1; i < argc; i++) {
        const std::string a = argv[i];
        const bool more = i + 1 < argc;
        if (a == "--list") {
            o.list = true;
        } else if (a == "--check") {
            o.check = true;
        } else if (a == "--candidate" && more) {
            o.name = argv[++i];
        } else if (a == "--input" && more) {
            o.input = argv[++i];
        } else if (a == "--inputs" && more) {
            o.inputs = argv[++i];
        } else if (a == "--json" && more) {
            o.json = argv[++i];
        } else if (a == "--repeat" && more) {
            o.repeats = std::strtoull(argv[++i], nullptr, 10);
        } else {
            return std::nullopt;
        }
    }
    if (static_cast<int>(o.list) + static_cast<int>(o.check) + static_cast<int>(!o.name.empty()) != 1 || o.repeats == 0) {
        return std::nullopt;
    }
    return o;
}

std::optional<std::vector<trace>> inputs_of(const options& o)
{
    std::vector<std::string> paths;
    if (!o.input.empty()) {
        paths.push_back(o.input);
    } else {
        std::error_code ec;
        for (const auto& e : fs::directory_iterator(o.inputs, ec)) {
            if (e.path().extension() == ".trace") {
                paths.push_back(e.path().string());
            }
        }
        std::ranges::sort(paths);
    }
    if (paths.empty()) {
        std::fprintf(stderr, "no trace in %s\n", o.inputs.c_str());
        return std::nullopt;
    }
    std::vector<trace> traces;
    for (const std::string& p : paths) {
        std::string error;
        std::optional<trace> t = read_trace(p, error);
        if (!t) {
            std::fprintf(stderr, "%s\n", error.c_str());
            return std::nullopt;
        }
        traces.push_back(std::move(*t));
    }
    return traces;
}

} // namespace

int run(int argc, const char* const* argv, const char* area, std::span<const candidate> candidates, std::FILE* out)
{
    const std::optional<options> o = parse(argc, argv);
    if (!o || candidates.empty()) {
        return usage(area);
    }
    if (o->list) {
        for (const candidate& c : candidates) {
            std::fprintf(out, "%-14s %s%s\n", c.name, &c == candidates.data() ? "(reference) " : "", c.what);
        }
        return 0;
    }
    const candidate* chosen = nullptr;
    for (const candidate& c : candidates) {
        if (o->name == c.name) {
            chosen = &c;
        }
    }
    if (!o->check && chosen == nullptr) {
        std::fprintf(stderr, "%s: no candidate %s (--list names them)\n", area, o->name.c_str());
        return 2;
    }
    const std::optional<std::vector<trace>> traces = inputs_of(*o);
    if (!traces) {
        return 2;
    }
    int status = 0;
    size_t taken = 0;
    std::string lines;
    for (const trace& t : *traces) {
        const answer expected = replay_once(candidates.front(), t);
        if (expected.operations == 0) {
            std::fprintf(stderr, "%s: %s holds no operation of this area\n", area, t.file.c_str());
            continue;
        }
        taken++;
        if (o->check) {
            for (const candidate& c : candidates) {
                const answer got = replay_once(c, t);
                const bool ok = same(expected, got) && same(expected, replay_once(c, t));
                std::fprintf(out,
                             "%-8s %-40s %-14s %-7s operations %llu answer %016llx allocations %llu\n",
                             area,
                             t.file.c_str(),
                             c.name,
                             ok ? "ok" : "DIFFERS",
                             static_cast<unsigned long long>(got.operations),
                             static_cast<unsigned long long>(got.value),
                             static_cast<unsigned long long>(got.allocations));
                status = ok ? status : 1;
            }
            continue;
        }
        const std::optional<std::string> line = measure(area, candidates.front(), *chosen, t, o->repeats);
        if (!line) {
            status = 1;
            continue;
        }
        std::fprintf(out, "%s\n", line->c_str());
        lines += *line + "\n";
    }
    if (taken == 0) {
        std::fprintf(stderr, "%s: no input holds an operation of this area\n", area);
        return 2;
    }
    if (!o->json.empty()) {
        std::ofstream f(o->json);
        f << lines;
        if (!f.flush()) {
            std::fprintf(stderr, "%s: cannot write %s\n", area, o->json.c_str());
            return 2;
        }
    }
    return status;
}

} // namespace microbench
