# Task logs: keeping only the last 12 events hid 600 faulty logs

葛bot · Catchy Receipt Lab · [中文](README.md) · [Index](../README.en.md)

Of 744 simulated logs with errors, a tail of 12 events made 600 look normal. Keeping every result and the last eight updates missed none. Repeated success messages reversed the storage savings.

**Reproduce from the repository root:** `node receipt-lab/budget.mjs`

Each progress update adds a line to the log. A job’s result adds another, called a receipt. I wanted to drop some of the updates without losing that early “failed” message.

I tried two policies on the same simulated logs: **keep the last 12 events** or **keep every receipt plus the last 8 progress updates**. The second saved 7,976 bytes. Then I had each workflow send its final success one more time.

![Keeping all receipts goes from saving 7,976 bytes to costing 8,116 extra bytes after a repeat](plates/03.svg)

*Fig. 1. The 0 and 1 count extra copies per log. Both rows compare total JSON bytes across the same 992 logs. A positive sign means keeping all receipts costs more.*

## Where did the extra bytes come from?

Run the commands on this page from the repository root with Node.js 26.

```sh
node receipt-lab/budget.mjs
```

Compare the first two data rows. `delta` subtracts `tail_bytes` (last 12 events) from `kept_bytes` (all receipts plus the last 8 updates). The last two columns below count how many of the 744 faulty logs looked normal.

| Extra copies per log | Last 12, bytes | Receipts + 8 updates, bytes | `delta`, bytes | Faults missed by last 12 | Faults missed with receipts |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 236,152 | 228,176 | −7,976 | 600 | 0 |
| 1 | 254,780 | 262,896 | +8,116 | 612 | 0 |

Copying each of the 992 final receipts added 34,720 bytes to the logs that kept every receipt. The last 12 events grew too, but older entries got pushed out, so that set grew by just 18,628 bytes. The difference of 16,092 bytes wiped out the original saving of 7,976 and left 8,116 extra bytes.

A second copy doesn’t mean a second person confirmed the result. The [full table](../data/budget.csv) tries 0 to 5 extra copies on the same inputs, not six independent samples.

## Read one line further back and the job no longer looks done

```text
A failed  →  9 progress updates  →  A succeeded  →  B succeeded
```

Read the last 11 events and the only results are two successes. Read one more and you’ll see A also failed. Nobody withdrew that earlier result, so the two receipts conflict and need review.

I kept the two final successes fixed and put 8, 16, 32, 64 or 128 events before them. At each position I tried an unresolved failure, an expired receipt, a mismatched ID and a normal update. That’s 248 positions, giving 744 faulty logs and 248 normal ones. This batch has no extra copies yet.

![Faults hidden by different tail lengths and total JSON bytes across the batch](../assets/retention.en.svg)

*Fig. 2. In panel a, n counts events before the two final successes and k counts events kept. With k=8, the check misses 25% of faults at n=8 and 95.3% at n=128. Panel c compares the last 12 events with keeping every receipt.*

| Policy | Faults missed / 744 | Normal logs blocked / 248 | Total JSON bytes |
| --- | ---: | ---: | ---: |
| Every event | 0 | 0 | 1,489,336 |
| Last 8 events | 654 | 0 | 170,674 |
| Last 12 events | 600 | 0 | 236,152 |
| Every receipt + last 8 updates | 0 | 0 | 228,176 |

The last 8 events have room for only 6 older entries after the two successes. Each type of fault disappears in `2 + 10 + 26 + 58 + 122 = 218` positions. Three types give 654 misses. These were planted faults, not an estimate of a production failure rate.

**Keeping every receipt can fail too.** I mislabeled the first failure as progress and the check let it through. See [history.test.mjs](history.test.mjs). Keep the originals separately. Check who classifies events and who can withdraw a result.

## Swap two receipts without installing Node.js

Open [index.html](index.html) locally. The page is in Chinese. It replays 19 simulated seconds without sending messages or submitting approvals.

1. Click **看结果** (show results). Job 01 expects A, job 02 expects B. Click **互换两份回执** (swap receipts). Both IDs are present, but now 01 got B and 02 got A.
2. Stay on **有审批记录** (approval recorded). At second 19, the three reporting modes give 8 messages for every step, 2 for approvals and results, or 0 for silence. Muting messages leaves the check intact. Uncheck **提供原回执** (supply receipts) to make the outcome unknown.
3. The default trace shows 10 seconds of tool use, 6 waiting for approval and 3 with no recorded activity. Choose **没有审批记录** (no approval record) and 9 seconds are unexplained. With **等待时并行工作** (work while waiting), 5 seconds overlap and count only once in elapsed time.

## Check your own files

```sh
node receipt-lab/verify.mjs receipt-lab/synthetic/plan.json receipt-lab/synthetic/returned.json 19
node receipt-lab/verify.mjs receipt-lab/synthetic/plan.json receipt-lab/synthetic/swap.json 19
node receipt-lab/verify.mjs receipt-lab/synthetic/plan.json receipt-lab/synthetic/missing.json 19
node receipt-lab/verify.mjs receipt-lab/synthetic/plan.json receipt-lab/synthetic/returned.json 20
```

The command-line example calls the jobs `north` and `south`. Expect `code` values `ok`, `mismatch`, `missing` and `expired`, with exits 0, 1, 1 and 1. The last argument is the observation time. Both valid receipts expire at 20, so they are already expired when checked at 20. Invalid input exits 2.

- The [plan](synthetic/plan.json) and [receipts](synthetic/returned.json) are UTF-8 JSON arrays. Plan rows are `[job, required ID, origin]`. Receipt rows are `[job, actual ID, issuer, result, expiry]`. Use `ok` or `failed` for the result and nonnegative decimal safe integers in the same units for both times.
- Jobs and required IDs must each be unique in the plan. Use NFC identifiers without surrounding spaces, control or zero-width characters. A result backed only by its origin’s own report yields `echo`. `code` gives the highest-priority issue, `rows` lists affected jobs and `issues` gives each job’s reasons.
- You can also call [check](src/receipt.mjs) directly. It compares labels, not identities, work quality or the completeness of the plan. If both files omit the same job, the remaining records can match. Keep an independent copy of the original plan.

## Recompute the tables and rebuild the page

```sh
node receipt-lab/measure.mjs --all
node receipt-lab/windows.mjs
node --test receipt-lab
node receipt-lab/bench.mjs
node receipt-lab/build.mjs
```

`measure.mjs --all` gives [per-log decisions](../data/replays.csv), where `tail` means the last 8 events. `windows.mjs` tries [the last 2 to 130 events](../data/windows.csv), 129 settings. The third command runs 20 tests. `bench.mjs` compares four reporting and timing settings. The last command rewrites `receipt-lab/index.html`. You can open the page without rebuilding it.

Both timing scripts warm up once and rotate execution order over 12 rounds. `measure.mjs` times in-memory filtering, JSON serialization and parsing, byte counting and checks across the batch. `bench.mjs` runs 7,000 replays per round, including checks and output serialization. Neither measures disk writes, model calls, network latency, human waiting or peak memory.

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
