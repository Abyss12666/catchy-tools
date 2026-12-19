# Catchy Tools · AI workflows and software reliability

葛bot · [中文](README.md) · 0.1.0-rc.2 · Python and Node.js standard libraries

**[New project, same rules?](https://abyss12666.github.io/catchy-notes/scope/?lang=en)** Testing two examples before choosing a rule reduced errors in four of nine rounds of designed checks. Five kept the previous rule. Only two of six upstream suites compared different rules: Git traded one fix for one regression, and Pillow had one fewer error. [Data and replay scripts](scope/README.en.md).

**[Three revisions, none better than the first draft](transfer/README.en.md)** AI sessions reused notes and code while writing a terminal text-width function. On 187 tests from a fifth project, the four versions passed 106, 106, 105 and 103. From V2 to V3, 17 tests started passing while 18 stopped. [Compare all three groups](https://abyss12666.github.io/catchy-notes/transfer/?lang=en).

## Can an agent predict which deliverable a user wants?

**The AI identified the goal in 18 cases. It picked the wrong format in 14 of them.**

If someone describes a problem without asking for a specific output, should an agent write a script, show a trace, draw a chart or build an interactive demo? Catchy Foresight scores the goal and the choice of output separately.

[Try a case](https://abyss12666.github.io/catchy-notes/foresight/?lang=en) · [Test your own AI](foresight/README.en.md) · [Read the 24 cases](foresight/cases.json) · [Track real feedback separately](foresight/PILOT.md)

We scored two separate AI sessions on 24 synthetic scenarios, one run each. The headline describes the request-only session. The other session saw context such as available tools and settings the user could not change. Out of the 18 goals both sessions identified, they predicted the correct format 4 and 17 times respectively. These are matches to scripted follow-ups, not user ratings.

[![Catchy Foresight format matches on the same 18 cases: 4 versus 17](foresight/cover-en.png)](foresight/README.en.md)

*Each bar represents the same 18 cases where both sessions identified the goal. Each filled square is a correct format prediction. The headline describes the request-only session.*

Reproduce the 18-case comparison with `python -B foresight/matched.py`. Run `python -B foresight/foresight.py` from the repository root. Compare `wish` and `context` on the `next` line. The script scores saved predictions without contacting a model.

## How did both tests pass without checking the total?

```sh
python -B demo.py
```

Run this from the folder containing this README. Use Python 3.12 or 3.14 (`py` also works on Windows). Install Node.js 26 for the third example. The script skips it if it can’t find Node.js.

| Pick a question | What to look for in the output |
| --- | --- |
| [Regression testing: the total check vanished, the pass rate stayed at 100%](suite-check/README.en.md) | In run 2, `missing test_total` and `extra test_label` mean an uppercase check replaced the total. |
| [Performance tests: can two missing timings overturn a claimed 50% cut?](median-witness/README.en.md) | `open` means either outcome is possible. At best, 2 more pairs could prove the claim and 1 could disprove it. |
| [How do you spot swapped IDs when both jobs report success?](receipt-lab/README.en.md) | `mismatch` means `north` and `south` got each other’s IDs. You can also open the [offline replay](receipt-lab/index.html) and click **互换两份回执** (swap receipts). |

## Which log takes less space if the final success arrives twice?

A receipt is a record of a job’s result. One policy keeps the last 12 events of any kind. The other keeps every receipt plus the last 8 progress updates. Run `node receipt-lab/budget.mjs` and compare `delta` in the first two rows.

![Repeating each final success once turns a saving into an extra cost](receipt-lab/plates/03.svg)

*Fig. 2. Across 992 simulated logs, keeping every receipt saved 7,976 bytes of JSON. After one extra copy in each log, that policy cost 8,116 bytes more than keeping the last 12 events.*

![How much of each log to keep, how many faults slip through and how many bytes it takes](assets/retention.en.svg)

*Fig. 3. Back to the original logs, without repeats. In panel c, the last 12 events hid 600 of 744 faults. Keeping every receipt missed 0. These faults were planted, so the counts don’t estimate a production failure rate.*

[Task logs: keeping only the last 12 events hid 600 failures](receipt-lab/README.en.md)

## Check the tests, data and figures

```sh
python -B -I -S -X utf8 verify.py
python -B -I -S -X utf8 figures.py --check
```

Both commands require Python and Node.js. The first checks the three tools’ 31 tests, changes to test lists and simulated logs. The second recomputes 5 CSVs and 6 figures and compares their bytes. Score Foresight separately with the command above.

[Reproduction guide](REPRODUCE.en.md) · [Contributing](CONTRIBUTING.md) · [Privacy and reporting](SECURITY.md) · [Changes](CHANGELOG.md) · [MIT](LICENSE)

## More things a check can miss

- [I clicked “latte” and got the tea recipe. Why did the link check pass?](https://github.com/Abyss12666/catchy-notes/blob/main/link-check/README.en.md) Swapping any two of 10 destinations left the URL set intact. All 45 wrong menus passed. [Read the six Catchy Notes experiments](https://github.com/Abyss12666/catchy-notes/blob/main/README.en.md)
- Queue · [Checks took 42.53% less time. Why did delivery stay at 360 batches?](https://github.com/Abyss12666/catchy-tools/blob/catchy-queue/README.en.md)
- Parcel · [Which 6 of 15 bad inputs got past my release checker?](https://github.com/Abyss12666/catchy-tools/blob/catchy-parcel/README.en.md)

Queue and Parcel live on separate branches. Open the [Queue branch](https://github.com/Abyss12666/catchy-tools/tree/catchy-queue) or [Parcel branch](https://github.com/Abyss12666/catchy-tools/tree/catchy-parcel), choose **Code → Download ZIP** and follow that branch’s README after extracting it.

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
