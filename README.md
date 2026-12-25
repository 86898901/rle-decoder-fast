[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/86898901/rle-decoder-fast/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/86898901/rle-decoder-fast/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

# Fast run-length decoder

This make.fun entry targets Python 3.13 and uses only the standard library.
Each pair consists of a lowercase ASCII letter and a positive decimal count.
The program reads one line and writes the decoded bytes without adding a newline.
An empty line or immediate end of input produces no output.

## Approach

For lines of at least 512 bytes, the decoder checks whether every pair is
exactly two bytes wide. If so, it builds a table of repeated strings indexed
by the ASCII values of the letter and digit. A shared iterator feeds two
bytes at a time to `zip`, and a single join assembles the result.

For shorter lines and multi-digit counts, the decoder scans the bytes once.
It accumulates each count in base ten and extends a bytearray when the next
letter arrives. Both paths buffer the decoded output in memory.

## Run

```sh
printf 'a3b2c1\n' | python3.13 main.py
```

The output is `aaabbc`.

## Test and benchmark

From the repository root, run

```sh
python3.13 -m unittest discover -s tests -v
python3.13 benchmark.py
```

The Unix benchmark verifies each decoder against a generated reference,
then times seven fresh processes per decoder with stdout sent to the null
device. It reports median child CPU time (user plus system) minus the median
for an empty Python command. The reference implementations use regex,
byte translation, and a manual scan.
