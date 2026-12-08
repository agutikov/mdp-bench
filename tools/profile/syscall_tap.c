/* LD_PRELOAD tap of the socket calls and the waits of a process, by thread name: what a diagnosis of the send side reads without
 * a change of the library (send_side.py). The product is not touched.
 *
 *   MDP_TAP_DIR   a file <pid>-tap.json is written there when the process ends
 *
 * Per thread (the name the thread gave itself, e.g. mdp-send, mdp-recv, peer-gen):
 *   sendmmsg, recvmmsg   calls, the datagrams asked for and returned (counts by value), the wall time of a call (counts by power
 *                        of two, sum), the thread's own CPU time inside the call (sum): wall above CPU is time spent blocked
 *   cond waits           pthread_cond_wait, _timedwait, _clockwait: calls, those that timed out, the wall time of each kind
 *   sleeps               nanosleep, clock_nanosleep: calls, wall time
 *   mutex                pthread_mutex_lock: calls, those that found the lock held (trylock failed) and the time they waited
 *   mutex sites          the same waits by the place that asked for the lock (the object and the offset of the return address), for
 *                        addr2line: which mutex a thread waited for
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <linux/udp.h>
#include <netinet/in.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <time.h>
#include <unistd.h>

enum
{
    max_threads = 128,
    max_sites = 48,
    lin_bins = 1100,
    log_bins = 48
};

struct lin
{
    uint64_t n, sum, b[lin_bins];
};
struct lg
{
    uint64_t n, sum, max, b[log_bins];
};
struct call
{
    struct lin asked, got;
    struct lg wall;
    uint64_t cpu_sum, errors, eagain;
};
struct site
{
    void* pc;
    uint64_t n, ns;
};
struct thr
{
    char name[32];
    int tid;
    struct call send, recv;
    uint64_t cond_calls, cond_timeouts;
    struct lg cond_woken, cond_timed_out;
    uint64_t sleep_calls;
    struct lg sleep;
    uint64_t mutex_calls, mutex_contended;
    struct lg mutex_wait;
    struct site sites[max_sites];
    unsigned seen;
};

static struct thr threads[max_threads];
static atomic_int nthreads;
static __thread struct thr* me;

static uint64_t mono(void)
{
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (uint64_t)t.tv_sec * 1000000000ull + (uint64_t)t.tv_nsec;
}
static uint64_t cpu(void)
{
    struct timespec t;
    clock_gettime(CLOCK_THREAD_CPUTIME_ID, &t);
    return (uint64_t)t.tv_sec * 1000000000ull + (uint64_t)t.tv_nsec;
}

static struct thr* self(void)
{
    if (me) {
        /* the creator of a library thread names it a moment after it started: read the name again at its first calls */
        if (me->seen < 64 && ++me->seen) {
            prctl(PR_GET_NAME, (unsigned long)me->name, 0, 0, 0);
        }
        return me;
    }
    int i = atomic_fetch_add(&nthreads, 1);
    if (i >= max_threads) {
        i = max_threads - 1;
    }
    struct thr* t = &threads[i];
    prctl(PR_GET_NAME, (unsigned long)t->name, 0, 0, 0);
    t->tid = (int)syscall(186);
    me = t;
    return t;
}

static void lin_add(struct lin* h, uint64_t v)
{
    h->b[v < lin_bins ? v : lin_bins - 1]++;
    h->n++;
    h->sum += v;
}
static void lg_add(struct lg* h, uint64_t v)
{
    unsigned k = v ? 64u - (unsigned)__builtin_clzll(v) : 0u;
    h->b[k < log_bins ? k : log_bins - 1]++;
    h->n++;
    h->sum += v;
    if (v > h->max) {
        h->max = v;
    }
}

/* The name of a thread is set after it started: read it again until it is not the process's own. */
#define SELF() struct thr* t = self()

typedef int (*sendmmsg_fn)(int, struct mmsghdr*, unsigned, int);
typedef int (*recvmmsg_fn)(int, struct mmsghdr*, unsigned, int, struct timespec*);

/* The datagrams of the first `r` messages of a call: a message sent with UDP_SEGMENT or received with UDP_GRO is several. */
static uint64_t datagrams_of(struct mmsghdr* msgs, int r)
{
    uint64_t n = 0;
    for (int i = 0; i < r; i++) {
        struct msghdr* h = &msgs[i].msg_hdr;
        size_t each = 0;
        for (struct cmsghdr* c = h->msg_control ? CMSG_FIRSTHDR(h) : NULL; c != NULL; c = CMSG_NXTHDR(h, c)) {
            if (c->cmsg_level == IPPROTO_UDP && c->cmsg_type == UDP_SEGMENT) {
                uint16_t v = 0;
                memcpy(&v, CMSG_DATA(c), sizeof(v));
                each = v;
            } else if (c->cmsg_level == IPPROTO_UDP && c->cmsg_type == UDP_GRO) {
                int v = 0;
                memcpy(&v, CMSG_DATA(c), sizeof(v));
                each = (size_t)v;
            }
        }
        size_t length = msgs[i].msg_len;
        n += each != 0 && length > each ? (length + each - 1) / each : 1;
    }
    return n;
}

