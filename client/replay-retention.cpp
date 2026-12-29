// Replay the native selector at three group origins. Input lines contain a
// spike flag and the original decimal detection frequency. Output indices
// refer to the corresponding original records, starting at zero.
#include "retention.hpp"
#include <iostream>
#include <sstream>

int main() {
    double base;
    if (!(std::cin >> base) || !std::isfinite(base)) return 1;
    const double offsets[] = {0, 8.5, 50};
    radiosky::Buffer grouped;
    radiosky::Buffer spread[] = {radiosky::Buffer(30, true), radiosky::Buffer(30, true),
                                 radiosky::Buffer(30, true)};
    std::string line;
    std::getline(std::cin, line);
    std::size_t index = 0;
    while (std::getline(std::cin, line)) {
        std::istringstream row(line);
        std::string hz, extra;
        bool spike;
        if (!(row >> spike >> hz) || row >> extra) return 2;
        std::string xml = std::to_string(index++) + "<detection_freq>" + hz + "</detection_freq>";
        if (grouped.add(base, spike, xml) != 0) return 3;
        for (unsigned j=0; j<3; ++j)
            if (spread[j].add(base + offsets[j], spike, xml) != 0) return 3;
    }
    auto emit = [](const radiosky::Buffer& selection, bool reorder) {
        for (const auto& item : selection.ordered(reorder))
            std::cout << item.xml.substr(0, item.xml.find('<')) << ' ';
        std::cout << '\n';
    };
    emit(grouped, false);
    for (const auto& selection : spread) emit(selection, true);
    return 0;
}
