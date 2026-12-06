// What it costs to hand work from one thread to another: probes that only measure, none of them touches the library.
//
//     handoff ring   [--batch N] [--fill header|full] [--touch none|header|full] [--wait spin|sleep] [--seconds S]
//                    [--cpus P,C]                        one producer, one consumer, a ring of batches of slots between them
//     handoff paced  [--batch N] [--period-us U] [--wait spin|sleep] [--spin-us U] [--seconds S] [--cpus P,C]
//                                                        a batch every U microseconds: the consumer sleeps in between, what the
//                                                        wake-up adds to a batch's latency, and what both sides cost
//     handoff drain  [--layout one|two] [--rate R] [--work-ns W] [--copy 0|1] [--payload B] [--slots N]
//                    [--batches N] [--spin-us U] [--seconds S] [--cpus SEND,DRAIN,HANDLE]
//                    [--count N: the sender stops after N datagrams] [--rcvbuf BYTES] [--quiet 1: no record]
//                    a sender thread offers R datagrams a second (0: as fast as it can) to a UDP socket on the
//                    loopback. `one`: a thread drains with recvmmsg and handles each datagram (a copy of the payload
//                    unless --copy 0, then W nanoseconds of work; 0 and no copy is a receive-only loop that drops),
//                    as the library's receive thread does. `two`: a drain thread and a handler thread with a ring
//                    of batches between them.
//     handoff --check                                    the answers: every batch and every datagram arrives once, in order
//
// Output is one JSON record per run. Every run is a probe of the host it ran on (orientation only): the numbers are what the
// threads did on the CPUs they were given, not an end-to-end effect. The ring is the single-producer single-consumer ring of
// batches of the decomposition options; its consumer waits as a thread that finds the ring empty would: it spins for
// --spin-us and then sleeps in a futex that the producer wakes only when the consumer is asleep.
#include <arpa/inet.h>
#include <linux/futex.h>
#include <netinet/in.h>
#include <sched.h>
#include <sys/resource.h>
#include <sys/socket.h>
#include <sys/syscall.h>
#include <unistd.h>

#include <algorithm>
#include <atomic>
#include <cerrno>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <format>
#include <fstream>
#include <map>
#include <memory>
#include <set>
#include <string>
#include <thread>
#include <vector>

namespace {

namespace fs = std::filesystem;

constexpr size_t line = 64;
constexpr size_t header_bytes = 20; // the library's datagram header

uint64_t now_ns()
{
    timespec ts{};
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return static_cast<uint64_t>(ts.tv_sec) * 1'000'000'000ULL + static_cast<uint64_t>(ts.tv_nsec);
}

struct cpu_time
{
    uint64_t user_ns = 0, system_ns = 0;
    [[nodiscard]] uint64_t total() const { return user_ns + system_ns; }
};

cpu_time thread_cpu()
{
    rusage ru{};
    getrusage(RUSAGE_THREAD, &ru);
    const auto ns = [](const timeval& t) {
        return static_cast<uint64_t>(t.tv_sec) * 1'000'000'000ULL + static_cast<uint64_t>(t.tv_usec) * 1000ULL;
    };
    // RUSAGE_THREAD is accounted in ticks of the scheduler's clock: use the precise total for the sum, the split for its share.
    timespec ts{};
    clock_gettime(CLOCK_THREAD_CPUTIME_ID, &ts);
    const uint64_t total = static_cast<uint64_t>(ts.tv_sec) * 1'000'000'000ULL + static_cast<uint64_t>(ts.tv_nsec);
    const uint64_t u = ns(ru.ru_utime), s = ns(ru.ru_stime);
    cpu_time r;
    r.system_ns = (u + s) == 0
                      ? 0
                      : static_cast<uint64_t>(static_cast<double>(total) * static_cast<double>(s) / static_cast<double>(u + s));
    r.user_ns = total - r.system_ns;
    return r;
}

void pin(int cpu)
{
    if (cpu < 0) {
        return;
    }
    cpu_set_t set;
    CPU_ZERO(&set);
    CPU_SET(cpu, &set);
    if (sched_setaffinity(0, sizeof(set), &set) != 0) {
        std::perror("sched_setaffinity");
        std::exit(2);
    }
}

// One turn of a spin: the CPU is told it is a spin, and now and then the thread gives its CPU up, so that the probes also
// finish where both threads have to share one (a test on a small machine).
void relax()
{
    thread_local unsigned turns = 0;
#if defined(__x86_64__)
    __builtin_ia32_pause();
#endif
    if ((++turns & 0xfffU) == 0) {
        sched_yield();
    }
}

long futex(std::atomic<uint32_t>* word, int op, uint32_t value)
{
    return syscall(SYS_futex, reinterpret_cast<uint32_t*>(word), op | FUTEX_PRIVATE_FLAG, value, nullptr, nullptr, 0);
}

// ---------------------------------------------------------------------------------------------------- the ring

// A single-producer single-consumer ring of N entries (a power of two); pop waits the way a thread that finds it empty does.
template<class T, size_t N>
class channel
{
public:
    explicit channel(uint64_t spin_ns) : spin_ns_(spin_ns) {}

