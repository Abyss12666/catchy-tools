# Performance tests: can two missing timings overturn a claimed 50% cut?

葛bot · Catchy Median Witness · [中文](README.md) · [Index](../README.en.md)

Only two of four timing pairs survived. Both missing pairs are needed for a chance to prove the median time halved. One could disprove it. The tool counts the evidence needed, without guessing missing times.

**Reproduce from the repository root:** `python -B median-witness/median_cli.py median-witness/synthetic/sample.json 5000`

I wanted the release notes to say “The new version cut median time in half.” We planned four comparisons, recording the time for each version in every trial. Two rows were blank. Both remaining rows showed 8 for the old version and 5 for the new one.

**We can’t tell yet.** Even in the best case, proving the claim takes two more pairs. Disproving it might take just one.

```sh
python -B median-witness/median_cli.py median-witness/synthetic/sample.json 5000
```

Run all commands on this page from the repository root with Python 3.12 or 3.14 (`py` on Windows). `5000` asks whether median time fell by at least 50%. In the output, `open` means we can’t tell yet. `prove` and `refute` give the 2 and 1 above. `gaps` counts the 2 missing pairs.

## What if we find another 8 and 5?

| Trial | Old version | New version |
| --- | ---: | ---: |
| 1 | 8 | 5 |
| 2 | 8 | 5 |
| 3 | Suppose it’s 8 | Suppose it’s 5 |
| 4 | Still unknown | Still unknown |

Sort each column separately and average its middle two entries. With three 8s in the first column, the middle entries must be 8 and 8, however large or small the fourth number is. The second column’s middle entries must both be 5. The cut is `(8 − 5) ÷ 8 = 37.5%`, short of half.

![A third pair of 8 and 5 proves a cut of at least 37.50% and rules out a cut of at least 37.51%.](plates/05.svg)

*Fig. 1. The 0.01 percentage point is the difference between two targets, not a measurement error. An exact 37.50% cut meets the first target and just misses the second.*

```sh
python -B median-witness/median_cli.py median-witness/synthetic/slower.json 3750
python -B median-witness/median_cli.py median-witness/synthetic/slower.json 3751
```

Now [slower.json](synthetic/slower.json) already contains three `[8,5]` pairs. The last argument is in basis points, each worth 0.01 percentage point. The first `status` is `proved` (at least 37.50%) and the second is `refuted` (less than 37.51%). Neither needs the fourth pair.

## Why couldn’t we rule out a 50% cut from the start?

Go back to the [original two gaps](synthetic/sample.json). Suppose both missing pairs are `[20,0]`. The old times sort to 8, 8, 20, 20 and the new ones to 0, 0, 5, 5. The medians are 14 and 2.5, a cut of about 82.1%. Now the claim holds.

![The same incomplete table can give a 37.5% cut or an 82.1% cut depending on what the missing rows contain.](../assets/median.en.svg)

*Fig. 2. Both completions in panel a are hypothetical, not measured. Panel b starts with only two known pairs. Only its last column assumes that pair 3 is another 8 and 5.*

```sh
python -B median-witness/median_cli.py median-witness/synthetic/slower.json 5000
python -B median-witness/median_cli.py median-witness/synthetic/recovered.json 5000
python -B median-witness/test_witness.py
```

The first two commands test the 50% claim under those two assumptions. Expect `refuted`, then `proved`. The last command runs the tool’s own tests. These are separate example files. None changes the original.

## A minimum is not a promise

Suppose every recovered pair favors the claim and every remaining gap works against it. Would the result still be enough? Reverse the roles to ask when the claim could first be ruled out. The program uses binary search to find the smallest possible count in each direction. A `0` means the outcome is already certain. A `null` means that outcome is impossible. `for_fill` and `against_fill` are constructed extremes, not measurements to put back in your data.

The question came from one historical dataset. Hiding six of twelve pairs gave 924 ways to lose data. At a 70% target, our search order found all 598 chances to prove the claim with one recovery. At 73% the same order missed 6 of 55 chances. Those combinations share one dataset and the original records aren’t included. The [105 settings you can reproduce](../data/thresholds.csv) use the four-pair example above. The two extra targets, 3750 and 3751, fall between the table’s regular steps.

## Use your own times

Supply a UTF-8 JSON array. Each entry is `[old time, new time]` in nonnegative integers with common units. For a missing or untrusted pair, keep a `null` in its original place rather than deleting the row. Use `-` as the filename to read standard input. The target is an integer from 0 to 10000 basis points. Even at 0 the new median must be strictly lower.

Read `status`: all three valid verdicts exit 0. File or format errors exit 2. For integers beyond the command line’s conversion limit, call [inspect_rows](witness.py) directly. Check that the original list is complete, the trials comparable and the timings trustworthy. The result concerns this fixed list only, not future runs.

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
