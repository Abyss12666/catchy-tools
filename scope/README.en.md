# Two probes before reusing a rule

[中文](README.md) · [Protocol](protocol.md) · [Per-input changes](scores.csv) · [All probe pairs](pairs.csv)

**[New project, same rules?](https://abyss12666.github.io/catchy-notes/scope/?lang=en)** Testing two examples before choosing a rule reduced errors in four of nine rounds of designed checks. Five kept the previous rule. Only two of six upstream suites compared different rules: Git traded one fix for one regression, and Pillow had one fewer error.

This directory contains a locally fixed experiment, a working copy of the locked records, and derived tables. The protocol was not registered externally. In `data.json`, `freeze` pins eight files by SHA-256, `trace` stores probes, choices and predictions, and `records` holds observed interface outputs. Replay does not call the measured interfaces.

## Sample and primary results

The study covers 11 interfaces in two separate categories, with 9 transfer decisions. The Boolean stream contains INI, Click, Django, Git, Pydantic, and Marshmallow (six interfaces, five rounds). The integer-rounding stream contains Timedelta, SQLite, Pillow, Node, and DuckDB (five interfaces, four rounds). The first interface in each stream seeds the archive. Each transfer uses two probes selected from 12 fixed probes, then scores the selected rule on 24 separate fixed inputs. These are constructed compatibility checks, not production traffic.

| Category | Scored cases | Selected rule errors | Fixed default errors | Previous interface errors | Exhaustive two-probe expected errors |
|---|---:|---:|---:|---:|---:|
| Boolean | 120 | 34 | 69 | 48 | 2900 / 66 = 43.94 |
| Integer rounding | 96 | 16 | 36 | 38 | 1616 / 66 = 24.48 |

Relative to the previous interface, Boolean predictions gained 21 correct answers and lost 7; integer predictions gained 22 and lost none. The first two probes also produced 16 integer errors, so adaptive selection did not beat that baseline there. In the final rounds Marshmallow stayed at 2 errors and DuckDB fell from 6 to 0.

The random baseline enumerates all 66 pairs from the 12 probes for every transfer; it is not a single random draw. Cumulative errors are below all three baselines in both streams, and the final round in each stream is no worse than reusing the previous interface. This meets the protocol's threshold for expanding the trial. The result applies only to these fixed software versions, inputs, and order; it does not establish performance on production traffic, other versions, or other tasks. `summary.json` also reports order sensitivity across permutations; these are not new measurements.

## Six upstream add-on checks

`external.py` extracts recognizable test assertions from six pinned upstream source snapshots listed in `provenance.json` and verifies each snapshot hash. Sources: Click option tests, Django BooleanField tests, Git configuration tests, Marshmallow deserialization tests, Test262 `Math.round` tests, and Pillow image-conversion tests. Their sampling frame differs from the primary study's common 24 scoring inputs, and sample sizes vary widely. Treat them only as supplementary project-specific checks, not as a pooled or representative benchmark.

| Source | Extracted | New beyond primary inputs | Previous interface errors | Selected rule errors |
|---|---:|---:|---:|---:|
| Click | 31 | 18 | 11 | 11 |
| Django | 7 | 3 | 1 | 1 |
| Git | 8 | 4 | 2 | 2 |
| Marshmallow | 22 | 8 | 0 | 0 |
| Pillow | 6 | 5 | 3 | 2 |
| Node / Test262 | 1997 | 1976 | 893 | 893 |

Upstream suites differ in purpose, assertion density, and case distribution. These results compare only the locked previous-interface rule with the selected rule on extractable new cases. Repository, commit, file, and SHA-256 are in `provenance.json`.

Only Pillow improved, by one error. The other five were unchanged. Node inputs expand a TC39 Test262 loop, not 1,976 independent Node tests. This check uses upstream expectations, not fresh target measurements, and does not reselect rules. Snapshot commits need not correspond to the installed releases.

## Replay locally

Run from this directory with LF line endings and assertions enabled. No third-party packages or network required. Replay recomputes and byte-compares `summary.json`, `scores.csv` and `pairs.csv`.

Reproduce from the repository root: `cd scope`, then:

```sh
python -B -S test_scope.py -v
python -B -S replay.py
python -B -S verify_package.py
python -B -S figures.py
```

`verify_package.py` checks the delivery manifest `integrity.json`, the initial lock `freeze.json` and the main replay. It then verifies uniqueness, overlap removal and all six scores from `upstream_cases.json` and `upstream.json`. The package contains extracted inputs and answers, not full upstream sources. The delivery manifest is not the initial lock.

For live checks, use a fresh virtual environment matching [sources.json](sources.json): Python 3.14.6, SQLite 3.50.4, Git 2.56.1.windows.1 and Node v26.13.1. Put Git and Node on PATH.

```sh
python -m pip install -r requirements.txt
python -B verify_live.py
python -B verify_package.py --live
```

`verify_live.py` makes two temporary collections and compares all 11 × (12 + 24) = 396 outputs in each. Only 9 × 2 = 18 probe answers inform selection; 9 × 24 = 216 items are scored. Pass additional historical `data.json` paths as arguments to compare them too. New scripts change the fresh manifest and final hash, so the comparison uses `records` and leaves the original lock intact.

`verify_package.py --live` reruns both sets of predictions locally without network access. For an optional source audit, `python -B external.py` downloads upstream snapshots and checks `upstream.json`. For offline verification run `python -B external.py SNAPSHOTS` with six matching `<interface>.source` files (e.g. `Node.source`) listed in `provenance.json`.

`figures.py` rebuilds the four SVG files and the standalone page from `template.html` and local data. For integers both strategies tested the same pair (−2.5 and −1.5) in all four rounds, sometimes in reverse. Only the flag trials distinguish targeted from fixed probes.
