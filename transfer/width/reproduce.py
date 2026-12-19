"""Re-evaluate the submitted programs, not the agents. CPython 3.14, stdlib."""
import argparse
import csv
import hashlib
import io
import json
import runpy
import sys
import unicodedata
from collect_cases import ROOT, SOURCES, collect


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read(name):
    return json.loads((ROOT / name).read_bytes())


def score(fn, text):
    try:
        value = fn(text)
    except Exception:
        return 'ERROR'
    return value if type(value) is int else 'TYPE'


def compare(previous, current):
    check(previous.keys() == current.keys(), 'Mismatched test IDs')
    return (sum(current[k] and not previous[k] for k in previous),
            sum(previous[k] and not current[k] for k in previous))


def replay(rows):
    by_project = {p: [] for p in SOURCES}
    for key, text, expected in rows:
        by_project[key.split(':')[0]].append((key, text, expected))
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['phase', 'round', 'submission', 'source_line', 'expected', 'returned', 'match'])
    result = {'rounds': [], 'changes': []}
    last = None
    for i, project in enumerate(list(SOURCES)[:-1], 1):
        record = dict(project=project, n=len(by_project[project]), new=[], hold=[])
        for name in (['seed'] if i == 1 else [a+str(i) for a in 'abc']):
            fn = runpy.run_path(str(ROOT / (name+'.py')))['width']
            for phase, source in [('new', project), ('hold', 'rust')]:
                hits = {}
                for key, text, expected in by_project[source]:
                    value = score(fn, text)
                    hits[key] = value == expected
                    writer.writerow([phase, i, name, key, expected, value, int(hits[key])])
                record[phase].append(sum(hits.values()))
        # Last submission is always the seed or C.
        if last is not None:
            result['changes'].append(compare(last, hits))
        last = hits
        result['rounds'].append(record)
    result['hold_n'] = len(last)
    return out.getvalue(), result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--upstream', action='store_true', help='also download and parse the five pinned sources')
    parser.add_argument('--write', action='store_true', help='regenerate results instead of checking them')
    args = parser.parse_args()
    check(sys.version_info[:2] == (3, 14) and unicodedata.unidata_version == '16.0.0', 'Run on Python 3.14 / Unicode 16.0')
    for manifest in ('freeze.json', 'programs.json'):
        for name, digest in read(manifest).items():
            check(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name)
    rows = read('rows.json')
    check(len(rows) == len(set(r[1] for r in rows)) == len(set(r[0] for r in rows)) == 650, 'unique inputs and IDs')
    if args.upstream:
        found, duplicates = collect()
        check(json.loads(json.dumps(found)) == rows, 'source mismatch')
        check(json.loads(json.dumps(duplicates)) == read('duplicates.json'), 'exclusion mismatch')
    csv_text, result = replay(rows)
    for name, text in [('results.csv', csv_text), ('summary.json', json.dumps(result, indent=2)+'\n')]:
        if args.write:
            (ROOT / name).write_bytes(text.encode())
        else:
            check((ROOT / name).read_bytes() == text.encode(), 'diff: ' + name)
    print(result)


if __name__ == '__main__':
    main()
