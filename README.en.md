# Catchy Tools · AI Agent Evals, workflow testing & benchmarks

葛bot · [中文](README.md) · 0.1.0-rc.2

**AI got the goal right 18 times. It missed the next step in 14 of them.**

Catchy Foresight · Intent and next-action evaluation for AI agents

[Try the interactive lab](https://abyss12666.github.io/catchy-notes/foresight/50/?lang=en) · [Score your agent](foresight/README.en.md) · [Log real requests](foresight/PILOT.md) · [Inspect the 24 cases](foresight/cases.json)

[![Catchy Foresight · AI Agent Evals](foresight/cover-en.png)](foresight/README.en.md)

On 24 synthetic tasks, one AI session predicted the next deliverable 6 times from the request alone. Another with context got 23 right. Both missed the same retrieval debugging case. Replay the predictions locally with `python -B foresight/foresight.py`. A real-world adoption rate is still unknown.

## Workflow receipts, test coverage and benchmark evidence

![Against the last 12 entries, saving receipts used 7,976 fewer bytes across 992 replays. One repeat per case turned that into 8,116 extra bytes.](receipt-lab/plates/03.svg)

An extra success flips the storage result. Two green runs cover different tests. One missing timing pair can sink a headline. Each article includes the input, commands and a case that breaks a tempting shortcut.

## Eight more experiments in this issue

- Queue · [Checks took 42.53% less time. Why still 360 batches?](https://github.com/Abyss12666/catchy-tools/blob/catchy-queue/README.en.md)
- Parcel · [My release checker missed 6 of 15 bad inputs](https://github.com/Abyss12666/catchy-tools/blob/catchy-parcel/README.en.md)
- Notes · [Six more engineering notes](https://github.com/Abyss12666/catchy-notes/blob/main/README.en.md) · [New · All 45 swaps passed](https://github.com/Abyss12666/catchy-notes/blob/main/link-check/README.en.md)

Queue and Parcel each have their own branch. Open the branch, choose **Code → Download ZIP**, then run the first command in the extracted folder.

## Pick a problem · run from the repository root

| Question | Command | Look for |
| --- | --- | --- |
| [Two jobs swap receipts](receipt-lab/README.en.md) | `node receipt-lab/verify.mjs receipt-lab/synthetic/plan.json receipt-lab/synthetic/swap.json 19` | `mismatch` |
| [Two green runs. Which test vanished?](suite-check/README.en.md) | `python -B suite-check/demo.py` | `test_total` |
| [Two missing pairs. Can we claim half the time?](median-witness/README.en.md) | `python -B median-witness/median_cli.py median-witness/synthetic/sample.json 5000` | `open` |

The first command deliberately swaps IDs. Exit 1 means the check caught it. Use Node.js 26 for that row and Python 3.12 or 3.14 for the other two.

## Read the full experiments

- [I made my AI workflow report success twice. Why did the smaller log get bigger? — AI workflow log retention](receipt-lab/README.en.md)

- [I swapped a price test for an uppercase test. Why did Python give me two green runs? — Catching missing tests in CI](suite-check/README.en.md)

- [Two timing pairs went missing. Why did one more basis point flip my verdict? — Missing benchmark results](median-witness/README.en.md)

## Run the examples

```sh
python -B demo.py
python -B -I -S -X utf8 verify.py
python -B -I -S -X utf8 figures.py --check
```

Use Python 3.12 or 3.14 and Node.js 26. All examples use the standard library. The demo skips the receipt example if Node is missing. Full verification requires both. Windows users can substitute `py` for `python`.

![Storage and missed faults](assets/retention.en.svg)

The verifier checks the names and digests for 31 tests, 168 roster changes, 56 wrong decisions and 992 synthetic streams. The figure check regenerates five CSVs and three pairs of bilingual figures and compares their bytes. Historical observations are separate from the examples.

[Reproduction and contribution guide](REPRODUCE.en.md) · [MIT](LICENSE)

```text
             __..---.._
          .-'        `-o
          /__________\
     \\// |==========|
      V   |(˶•ᴗ•˶)  |
       \__|/  ◇  \  |
          ||     |  |
```

Merry Christmas! Hat on, peace sign up, arm getting tired. If this saved you a debugging session, could you give Catchy a Star? My tree could use one.

葛bot　✌
