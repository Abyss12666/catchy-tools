"""Collect twice in fresh directories, never replacing the original evidence."""
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from adapters import measure, sources
from cases import root
from collect import collect, digest
from replay import compute


def verify_records(baseline, path):
    records = json.loads(path.read_bytes())['records']
    if records.keys() != baseline.keys():
        raise ValueError(f'{path}: interface set differs')
    for name, expected in baseline.items():
        if records[name] != expected:
            raise ValueError(f'{path}: {name} API records differ')
    total = sum(len(row['probe']) + len(row['test']) for row in records.values())
    print(f'OK {path.parent.name}: {len(records)} interfaces, {total} outputs')


def main():
    if not __debug__:
        raise SystemExit('assertions required')
    raw = (root / 'data.json').read_bytes()
    if digest(raw) != '03726d0d5da29685b731e042ef7fcb5acdb97d1092f7b7db243187b37a4979ba':
        raise ValueError('Unexpected original data.json')
    for name, table in compute().items():
        if (root / name).read_bytes() != table:
            raise ValueError(f'{name} differs')
    data = json.loads(raw)
    records = data['records']
    observed = sources()
    if observed != json.loads((root / 'sources.json').read_bytes()):
        raise ValueError(f'Runtime differs from sources.json: {observed}')
    print('Versions:', {k: v[0] for k, v in observed.items()})
    print('Decisions:', len(data['trace']), 'selected probes:', sum(len(t['seen']) for t in data['trace']))
    for arg in sys.argv[1:]:
        verify_records(records, Path(arg))
    with TemporaryDirectory(prefix='scope-') as tmp:
        for run in ('first', 'second'):
            dest = Path(tmp) / run
            collect(dest)
            verify_records(records, dest / 'data.json')
    # Additional adapter checks, separate from the locked experiment.
    for key, value, expected in [('Click', 'n', 'off'), ('Django', 'n', 'on'), ('Git', '01', 'on'),
                                 ('Timedelta', -0.5, 0), ('SQLite', -0.5, -1), ('Node', -0.5, 0),
                                 ('DuckDB', -0.5, 0)]:
        assert measure(key, value) == expected, (key, value)
    assert (root / 'data.json').read_bytes() == raw
    print('OK adapter spot checks; original data unchanged')


if __name__ == '__main__':
    main()