int sendmmsg(int fd, struct mmsghdr* msgs, unsigned vlen, int flags)
{
    static sendmmsg_fn real;
    if (!real) {
        real = (sendmmsg_fn)dlsym(RTLD_NEXT, "sendmmsg");
    }
    SELF();
    const uint64_t c0 = cpu(), w0 = mono();
    const int r = real(fd, msgs, vlen, flags);
    const uint64_t w1 = mono(), c1 = cpu();
    const int e = errno;
    lin_add(&t->send.asked, vlen);
    lg_add(&t->send.wall, w1 - w0);
    t->send.cpu_sum += c1 - c0;
    if (r > 0) {
        lin_add(&t->send.got, datagrams_of(msgs, r));
    } else {
        t->send.errors++;
        t->send.eagain += (e == EAGAIN);
    }
    errno = e;
    return r;
}

int recvmmsg(int fd, struct mmsghdr* msgs, unsigned vlen, int flags, struct timespec* to)
{
    static recvmmsg_fn real;
    if (!real) {
        real = (recvmmsg_fn)dlsym(RTLD_NEXT, "recvmmsg");
    }
    SELF();
    const uint64_t c0 = cpu(), w0 = mono();
    const int r = real(fd, msgs, vlen, flags, to);
    const uint64_t w1 = mono(), c1 = cpu();
    const int e = errno;
    lin_add(&t->recv.asked, vlen);
    lg_add(&t->recv.wall, w1 - w0);
    t->recv.cpu_sum += c1 - c0;
    if (r > 0) {
        lin_add(&t->recv.got, datagrams_of(msgs, r));
    } else {
        t->recv.errors++;
    }
    errno = e;
    return r;
}

typedef int (*cw_fn)(pthread_cond_t*, pthread_mutex_t*);
typedef int (*ctw_fn)(pthread_cond_t*, pthread_mutex_t*, const struct timespec*);
typedef int (*ccw_fn)(pthread_cond_t*, pthread_mutex_t*, clockid_t, const struct timespec*);

static void cond_done(struct thr* t, int r, uint64_t w0)
{
    const uint64_t d = mono() - w0;
    t->cond_calls++;
    if (r == ETIMEDOUT) {
        t->cond_timeouts++;
        lg_add(&t->cond_timed_out, d);
    } else {
        lg_add(&t->cond_woken, d);
    }
}

int pthread_cond_wait(pthread_cond_t* c, pthread_mutex_t* m)
{
    static cw_fn real;
    if (!real) {
        real = (cw_fn)dlvsym(RTLD_NEXT, "pthread_cond_wait", "GLIBC_2.3.2");
        if (!real) {
            real = (cw_fn)dlsym(RTLD_NEXT, "pthread_cond_wait");
        }
    }
    SELF();
    const uint64_t w0 = mono();
    const int r = real(c, m);
    cond_done(t, r, w0);
    return r;
}

int pthread_cond_timedwait(pthread_cond_t* c, pthread_mutex_t* m, const struct timespec* ts)
{
    static ctw_fn real;
    if (!real) {
        real = (ctw_fn)dlvsym(RTLD_NEXT, "pthread_cond_timedwait", "GLIBC_2.3.2");
        if (!real) {
            real = (ctw_fn)dlsym(RTLD_NEXT, "pthread_cond_timedwait");
        }
    }
    SELF();
    const uint64_t w0 = mono();
    const int r = real(c, m, ts);
    cond_done(t, r, w0);
    return r;
}

int pthread_cond_clockwait(pthread_cond_t* c, pthread_mutex_t* m, clockid_t clk, const struct timespec* ts)
{
    static ccw_fn real;
    if (!real) {
        real = (ccw_fn)dlsym(RTLD_NEXT, "pthread_cond_clockwait");
    }
    SELF();
    const uint64_t w0 = mono();
    const int r = real(c, m, clk, ts);
    cond_done(t, r, w0);
    return r;
}

typedef int (*cns_fn)(clockid_t, int, const struct timespec*, struct timespec*);
typedef int (*ns_fn)(const struct timespec*, struct timespec*);

int clock_nanosleep(clockid_t clk, int flags, const struct timespec* req, struct timespec* rem)
{
    static cns_fn real;
    if (!real) {
        real = (cns_fn)dlsym(RTLD_NEXT, "clock_nanosleep");
    }
    SELF();
    const uint64_t w0 = mono();
    const int r = real(clk, flags, req, rem);
    t->sleep_calls++;
    lg_add(&t->sleep, mono() - w0);
    return r;
}

int nanosleep(const struct timespec* req, struct timespec* rem)
{
    static ns_fn real;
    if (!real) {
        real = (ns_fn)dlsym(RTLD_NEXT, "nanosleep");
    }
    SELF();
    const uint64_t w0 = mono();
    const int r = real(req, rem);
    t->sleep_calls++;
    lg_add(&t->sleep, mono() - w0);
    return r;
}

typedef int (*ml_fn)(pthread_mutex_t*);

