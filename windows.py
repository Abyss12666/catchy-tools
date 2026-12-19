"""Repeat the deadline calculation with 12 starting points, not 12 new samples."""
from pathlib import Path
import csv
import argparse
from queue_gain import simulate, totals


def windows(deadline_ms=500):
    path = Path(__file__).with_name('pairs.csv')
    totals(path)
    with path.open(encoding='ascii') as stream:
        rows = list(csv.DictReader(stream))
    unit = 1_000_000
    for mode, gap, pickup in [('backlog', 0, 0), ('sparse', 80, 0), ('pickup', 0, 100)]:
        arrivals = [i * gap * unit for i in range(len(rows))]
        for start in range(len(rows)):
            run = rows[start:] + rows[:start]
            counts = []
            for field in ('full_ns', 'reuse_ns'):
                costs = [int(row[field]) for row in run]
                finished = simulate(arrivals, costs, deadline_ms * unit, pickup * unit)
                counts.append(sum(int(row['full_approved']) for row in run[:len(finished)]))
            yield mode, start + 1, *counts


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('milliseconds', nargs='?', type=int, default=500)
    args = parser.parse_args()
    if args.milliseconds < 0:
        parser.error('negative deadline')
    for name, start, old, new in windows(args.milliseconds):
        print(f'{name:8} start={start:2} | {old:3} -> {new:3} | {new-old:+d}')
