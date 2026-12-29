// No upstream checkout needed. Compile with a C++11 or later compiler.
#include "retention.hpp"
#include <cassert>

std::string xml(int hz) {
    return "<detection_freq>" + std::to_string(hz) + "</detection_freq>";
}

int main() {
    radiosky::Buffer grouped;
    for (int i=0; i<1000; ++i) {
        assert(grouped.add(0, true, xml(1001)) == 0);
        assert(grouped.size() <= 30);
    }
    grouped.add(0, true, xml(1020));
    grouped.add(0, true, xml(1200));
    auto result = grouped.ordered(false);
    assert(result.size()==30 && result[1].hz==1200 && result[2].hz==1020);

    radiosky::Buffer reserved(30, true);
    for (int i=0; i<30; ++i) reserved.add(0, false, xml(20*i));
    for (int i=0; i<10; ++i) reserved.add(0, true, xml(1000 + 20*i));
    auto protected_list = reserved.ordered(true);
    assert(protected_list.size()==30);
    // 100 Hz grouping interleaves types. Spread only reorders spike slots.
    auto unspread = reserved.ordered(false);
    std::vector<double> spikes;
    for (std::size_t i=0; i<protected_list.size(); ++i) {
        assert(protected_list[i].spike == unspread[i].spike);
        if (protected_list[i].spike) spikes.push_back(protected_list[i].hz);
        else assert(protected_list[i].xml == unspread[i].xml);
    }
    assert(spikes.size()==8 && spikes[0]==1000 && spikes[1]==1140);
    std::sort(spikes.begin(), spikes.end());
    for (int i=0; i<8; ++i) assert(spikes[i] == 1000+20*i);
    assert(reserved.add(0, true, "bad") < 0);

    radiosky::Buffer edge(2);
    edge.add(0, true, xml(-1));
    edge.add(0, true, xml(0));
    assert(edge.ordered(false).size()==2);
}
