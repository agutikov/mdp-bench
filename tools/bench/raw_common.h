#pragma once

// What the raw programs of tools/bench (raw_mem, raw_mmsg, raw_tcp) share: the clock, the option lists, pinning, the CPU of a
// thread read from outside, and a small JSON writer. The raw programs link nothing of the library and nothing of bench_common:
// a busy loop over a pre-allocated pool, counters, one JSON document (docs/raw-programs.md).

#include <pthread.h>
#include <sched.h>
#include <sys/syscall.h>
#include <unistd.h>

#include <algorithm>
#include <atomic>
#include <cctype>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace raw {

inline int64_t now_ns()
{
    timespec ts{};
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return static_cast<int64_t>(ts.tv_sec) * 1'000'000'000LL + ts.tv_nsec;
}

// A counter written by one thread and read by the thread that takes the snapshots: no read-modify-write on the hot path.
inline void bump(std::atomic<uint64_t>& a, uint64_t n = 1)
{
    a.store(a.load(std::memory_order_relaxed) + n, std::memory_order_relaxed);
}

inline uint64_t get(const std::atomic<uint64_t>& a)
{
    return a.load(std::memory_order_relaxed);
}

// "2,4,6-8" -> 2 4 6 7 8; empty -> none.
inline std::vector<int> parse_cpu_list(const std::string& text)
{
    std::vector<int> out;
    size_t pos = 0;
    while (pos < text.size()) {
        size_t end = text.find(',', pos);
        if (end == std::string::npos) {
            end = text.size();
        }
        const std::string part = text.substr(pos, end - pos);
        const size_t dash = part.find('-');
        try {
            if (dash == std::string::npos) {
                out.push_back(std::stoi(part));
            } else {
                const int a = std::stoi(part.substr(0, dash)), b = std::stoi(part.substr(dash + 1));
                if (b < a) {
                    throw std::invalid_argument("range");
                }
                for (int c = a; c <= b; c++) {
                    out.push_back(c);
                }
            }
        } catch (const std::exception&) {
            throw std::invalid_argument("not a CPU list: " + text);
        }
        pos = end + 1;
    }
    for (int c : out) {
        if (c < 0 || c >= CPU_SETSIZE) {
            throw std::invalid_argument("CPU out of range: " + text);
        }
    }
    return out;
}

// "20,4096" -> 20 4096 (1 to `max_count` sizes, each from 1 byte).
inline std::vector<size_t> parse_sizes(const std::string& text, size_t max_count)
{
    std::vector<size_t> out;
    size_t pos = 0;
    while (pos <= text.size()) {
        size_t end = text.find(',', pos);
        if (end == std::string::npos) {
            end = text.size();
        }
        const std::string part = text.substr(pos, end - pos);
        unsigned long long v = 0;
        try {
            size_t used = 0;
            v = std::stoull(part, &used);
            if (used != part.size()) {
                throw std::invalid_argument("size");
            }
        } catch (const std::exception&) {
            throw std::invalid_argument("not a list of sizes: " + text);
        }
        if (v == 0) {
            throw std::invalid_argument("a size from 1 byte: " + text);
        }
        out.push_back(static_cast<size_t>(v));
        pos = end + 1;
    }
    if (out.empty() || out.size() > max_count) {
        throw std::invalid_argument("1 to " + std::to_string(max_count) + " sizes: " + text);
    }
    return out;
}

// "3s", "500ms", "2" (seconds), "0.5s"; "" or "0" is none.
inline int64_t parse_duration_ns(const std::string& text)
{
    if (text.empty()) {
        return 0;
    }
    size_t used = 0;
    double v = 0;
    try {
        v = std::stod(text, &used);
    } catch (const std::exception&) {
        throw std::invalid_argument("not a duration: " + text);
    }
    const std::string unit = text.substr(used);
    double scale = 1e9;
    if (unit == "ms") {
        scale = 1e6;
    } else if (unit == "us") {
        scale = 1e3;
    } else if (!unit.empty() && unit != "s") {
        throw std::invalid_argument("not a duration: " + text);
    }
    if (v < 0) {
        throw std::invalid_argument("not a duration: " + text);
    }
    return static_cast<int64_t>(v * scale);
}

