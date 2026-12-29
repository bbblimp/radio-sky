#include "overlap.hpp"
#include <cassert>

int main() {
    using namespace radiosky;
    const Record first{10, true, "0"}, pulse{500, false, "1"};
    const std::vector<Record> a{first, pulse, {12, true, "2"}, {11, true, "3"}};
    const std::vector<Record> b{first, {9, true, "4"}, {20, true, "5"}};
    auto alternate = interleave(a, b);
    assert(alternate[0].xml == "0" && alternate[1].xml == "1");
    assert(alternate[2].xml == "4" && alternate[3].xml == "2");
    auto union_order = merged(a, b);
    assert(union_order[0].xml == "0" && union_order[1].xml == "1");
    assert(union_order[2].xml == "5" && union_order[3].xml == "2");
    // A tie in distance goes to the earlier primary entry.
    assert(merged({first, a[2]}, {{8, true, "6"}})[1].xml == "2");
    assert(merged({pulse}, b)[0].xml == "1");
    assert(interleave(a, {})[3].xml == "3");
}
