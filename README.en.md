# Catchy Tools · Testing AI assistants: send a chart or build a demo?

葛bot · [中文](README.md) · 0.1.0-rc.2 · Python and Node.js standard libraries

“Can we take another look at that threshold?”

A support manager has room for 200 handoffs a day and needs to compare settings for next week. A student looking at leaf photos wants to move a slider and see which matches disappear. With just the opening line, what would you make first?

[Try Catchy Foresight: read the request and context, pick a proposal, then see which session suggested it and what the user asks for next](https://abyss12666.github.io/catchy-notes/foresight/?lang=en) · [Test your own AI](foresight/README.en.md) · [Read the 24 cases](foresight/cases.json) · [Track real feedback separately](foresight/PILOT.md)

**One AI session saw only the requests and predicted the right format in 6 of 24 simulated cases. A second session also saw background information and got 23 of 24 right.** Each session took one pass. We compared its choices with scripted follow-up requests. The scores don’t tell us how often real users would accept a first draft.

[![Catchy Foresight asks what the person wants to receive next](foresight/cover-en.png)](foresight/README.en.md)

*Fig. 1. “Next” means the format to deliver, such as a chart or an interactive demo. The first session got the goal right 18 times. Only 4 of those also had the right format. Another 2 got just the format right, making 6/24.*

Run `python -B foresight/foresight.py` from the repository root. Compare `wish` and `context` on the `next` line. The script scores saved predictions without contacting a model.

## How did both tests pass without checking the total?

```sh
python -B demo.py
```

Run this from the folder containing this README. Use Python 3.12 or 3.14 (`py` also works on Windows). Install Node.js 26 for the third example. The script skips it if it can’t find Node.js.

| Pick a question | What to look for in the output |
| --- | --- |
| [Both runs passed two tests. Which one never checked the total?](suite-check/README.en.md) | In run 2, `missing test_total` and `extra test_label` mean an uppercase check replaced the total. |
| [Two of four timing pairs are missing. Can we claim the median time fell by half?](median-witness/README.en.md) | `open` means either outcome is possible. At best, 2 more pairs could prove the claim and 1 could disprove it. |
| [Both jobs reported success. Why check again?](receipt-lab/README.en.md) | `mismatch` means `north` and `south` got each other’s IDs. You can also open the [offline replay](receipt-lab/index.html) and click **互换两份回执** (swap receipts). |

## Which log takes less space if the final success arrives twice?

A receipt is a record of a job’s result. One policy keeps the last 12 events of any kind. The other keeps every receipt plus the last 8 progress updates. Run `node receipt-lab/budget.mjs` and compare `delta` in the first two rows.

![Repeating each final success once turns a saving into an extra cost](receipt-lab/plates/03.svg)

*Fig. 2. Across 992 simulated logs, keeping every receipt saved 7,976 bytes of JSON. After one extra copy in each log, that policy cost 8,116 bytes more than keeping the last 12 events.*

![How much of each log to keep, how many faults slip through and how many bytes it takes](assets/retention.en.svg)

*Fig. 3. Back to the original logs, without repeats. In panel c, the last 12 events hid 600 of 744 faults. Keeping every receipt missed 0. These faults were planted, so the counts don’t estimate a production failure rate.*

[See which failure vanished and reproduce the counts](receipt-lab/README.en.md)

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
