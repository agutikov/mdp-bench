/* LD_PRELOAD tap for the invariance harness (tools/invariance/run.py).
 *
 * Product code is not touched. The tap
 *  - for the original build only (which has the global): sets
 *    `number_of_load_messages` of the library to $MDP_TAP_LOAD_MESSAGES at
 *    load time (fixed message count). Current builds do not set the variable;
 *    tests/helper_peer takes the count from its own environment and sends it
 *    through the public API,
 *  - logs every datagram passed to sendmmsg (after the call, only those the
 *    kernel accepted) and returned by recvmmsg to $MDP_TAP_OUT, one line each:
 *      S|R <flags-hex> <id> <msg_size_bytes> <wire-bytes> <fnv1a64-of-payload>
 *    A datagram is two iovecs: the packed 20-byte header and the payload. A message sent with UDP_SEGMENT is
 *    several datagrams (the segment size of its control message, the last one may be shorter): one line each, and so is
 *    a message returned with UDP_GRO.
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <inttypes.h>
#include <linux/udp.h>
#include <netinet/in.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/uio.h>
#include <unistd.h>

static FILE* out;
static int applied;

__attribute__((constructor)) static void tap_init(void)
{
    const char* path = getenv("MDP_TAP_OUT");
    if (path) {
        out = fopen(path, "w");
    }
    const char* n = getenv("MDP_TAP_LOAD_MESSAGES");
    if (n) {
        int64_t* p = (int64_t*)dlsym(RTLD_DEFAULT, "number_of_load_messages");
        /* Not found in helper programs that load the tap (stdbuf). */
        if (p) {
            *p = strtoll(n, NULL, 10);
            applied = 1;
        }
    }
}

static uint64_t fnv(const unsigned char* p, size_t n)
{
    uint64_t h = 1469598103934665603ull;
    for (size_t i = 0; i < n; i++) {
        h = (h ^ p[i]) * 1099511628211ull;
    }
    return h;
}

/* Copies up to `max` bytes of the message's iovecs into `buf`; returns the count. */
static size_t gather(const struct msghdr* h, unsigned char* buf, size_t max, size_t limit)
{
    size_t n = 0;
    for (size_t i = 0; i < h->msg_iovlen && n < max && n < limit; i++) {
        size_t c = h->msg_iov[i].iov_len;
        if (c > max - n)
            c = max - n;
        if (c > limit - n)
            c = limit - n;
        memcpy(buf + n, h->msg_iov[i].iov_base, c);
        n += c;
    }
    return n;
}

/* The length of the datagrams of a message of several (0: it is one datagram): UDP_SEGMENT of one to send, UDP_GRO of one
 * received. */
static size_t segment_of(char dir, const struct msghdr* h)
{
    if (h->msg_control == NULL) {
        return 0;
    }
    for (struct cmsghdr* c = CMSG_FIRSTHDR(h); c != NULL; c = CMSG_NXTHDR((struct msghdr*)h, c)) {
        if (c->cmsg_level == IPPROTO_UDP && dir == 'S' && c->cmsg_type == UDP_SEGMENT) {
            uint16_t segment = 0;
            memcpy(&segment, CMSG_DATA(c), sizeof(segment));
            return segment;
        }
        if (c->cmsg_level == IPPROTO_UDP && dir == 'R' && c->cmsg_type == UDP_GRO) {
            int segment = 0;
            memcpy(&segment, CMSG_DATA(c), sizeof(segment));
            return (size_t)segment;
        }
    }
    return 0;
}

static void log_datagram(char dir, const unsigned char* buf, size_t got, size_t wire)
{
    static int big_endian = -1;
    if (big_endian < 0) {
        /* MDP_TAP_BE=1: the build under test writes network byte order */
        big_endian = getenv("MDP_TAP_BE") != NULL;
    }
    uint64_t fid = 0;
    uint32_t size = 0;
    if (got >= 12) {
        if (big_endian) {
            for (int k = 0; k < 8; k++)
                fid = (fid << 8) | buf[k];
            for (int k = 8; k < 12; k++)
                size = (size << 8) | buf[k];
        } else {
            memcpy(&fid, buf, 8);
            memcpy(&size, buf + 8, 4);
        }
    }
    size_t plen = got > 20 ? got - 20 : 0;
    fprintf(out,
            "%c %02x %" PRIu64 " %u %zu %016" PRIx64 "\n",
            dir,
            (unsigned)(fid >> 56),
            fid & ((1ull << 56) - 1),
            size,
            wire,
            fnv(buf + 20, plen));
}

static void log_msgs(char dir, struct mmsghdr* msgs, int count, int use_len)
{
    unsigned char buf[65536]; /* on the stack: the send and the receive thread both log */
    if (!out) {
        return;
    }
    for (int i = 0; i < count; i++) {
        size_t sum = 0;
        for (size_t k = 0; k < msgs[i].msg_hdr.msg_iovlen; k++) {
            sum += msgs[i].msg_hdr.msg_iov[k].iov_len;
        }
        size_t wire = use_len ? msgs[i].msg_len : sum;
        size_t got = gather(&msgs[i].msg_hdr, buf, sizeof(buf), wire);
        size_t segment = segment_of(dir, &msgs[i].msg_hdr);
        if (segment == 0 || segment >= got) {
            log_datagram(dir, buf, got > 4096 ? 4096 : got, wire);
            continue;
        }
        for (size_t at = 0; at < got; at += segment) {
            size_t n = got - at < segment ? got - at : segment;
            log_datagram(dir, buf + at, n > 4096 ? 4096 : n, n); /* as for one datagram: the first 4096 bytes are hashed */
        }
    }
    fflush(out);
}

int sendmmsg(int fd, struct mmsghdr* msgs, unsigned vlen, int flags)
{
    static int (*real)(int, struct mmsghdr*, unsigned, int);
    if (!real) {
        real = dlsym(RTLD_NEXT, "sendmmsg");
    }
    /* sizes are known before the call; lengths of sent packets are the iovec sums */
    if (getenv("MDP_TAP_LOAD_MESSAGES") && !applied) {
        fprintf(stderr, "tap: number_of_load_messages not found\n");
        _exit(3);
    }
    int r = real(fd, msgs, vlen, flags);
    if (r > 0) {
        log_msgs('S', msgs, r, 1);
    }
    return r;
}

int recvmmsg(int fd, struct mmsghdr* msgs, unsigned vlen, int flags, struct timespec* to)
{
    static int (*real)(int, struct mmsghdr*, unsigned, int, struct timespec*);
    if (!real) {
        real = dlsym(RTLD_NEXT, "recvmmsg");
    }
    int r = real(fd, msgs, vlen, flags, to);
    if (r > 0) {
        log_msgs('R', msgs, r, 1);
    }
    return r;
}
