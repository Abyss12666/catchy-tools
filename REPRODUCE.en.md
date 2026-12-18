# Reproduce Catchy Tools

[中文](REPRODUCE.md) · [Index](README.en.md)

Run the commands in the root README offline. Use Python 3.12 or 3.14 and Node.js 26 with their default runners. The counterexample is available separately as `python -B counterexample.py`. The figure builder writes files when run without `--check`.

| Data | Rows | Meaning |
| --- | ---: | --- |
| [Checks](data/checks.csv) | 168 | Delete, replace or repeat one ID at every position. One means detected. The figure separately computes skips and joint omissions. |
| [Replays](data/replays.csv) | 992 | Synthetic stream length, marker position, expected decision and three observed decisions. |
| [Windows](data/windows.csv) | 645 | Five lengths and 129 windows. Counts of faults, misses, false holds and total serialized UTF-8 bytes. |
| [Budget](data/budget.csv) | 6 | Extra successes per stream. Delta is receipt bytes minus last-12 bytes. All settings reuse the same cases. |
| [Thresholds](data/thresholds.csv) | 105 | Zero to four known pairs of (8, 5). Targets in steps of 500 basis points. The figure also tests 3750 and 3751. |

Use `data/expected.json` as a frozen roster. In the order defined by FILES in `verify.py`, concatenate each UTF-8 filename, one zero byte and the raw 32-byte SHA-256 of its contents. Hash the concatenation with SHA-256. A matching digest cannot prove which code was actually loaded. Keep a separate independent original.

## Contributing and privacy

A minimal failing example and a passing control make a useful contribution. Use invented IDs and relative times. Check changed test names and digests independently before refreshing the roster. Run verification and figure checks. For the replay, rebuild with `node build.mjs` inside `receipt-lab`. Only share material you can distribute. Keep personal information, credentials, machine paths and raw logs out of issues. For sensitive reports use private reporting if available or ask for a private channel without including details.