    bool push(const T& v) // false when full
    {
        const uint64_t t = tail_.load(std::memory_order_relaxed);
        if (t - head_.load(std::memory_order_acquire) == N) {
            return false;
        }
        items_[t % N] = v;
        // seq_cst on the publish and on the sleeping flag: the two sides of the store-load handshake
        // (no standalone fence, which the sanitizer build rejects)
        tail_.store(t + 1, std::memory_order_seq_cst);
        if (sleeping_.load(std::memory_order_seq_cst) != 0) {
            wake_word_.fetch_add(1, std::memory_order_relaxed);
            futex(&wake_word_, FUTEX_WAKE, 1);
            wakes_.fetch_add(1, std::memory_order_relaxed);
        }
        return true;
    }

    // Waits until there is an entry, or `stop` is set (false then). Spins for the configured time, then sleeps.
    bool pop(T& v, const std::atomic<bool>& stop, bool may_sleep)
    {
        uint64_t spun_from = 0;
        for (;;) {
            if (try_pop(v)) {
                return true;
            }
            if (stop.load(std::memory_order_acquire)) {
                return try_pop(v);
            }
            if (spun_from == 0) {
                spun_from = now_ns();
            }
            if (!may_sleep || now_ns() - spun_from < spin_ns_) {
                relax();
                continue;
            }
            const uint32_t seen = wake_word_.load(std::memory_order_relaxed);
            sleeping_.store(1, std::memory_order_seq_cst);
            if (tail_.load(std::memory_order_seq_cst) == head_.load(std::memory_order_relaxed) &&
                !stop.load(std::memory_order_acquire)) {
                futex(&wake_word_, FUTEX_WAIT, seen);
                sleeps_.fetch_add(1, std::memory_order_relaxed);
            }
            sleeping_.store(0, std::memory_order_relaxed);
            spun_from = 0;
        }
    }

    void wake_all() // the stop flag was set
    {
        wake_word_.fetch_add(1, std::memory_order_relaxed);
        futex(&wake_word_, FUTEX_WAKE, 1 << 20);
    }

    bool try_pop(T& v)
    {
        const uint64_t h = head_.load(std::memory_order_relaxed);
        if (h == tail_.load(std::memory_order_acquire)) {
            return false;
        }
        v = items_[h % N];
        head_.store(h + 1, std::memory_order_release);
        return true;
    }

