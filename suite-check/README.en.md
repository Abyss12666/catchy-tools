# I swapped a price test for an uppercase test. Why did Python give me two green runs? — Catching missing tests in CI

葛bot · Catchy Suite Check · [中文](README.md) · [Index](../README.en.md)

![Both papers got full marks. On the second, I traded arithmetic for capital letters.](plates/04.svg)

**Run from the repository root** · Python 3.12 / 3.14

```sh
python -B suite-check/demo.py
```

Look for `test_total`.

**Two tests passed in each run. Only one run checked the price.** As it turns out, converting a letter to uppercase has very little to say about the cost of groceries.

A packaging check once gave us two successful exits after swapping a test name. We checked six archived suites with 227 test instances. Their rosters agreed. That was a relief. It also left us with a question the old count check could never answer. Did the promised tests actually run?

```sh
python -B demo.py
python -B ../counterexample.py
python -B test_suite_check.py
```

Run from this directory with Python 3.12 or 3.14. The first command runs two real `unittest` suites. Look for `match`, then `review` with `test_total` missing and `test_label` extra.

![Two runs and the faults each check detects](../assets/suite.en.svg)

## The embarrassing part was my own check

I used rosters of 5, 6, 7, 9, 13 and 16 tests. At every position I deleted a test, replaced it or repeated it. All [168 changes](../data/checks.csv) were caught by a full comparison. Six reorderings passed. Skipping a test was caught at all 56 positions. When both lists lost the same entry, every comparison agreed. A separately frozen roster caught all 56 losses.

Then a reviewer kept the right missing name but flipped the verdict to `match`. My old check accepted every one of the 56 wrong decisions. Checking the verdict and all differences caught all 56. This reuses the deletion positions.

## Try your own roster

```sh
python -B suite_check.py synthetic/approved.json synthetic/swapped.json
```

Provide two UTF-8 objects with `scope`, `source` (lowercase SHA-256) and `tests`. Use unique names in the plan and `[name, status]` pairs in the run. Status is `pass`, `fail`, `error` or `skip`. Exit 0 means `match`, 1 means `review`, 2 means `invalid`. Verify the actual loaded code, runner and digest separately. The comparator trusts the records you supply.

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