inline void pin_this_thread(int cpu)
{
    cpu_set_t set;
    CPU_ZERO(&set);
    CPU_SET(static_cast<size_t>(cpu), &set);
    if (sched_setaffinity(0, sizeof(set), &set) != 0) {
        throw std::runtime_error("cannot pin to CPU " + std::to_string(cpu));
    }
}

inline int this_tid()
{
    return static_cast<int>(syscall(SYS_gettid));
}

// CPU time of a thread of this process, read from another thread: the clock of the thread and the user and system share of
// /proc (a clock tick of 10 ms, over windows of seconds).
struct cpu_times
{
    int64_t cpu_ns = 0, user_ns = 0, sys_ns = 0;
};

inline cpu_times sample_thread(pthread_t th, int tid)
{
    cpu_times t;
    clockid_t cid{};
    timespec ts{};
    if (pthread_getcpuclockid(th, &cid) == 0 && clock_gettime(cid, &ts) == 0) {
        t.cpu_ns = static_cast<int64_t>(ts.tv_sec) * 1'000'000'000LL + ts.tv_nsec;
    }
    std::ifstream f("/proc/self/task/" + std::to_string(tid) + "/stat");
    std::string line;
    if (std::getline(f, line)) {
        const size_t close = line.rfind(')');
        if (close != std::string::npos) {
            // after the command: state ppid pgrp session tty tpgid flags minflt cminflt majflt cmajflt utime stime
            size_t pos = close + 2;
            for (int field = 3; field < 14 && pos != std::string::npos; field++) {
                pos = line.find(' ', pos);
                if (pos != std::string::npos) {
                    pos++;
                }
            }
            if (pos != std::string::npos) {
                const long ticks = sysconf(_SC_CLK_TCK);
                const long long ut = std::atoll(line.c_str() + pos);
                const size_t sp = line.find(' ', pos);
                const long long st = sp == std::string::npos ? 0 : std::atoll(line.c_str() + sp + 1);
                t.user_ns = ut * 1'000'000'000LL / ticks;
                t.sys_ns = st * 1'000'000'000LL / ticks;
            }
        }
    }
    return t;
}

// The CPU of all the threads of a list of statistics (each with `th` and `tid`).
template<typename Stats>
cpu_times sample_threads(const Stats& stats)
{
    cpu_times t;
    for (const auto& s : stats) {
        const cpu_times x = sample_thread(s.th, s.tid.load());
        t.cpu_ns += x.cpu_ns, t.user_ns += x.user_ns, t.sys_ns += x.sys_ns;
    }
    return t;
}

// The busy time of the CPUs a side is pinned to, from /proc/stat: all of it, the kernel's softirq (the receive half of a
// loopback send runs there, in the sender's context, and the thread's own clock does not count it) included. Clock ticks of 10
// ms.
struct busy_ticks
{
    uint64_t user = 0, system = 0, irq = 0, softirq = 0, idle = 0;
};

inline std::vector<int> unique_cpus(std::vector<int> cpus)
{
    std::sort(cpus.begin(), cpus.end());
    cpus.erase(std::unique(cpus.begin(), cpus.end()), cpus.end());
    return cpus;
}

