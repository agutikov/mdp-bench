#pragma once

// The kernel's path as raw_mdp uses it: two UDP sockets over the loopback with UDP_GRO, a batch of receive slots for
// recvmmsg() and the messages of one sendmmsg(), each a run of equal datagrams that the kernel cuts (UDP_SEGMENT).

#include <arpa/inet.h>
#include <netinet/in.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <unistd.h>

#include <algorithm>
#include <array>
#include <cerrno>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <span>
#include <sstream>
#include <stdexcept>
#include <string>
#include <system_error>
#include <vector>

#ifndef SOL_UDP
#define SOL_UDP 17
#endif
#ifndef UDP_SEGMENT
#define UDP_SEGMENT 103
#endif
#ifndef UDP_GRO
#define UDP_GRO 104
#endif

namespace raw_mdp {

constexpr size_t slot_bytes = 65536;    // a receive slot: what the kernel may join into one message
constexpr size_t rx_slots = 64;         // messages one recvmmsg() takes (the library's number with UDP_GRO)
constexpr size_t max_gso_bytes = 65507; // the largest UDP payload

[[noreturn]] inline void fail(const std::string& what)
{
    throw std::system_error(errno, std::generic_category(), what);
}

// A UDP socket on a port of the loopback with large buffers and UDP_GRO; `addr` is where it is bound.
inline int make_socket(sockaddr_in& addr)
{
    const int fd = socket(AF_INET, SOCK_DGRAM, 0);
    if (fd < 0) {
        fail("socket");
    }
    const int size = 16 << 20, one = 1;
    setsockopt(fd, SOL_SOCKET, SO_RCVBUF, &size, sizeof(size));
    setsockopt(fd, SOL_SOCKET, SO_SNDBUF, &size, sizeof(size));
    if (setsockopt(fd, SOL_UDP, UDP_GRO, &one, sizeof(one)) != 0) {
        fail("UDP_GRO");
    }
    addr = {};
    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (bind(fd, reinterpret_cast<sockaddr*>(&addr), sizeof(addr)) != 0) {
        fail("bind");
    }
    socklen_t len = sizeof(addr);
    getsockname(fd, reinterpret_cast<sockaddr*>(&addr), &len);
    return fd;
}

// The datagrams the kernel dropped at `fd` (the last column of its line in /proc/net/udp).
inline uint64_t socket_drops(int fd)
{
    struct stat st{};
    fstat(fd, &st);
    std::ifstream f("/proc/net/udp");
    std::string line;
    std::getline(f, line);
    while (std::getline(f, line)) {
        std::istringstream in(line);
        std::vector<std::string> w;
        for (std::string x; in >> x;) {
            w.push_back(x);
        }
        if (w.size() > 12 && std::stoull(w[9]) == st.st_ino) {
            return std::stoull(w[12]);
        }
    }
    return 0;
}

// One batch of receive slots.
class rx_batch
{
public:
    rx_batch() : store_(rx_slots * slot_bytes)
    {
        for (size_t i = 0; i < rx_slots; i++) {
            iov_[i] = { store_.data() + i * slot_bytes, slot_bytes };
            msgs_[i].msg_hdr.msg_iov = &iov_[i];
            msgs_[i].msg_hdr.msg_iovlen = 1;
        }
    }

    int receive(int fd)
    {
        for (size_t i = 0; i < rx_slots; i++) {
            msgs_[i].msg_hdr.msg_control = controls_[i].raw.data();
            msgs_[i].msg_hdr.msg_controllen = controls_[i].raw.size();
        }
        count_ = recvmmsg(fd, msgs_.data(), rx_slots, MSG_DONTWAIT, nullptr);
        return count_;
    }

    // Every datagram of the last receive(), the joined ones cut at the length the kernel names.
    template<class F>
    void for_each_datagram(F f)
    {
        for (int i = 0; i < count_; i++) {
            const auto at = static_cast<size_t>(i);
            msghdr& h = msgs_[at].msg_hdr;
            const size_t len = msgs_[at].msg_len;
            size_t each = len;
            for (cmsghdr* c = CMSG_FIRSTHDR(&h); c != nullptr; c = CMSG_NXTHDR(&h, c)) {
                if (c->cmsg_level == SOL_UDP && c->cmsg_type == UDP_GRO) {
                    int v = 0;
                    memcpy(&v, CMSG_DATA(c), sizeof(v));
                    each = static_cast<size_t>(v);
                }
            }
            const std::byte* base = store_.data() + at * slot_bytes;
            for (size_t off = 0; off < len; off += each) {
                f(std::span<const std::byte>(base + off, std::min(each, len - off)));
            }
        }
    }

private:
    struct control
    {
        alignas(cmsghdr) std::array<char, 64> raw;
    };
    std::vector<std::byte> store_;
    std::array<mmsghdr, rx_slots> msgs_{};
    std::array<iovec, rx_slots> iov_{};
    std::array<control, rx_slots> controls_{};
    int count_ = 0;
};

// The messages of one sendmmsg(): each a run of equal datagrams that lie one after the other.
class tx_job
{
public:
    tx_job(size_t most, sockaddr_in* to) : msgs_(most), iov_(most), controls_(most), to_(to) {}

    [[nodiscard]] bool full() const { return n_ == msgs_.size(); }
    [[nodiscard]] bool empty() const { return n_ == 0; }

    // The datagrams of the messages added, `datagram` bytes each at most.
    [[nodiscard]] uint64_t datagrams(size_t datagram) const
    {
        uint64_t all = 0;
        for (size_t i = 0; i < n_; i++) {
            all += (iov_[i].iov_len + datagram - 1) / datagram;
        }
        return all;
    }

    void add(const std::byte* data, size_t bytes, size_t segment)
    {
        iov_[n_] = { const_cast<std::byte*>(data), bytes };
        msghdr& h = msgs_[n_].msg_hdr;
        h = {};
        h.msg_name = to_;
        h.msg_namelen = sizeof(*to_);
        h.msg_iov = &iov_[n_];
        h.msg_iovlen = 1;
        if (bytes > segment) {
            h.msg_control = controls_[n_].raw.data();
            h.msg_controllen = controls_[n_].raw.size();
            auto* c = reinterpret_cast<cmsghdr*>(controls_[n_].raw.data());
            c->cmsg_level = SOL_UDP;
            c->cmsg_type = UDP_SEGMENT;
            c->cmsg_len = CMSG_LEN(sizeof(uint16_t));
            const auto s = static_cast<uint16_t>(segment);
            memcpy(CMSG_DATA(c), &s, sizeof(s));
        }
        n_++;
    }

    void send(int fd)
    {
        size_t done = 0;
        while (done < n_) {
            const int r = sendmmsg(fd, msgs_.data() + done, static_cast<unsigned>(n_ - done), 0);
            if (r < 0) {
                if (errno == EAGAIN || errno == EINTR || errno == ENOBUFS) {
                    continue;
                }
                fail("sendmmsg");
            }
            done += static_cast<size_t>(r);
        }
        n_ = 0;
    }

private:
    struct control
    {
        alignas(cmsghdr) std::array<char, CMSG_SPACE(sizeof(uint16_t))> raw;
    };
    std::vector<mmsghdr> msgs_;
    std::vector<iovec> iov_;
    std::vector<control> controls_;
    size_t n_ = 0;
    sockaddr_in* to_;
};

} // namespace raw_mdp