int pthread_mutex_lock(pthread_mutex_t* m)
{
    static ml_fn real_lock, real_try;
    if (!real_lock) {
        real_lock = (ml_fn)dlsym(RTLD_NEXT, "pthread_mutex_lock");
        real_try = (ml_fn)dlsym(RTLD_NEXT, "pthread_mutex_trylock");
    }
    SELF();
    t->mutex_calls++;
    if (real_try(m) == 0) {
        return 0;
    }
    const uint64_t w0 = mono();
    const int r = real_lock(m);
    const uint64_t waited = mono() - w0;
    t->mutex_contended++;
    lg_add(&t->mutex_wait, waited);
    void* pc = __builtin_return_address(0);
    for (int i = 0; i < max_sites; i++) {
        if (t->sites[i].pc == pc || t->sites[i].pc == NULL) {
            t->sites[i].pc = pc;
            t->sites[i].n++;
            t->sites[i].ns += waited;
            break;
        }
    }
    return r;
}

static void put_lin(FILE* f, const char* name, const struct lin* h)
{
    unsigned top = 0;
    for (unsigned i = 0; i < lin_bins; i++) {
        top = h->b[i] ? i + 1 : top;
    }
    fprintf(f, "\"%s\":{\"n\":%llu,\"sum\":%llu,\"bins\":[", name, (unsigned long long)h->n, (unsigned long long)h->sum);
    for (unsigned i = 0; i < top; i++) {
        fprintf(f, "%s%llu", i ? "," : "", (unsigned long long)h->b[i]);
    }
    fprintf(f, "]},");
}
static void put_lg(FILE* f, const char* name, const struct lg* h)
{
    unsigned top = 0;
    for (unsigned i = 0; i < log_bins; i++) {
        top = h->b[i] ? i + 1 : top;
    }
    fprintf(f,
            "\"%s\":{\"n\":%llu,\"sum\":%llu,\"max\":%llu,\"bins\":[",
            name,
            (unsigned long long)h->n,
            (unsigned long long)h->sum,
            (unsigned long long)h->max);
    for (unsigned i = 0; i < top; i++) {
        fprintf(f, "%s%llu", i ? "," : "", (unsigned long long)h->b[i]);
    }
    fprintf(f, "]},");
}
static void put_call(FILE* f, const char* name, const struct call* c)
{
    fprintf(f, "\"%s\":{", name);
    put_lin(f, "asked", &c->asked);
    put_lin(f, "got", &c->got);
    put_lg(f, "wall", &c->wall);
    fprintf(f, "\"cpu_sum\":%llu,\"errors\":%llu,\"eagain\":%llu},", (unsigned long long)c->cpu_sum, (unsigned long long)c->errors, (unsigned long long)c->eagain);
}

__attribute__((destructor)) static void tap_end(void)
{
    const char* dir = getenv("MDP_TAP_DIR");
    if (!dir) {
        return;
    }
    char path[4096];
    snprintf(path, sizeof(path), "%s/%d-tap.json", dir, (int)getpid());
    FILE* f = fopen(path, "w");
    if (!f) {
        return;
    }
    fprintf(f, "{\"threads\":[");
    int n = atomic_load(&nthreads);
    if (n > max_threads) {
        n = max_threads;
    }
    for (int i = 0; i < n; i++) {
        struct thr* t = &threads[i];
        fprintf(f, "%s{\"name\":\"%s\",\"tid\":%d,", i ? "," : "", t->name, t->tid);
        put_call(f, "sendmmsg", &t->send);
        put_call(f, "recvmmsg", &t->recv);
        fprintf(f, "\"cond_calls\":%llu,\"cond_timeouts\":%llu,", (unsigned long long)t->cond_calls, (unsigned long long)t->cond_timeouts);
        put_lg(f, "cond_woken", &t->cond_woken);
        put_lg(f, "cond_timed_out", &t->cond_timed_out);
        fprintf(f, "\"sleep_calls\":%llu,", (unsigned long long)t->sleep_calls);
        put_lg(f, "sleep", &t->sleep);
        fprintf(f, "\"mutex_calls\":%llu,\"mutex_contended\":%llu,", (unsigned long long)t->mutex_calls, (unsigned long long)t->mutex_contended);
        put_lg(f, "mutex_wait", &t->mutex_wait);
        fprintf(f, "\"mutex_sites\":[");
        for (int s = 0; s < max_sites && t->sites[s].pc != NULL; s++) {
            Dl_info info;
            const int known = dladdr(t->sites[s].pc, &info) != 0 && info.dli_fname != NULL;
            fprintf(f,
                    "%s{\"object\":\"%s\",\"offset\":%llu,\"n\":%llu,\"ns\":%llu}",
                    s ? "," : "",
                    known ? info.dli_fname : "?",
                    (unsigned long long)(known ? (uintptr_t)t->sites[s].pc - (uintptr_t)info.dli_fbase : 0),
                    (unsigned long long)t->sites[s].n,
                    (unsigned long long)t->sites[s].ns);
        }
        fprintf(f, "],");
        fprintf(f, "\"end\":0}");
    }
    fprintf(f, "]}\n");
    fclose(f);
}
