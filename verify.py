"""Offline verification for the Catchy Tools examples and recorded test inventory."""
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'suite-check'))
from suite_check import compare, read

FILES = {
    'receipt-lab': ['test.mjs', 'history.test.mjs', 'properties.test.mjs', 'edge.test.mjs'],
    'median-witness': ['test_witness.py'],
    'suite-check': ['test_suite_check.py'],
}


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def capture(folder, command):
    try:
        proc = subprocess.run(command, cwd=ROOT / folder, capture_output=True, timeout=60,
                              env={**os.environ, 'NO_COLOR': '1'})
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise SystemExit(f'{folder}: {type(exc).__name__}. Check Python and Node.js.') from exc
    require(proc.returncode == 0, f'{folder} failed. Run the tests in that folder for details.')
    return (proc.stdout + proc.stderr).decode('utf8')


def verify_suite(key, files, plan):
    fingerprint = hashlib.sha256()
    for f in files:
        data = (ROOT / key / f).read_bytes()
        fingerprint.update(f.encode() + b'\0' + hashlib.sha256(data).digest())
    if key == 'receipt-lab':
        output = capture(key, ['node', '--test', '--test-reporter=tap'])
        require(not re.search(r'^not ok |^ok \d+ - .*# (?:SKIP|TODO)\b|^# (?:skipped|todo) [1-9]', output, re.M | re.I), 'Incomplete TAP run')
        names = re.findall(r'^ok \d+ - (.+?)\s*$', output, re.M)
        for field in ('tests', 'pass', 'fail', 'cancelled', 'skipped', 'todo'):
            expected = len(names) if field in ('tests', 'pass') else 0
            counts = re.findall(r'^# ' + field + r' (\d+)\s*$', output, re.M)
            require(counts == [str(expected)], 'Incomplete TAP totals: ' + field)
    else:
        output = capture(key, [sys.executable, '-B', '-I', '-S', '-X', 'utf8', files[0], '-v'])
        names = re.findall(r'^test_\w+ \(__main__\.(\w+\.test_\w+)\) \.\.\. ok\s*$', output, re.M)
        require(f'Ran {len(names)} tests in ' in output, 'Incomplete unittest run')
    actual = dict(scope=key, source=fingerprint.hexdigest(), tests=[[n, 'pass'] for n in names])
    verdict = compare(plan, actual)
    require(verdict['verdict'] == 'match', f'{key} {verdict}')
    print(f'{key} | {len(names)} passed | roster and test sources match')
    return len(names)


def exact_review(review, name, replacement):
    return review == dict(verdict='review', missing=[name], extra=['new'] if replacement else [],
                          incomplete=[], changed=[])


def check_positions():
    detected = 0
    for n in (5, 6, 7, 9, 13, 16):
        names = [f'case-{i}' for i in range(n)]
        plan = dict(scope='example', source=hashlib.sha256(b'example').hexdigest(), tests=names)
        good = [[name, 'pass'] for name in names]
        require(compare(plan, dict(plan, tests=good[::-1]))['verdict'] == 'match', 'Rejected reorder')
        for pos in range(n):
            without = good[:pos] + good[pos+1:]
            changed = good[:pos] + [['new', 'pass']] + good[pos+1:]
            for replacement, records in ((False, without), (True, changed)):
                review = compare(plan, dict(plan, tests=records))
                require(exact_review(review, names[pos], replacement), 'Wrong verdict or test IDs')
                detected += 1
            try:
                compare(plan, dict(plan, tests=good+[good[pos]]))
            except ValueError as exc:
                require(str(exc) == 'duplicate test ID', 'Unexpected rejection')
                detected += 1
    require(detected == 168, 'Position check failed')
    print('168 changes caught | 6 reorders accepted')


def main():
    plans = read(ROOT / 'data' / 'expected.json')
    require(set(plans) == set(FILES), 'Unknown suite inventory')
    total = sum(verify_suite(k, files, plans[k]) for k, files in FILES.items())
    require(total == 31, 'Unexpected suite size')
    print(f'{total} tests verified')
    check_positions()
    replay = json.loads(capture('receipt-lab', ['node', 'measure.mjs', '--all']))
    rows = replay['matrix']
    bad = sum(x['expected'] != 'ok' for x in rows)
    escaped = sum(x['expected'] != 'ok' and x['tail'] == 'ok' for x in rows)
    require((len(rows), bad, escaped) == (992, 744, 654), 'Unexpected fixture distribution')
    require(all(x['expected'] == x['receipts'] == x['full'] for x in rows), 'Unexpected audit result')
    print(f'{len(rows)} replays | {bad} abnormal | last eight missed {escaped} | receipts missed 0')
    with (ROOT / 'data/replays.csv').open(encoding='utf8', newline='') as stream:
        require(list(csv.DictReader(stream)) == [{k: str(v) for k, v in x.items()} for x in rows],
                'Published rows differ from replay')
    sizes = {a['policy']: a['bytes'] for a in replay['stats']}
    require(sizes == dict(full=1489336, tail=170674, receipts=228176), 'Unexpected byte counts')
    print('JSON bytes', sizes)
    print(capture('.', [sys.executable, '-B', '-I', '-S', 'counterexample.py']).strip())


if __name__ == '__main__':
    main()

