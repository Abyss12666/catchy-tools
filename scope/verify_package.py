"""Check the public package and recalculate upstream scores without network access."""
import json
import sys

from cases import root, streams, base
from collect import digest
from replay import compute


def read(name):
    return json.loads((root / name).read_bytes())


def main():
    if not __debug__:
        raise SystemExit('assertions required')
    if sys.argv[1:] not in ([], ['--live']):
        raise SystemExit('Usage: verify_package.py [--live]')
    for name, expected in read('integrity.json').items():
        assert digest((root / name).read_bytes()) == expected, name
    data = read('data.json')
    assert data['freeze'] == read('freeze.json')
    for name, raw in compute().items():
        assert (root / name).read_bytes() == raw, name
    print('OK package files, main trace and tables')
    bundle = read('upstream_cases.json')
    upstream = read('upstream.json')
    meta = read('provenance.json')['upstream_source_snapshots']
    assert set(upstream) == set(bundle)
    decisions = {d['project']: d for d in data['trace']}
    for name, item in bundle.items():
        decision = decisions[name]
        family = next(f for f, (ids, _, _) in streams.items() if name in ids)
        _, probes, tests = streams[family]
        excluded = set(probes + tests)
        assert meta[name]['sha256'] == item['source_sha256'], name
        cases = item['cases']
        saved = upstream[name]
        assert len(cases) == len(dict(cases)) == saved['extracted'] == item['extracted']
        rows = saved['rows']
        assert [pair for pair in cases if pair[0] not in excluded] == [row[:2] for row in rows]
        assert len(rows) == saved['new']
        for index, key in [(2, 'last'), (3, 'active')]:
            assert sum(row[1] != row[index] for row in rows) == saved[key], name
        if sys.argv[1:]:
            from adapters import measure
            for x, _, previous, selected in rows:
                for rule, expected in [(decision['previous'], previous), (decision['chosen'], selected)]:
                    result = base(family, x) if rule == 'Default' else measure(rule, x)
                    assert result == expected, (name, rule, x)
        print('OK', name, len(rows), saved['last'], saved['active'])


if __name__ == '__main__':
    main()
