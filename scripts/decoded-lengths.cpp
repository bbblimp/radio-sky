// Compare the size implied by the encoded text with the pinned client reader.
// Intended for the three upstream test workunits named below.
#include "xml_util.h"
#include <iterator>
#include <stdexcept>

int main() {
    std::cout << "file,required_bytes,text_bytes,reader_bytes,last_used_bytes\n";
    for (const std::string name : {"reference_work_unit.sah", "voyager_data_channel_wu.sah",
                                   "voyager_carrier_wu.sah"}) {
        std::ifstream src("vendor/seti-boinc/client/test_workunits/" + name, std::ios::binary);
        if (!src) throw std::runtime_error("Missing test unit");
        const std::string input((std::istreambuf_iterator<char>(src)), {});
        const size_t required = name[0] == 'v' ? 524288 : 262144;
        const size_t start = input.find('>', input.find("<data length=")) + 1;
        const auto payload = input.substr(start, input.find("</data>", start) - start);
        const size_t chars = payload.size() - std::count(payload.begin(), payload.end(), '\n');
        const auto bytes = xml_decode_field<unsigned char>(input, "data");
        if (chars % 4 || bytes.size() < required) throw std::runtime_error("Unexpected input");
        std::cout << name << "," << required << "," << chars/4*3 << "," << bytes.size()
                  << "," << int(bytes[required-2]) << " " << int(bytes[required-1]) << "\n";
    }
}
