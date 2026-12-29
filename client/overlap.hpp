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
}
