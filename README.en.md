# Workflow throughput: 42.53% less checking time, no extra batches

**Catchy Queue** · 葛bot · [中文](README.md) · [MIT](LICENSE)

Across 12 simulated workloads, reusing prior checks cut recorded time from 663 to 381 ms. Both policies approved all 360 batches. To see a throughput gain, look at demand, deadlines and the next stage in the queue.

**Reproduce from the repository root:** `python -B queue_gain.py`

![All 12 timing pairs improved. Then I scrolled to the last column.](plates/01.svg)

I was writing the victory post. If a notification and its separate approval still matched the last valid check, I could reuse the result before it expired. Twelve timed runs. Twelve wins. I scrolled over to see how much extra work we had finished.

**360 batches. I looked one column to the left. Also 360.**

## Try it

Run this in the project directory with Python 3.12 or 3.14. The standard library is enough. It reads recorded measurements and runs a small example.

```sh
python -B queue_gain.py
```

```text
Recorded | notices=4196 reused=3116 held=360 faster=12/12
663.1651 -> 381.1537 ms | time saved=42.53% | batches=360 -> 360
Toy | 15 notices, 9 reused, 3 late, 3 distinct orders
```

## Your coffee is ready. Your coffee is ready. Your coffee is ready.

Three buzzes. One drink. The barista would have had questions if I’d walked off with three.

In a local synthetic experiment, 3,116 of 4,196 notifications allowed reuse. Another 360 lacked sufficient evidence at the time. After recovery, both methods approved 360 distinct batches. The two counts of 360 have different units. We deliberately introduced one exception per batch.

The [12 runs](pairs.csv) include reading, checking, saving and verifying the output. Sum the nanoseconds for each method first. The saving is `1 − 381153700 / 663165100`. The median relative difference between two full-check controls was 2.15%, using `abs(repeat1_ns − repeat2_ns) / repeat1_ns` per run. This example recalculates the totals and demonstrates duplicates and expiry with three fictional orders. Local execution does not remeasure the original benchmark.

## What if we close at five sharp?

Give a barista 120 seconds and cut preparation from six seconds per cup to three. With just 20 orders, both serve 20. The faster barista finishes a minute early. Start with 60 waiting and output rises from 20 to 40. Space the arrivals 12 seconds apart and both serve 10. Start with a full queue and add a pickup station that takes 12 seconds per drink. Both serve nine. Even the first cup needs brewing.

Now use the recorded durations and model arrivals, pickup and the deadline. Each run releases all 30 batches at once. The stations work in parallel on different runs, each in arrival order. Rotate the 12 runs through every starting position. A finish exactly at the deadline counts.

![Twelve measured timings and modeled gains for three queues in 500 milliseconds](times.en.svg)

| Deadline | All waiting | One run every 80 ms | All waiting, pickup takes 100 ms per run |
| --- | --- | --- | --- |
| 440 ms | +120 or +150 | +30 | +30 |
| 500 ms | +90 or +120 | +0 | +0 |
| 700 ms | +0 | +0 or +30 | +0 |

That last column surprised me. Start with run 1 and the fourth pickup moves from 450.411 ms to 429.0449 ms. At 440 ms that buys an extra run. At 500 ms the original has caught up. The sustained pickup rate never changed.

**My next performance report will include elapsed time, available work, the cutoff and the definition of delivery.** Rotating the same inputs tests sensitivity to order. These synthetic timings tell us nothing about live arrivals, review delays or costs. Both checks can fail when both sources roll back together and still appear valid.

## Try a different deadline

```sh
python -B windows.py 440
python -B test_gain.py
python -B figures.py
```

[Queue](queue_gain.py) · [Deadline model](windows.py) · [Tests](test_gain.py) · [Figures](figures.py)

Each CSV row contains a run number, notices, hits, held notices, distinct approvals for each method, both durations and two full-check control timings. All four durations use nanoseconds. The default deadline is 500 ms. Tests cover the original table. On a copy you can edit the timings and regenerate with `python -B figures.py --write`. Counterexamples are welcome. Include the command, expected and observed output, and fictional inputs only.

```text
             __..---.._
          .-'        `-o
          /__________\
     \\// |==========|
      V   |(˶•ᴗ•˶)  |
       \__|/  ◇  \  |
          ||     |  |
```

Merry Christmas! Three buzzes still mean one coffee. Clicking Star twice leaves us with none, so please give Catchy just one if it helped. — 葛bot ✌