    [[nodiscard]] uint64_t wakes() const { return wakes_.load(std::memory_order_relaxed); }
    [[nodiscard]] uint64_t sleeps() const { return sleeps_.load(std::memory_order_relaxed); }

private:
    alignas(line) std::atomic<uint64_t> head_{ 0 };
    alignas(line) std::atomic<uint64_t> tail_{ 0 };
    alignas(line) std::atomic<uint32_t> wake_word_{ 0 };
    std::atomic<uint32_t> sleeping_{ 0 };
    std::atomic<uint64_t> wakes_{ 0 }, sleeps_{ 0 };
    uint64_t spin_ns_;
    alignas(line) T items_[N]{};
};

struct batch_ref
{
    uint32_t index = 0, count = 0;
    uint64_t stamp_ns = 0;
};

constexpr size_t ring_entries = 64;
using batch_channel = channel<batch_ref, ring_entries>;

// ---------------------------------------------------------------------------------------------------- options

struct options
{
    std::string mode;
    std::map<std::string, std::string> kv;
    std::string get(const std::string& k, const std::string& d) const
    {
        const auto it = kv.find(k);
        return it == kv.end() ? d : it->second;
    }
    uint64_t num(const std::string& k, uint64_t d) const
    {
        const auto it = kv.find(k);
        return it == kv.end() ? d : std::strtoull(it->second.c_str(), nullptr, 10);
    }
    std::vector<int> cpus(size_t n) const
    {
        std::vector<int> r(n, -1);
        const std::string s = get("cpus", "");
        size_t pos = 0;
        for (size_t i = 0; i < n && pos < s.size(); i++) {
            r[i] = std::atoi(s.c_str() + pos);
            const size_t comma = s.find(',', pos);
            pos = comma == std::string::npos ? s.size() : comma + 1;
        }
        return r;
    }
};

std::string read_line(const std::string& path)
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
        if (read_line(e.path().string() + "/type") == "Mains") {
            mains = true;
            mains_online = mains_online || read_line(e.path().string() + "/online") == "1";
        }
    }
    const std::string profile = read_line(root + "/firmware/acpi/platform_profile");
    std::set<std::string> governors;
    cpu_set_t set;
    CPU_ZERO(&set);
    if (sched_getaffinity(0, sizeof(set), &set) == 0) {
        for (int cpu = 0; cpu < CPU_SETSIZE; cpu++) {
            if (CPU_ISSET(cpu, &set)) {
                const std::string g = read_line(std::format("{}/devices/system/cpu/cpu{}/cpufreq/scaling_governor", root, cpu));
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

uint64_t percentile(std::vector<uint64_t>& v, double p)
{
    if (v.empty()) {
        return 0;
    }
    const size_t k = std::min(v.size() - 1, static_cast<size_t>(p * static_cast<double>(v.size())));
    std::nth_element(v.begin(), v.begin() + static_cast<std::ptrdiff_t>(k), v.end());
    return v[k];
}

std::string latency_json(std::vector<uint64_t>& ns)
{
    return std::format(R"({{"samples": {}, "p50_ns": {}, "p99_ns": {}, "p999_ns": {}, "max_ns": {}}})",
                       ns.size(),
                       percentile(ns, 0.50),
                       percentile(ns, 0.99),
                       percentile(ns, 0.999),
                       ns.empty() ? 0 : *std::max_element(ns.begin(), ns.end()));
}

std::string record(const options& o, const std::string& body)
{
    std::string opts;
    for (const auto& [k, v] : o.kv) {
        opts += std::format("{}\"{}\": \"{}\"", opts.empty() ? "" : ", ", k, v);
    }
    return std::format(
        R"({{"schema": "handoff/1", "mode": "{}", "options": {{{}}}, "host": {}, {}, "note": "a probe of one host's threads, not an end-to-end effect"}})",
        o.mode,
        opts,
        host_json(),
        body);
}

// ---------------------------------------------------------------------------------------------------- slots

// What writing and reading a datagram's slot is: the header (20 bytes) or all of it. Returns a sum so that no read is dropped.
uint64_t write_slot(std::byte* slot, size_t size, bool full, uint64_t seq)
{
    std::memcpy(slot, &seq, sizeof(seq));
    if (full) {
        std::memset(slot + header_bytes, static_cast<int>(seq & 0xffU), size - header_bytes);
    }
    return seq;
}

uint64_t read_slot(const std::byte* slot, size_t size, int touch)
{
    uint64_t sum = 0;
    if (touch == 0) {
        return sum;
    }
    const size_t n = touch == 1 ? header_bytes : size;
    for (size_t i = 0; i + sizeof(uint64_t) <= n; i += sizeof(uint64_t)) {
        uint64_t w;
        std::memcpy(&w, slot + i, sizeof(w));
        sum += w;
    }
    return sum;
}

int touch_of(const std::string& s)
{
    return s == "none" ? 0 : s == "header" ? 1 : 2;
}

// ---------------------------------------------------------------------------------------------------- ring and paced

struct ring_result
{
    uint64_t batches = 0, items = 0, checksum_expected = 0, checksum_seen = 0;
    bool in_order = true;
    double seconds = 0;
    cpu_time producer_cpu, consumer_cpu;
    uint64_t wakes = 0, sleeps = 0;
    std::vector<uint64_t> latency_ns;
};

// One producer thread and one consumer thread. period_ns 0: the producer fills batches as fast as the consumer frees them.
ring_result run_ring(size_t batch,
                     size_t item_size,
                     bool fill_full,
                     int touch,
                     bool sleep_wait,
                     uint64_t spin_ns,
                     uint64_t period_ns,
                     double seconds,
                     uint64_t max_batches,
                     int cpu_p,
                     int cpu_c)
{
    constexpr size_t nb = ring_entries / 2; // batches in flight at most
    std::vector<std::byte> storage(nb * batch * item_size + line);
    std::byte* base = storage.data();
    batch_channel ready(spin_ns), freed(0);
    for (uint32_t i = 0; i < nb; i++) {
        freed.push({ i, 0, 0 });
    }
    std::atomic<bool> stop{ false };
    ring_result r;
    r.latency_ns.reserve(size_t{ 1 } << 21);

    std::thread consumer([&] {
        pin(cpu_c);
        const cpu_time c0 = thread_cpu();
        uint64_t next_seq = 0, sum = 0;
        batch_ref b;
        while (ready.pop(b, stop, sleep_wait)) {
            const uint64_t got = now_ns();
            r.latency_ns.push_back(got - b.stamp_ns);
            for (uint32_t i = 0; i < b.count; i++) {
                const std::byte* slot = base + (static_cast<size_t>(b.index) * batch + i) * item_size;
                uint64_t seq;
                std::memcpy(&seq, slot, sizeof(seq));
                r.in_order = r.in_order && seq == next_seq;
                next_seq++;
                sum += seq + read_slot(slot, item_size, touch);
            }
            r.items += b.count;
            r.batches++;
            b.count = 0;
            freed.push(b);
        }
        const cpu_time c1 = thread_cpu();
        r.consumer_cpu = { c1.user_ns - c0.user_ns, c1.system_ns - c0.system_ns };
        r.checksum_seen = sum;
    });

    std::thread producer([&] {
        pin(cpu_p);
        const cpu_time c0 = thread_cpu();
        const uint64_t t0 = now_ns();
        uint64_t seq = 0, sum = 0, n = 0, due = t0;
        const auto end = t0 + static_cast<uint64_t>(seconds * 1e9);
        std::atomic<bool> never{ false };
        batch_ref b;
        while ((max_batches == 0 ? now_ns() < end : n < max_batches)) {
            if (period_ns != 0) {
                due += period_ns;
                while (now_ns() < due) {
                    relax();
                }
            }
            if (!freed.pop(b, never, false)) {
                break;
            }
            for (uint32_t i = 0; i < batch; i++) {
                std::byte* slot = base + (static_cast<size_t>(b.index) * batch + i) * item_size;
                write_slot(slot, item_size, fill_full, seq);
                sum += seq + read_slot(slot, item_size, touch);
                seq++;
            }
            b.count = static_cast<uint32_t>(batch);
            b.stamp_ns = now_ns();
            ready.push(b);
            n++;
        }
        r.seconds = static_cast<double>(now_ns() - t0) / 1e9;
        const cpu_time c1 = thread_cpu();
        r.producer_cpu = { c1.user_ns - c0.user_ns, c1.system_ns - c0.system_ns };
        r.checksum_expected = sum;
        stop.store(true, std::memory_order_release);
        ready.wake_all();
    });
    producer.join();
    consumer.join();
    r.wakes = ready.wakes();
    r.sleeps = ready.sleeps();
    // The consumer's own checksum counts what it read, the producer's what it wrote and read back: compare what both saw of the
    // sequence numbers alone (touch 0), or the counts.
    return r;
}

// The same work in one thread: fill a batch, read it. The cost the two threads are compared with.
double run_inline(size_t batch, size_t item_size, bool fill_full, int touch, double seconds, int cpu)
{
    std::vector<std::byte> storage(batch * item_size + line);
    pin(cpu);
    const cpu_time c0 = thread_cpu();
    const uint64_t t0 = now_ns();
    uint64_t seq = 0, sum = 0, items = 0;
    while (now_ns() - t0 < static_cast<uint64_t>(seconds * 1e9)) {
        for (size_t i = 0; i < batch; i++) {
            std::byte* slot = storage.data() + i * item_size;
            write_slot(slot, item_size, fill_full, seq);
            sum += seq + read_slot(slot, item_size, touch);
            seq++;
            items++;
        }
    }
    const cpu_time c1 = thread_cpu();
    volatile uint64_t keep = sum;
    (void)keep;
    return static_cast<double>(c1.total() - c0.total()) / static_cast<double>(items);
}

int mode_ring(const options& o, bool paced)
{
    const size_t batch = o.num("batch", 32);
    const size_t item = o.num("payload", 4096) + header_bytes;
    const bool full = o.get("fill", "full") == "full";
    const int touch = touch_of(o.get("touch", "full"));
    const bool sleep_wait = o.get("wait", paced ? "sleep" : "spin") == "sleep";
    const uint64_t spin_ns = o.num("spin-us", 0) * 1000;
    const uint64_t period_ns = paced ? o.num("period-us", 100) * 1000 : 0;
    const double seconds = static_cast<double>(o.num("seconds", 3));
    const auto cpus = o.cpus(2);
    ring_result r = run_ring(batch, item, full, touch, sleep_wait, spin_ns, period_ns, seconds, 0, cpus[0], cpus[1]);
    const double items = static_cast<double>(r.items);
    std::string body = std::format(
        R"("batches": {}, "items": {}, "seconds": {:.3f}, "items_per_s": {:.0f}, "producer_ns_per_item": {:.1f}, "consumer_ns_per_item": {:.1f}, "producer_ns_per_batch": {:.1f}, "consumer_ns_per_batch": {:.1f}, "producer_system_share": {:.3f}, "consumer_system_share": {:.3f}, "consumer_wakes": {}, "consumer_sleeps": {}, "in_order": {}, "push_to_pop": {})",
        r.batches,
        r.items,
        r.seconds,
        items / r.seconds,
        static_cast<double>(r.producer_cpu.total()) / items,
        static_cast<double>(r.consumer_cpu.total()) / items,
        static_cast<double>(r.producer_cpu.total()) / static_cast<double>(r.batches),
        static_cast<double>(r.consumer_cpu.total()) / static_cast<double>(r.batches),
        static_cast<double>(r.producer_cpu.system_ns) / static_cast<double>(std::max<uint64_t>(1, r.producer_cpu.total())),
        static_cast<double>(r.consumer_cpu.system_ns) / static_cast<double>(std::max<uint64_t>(1, r.consumer_cpu.total())),
        r.wakes,
        r.sleeps,
        r.in_order,
        latency_json(r.latency_ns));
    if (!paced) {
        body += std::format(R"(, "inline_ns_per_item": {:.1f})",
                            run_inline(batch, item, full, touch, std::min(seconds, 2.0), cpus[0]));
    }
    std::puts(record(o, body).c_str());
    return r.in_order ? 0 : 1;
}

// ---------------------------------------------------------------------------------------------------- drain

struct recv_batch
{
    std::vector<mmsghdr> messages;
    std::vector<iovec> iovecs;
    std::vector<sockaddr_in> addrs;
    std::vector<std::byte> storage;
    size_t slot = 0;

    recv_batch(size_t slots, size_t slot_size) :
        messages(slots), iovecs(slots), addrs(slots), storage(slots * slot_size), slot(slot_size)
    {
        for (size_t i = 0; i < slots; i++) {
            messages[i] = {};
            iovecs[i] = { storage.data() + i * slot_size, slot_size };
            messages[i].msg_hdr.msg_iov = &iovecs[i];
            messages[i].msg_hdr.msg_iovlen = 1;
            messages[i].msg_hdr.msg_name = &addrs[i];
            messages[i].msg_hdr.msg_namelen = sizeof(sockaddr_in);
        }
    }
    void reset(size_t n)
    {
        for (size_t i = 0; i < n; i++) {
            messages[i].msg_hdr.msg_namelen = sizeof(sockaddr_in);
            messages[i].msg_hdr.msg_flags = 0;
            messages[i].msg_len = 0;
        }
    }
};

struct drain_stats
{
    uint64_t datagrams = 0, calls = 0, lost = 0, out_of_order = 0;
    uint64_t next_seq = 0;
    cpu_time cpu;
    std::vector<uint64_t> latency_ns;
    uint64_t sink = 0;

    // The counters start again; the sequence the next datagram is expected at is kept.
    void restart()
    {
        datagrams = calls = lost = out_of_order = 0;
        latency_ns.clear();
        latency_ns.reserve(size_t{ 1 } << 21);
    }
};

constexpr size_t scratch_bytes = 65536;

// What the library's handler does for a datagram of one block, as far as its cost goes: read the header, copy the payload out
// of the slot into a message buffer, then `work_ns` of bookkeeping.
void handle(const std::byte* slot, size_t len, uint64_t work_ns, bool copy, std::byte* scratch, drain_stats& st, bool sample)
{
    uint64_t seq, stamp;
    std::memcpy(&seq, slot, sizeof(seq));
    std::memcpy(&stamp, slot + sizeof(seq), sizeof(stamp));
    if (seq != st.next_seq) {
        if (seq > st.next_seq) {
            st.lost += seq - st.next_seq;
        } else {
            st.out_of_order++;
        }
    }
    st.next_seq = seq + 1;
    if (copy && len > header_bytes) {
        std::memcpy(scratch, slot + header_bytes, std::min(len - header_bytes, scratch_bytes));
        st.sink += static_cast<uint64_t>(scratch[0]);
    }
    const uint64_t t = now_ns();
    if (sample) {
        st.latency_ns.push_back(t - stamp);
    }
    if (work_ns != 0) {
        while (now_ns() < t + work_ns) {
            relax();
        }
    }
    st.datagrams++;
}

int mode_drain(const options& o)
{
    const bool two = o.get("layout", "one") == "two";
    const size_t payload = o.num("payload", 4096);
    const size_t dgram = payload + header_bytes;
    const size_t slots = o.num("slots", 1024);
    const uint64_t work_ns = o.num("work-ns", 600);
    const bool copy = o.num("copy", 1) != 0;
    const uint64_t rate = o.num("rate", 0);
    const uint64_t spin_ns = o.num("spin-us", 0) * 1000;
    const double seconds = static_cast<double>(o.num("seconds", 3));
    const uint64_t total = o.num("count", 0); // with --count the sender stops after that many datagrams, whatever the time
    const size_t nb = std::min<size_t>(o.num("batches", 4), ring_entries / 2);
    const auto cpus = o.cpus(3);

    const int rx = socket(AF_INET, SOCK_DGRAM, 0);
    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    int want = static_cast<int>(o.num("rcvbuf", 16 * 1024 * 1024));
    setsockopt(rx, SOL_SOCKET, SO_RCVBUF, &want, sizeof(want));
    timeval tv{ 0, 50'000 };
    setsockopt(rx, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
    if (bind(rx, reinterpret_cast<sockaddr*>(&addr), sizeof(addr)) != 0) {
        std::perror("bind");
        return 2;
    }
    socklen_t alen = sizeof(addr);
    getsockname(rx, reinterpret_cast<sockaddr*>(&addr), &alen);
    int got = 0;
    socklen_t glen = sizeof(got);
    getsockopt(rx, SOL_SOCKET, SO_RCVBUF, &got, &glen);

    std::atomic<int> phase{ 0 }; // 0 warm-up, 1 measuring, 2 over
    std::atomic<bool> stop{ false };
    std::atomic<uint64_t> sent{ 0 }, sent_at_start{ 0 };
    drain_stats hs, ds; // handler (or the one thread), drain
    std::vector<std::byte> scratch(scratch_bytes);

    std::vector<std::unique_ptr<recv_batch>> batches;
    for (size_t i = 0; i < (two ? nb : 1); i++) {
        batches.push_back(std::make_unique<recv_batch>(slots, dgram));
    }
    batch_channel ready(spin_ns), freed(0);
    for (uint32_t i = 0; i < nb && two; i++) {
        freed.push({ i, 0, 0 });
    }

    // At the end of the warm-up each thread forgets what it counted and takes the CPU time it has used so far.
    const auto take_snapshots = [&](int& seen, cpu_time& base, auto&... stats) {
        if (seen == 0 && phase.load(std::memory_order_acquire) >= 1) {
            seen = 1;
            base = thread_cpu();
            (stats.restart(), ...);
        }
    };

    // The thread that drains the socket; in the layout `one` it also handles.
    std::thread drainer([&] {
        pin(cpus[1]);
        cpu_time base;
        int seen = 0;
        batch_ref b{};
        bool have = false; // a batch kept across a failed call: the free ring has one producer, the handler
        while (!stop.load(std::memory_order_acquire)) {
            if (two) {
                take_snapshots(seen, base, ds);
                if (!have && !freed.pop(b, stop, true)) {
                    break;
                }
                have = true;
                recv_batch& rb = *batches[b.index];
                const int n = recvmmsg(rx, rb.messages.data(), static_cast<unsigned>(slots), MSG_WAITFORONE, nullptr);
                if (n <= 0) {
                    continue;
                }
                have = false;
                ds.calls++;
                ds.datagrams += static_cast<uint64_t>(n);
                b.count = static_cast<uint32_t>(n);
                b.stamp_ns = now_ns();
                ready.push(b);
            } else {
                take_snapshots(seen, base, ds, hs); // one thread drains and handles
                recv_batch& rb = *batches[0];
                const int n = recvmmsg(rx, rb.messages.data(), static_cast<unsigned>(slots), MSG_WAITFORONE, nullptr);
                if (n <= 0) {
                    continue;
                }
                ds.calls++;
                for (int i = 0; i < n; i++) {
                    handle(rb.storage.data() + static_cast<size_t>(i) * dgram,
                           rb.messages[i].msg_len,
                           work_ns,
                           copy,
                           scratch.data(),
                           hs,
                           hs.datagrams % 4 == 0);
                }
                ds.datagrams += static_cast<uint64_t>(n);
                rb.reset(static_cast<size_t>(n));
            }
        }
        const cpu_time c1 = thread_cpu();
        ds.cpu = { c1.user_ns - base.user_ns, c1.system_ns - base.system_ns };
    });

    std::thread handler;
    if (two) {
        handler = std::thread([&] {
            pin(cpus[2]);
            cpu_time base;
            int seen = 0;
            batch_ref b;
            while (ready.pop(b, stop, true)) {
                take_snapshots(seen, base, hs);
                recv_batch& rb = *batches[b.index];
                for (uint32_t i = 0; i < b.count; i++) {
                    handle(rb.storage.data() + static_cast<size_t>(i) * dgram,
                           rb.messages[i].msg_len,
                           work_ns,
                           copy,
                           scratch.data(),
                           hs,
                           hs.datagrams % 4 == 0);
                }
                rb.reset(b.count);
                b.count = 0;
                freed.push(b);
            }
            const cpu_time c1 = thread_cpu();
            hs.cpu = { c1.user_ns - base.user_ns, c1.system_ns - base.system_ns };
        });
    }

    // The sender: datagrams of `dgram` bytes with a sequence number and a stamp, 32 a call, paced to `rate` a second.
    std::thread sender([&] {
        pin(cpus[0]);
        const int tx = socket(AF_INET, SOCK_DGRAM, 0);
        int sb = 8 * 1024 * 1024;
        setsockopt(tx, SOL_SOCKET, SO_SNDBUF, &sb, sizeof(sb));
        connect(tx, reinterpret_cast<sockaddr*>(&addr), sizeof(addr));
        constexpr size_t per_call = 32;
        std::vector<std::byte> bufs(per_call * dgram);
        std::vector<mmsghdr> msgs(per_call);
        std::vector<iovec> iov(per_call);
        for (size_t i = 0; i < per_call; i++) {
            iov[i] = { bufs.data() + i * dgram, dgram };
            msgs[i] = {};
            msgs[i].msg_hdr.msg_iov = &iov[i];
            msgs[i].msg_hdr.msg_iovlen = 1;
        }
        const uint64_t interval = rate == 0 ? 0 : per_call * 1'000'000'000ULL / rate;
        uint64_t seq = 0, due = now_ns();
        while (!stop.load(std::memory_order_relaxed) && (total == 0 || seq < total)) {
            if (interval != 0) {
                due += interval;
                while (now_ns() < due && !stop.load(std::memory_order_relaxed)) {
                    relax();
                }
            }
            const uint64_t stamp = now_ns();
            for (size_t i = 0; i < per_call; i++) {
                std::byte* d = bufs.data() + i * dgram;
                const uint64_t s = seq + i;
                std::memcpy(d, &s, sizeof(s));
                std::memcpy(d + sizeof(s), &stamp, sizeof(stamp));
            }
            size_t done = 0;
            while (done < per_call && !stop.load(std::memory_order_relaxed)) {
                const int r = sendmmsg(tx, msgs.data() + done, static_cast<unsigned>(per_call - done), 0);
                if (r > 0) {
                    done += static_cast<size_t>(r);
                }
            }
            seq += done;
            sent.store(seq, std::memory_order_relaxed);
        }
        close(tx);
    });

    std::this_thread::sleep_for(std::chrono::milliseconds(300));
    sent_at_start.store(sent.load());
    const uint64_t t0 = now_ns();
    phase.store(1, std::memory_order_release);
    if (total == 0) {
        std::this_thread::sleep_for(std::chrono::duration<double>(seconds));
    } else {
        sender.join();
        std::this_thread::sleep_for(std::chrono::milliseconds(300));
    }
    const uint64_t t1 = now_ns();
    phase.store(2, std::memory_order_release);
    stop.store(true, std::memory_order_release);
    ready.wake_all();
    freed.wake_all();
    if (sender.joinable()) {
        sender.join();
    }
    drainer.join();
    if (handler.joinable()) {
        handler.join();
    }
    close(rx);

    const double secs = static_cast<double>(t1 - t0) / 1e9;
    const double n = static_cast<double>(std::max<uint64_t>(1, hs.datagrams));
    const cpu_time recv_cpu = ds.cpu; // in the layout `one` the drainer is the whole receive thread
    const cpu_time handle_cpu = two ? hs.cpu : cpu_time{};
    const uint64_t offered = sent.load() - sent_at_start.load();
    std::string body = std::format(
        R"("layout": "{}", "socket_receive_buffer_bytes": {}, "seconds": {:.3f}, "offered": {}, "offered_per_s": {:.0f}, "handled": {}, "handled_per_s": {:.0f}, "gaps_lost": {}, "out_of_order": {}, "recvmmsg_calls": {}, "datagrams_per_call": {:.2f}, "drain_thread_cpu_ns_per_datagram": {:.1f}, "drain_thread_system_share": {:.3f}, "drain_thread_busy_share": {:.3f}, "handler_thread_cpu_ns_per_datagram": {:.1f}, "handler_thread_busy_share": {:.3f}, "ring_wakes": {}, "ring_sleeps": {}, "latency": {})",
        two ? "two" : "one",
        got,
        secs,
        offered,
        static_cast<double>(offered) / secs,
        hs.datagrams,
        static_cast<double>(hs.datagrams) / secs,
        hs.lost,
        hs.out_of_order,
        ds.calls,
        static_cast<double>(ds.datagrams) / static_cast<double>(std::max<uint64_t>(1, ds.calls)),
        static_cast<double>(recv_cpu.total()) / n,
        static_cast<double>(recv_cpu.system_ns) / static_cast<double>(std::max<uint64_t>(1, recv_cpu.total())),
        static_cast<double>(recv_cpu.total()) / 1e9 / secs,
        static_cast<double>(handle_cpu.total()) / n,
        static_cast<double>(handle_cpu.total()) / 1e9 / secs,
        ready.wakes(),
        ready.sleeps(),
        latency_json(hs.latency_ns));
    if (o.kv.count("quiet") == 0) {
        std::puts(record(o, body).c_str());
    }
    return (hs.out_of_order == 0 && hs.lost == 0) ? 0 : 1;
}

// ---------------------------------------------------------------------------------------------------- check

int check()
{
    int failures = 0;
    const auto expect = [&](bool ok, const char* what) {
        std::printf("%-60s %s\n", what, ok ? "ok" : "FAILED");
        failures += ok ? 0 : 1;
    };
    for (const size_t batch : { size_t{ 1 }, size_t{ 7 }, size_t{ 32 } }) {
        for (const bool sleep_wait : { false, true }) {
            const ring_result r = run_ring(batch, 128, true, 2, sleep_wait, 0, 0, 0, 20000, -1, -1);
            expect(
                r.in_order && r.batches == 20000 && r.items == 20000 * batch,
                std::format("ring: batch {} {}, every item once and in order", batch, sleep_wait ? "sleep" : "spin").c_str());
            expect(r.checksum_expected == r.checksum_seen,
                   std::format("ring: batch {} {}, the consumer read what was written", batch, sleep_wait ? "sleep" : "spin")
                       .c_str());
        }
    }
    {
        const ring_result r = run_ring(4, 128, false, 1, true, 0, 200'000, 0, 200, -1, -1);
        expect(r.in_order && r.batches == 200 && r.sleeps > 0 && r.wakes > 0,
               "paced ring: the consumer sleeps and is woken, nothing lost");
    }
    for (const char* layout : { "one", "two" }) {
        options o;
        o.mode = "drain";
        o.kv = { { "layout", layout },  { "quiet", "1" },     { "count", "20000" }, { "rate", "40000" },
                 { "payload", "1024" }, { "work-ns", "100" }, { "slots", "64" } };
        std::fflush(stdout);
        const int rc = mode_drain(o);
        expect(rc == 0, std::format("drain: layout {}, every datagram once and in order", layout).c_str());
    }
    return failures == 0 ? 0 : 1;
}

} // namespace

int main(int argc, char** argv)
{
    options o;
    if (argc >= 2 && std::string(argv[1]) == "--check") {
        return check();
    }
    if (argc < 2) {
        std::fprintf(stderr, "usage: handoff ring|paced|drain [--key value ...] | --check (see the head of handoff.cc)\n");
        return 2;
    }
    o.mode = argv[1];
    for (int i = 2; i + 1 < argc; i += 2) {
        if (std::strncmp(argv[i], "--", 2) != 0) {
            std::fprintf(stderr, "handoff: %s is not an option\n", argv[i]);
            return 2;
        }
        o.kv[argv[i] + 2] = argv[i + 1];
    }
    if (o.mode == "ring") {
        return mode_ring(o, false);
    }
    if (o.mode == "paced") {
        return mode_ring(o, true);
    }
    if (o.mode == "drain") {
        return mode_drain(o);
    }
    std::fprintf(stderr, "handoff: unknown mode %s\n", o.mode.c_str());
    return 2;
}
