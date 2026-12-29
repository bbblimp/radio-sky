// Standalone research build only. Keep a fixed number of complete reports.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

namespace radiosky {
struct Record {
    double hz;
    bool spike;
    std::string xml;
};

class Buffer {
    std::size_t limit;
    bool reserve;
    std::vector<Record> representatives, repeats;
    static bool shares(const std::vector<Record>& items, double hz, double width) {
        for (const auto& r : items)
            if (std::floor(r.hz/width) == std::floor(hz/width)) return true;
        return false;
    }
public:
    explicit Buffer(std::size_t n = 30, bool protect = false): limit(n), reserve(protect) {}

    std::size_t size() const { return representatives.size() + repeats.size(); }

    int add(double base, bool spike, const std::string& xml) {
        // Use the serialized precision for parity with the offline reader.
        const std::string tag = "<detection_freq>";
        auto pos = xml.find(tag);
        if (pos == std::string::npos) return -1;
        auto start = xml.c_str() + pos + tag.size();
        char* end;
        double hz = std::strtod(start, &end) - base;
        if (end == start || *end != '<' || !std::isfinite(hz)) return -1;
        // In spread mode, protect the first spike in up to eight different
        // 10 Hz intervals. A pulse-only list can otherwise fill before any spike.
        if (reserve && spike) {
            std::size_t protected_count = 0;
            bool seen = false;
            for (const auto& r : representatives) if (r.spike) {
                ++protected_count;
                if (std::floor(r.hz/10) == std::floor(hz/10)) seen = true;
            }
            if (!seen && protected_count < std::min<std::size_t>(limit, 8)) {
                if (size() == limit) {
                    if (!repeats.empty()) repeats.pop_back();
                    else {
                        auto i = std::find_if(representatives.rbegin(), representatives.rend(),
                                              [](const Record& r){ return !r.spike; });
                        representatives.erase(i.base() - 1);
                    }
                }
                representatives.push_back({hz, true, xml});
                return 0;
            }
        }
        if (representatives.size() == limit) return 0;
        if (shares(representatives, hz, 10)) {
            if (size() < limit) repeats.push_back({hz, spike, xml});
        } else {
            if (size() == limit) repeats.pop_back();
            representatives.push_back({hz, spike, xml});
        }
        return 0;
    }

    std::vector<Record> ordered(bool spread) const {
        std::vector<Record> first, later;
        for (const auto& r : representatives)
            (shares(first, r.hz, 100) ? later : first).push_back(r);
        first.insert(first.end(), later.begin(), later.end());
        first.insert(first.end(), repeats.begin(), repeats.end());
        if (!spread) return first;

        // Greedily prefer spikes far from those already emitted. Leave other
        // report types in their slots. Resolve equal distances by earlier rank.
        std::vector<Record> spikes;
        for (const auto& r : first) if (r.spike) spikes.push_back(r);
        std::vector<double> used;
        for (auto& r : first) {
            if (!r.spike) continue;
            auto best = spikes.begin();
            double maximum = -1;
            for (auto i = spikes.begin(); i != spikes.end(); ++i) {
                double nearest = HUGE_VAL;
                for (double f : used) nearest = std::min(nearest, std::abs(f - i->hz));
                if (nearest > maximum) { maximum = nearest; best = i; }
            }
            r = *best;
            used.push_back(r.hz);
            spikes.erase(best);
        }
        return first;
    }
};

inline Buffer& reports() {
    static Buffer buffer(30, std::getenv("RADIO_SKY_SPREAD") != nullptr);
    return buffer;
}
}
