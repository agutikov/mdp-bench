// The accounting by which raw_mdp and mdp_calls say that every message arrived exactly once (tools/bench/delivery_ledger.h):
// it has to say no for a missing id, a second arrival, an id that was never sent and a count that does not match.

#include "delivery_ledger.h"

#include <cstdio>
#include <initializer_list>
#include <memory>

namespace {

int failures = 0;

void check(bool ok, const char* what)
{
    if (!ok) {
        std::printf("FAILED %s\n", what);
        failures++;
    }
}

std::unique_ptr<raw::delivery_ledger> of(std::initializer_list<uint64_t> ids)
{
    auto l = std::make_unique<raw::delivery_ledger>(1000);
    for (const uint64_t id : ids) {
        l->record(id);
    }
    return l;
}

} // namespace

int main()
{
    check(of({})->complete(0), "nothing sent, nothing arrived");
    check(of({ 1, 2, 3 })->complete(3), "every id once, in order");
    check(of({ 3, 1, 2 })->complete(3), "every id once, in any order");
    check(!of({ 1, 3 })->complete(3), "a missing id");
    check(of({ 1, 3 })->missing(3) == 1, "one missing of three");
    check(!of({ 1, 2, 2, 3 })->complete(3), "a second arrival");
    check(of({ 1, 2, 2, 3 })->repeated() == 1, "one repeated");
    check(!of({ 1, 2, 3, 4 })->complete(3), "an id above the last one sent");
    check(!of({ 0, 1, 2, 3 })->complete(3), "id 0");
    check(of({ 0, 1000, 5000 })->foreign() == 3, "ids outside the room of the ledger");

    // across the words of the bitmap, with the last one on every side of a boundary
    for (const uint64_t sent : { 62U, 63U, 64U, 65U, 127U, 128U, 129U, 999U }) {
        raw::delivery_ledger all(1000);
        raw::delivery_ledger holed(1000);
        for (uint64_t id = 1; id <= sent; id++) {
            check(all.record(id), "a first arrival is accepted");
            if (id != sent) {
                holed.record(id);
            }
        }
        check(all.complete(sent), "all of a long run");
        check(!all.complete(sent + 1), "one more sent than arrived");
        check(!holed.complete(sent) && holed.missing(sent) == 1, "the last one missing");
        check(!all.record(sent), "a second arrival is refused");
    }
    std::printf("delivery_ledger: %d failures\n", failures);
    return failures == 0 ? 0 : 1;
}
