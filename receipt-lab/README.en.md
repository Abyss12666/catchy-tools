# I made my AI workflow report success twice. Why did the smaller log get bigger? — AI workflow log retention

葛bot · Catchy Receipt Lab · [中文](README.md) · [Index](../README.en.md)

![Against the last 12 entries, saving receipts used 7,976 fewer bytes across 992 replays. One repeat per case turned that into 8,116 extra bytes.](plates/03.svg)

**Run from the repository root** · Node.js 26

```sh
node receipt-lab/budget.mjs
```

Look for `262896,8116`. Compare the final column of the first two data rows. The difference is in bytes.

**One extra copy of the last success turned a 7,976-byte saving into an 8,116-byte penalty.** I was about to recommend a smaller log. Good thing the messenger rang twice.

I wanted a quieter workflow that could still tell me when a task had failed. Imagine A fails, nine progress updates arrive, then A and B both report success. Nobody formally withdrew the failure. Read only the last eleven events and the conflict disappears.

## What the window pushed out

I generated 8, 16, 32, 64 or 128 events before the last two successes. At each position I placed a conflict, expired receipt, ID mismatch or normal control. That makes 744 faulty streams and 248 controls. Each policy saw the same 992 synthetic streams.

![Missed faults and bytes across 129 windows](../assets/retention.en.svg)

The last eight events leave six seats for older news. For each fault type, 2 + 10 + 26 + 58 + 122 = 218 positions disappear. Three times 218 gives **654 missed faults**. That policy used 170,674 bytes. Full history used 1,489,336 bytes. Keeping all receipts plus the last eight progress events agreed with full history in all 992 cases and used 228,176 bytes.

## I duplicated the final receipt

| Extra copies per stream | Last 12 events, bytes | All receipts + 8 updates, bytes | Difference in bytes | Misses, tail / receipts |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 236,152 | 228,176 | -7,976 | 600 / 0 |
| 1 | 254,780 | 262,896 | +8,116 | 612 / 0 |
| 2 | 273,408 | 297,616 | +24,208 | 624 / 0 |
| 3 | 291,481 | 332,336 | +40,855 | 639 / 0 |
| 4 | 309,554 | 367,056 | +57,502 | 654 / 0 |
| 5 | 327,567 | 401,776 | +74,209 | 669 / 0 |

Each extra copy takes up space without adding independent evidence. A fixed window also pushes older records out. These six settings reuse the same streams. The totals measure serialized JSON. Production error rates, token costs and end-to-end latency still need separate measurement.

## Reproduce locally

Run these from this folder with Node.js 26. The first command prints the table. [Budget](../data/budget.csv), [per-case results](../data/replays.csv) and [window sweep](../data/windows.csv) are included.

```sh
node budget.mjs
node measure.mjs --all
node windows.mjs
node --test
node verify.mjs synthetic/plan.json synthetic/returned.json 19
node verify.mjs synthetic/plan.json synthetic/swap.json 19
```

The last two commands should yield `ok` and `mismatch`. Plans contain `[slot, required ID, origin]` rows. Replies use `[slot, ID, source, status, expiry]`. Use UTF-8 JSON arrays, NFC identifiers, `ok` or `failed` and nonnegative safe integer times. Expiry is exclusive. Exit 0 means a match, 1 means review, 2 means invalid input. Check the original roster and source identities independently.

My favorite failure case is in [history.test.mjs](history.test.mjs). Label the first failure as progress and even the receipt policy misses it. Keep your originals. The Chinese offline replay in `index.html` also lets you mute reports and swap two receipts. It simulates time and sends nothing.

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