inline busy_ticks read_busy(const std::vector<int>& cpus)
{
    busy_ticks t;
    std::ifstream f("/proc/stat");
    std::string line;
    while (std::getline(f, line)) {
        if (line.compare(0, 3, "cpu") != 0 || line.size() < 4 || !std::isdigit(static_cast<unsigned char>(line[3]))) {
            continue;
        }
        const int cpu = std::atoi(line.c_str() + 3);
        if (std::find(cpus.begin(), cpus.end(), cpu) == cpus.end()) {
            continue;
        }
        unsigned long long v[10] = {};
        const size_t sp = line.find(' ');
        if (sscanf(line.c_str() + sp,
                   " %llu %llu %llu %llu %llu %llu %llu %llu %llu %llu",
                   &v[0],
                   &v[1],
                   &v[2],
                   &v[3],
                   &v[4],
                   &v[5],
                   &v[6],
                   &v[7],
                   &v[8],
                   &v[9]) >= 7) {
            t.user += v[0] + v[1], t.system += v[2], t.idle += v[3] + v[4], t.irq += v[5], t.softirq += v[6];
        }
    }
    return t;
}

// HOST:PORT, :PORT or PORT.
inline void split_endpoint(const std::string& text, std::string& host, std::string& port)
{
    const size_t colon = text.rfind(':');
    if (colon == std::string::npos) {
        host = "127.0.0.1";
        port = text;
    } else {
        host = colon == 0 ? "127.0.0.1" : text.substr(0, colon);
        port = text.substr(colon + 1);
    }
    if (port.empty()) {
        throw std::invalid_argument("not an endpoint: " + text);
    }
}

// A JSON document written in order; nothing is escaped but the quote and the backslash (the strings are option names).
class json
{
public:
    json& begin(const std::string& key = "")
    {
        sep(key);
        out_ += '{';
        first_ = true;
        return *this;
    }
    json& end()
    {
        out_ += '}';
        first_ = false;
        return *this;
    }
    json& begin_array(const std::string& key)
    {
        sep(key);
        out_ += '[';
        first_ = true;
        return *this;
    }
    json& end_array()
    {
        out_ += ']';
        first_ = false;
        return *this;
    }
    json& kv(const std::string& key, const std::string& v)
    {
        sep(key);
        out_ += '"';
        for (char c : v) {
            if (c == '"' || c == '\\') {
                out_ += '\\';
            }
            out_ += c;
        }
        out_ += '"';
        return *this;
    }
    json& kv(const std::string& key, const char* v) { return kv(key, std::string(v)); }
    json& kv(const std::string& key, bool v)
    {
        sep(key);
        out_ += v ? "true" : "false";
        return *this;
    }
    json& kv(const std::string& key, uint64_t v)
    {
        sep(key);
        out_ += std::to_string(v);
        return *this;
    }
    json& kv(const std::string& key, int64_t v)
    {
        sep(key);
        out_ += std::to_string(v);
        return *this;
    }
    json& kv(const std::string& key, int v) { return kv(key, static_cast<int64_t>(v)); }
    json& kv(const std::string& key, unsigned v) { return kv(key, static_cast<uint64_t>(v)); }
    json& kv(const std::string& key, double v)
    {
        sep(key);
        char buf[48];
        snprintf(buf, sizeof(buf), "%.6g", v);
        out_ += buf;
        return *this;
    }
    json& list(const std::string& key, const std::vector<size_t>& v)
    {
        begin_array(key);
        for (size_t x : v) {
            sep("");
            out_ += std::to_string(x);
        }
        return end_array();
    }
    json& list(const std::string& key, const std::vector<int>& v)
    {
        begin_array(key);
        for (int x : v) {
            sep("");
            out_ += std::to_string(x);
        }
        return end_array();
    }
    const std::string& text() const { return out_; }

private:
    void sep(const std::string& key)
    {
        if (!first_) {
            out_ += ',';
        }
        first_ = false;
        if (!key.empty()) {
            out_ += '"' + key + "\":";
        }
    }
    std::string out_;
    bool first_ = true;
};

// The document to FILE, or to the standard output for "" and "-".
inline void write_document(const std::string& file, const std::string& text)
{
    if (file.empty() || file == "-") {
        std::cout << text << "\n";
        return;
    }
    std::ofstream f(file);
    f << text << "\n";
    if (!f) {
        throw std::runtime_error("cannot write " + file);
    }
}

} // namespace raw
