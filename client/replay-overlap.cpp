// Reads: subband base on line 1, then one spike flag, frequency and FFT length per report.
#include "overlap.hpp"
#include <iostream>
#include <sstream>

struct Grid {
    radiosky::Buffer primary{30, true}, shifted{30, true}, detail{30, true};

    bool add(double base, bool spike, const std::string& xml, int fft) {
        return primary.add(base, spike, xml) == 0 &&
               shifted.add(base+5, spike, xml) == 0 &&
               ((spike && fft < 8192) || detail.add(base+5, spike, xml) == 0);
    }

    void write() const {
        auto emit = [](const std::vector<radiosky::Record>& records) {
            for (const auto& r : records) std::cout << r.xml.substr(0, r.xml.find('<')) << ' ';
            std::cout << '\n';
        };
        auto first = primary.ordered(true);
        emit(first);
        emit(radiosky::interleave(first, shifted.ordered(true)));
        emit(radiosky::interleave(first, detail.ordered(true)));
        emit(radiosky::merged(first, shifted.ordered(true)));
    }
};

int main() {
    double base;
    if (!(std::cin >> base) || !std::isfinite(base)) return 1;
    Grid original, alternate;
    std::string line;
    std::getline(std::cin, line);
    std::size_t i = 0;
    while (std::getline(std::cin, line)) {
        std::istringstream row(line);
        std::string hz, extra;
        bool spike;
        int fft;
        if (!(row >> spike >> hz >> fft) || row >> extra || fft <= 0) return 2;
        std::string xml = std::to_string(i++) + "<detection_freq>" + hz + "</detection_freq>";
        if (!original.add(base, spike, xml, fft) || !alternate.add(base+8.5, spike, xml, fft))
            return 3;
    }
    original.write();
    alternate.write();
}
