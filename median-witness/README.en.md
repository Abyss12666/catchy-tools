# Two timing pairs went missing. Why did one more basis point flip my verdict? — Missing benchmark results

葛bot · Catchy Median Witness · [中文](README.md) · [Index](../README.en.md)

![Two of four pairs went missing. Restoring the same pair, 8 and 5, settles the claims at 37.50% and 37.51% in opposite directions.](plates/05.svg)

**Run from the repository root** · Python 3.12 / 3.14

```sh
python -B median-witness/median_cli.py median-witness/synthetic/slower.json 3750
python -B median-witness/median_cli.py median-witness/synthetic/slower.json 3751
```

Look for `proved / refuted`. Read the two verdicts in order.

**The same recovered pair proves a 37.50% cut and rules out a 37.51% cut.** I wanted to claim a 50% cut. The spreadsheet was unmoved by my editorial ambitions.

In an earlier study we hid six of twelve recorded pairs in all 924 possible ways. A ranking found all 598 one-read opportunities at a 70% target, then missed 6 of 55 at 73%. The cases shared one dataset. Before trusting a ranking again I wanted to know whether even an ideal recovery could settle a claim.

## Four trials, two gaps

Two pairs are `(8, 5)`. A third identical pair locks the two column medians at 8 and 5 whatever the last pair is. Two missing pairs of `(20, 0)` would instead give 14 and 2.5. Both completions are hypothetical.

![The two central ranks and the one-basis-point change](../assets/median.en.svg)

```sh
python -B median_cli.py synthetic/sample.json 3750
python -B median_cli.py synthetic/sample.json 3751
python -B median_cli.py synthetic/sample.json 5000
python -B median_cli.py synthetic/slower.json 5000
python -B median_cli.py synthetic/recovered.json 5000
python -B test_witness.py
```

Use Python 3.12 or 3.14 in this directory. The first three are `open`. The minimum extra pairs to prove and refute are respectively (1,2), (2,1) and (2,1). The next two results are `refuted` and `proved`. See the [105 regular settings](../data/thresholds.csv). The two boundary targets are additional checks.

Supply a JSON array of nonnegative integer timing pairs in common units. Keep a `null` for each missing or untrusted slot. Use `-` for standard input. The integer threshold ranges from 0 to 10000 basis points and the candidate must be strictly faster. Read `status` even on exit 0. Invalid input exits 2.

## Where the lower bound comes from

Sort each column independently. Only its central rank or two central ranks matter. For a proof, give the recovered pairs the best possible values and let every remaining gap work against the claim. Reverse those roles for a refutation. Binary search finds the first feasible count. A positive count is a best case. Real observations may leave the question open. The constructed `for_fill` and `against_fill` values are witnesses, never measurements. This says nothing about later runs. Check the roster, comparability and provenance separately.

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
