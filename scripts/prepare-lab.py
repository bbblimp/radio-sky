"""Generate three local translation units from an exact upstream revision."""
from pathlib import Path
import hashlib
import re

SOURCE = Path("vendor/seti-boinc/client")
DEST = Path("out/lab")
DIGESTS = {
    "main": "28ffb5e9700dfb0b8e90e6666e6dc78801a4085520bbc4afd52f5e410913f562",
    "analyzeFuncs": "0bc1d511a70946d9b4d4b25003a769ff344a55488f2ee7ffd11816df48cc75cc",
    "analyzeReport": "bbef32125ad9d5327605bda1414b7d3413cfa100ee9390ed132f4aad297facfd",
}


def sub(text, pattern, replacement, count=1):
    result, n = re.subn(pattern, lambda _: replacement, text)
    if n != count:
        raise ValueError(f"Expected {count} matches for {pattern}, got {n}")
    return result


def prepare(name):
    raw = (SOURCE / (name+".cpp")).read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGESTS[name]:
        raise ValueError(f"Unknown upstream revision for {name}")
    text = raw.decode("latin-1")
    if name == "main":
        guard = r'''
    if (!standalone || argc < 2 || strcmp(argv[1], "-standalone") ||
        !access("state.sah", F_OK) || !access("result.sah", F_OK) ||
        !access("init_data.xml", F_OK)) {
        fprintf(stderr, "Radio Sky requires -standalone in a fresh local directory.\n");
        return 2;
    }
    fprintf(stderr, "Radio Sky experimental client. In-memory selection, no restart.\n");
'''
        text = '#include <unistd.h>\n' + sub(text, '    // Initialize Diagnostics', guard)
    else:
        include = '#include "analyzeReport.h"'
        text = sub(text, re.escape(include), include + '\n#include "retention.hpp"')
    if name == "analyzeReport":
        for obj in ("si.s", "gi.g", "ti.t", "ai.a", "pi.p"):
            old = f'outfile.printf("%s", {obj}.print_xml(0,0,1).c_str())'
            spike = "true" if obj == "si.s" else "false"
            new = f'radiosky::reports().add(swi.subband_base, {spike}, {obj}.print_xml(0,0,1))'
            text = sub(text, re.escape(old), new)
        text = sub(text, r'if \(retval >= 0\) \{\s*(?:retval= )?outfile.printf\("\\n"\);\s*\}', "", 2)
        text = sub(text, r'if \(signal_count >= swi.analysis_cfg.max_signals\) \{\s*'
                   r'SETIERROR\(RESULT_OVERFLOW,[^;]+;\s*\}', "", 5)
    if name == "analyzeFuncs":
        text = sub(text, '    // Return the "best of" signals.*', r'''
    const bool spread = std::getenv("RADIO_SKY_SPREAD") != nullptr;
    const auto reports = radiosky::reports().ordered(spread);
    for (const auto& report : reports) {
        if (outfile.printf("%s", report.xml.c_str()) < 0)
            SETIERROR(WRITE_FAILED,"Radio Sky report write");
    }
    fprintf(stderr, "Radio Sky examined %d reports and kept %zu.\n", signal_count, reports.size());
''')
        text = sub(text, '    unsigned long bitfield=swi.analysis_cfg.analysis_fft_lengths;', '''
    if (swi.analysis_cfg.max_signals != 30)
        SETIERROR(BAD_HEADER,"Radio Sky requires a 30-report header");
    unsigned long bitfield=swi.analysis_cfg.analysis_fft_lengths;''')
    (DEST / (name+".cpp")).write_bytes(text.encode("latin-1"))


if __name__ == "__main__":
    DEST.mkdir(parents=True, exist_ok=True)
    for name in DIGESTS:
        prepare(name)
