"""Catchy Suite Check. Compare an approved test roster with one observed run."""
import json
import re
import sys
from pathlib import Path


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError('duplicate key')
    return data


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'), object_pairs_hook=unique)


def field(value):
    if type(value) is not str or not value or value.strip() != value or not value.isprintable():
        raise ValueError('invalid label')
    return value


def collect(data, observed):
    if type(data) is not dict or set(data) != {'scope', 'source', 'tests'}:
        raise ValueError('invalid structure')
    field(data['scope'])
    if not re.fullmatch('[a-f0-9]{64}', field(data['source'])):
        raise ValueError('invalid digest')
    tests = data['tests']
    if type(tests) is not list or not tests:
        raise ValueError('empty suite')
    out = {}
    for row in tests:
        if observed:
            if type(row) is not list or len(row) != 2 or row[1] not in ('pass','fail','error','skip'):
                raise ValueError('invalid result')
            name, status = row
        else:
            name, status = row, 'pass'
        if field(name) in out:
            raise ValueError('duplicate test ID')
        out[name] = status
    return out


def compare(plan, actual):
    required, seen = collect(plan, False), collect(actual, True)
    issues = dict(changed=[k for k in ('scope','source') if plan[k] != actual[k]],
                  missing=sorted(required.keys() - seen.keys()),
                  extra=sorted(seen.keys() - required.keys()),
                  incomplete=sorted(k for k,v in seen.items() if v != 'pass'))
    return dict(verdict='review' if any(issues.values()) else 'match', **issues)


def main(args):
    try:
        baseline, actual = args
        result = compare(read(baseline), read(actual))
    except (OSError, ValueError, RecursionError) as error:
        print(json.dumps(dict(verdict='invalid', error=type(error).__name__)))
        return 2
    print(json.dumps(result))
    return int(result['verdict'] != 'match')


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
