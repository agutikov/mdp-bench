// A count of what is in flight, and the wait of the one thread that fills it for room under a limit. The wait ends by a
// notification; its timeout is a safety net only.
#pragma once

#include <atomic>
#include <chrono>
#include <condition_variable>
#include <cstdint>
#include <mutex>

namespace peer {

// take() and release() from any thread; await() from one thread at a time.
//
// No wake-up is lost although release() takes the mutex only while somebody waits: the waiter stores waiting_ before it
// reads the count, a releaser changes the count before it reads waiting_, both sequentially consistent, so a releaser
// that does not see the waiter has made its change visible to the waiter's test. One that does see it passes through
// the mutex before it notifies, and the waiter holds the mutex from its test until it sleeps.
class room_gate
{
public:
    static constexpr std::chrono::milliseconds default_safety{ 100 };

    explicit room_gate(std::chrono::nanoseconds safety = default_safety) : safety_(safety) {}

    void take() { count_.fetch_add(1); }

    void release()
    {
        count_.fetch_sub(1);
        if (waiting_.load()) {
            pass();
            cv_.notify_one();
        }
    }

    // Wakes the waiter to test again what it was told to give up for: call it after that was made true.
    void wake()
    {
        pass();
        cv_.notify_all();
    }

    [[nodiscard]] int64_t count() const { return count_.load(); }

    // Waits until the count is below `limit`, until `give_up()` is true or until the steady clock reads `until_ns`
    // nanoseconds (0: no such end). True when there is room.
    bool await(int64_t limit, int64_t until_ns, const auto& give_up)
    {
        using clock = std::chrono::steady_clock;
        const clock::time_point until{ std::chrono::duration_cast<clock::duration>(std::chrono::nanoseconds(until_ns)) };
        std::unique_lock lock(m_);
        waiting_.store(true);
        while (count_.load() >= limit && !give_up()) {
            const auto now = clock::now();
            if (until_ns != 0 && now >= until) {
                break;
            }
            auto next = now + std::chrono::duration_cast<clock::duration>(safety_);
            if (until_ns != 0 && until < next) {
                next = until;
            }
            cv_.wait_until(lock, next);
        }
        waiting_.store(false);
        return count_.load() < limit;
    }

private:
    // Whoever holds the mutex is either before its test or asleep once this returns.
    void pass() { const std::scoped_lock lock(m_); }

    const std::chrono::nanoseconds safety_;
    std::atomic<int64_t> count_{ 0 };
    std::atomic<bool> waiting_{ false };
    std::mutex m_;
    std::condition_variable cv_;
};

} // namespace peer
