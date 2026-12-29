// Offline experiment. Every record carries its unique original ordinal in xml.
#pragma once
#include "retention.hpp"

namespace radiosky {
inline std::vector<Record> interleave(const std::vector<Record>& primary,
                                      const std::vector<Record>& secondary) {
    std::vector<Record> output(primary);
    const std::vector<Record>* lists[] = {&primary, &secondary};
    std::size_t next[] = {0, 0};
    std::vector<std::string> emitted;
    unsigned turn = 0;
    for (auto& slot : output) {
        if (!slot.spike) continue;
        for (unsigned pass = 0; pass < 2; ++pass) {
            unsigned which = (turn + pass) % 2;
            const auto& list = *lists[which];
            auto& i = next[which];
            while (i < list.size() && (!list[i].spike ||
                   std::find(emitted.begin(), emitted.end(), list[i].xml) != emitted.end())) ++i;
            if (i == list.size()) continue;
            slot = list[i++];
            emitted.push_back(slot.xml);
            turn = 1 - which;
            break;
        }
    }
    return output;
}

// Rerank the union, so that the second list cannot consume a slot with
// a nearby copy before a more distant candidate has been considered.
inline std::vector<Record> merged(const std::vector<Record>& primary,
                                  const std::vector<Record>& secondary) {
    std::vector<Record> output(primary), pool;
    for (auto list : {&primary, &secondary}) {
        for (const auto& r : *list) {
            if (!r.spike) continue;
            if (std::none_of(pool.begin(), pool.end(), [&](const Record& t) {
                return t.xml == r.xml;
            })) pool.push_back(r);
        }
    }
    std::vector<double> emitted;
    for (auto& slot : output) {
        if (!slot.spike) continue;
        auto best = pool.begin();
        double maximum = -1;
        for (auto it=pool.begin(); it!=pool.end(); ++it) {
            double nearest = HUGE_VAL;
            for (double f : emitted) nearest = std::min(nearest, std::abs(it->hz-f));
            if (nearest > maximum) { maximum = nearest; best = it; }
        }
        slot = *best;
        emitted.push_back(slot.hz);
        pool.erase(best);
    }
    return output;
}
}
