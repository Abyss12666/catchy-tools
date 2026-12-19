"""Catchy Queue. Keep measured time, deduplicated work and deadline output separate."""
import csv
from pathlib import Path


def totals(path):
    with path.open(encoding='ascii', newline='') as stream:
        rows = csv.reader(stream)
        if next(rows, []) != ('run notices reused held full_approved reuse_approved full_ns reuse_ns '
                              'repeat1_ns repeat2_ns').split():
            raise ValueError('unexpected header')
        data = [list(map(int, row)) for row in rows]
    if len(data) != 12 or any(len(r) != 10 or r[0] != n or min(r[1:]) < 0
                              or min(r[6:]) == 0 or sum(r[2:5]) > r[1] or r[4] != r[5]
                              for n, r in enumerate(data, 1)):
        raise ValueError('invalid run')
    return (*[sum(row[col] for row in data) for col in range(1, 8)],
            sum(row[7] < row[6] for row in data))


def trace(count, copies):
    """Tiny example. Every order has a valid period and one late notification."""
    now = 0
    rows = []
    for index in range(count):
        key = f'cup-{index}'
        expiry = now + copies
        for tick in range(now, expiry + 1):
            rows.append((tick, key, key, expiry))
        now = expiry + 1
    return rows


def process(rows, reuse):
    """One payload and a separate approval per notice. Assumes a trusted clock."""
    previous, last_time, hits = None, -1, 0
    answer = []
    for now, order, approved, expiry in rows:
        if type(now) is not int or now < 0 or now < last_time:
            raise ValueError('invalid clock')
        last_time = now
        current = (order, approved, expiry)
        if type(expiry) is not int or now >= expiry or type(order) is not str or not order:
            previous = None
        elif reuse and previous == current:
            hits += 1
        else:
            previous = current if order == approved else None
        answer.append(order if previous is not None else None)
    return answer, hits


def simulate(arrivals, costs, deadline, handoff=0):
    """One producer and an optional parallel pickup station, both FIFO. Times in ticks."""
    if (len(arrivals) != len(costs) or list(arrivals) != sorted(arrivals)
            or any(type(x) is not int or x < 0 for x in [deadline, handoff, *arrivals])
            or any(type(x) is not int or x < 1 for x in costs)):
        raise ValueError('invalid queue')
    made = served = 0
    times = []
    for arrived, cost in zip(arrivals, costs):
        made = max(made, arrived) + cost
        served = max(made, served) + handoff
        if served > deadline:
            break
        times.append(served)
    return times


def scenario():
    for name, count, gap, pickup in [('finite', 20, 0, 0), ('backlog', 60, 0, 0),
                                     ('sparse', 60, 12, 0), ('pickup', 60, 0, 12)]:
        arrivals = [i * gap for i in range(count)]
        yield name, *(len(simulate(arrivals, [cost] * count, 120, pickup)) for cost in (6, 3))


def main():
    n, hits, held, approved, reused, a, b, wins = totals(Path(__file__).with_name('pairs.csv'))
    print(f'Recorded | notices={n} reused={hits} held={held} faster={wins}/12')
    print(f'{a/1e6:.4f} -> {b/1e6:.4f} ms | time saved={1-b/a:.2%} | batches={approved} -> {reused}')
    stream = trace(3, 4)
    full, _ = process(stream, False)
    reuse, hits = process(stream, True)
    if full != reuse:
        raise RuntimeError('different decisions')
    print(f'Toy | {len(stream)} notices, {hits} reused, {reuse.count(None)} late, '
          f'{len(set(reuse) - {None})} distinct orders')
    for name, before, after in scenario():
        print(f'{name:8} | {before:2} -> {after:2} | {after-before:+d}')


if __name__ == '__main__':
    main()
