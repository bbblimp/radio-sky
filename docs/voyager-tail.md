# What happens to the last four Voyager samples?

While preparing injections, we found that the encoded text in **both**
Voyager test workunits holds four fewer complex samples than the header
requests. In the pinned reader, the closing line of the data field supplies
the last two bytes consumed by the client. We reproduced the reader's
behaviour and tested how much it mattered in these two files.

## Count the bytes

Each file requests 1,048,576 complex samples. At four bits per sample
this requires 524,288 bytes. The 709,972-character data field includes
line breaks. Removing those leaves 699,048 characters in the SETI alphabet.
Every four characters carry three bytes, giving **524,286 bytes**.
All counts refer to the exact source files pinned in the [loader](../experiments/recordings.py).

| Workunit | Required bytes | Encoded groups can supply | Upstream reader returns |
| --- | ---: | ---: | ---: |
| Arecibo reference, 2 bits | 262,144 | 262,146 | 262,152 |
| Voyager data channel, 4 bits | 524,288 | 524,286 | 524,292 |
| Voyager carrier, 4 bits | 524,288 | 524,286 | 524,292 |

The extra two encoded bytes for the reference arise from rounding up to
a complete group of three. That file contains enough samples.

In the [upstream source](https://sourceforge.net/p/seti-boinc/code/),
`db/xml_util.h` functions `xml_decode_field` and `x_setiathome_decode`
read the field length and decode lines. When the last newline is reached,
the reader advances to the next printable text before decoding one more
line. For these three files the six extra bytes correspond to the closing
line. The data reader in `client/seti.cpp` uses the requested number of
samples. The Arecibo reference never needs the extras. The two Voyager
files use the first two extra bytes, decimal 220 and 67. We have no
independent copy of the original voltages to determine the intended values
or at what stage the discrepancy arose.

## Change only the ending

We ran each file in three forms. The original preserves the supplied text.
The explicit version appends the two bytes used by this client to the
decoded payload and re-encodes it with complete groups. The alternate
version does the same using an arbitrary balanced pair of inner-level
codes (`66 99` in hexadecimal). The alternate is a sensitivity test.
It cannot reconstruct missing data.

For each form we ran 30- and 10,000-record caps. We kept the original
drift ranges. Both explicit versions reproduced **all 10,000** detections
in order, byte for byte, as well as all 30 in the smaller runs.

| Alternate ending | Exact records at 30 | Exact records at 10,000 | Frequency changes at 10,000 |
| --- | ---: | ---: | ---: |
| Data channel | 27 | 8,578 | 0 |
| Carrier | 29 | 9,315 | 1 |

The alternate shifted some numerical scores. Carrier record 7,886 moved
from 8,419,296,999.4266 to 8,419,296,999.6012 Hz, about one bin for that
65,536-point FFT. We repeated the two carrier runs at 10,000 records
and each reproduced its own result byte for byte. The reported times,
trial drift rates and record types stayed the same throughout. A change
to a few samples can affect many overlapping analyses. These tests show
no lost source and establish no prevalence in the wider archive.

## Reproduce

After the [standalone build](client.md), run these commands on the pinned
files with GNU time installed. The client runs take a few minutes. Use a
fresh output directory. Omit `--run` to re-score saved results.

```sh
make -f scripts/seti.mk out/build/decoded-lengths
out/build/decoded-lengths
python3 -m experiments.recordings --run
```

[Reader check](../scripts/decoded-lengths.cpp) · [Byte counts](../results/decoded-lengths.csv)
· [Paired comparisons](../results/tail-check.csv) · [Recorded-background experiment](fields.md)
