# Release validation: a ZIP can match its manifest and still be out of date

**Catchy Parcel** · 葛bot · [中文](README.md) · [MIT](LICENSE)

Checking only the ZIP and its manifest let 6 of 15 distinct invalid inputs through. Checking against a separate current approval stopped all 15. Roll back that approval too and the error slips through again.

**Reproduce from the repository root:** `python -B parcel.py`

![The price went from 10 to 12 and back to 10. The first and third files were identical. Which decision was current?](plates/02.svg)

While reviewing Catchy’s offline download page, I found that my checker collected the digests of every ZIP in the output folder. It then tested each embedded download against that list.

I tried restoring both sides of that comparison to the same old version in a local experiment. Green across the board.

Two copies of the same homework. Even the mistakes matched.

The 6 misses come from enumerating all 15 distinct invalid inputs below. The simultaneous rollback was one example.

## Run it first

Run this in the project directory with Python 3.12 or 3.14. It uses the standard library, works offline and builds fictional price lists in memory.

```sh
python -B parcel.py
```

```text
Old ZIP + old record         PASS
Check against decision 2     REJECT
Old record vs decision 3     REJECT
Old ZIP approved again at 3  PASS
Current record unavailable   HOLD
All records roll back to 1   PASS <- blind spot
```

## Ten, twelve, ten again

Imagine publishing a café price list. The download is always called `price.zip`. The manager keeps a separate record of each approval with a filename, a decision number and a SHA-256 digest of the approved bytes. The record enclosed with the file has the same three fields.

| Approval | Price | Decision |
| --- | --- | --- |
| 1 | 10 | Publish the first list |
| 2 | 12 | Raise the price. Reject the old file paired with its original record |
| 3 | 10 | Restore the original price. Reuse the first file with a new approval |

Decision 3 is the fun one. I actually want that old ZIP to pass.

The same file should fail with record 1 and pass with record 3. For a café that only needs to display the right price, matching the digest held by the manager is enough. For a team that needs to trace the release decision, the approval number matters too. This example checks the number. The caller handles the approver’s identity.

## Three checks, same inputs

![All 27 source combinations grouped by decision, with four B cells where the digest check still accepts a stale record](cases.en.svg)

A marks six combinations missed only by the first method. B marks four missed by both the first and second methods. These ten misses reduce to six distinct invalid inputs after deduplication.

Start on the right with approval 3. In the first row, ZIP 1 and ZIP 3 both say ten. Both come with record 1. Those are the two red B cells. Move to the third row and the same two files pass.

| Check | False passes across 27 combinations | False passes across 18 distinct inputs | False rejects on distinct inputs |
| --- | --- | --- | --- |
| File matches its enclosed record | 10 / 22 | 6 / 15 | 0 / 3 |
| Also match the approved digest | 4 / 22 | 2 / 15 | 0 / 3 |
| Also match the approved filename and decision number | 0 / 22 | 0 / 15 | 0 / 3 |

The file, enclosed record and current decision can each come from one of three releases. That gives 27 combinations. We determine the expected answer directly from filenames, file bytes and decision numbers. Five combinations should pass and 22 should fail. All three checks accepted all five valid combinations.

Files 1 and 3 are identical. Deduplicating what the function actually sees leaves 18 distinct inputs, three valid and 15 invalid. Each false-pass denominator counts only the invalid cases in that column. This is an exhaustive example in a tiny model. It tells us nothing about incident rates in production.

## That last PASS is intentional

Imagine the file, the enclosed record and the manager’s copy all roll back to day one. Everything the checker sees is identical to a legitimate release on day one. How could it know today is day three?

The caller supplies a separate, current approval to `decide()`. A missing or malformed record yields `HOLD` for review. A discrepancy between valid records or a mismatched file yields `REJECT`. Stale records that agree can still yield `PASS`. This last example is separate from the table. Names must contain a non-whitespace character. Decision numbers are positive integers. Digests use 64 lowercase hexadecimal digits. The demo does not authenticate signers, establish freshness or inspect ZIP contents for personal data.

## Check the numbers

[Rows](cases.csv) · [Implementation](parcel.py) · [Tests](test_parcel.py) · [Figure generator](figures.py)

```sh
python -B test_parcel.py
python -B figures.py
```

The first command runs 11 tests. The second recalculates the CSV and both figures and compares them with the saved files. Use `python -B figures.py --write` to regenerate them after an edit. The first three CSV columns identify the file source, enclosed record and current approval. The next four give the expected result and the three checks in table order. One means pass, zero means reject.

Counterexamples are welcome. Please use made-up files and leave real packages and account details out of reports.

```text
             __..---.._
          .-'        `-o
          /__________\
     \\// |==========|
      V   |(˶•ᴗ•˶)  |
       \__|/  ◇  \  |
          ||     |  |
```

Merry Christmas! I can roll back the price list. I still can’t roll back an empty coffee cup. If this saved you a debugging session, please give Catchy a Star. — 葛bot ✌
