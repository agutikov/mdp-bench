/* LD_PRELOAD tap that records the inputs of the microbenchmarks (record.py): the data datagrams a process hands to the
 * kernel and receives, and the confirmation entries it receives, as trace lines (harness.h). The product is not touched.
 *
 *   MDP_TRACE_DIR    a file <pid>.trace is written there: the command line first, then the lines
 *   MDP_TRACE_SKIP   lines of the run left out at its start
 *   MDP_TRACE_LIMIT  lines written after them
 *
 * Both calls use two iovecs, the header and the payload. A blocks entry of a confirmation is followed by a bitmap whose
 * length is known from the message: the tap knows it for messages it saw being sent. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <inttypes.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/uio.h>
#include <unistd.h>

enum
{
    header_bytes = 20,
    max_peers = 4096,
    size_slots = 1 << 20
};

static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static FILE* out;
static uint64_t skip, limit, seen, written, block_size;
static struct
{
    unsigned char name[32];
    socklen_t len;
} peers[max_peers];
static unsigned npeers;
static struct
{
    uint64_t id;
    uint32_t peer, size;
} sizes[size_slots];

__attribute__((constructor)) static void tap_init(void)
{
    const char* dir = getenv("MDP_TRACE_DIR");
    if (!dir) {
        return;
    }
    char path[4096];
    snprintf(path, sizeof(path), "%s/%d.trace", dir, (int)getpid());
    const char* s = getenv("MDP_TRACE_SKIP");
    const char* l = getenv("MDP_TRACE_LIMIT");
    skip = s ? strtoull(s, NULL, 10) : 0;
    limit = l ? strtoull(l, NULL, 10) : 10000;
    out = fopen(path, "w");
    if (!out) {
        return;
    }
    char cmd[8192];
    FILE* f = fopen("/proc/self/cmdline", "r");
    size_t n = f ? fread(cmd, 1, sizeof(cmd) - 1, f) : 0;
    if (f) {
        fclose(f);
    }
    for (size_t i = 0; i < n; i++) {
        if (cmd[i] == '\0' || cmd[i] == '\n') {
            cmd[i] = ' ';
        }
    }
    cmd[n] = '\0';
    fprintf(out, "# argv %s\n", cmd);
}

__attribute__((destructor)) static void tap_end(void)
{
    if (out) {
        fprintf(out, "# observed_block_size %" PRIu64 "\n", block_size);
        fclose(out);
        out = NULL;
    }
}

static uint64_t be(const unsigned char* p, int n)
{
    uint64_t v = 0;
    for (int i = 0; i < n; i++) {
        v = (v << 8) | p[i];
    }
    return v;
}

static unsigned peer_of(const struct msghdr* h)
{
    socklen_t len = h->msg_name ? h->msg_namelen : 0;
    if (len > sizeof(peers[0].name)) {
        len = sizeof(peers[0].name);
    }
    for (unsigned i = 0; i < npeers; i++) {
        if (peers[i].len == len && (len == 0 || memcmp(peers[i].name, h->msg_name, len) == 0)) {
            return i + 1;
        }
    }
    if (npeers == max_peers) {
        return max_peers;
    }
    peers[npeers].len = len;
    if (len) {
        memcpy(peers[npeers].name, h->msg_name, len);
    }
    return ++npeers;
}

static size_t gather(const struct msghdr* h, unsigned char* buf, size_t max, size_t wire)
{
    size_t n = 0;
    for (size_t i = 0; i < h->msg_iovlen && n < max && n < wire; i++) {
        size_t c = h->msg_iov[i].iov_len;
        if (c > max - n) c = max - n;
        if (c > wire - n) c = wire - n;
        memcpy(buf + n, h->msg_iov[i].iov_base, c);
        n += c;
    }
    return n;
}

/* True when the line is to be written. */
static int take(void)
{
    if (seen++ < skip || written >= limit) {
        return 0;
    }
    written++;
    return 1;
}

static void datagram(char dir, const struct msghdr* h, size_t wire)
{
    unsigned char buf[2048];
    size_t got = gather(h, buf, sizeof(buf), wire);
    if (got < header_bytes) {
        return;
    }
    unsigned flags = buf[0];
    uint64_t id = be(buf, 8) & ((1ull << 56) - 1);
    uint32_t size = (uint32_t)be(buf + 8, 4);
    uint32_t block = (uint32_t)be(buf + 12, 4);
    unsigned peer = peer_of(h);
    uint64_t payload = wire - header_bytes;
    if (!(flags & 0x80)) {
        if (size > payload && payload > block_size) {
            block_size = payload; /* the largest block of a message of several */
        }
        if (dir == 'S') {
            size_t at = (id * 31 + peer) % size_slots;
            sizes[at].id = id;
            sizes[at].peer = peer;
            sizes[at].size = size;
        }
        if (take()) {
            fprintf(out, "%c %u %" PRIu64 " %u %u\n", dir == 'S' ? 's' : 'r', peer, id, size, block);
        }
        return;
    }
    if (dir != 'R' || (flags & 0x0f) != 0x01) {
        return; /* only confirmations received */
    }
    for (size_t at = header_bytes + 16; at + 8 <= got; at += 8) { /* after the watermark and the incarnation */
        unsigned type = buf[at];
        uint64_t entry = be(buf + at, 8) & ((1ull << 56) - 1);
        if (type != 0x40 && type != 0x08 && type != 0x20) {
            return;
        }
        if (take()) {
            fprintf(out, "c %u %" PRIu64 " %u\n", peer, entry, type);
        }
        if (type == 0x20) {
            size_t slot = (entry * 31 + peer) % size_slots;
            if (sizes[slot].id != entry || sizes[slot].peer != peer || block_size == 0) {
                return;
            }
            uint64_t blocks = (sizes[slot].size + block_size - 1) / block_size;
            at += 8 * ((blocks + 63) / 64);
        }
    }
}

static void log_msgs(char dir, struct mmsghdr* msgs, int count)
{
    pthread_mutex_lock(&lock);
    if (out) {
        for (int i = 0; i < count; i++) {
            datagram(dir, &msgs[i].msg_hdr, msgs[i].msg_len);
        }
    }
    pthread_mutex_unlock(&lock);
}

int sendmmsg(int fd, struct mmsghdr* msgs, unsigned vlen, int flags)
{
    static int (*real)(int, struct mmsghdr*, unsigned, int);
    if (!real) {
        real = (int (*)(int, struct mmsghdr*, unsigned, int))dlsym(RTLD_NEXT, "sendmmsg");
    }
    int r = real(fd, msgs, vlen, flags);
    if (r > 0) {
        log_msgs('S', msgs, r);
    }
    return r;
}

int recvmmsg(int fd, struct mmsghdr* msgs, unsigned vlen, int flags, struct timespec* to)
{
    static int (*real)(int, struct mmsghdr*, unsigned, int, struct timespec*);
    if (!real) {
        real = (int (*)(int, struct mmsghdr*, unsigned, int, struct timespec*))dlsym(RTLD_NEXT, "recvmmsg");
    }
    int r = real(fd, msgs, vlen, flags, to);
    if (r > 0) {
        log_msgs('R', msgs, r);
    }
    return r;
}
