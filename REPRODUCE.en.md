# Reproduce Catchy Tools: did you get the same result?

[中文](REPRODUCE.md) · [Index](README.en.md)

Run these commands from the extracted repository root, the folder with both `demo.py` and `verify.py`. Use Python 3.12 or 3.14 and Node.js 26. On Windows you can substitute `py` for `python`. The examples run offline with no extra packages.

## Start with an example that catches a mistake

```sh
python -B demo.py
```

```text
Run 1 | passed=2 | match
Run 2 | passed=2 | review
missing test_total
extra test_label
Median | open | prove=2 | refute=1
Receipts | mismatch | north, south
```

- Two tests passed in each real run, but a label check replaced the price total in the second. `review` is the verdict from comparing the test lists.
- `open` means we can’t tell whether median time fell by half. Two of four pairs are missing. In the best case, 2 more pairs could prove the claim and 1 could disprove it.
- The jobs returned each other’s receipt IDs. `mismatch` is the expected finding. Without Node.js the script explicitly skips this example. You can also open the [offline replay](receipt-lab/index.html) and click **互换两份回执** (swap receipts).

## Why does one of the commands exit with 1?

```sh
python -B suite-check/suite_check.py suite-check/synthetic/approved.json suite-check/synthetic/swapped.json
```

This calls the checker directly. Unlike the demo above, it returns a code for the verdict. Try changing the last filename:

| File | `verdict` | Exit | Why |
| --- | --- | ---: | --- |
| `same.json` | `match` | 0 | The lists agree and every test passed. |
| `swapped.json` | `review` | 1 | `b` is missing and `c` is extra. |
| `duplicate.json` | `invalid` | 2 | A name appears twice. |

The [receipt checker](receipt-lab/README.en.md) also uses 0, 1 and 2 for a match, a review and invalid input. `19` is the observation time in relative units. A receipt expires at its stated time. [Median Witness](median-witness/README.en.md) uses a different convention: `proved`, `refuted` and `open` all exit 0. Read `status`. The target `5000` means 50%, and the candidate must also be strictly faster.

## Verify the three tools and their figures

Both commands require Python and Node.js. Use the default test runners without filters, preloads or custom output formats.

```sh
python -B -I -S -X utf8 verify.py
python -B -I -S -X utf8 figures.py --check
```

Both should exit 0. The first checks 20 [Receipt Lab](receipt-lab/README.en.md) tests, 5 [Median Witness](median-witness/README.en.md) tests and 6 [Suite Check](suite-check/README.en.md) tests, then tries deliberately altered inputs. Look for:

```text
31 tests verified
168 changes caught | 6 reorders accepted
992 replays | 744 abnormal | last eight missed 654 | receipts missed 0
JSON bytes {'full': 1489336, 'tail': 170674, 'receipts': 228176}
Wrong verdicts | names alone accepted 56 | full check rejected 56
```

Run `python -B counterexample.py` for the last line alone. It keeps the right missing name but changes the verdict to a match. Checking only the name accepted 56 wrong decisions. Checking the full response rejected those same 56 decisions.

The second command should print `5 CSVs and 6 vector figures verified`. With `--check` it recomputes the files in memory and compares bytes. Without it, it overwrites the tables and figures. The six figures are three English and Chinese pairs under `assets`. This check doesn’t cover article covers, interactive pages or the accuracy of captions. To regenerate the offline page, run `node receipt-lab/build.mjs`. You can open it without rebuilding.

**Score Foresight separately.** `python -B foresight/foresight.py` scores saved predictions. On the `next` row, `wish` shows 6 correct formats from the requests alone. `context` shows 23 correct formats from a separate session that also saw background information. Both sessions used the same 24 simulated cases, not 24 real users. See the [Foresight guide](foresight/README.en.md).

## Trace a number in a figure back to its table

| Table | Rows excluding header | What one row describes |
| --- | ---: | --- |
| [checks.csv](data/checks.csv) | 168 | Delete or rename the test at zero-based `position` on a list of length `n`, or append a duplicate of that test. A 1 in `count`, `unique` or `strict` means the count, set or full check caught it. |
| [replays.csv](data/replays.csv) | 992 | Place a normal or faulty event among `n` events before two final successes. Compare `expected` with `full` (everything), `tail` (last 8 events) and `receipts` (every receipt plus the last 8 progress updates). |
| [windows.csv](data/windows.csv) | 645 | One of 129 windows (last 2 to 130 events) at each of 5 lengths. `abnormal` counts faults, `missed` counts faults let through, `false_hold` counts normal cases blocked and `bytes` totals UTF-8 JSON bytes in that group. |
| [budget.csv](data/budget.csv) | 6 | Append 0 to 5 copies of the final success to each log. `delta` is total bytes for all receipts plus the last 8 updates minus total bytes for the last 12 events. |
| [thresholds.csv](data/thresholds.csv) | 105 | Zero to four known `[8,5]` pairs out of four, with targets from 0 to 10000 basis points in steps of 500. `prove` and `refute` are the fewest extra pairs needed in the best case. `None` means impossible. |

Three places where the figure goes beyond a single row:

1. Skips and joint omissions aren’t rows in `checks.csv`. In [figures.py](figures.py), `suite()` tests them separately, reusing all 56 positions. Counts include skipped tests, sets ignore duplicates and an independent list can expose joint omissions.
2. For the last 12 events, sum the five rows with `window=12` in `windows.csv`. Compare those totals with `receipts` in `node receipt-lab/measure.mjs --all`. Both use the same 992 logs. A kB is 1,000 bytes in the figure. Archive size is separate.
3. The `3750` and `3751` targets fall between regular steps. `median()` computes those two targets and `5000` separately. Neither hypothetical completion changes the original file.

## What can’t these checks establish?

The [agreed list](data/expected.json) records full test names and test file digests. For each file in the `FILES` order in `verify.py`, concatenate its UTF-8 filename, a zero byte and the raw 32-byte SHA-256 digest of its contents. Hash the entire sequence with SHA-256. Text uses LF endings. When a digest changes, check the files and line endings before independently reviewing the difference. Don’t just replace the list with the latest output.

Even if the names, scope, digests and results match, verify which code the runner loaded. A single faulty source can omit the same test from the plan and the report. Keep a reviewed original separately.

The archive of six suites covering 227 test instances and the 924 ways to hide six of twelve historical timing pairs are described only in summary. The original records aren’t distributed. The reproducible examples use synthetic inputs and deliberate faults. Several tables reuse the same inputs, so adding row counts won’t give you independent samples or an estimate of a production failure rate.

## Share a reproducible example

Include a small failing example and a passing control. Use invented IDs and relative times. Share only material you can distribute. Leave personal information, credentials, local paths and raw logs out of public reports. See [contributing](CONTRIBUTING.md) and [private reporting](SECURITY.md).
