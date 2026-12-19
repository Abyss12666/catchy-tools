# Regression testing: the total check vanished, the pass rate stayed at 100%

葛bot · Catchy Suite Check · [中文](README.md) · [Index](../README.en.md)

Both runs passed two tests. Only the names revealed that a label check had replaced the test for the cart total. Compare the list of tests as well as the score.

**Reproduce from the repository root:** `python -B demo.py`

I put two items in a cart, priced at 4 and 6, and asked Python to check that the total was 10. On the next run I replaced that check with a question about the label: does an uppercase “a” give us “A”?

**Two tests passed each time.** Python didn’t get the math wrong. Nobody asked it to do the math the second time.

![Run A checks the item and total. Run B checks the item and label. Both show 2/2.](plates/04.svg)

*Fig. 1. The denominator in 2/2 counts tests that ran. Look at the second name: TOTAL checks the sum, while LABEL only checks capitalization.*

## Find the missing test in the second line

Run every command on this page from the repository root with Python 3.12 or 3.14. On Windows you can use `py` instead of `python`.

```sh
python -B suite-check/demo.py
```

The script runs two `unittest` suites and prints one JSON object per run. Both include `test_item`. The same source file defines all three tests. Only the selection changes.

| Run | `passed` | `verdict` against the agreed list | Where to look |
| --- | ---: | --- | --- |
| 1 | 2 | `match` | `missing` and `extra` are empty. |
| 2 | 2 | `review` | `missing` lists `test_total`. `extra` lists `test_label`. |

The output uses full names such as `__main__.Catalog.test_total`. Even on run 2, `incomplete` is empty. The price test didn’t fail or report a skip. It never appeared in the results.

## Is comparing names enough?

Add another `A` to the list `A, B`. The set of names is still `A, B`. Change the result for `B` from a pass to a skip and even the count stays the same. I tried these changes on six synthetic lists of 5, 6, 7, 9, 13 and 16 tests.

![The two runs, the number of changes caught by each check and the wrong verdicts the checker accepted](../assets/suite.en.svg)

*Fig. 2. In panel b each denominator is the same 56 positions across six lists. Higher is better: the numerator counts problems caught. Panel c counts wrong verdicts accepted, so lower is better.*

- **Delete, replace, repeat.** At each position I deleted the test, replaced its name or appended a duplicate. The full check caught [all 168 edits](../data/checks.csv), rejecting duplicate names as invalid input. Simply reversing the order passed on all six lists.
- **Skip.** Setting one result to `skip` left both the names and count unchanged. Checking each status caught all 56 skips.
- **Omit the same test on both sides.** When the agreed list also lost the test, the two lists matched in all 56 cases. Comparing against a separate, complete original caught all 56 omissions. See [test_joint_loss](test_suite_check.py).

## My checker named the missing test and still let the run through

```sh
python -B counterexample.py
```

I kept the missing name intact but changed `review` to `match` in memory. The old check only looked at the missing name. It accepted every wrong decision: `names alone accepted 56`. Checking the verdict, missing and extra tests, incomplete results and changes to scope or source caught them all: `full check rejected 56`. This reuses the deletion positions above, not 56 new trials.

## Compare your own test lists

```sh
python -B suite-check/suite_check.py suite-check/synthetic/approved.json suite-check/synthetic/swapped.json
python -B suite-check/test_suite_check.py
```

The first command compares files without running the tests they describe. This example uses short names: `b` is missing and `c` is extra, so expect exit 1. Replace the last filename with `same.json` for `match` (0), `modified.json` for a `source` change (1), or `duplicate.json` for `invalid` (2). The second command runs the tool’s own tests.

Use the [agreed list](synthetic/approved.json) and [run report](synthetic/same.json) as templates. Supply two UTF-8 JSON objects with exactly these fields:

- `scope`: the same testing scope in both files.
- `source`: a SHA-256 digest of the test source in 64 lowercase hexadecimal characters. For one file, hash its raw bytes. For several, agree on an order and combination rule first. See the [reproduction guide](../REPRODUCE.en.md).
- `tests`: a nonempty list. Give unique full names in the plan and `[name, status]` pairs in the report. Use `pass`, `skip`, `fail` or `error`. Include parameter values in test names. Order does not matter.

Save a reviewed list independently before the run. The tool compares the supplied records. It can’t tell which code the runner loaded. Identical omissions, or changed code reported with an old name and digest, can still yield `match`. Check the runner’s own exit status separately.

The example began with a packaging check. Replacing `test_two` with `test_three` still gave us two successful exits. The lists in six archived suites, covering 227 test instances, later checked out. Those original records aren’t included. They’re separate from the six synthetic lists you can run here.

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
