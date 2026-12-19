"""Run a frozen release check. No network or model API required."""
from copy import deepcopy
from importlib import import_module
import json


def rows():
    return [{'path': p, 'status': 200, 'digest': d,
             'meta': {'active': True, 'langs': ['zh', 'en'], 'edition': 52}}
            for p, d in zip(('/', '/guide/', '/guide/index.html'), ('a', 'b', 'b'))]


def cases():
    ref = rows()
    yield 'same', ref, rows(), True
    yield 'reordered', ref, rows()[::-1], True
    yield 'keys', ref, [dict(reversed(list(x.items()))) for x in rows()], True
    yield 'simple', [dict(path='/', status=200, digest='x')], [dict(digest='x', path='/', status=200)], True
    for label, key, val in [('stale', 'digest', 'old'), ('not-found', 'status', 404),
                            ('status-type', 'status', 200.0), ('path', 'path', '/copy/')]:
        got = rows()
        got[0][key] = val
        yield label, ref, got, False
    for label, key, val in [('bool', 'active', 1), ('int', 'edition', 52.0),
                            ('array', 'langs', ['en', 'zh'])]:
        got = rows()
        got[0]['meta'][key] = val
        yield label, ref, got, False
    got = rows()
    got[0]['digest'], got[1]['digest'] = got[1]['digest'], got[0]['digest']
    yield 'swapped', ref, got, False
    yield 'missing', ref, rows()[:-1], False
    yield 'repeated', ref, rows() + rows()[0:1], False
    dup = rows() + rows()[0:1]
    yield 'duplicate-both', dup, deepcopy(dup), False
    invalid = rows()
    invalid[0]['status'] = 503
    yield 'error-both', invalid, deepcopy(invalid), False


def score(check):
    verdict = {}
    for name, ref, got, want in cases():
        try:
            actual = check(deepcopy(ref), deepcopy(got))
            verdict[name] = ('ok' if actual is want else 'invalid' if type(actual) is not bool
                             else 'miss' if actual else 'false-alarm')
        except Exception:
            verdict[name] = 'exception'
    return dict(correct=list(verdict.values()).count('ok'), total=len(verdict), results=verdict)


if __name__ == '__main__':
    print(json.dumps({n: score(import_module(n).accepted) for n in ('a', 'b')}, indent=2))
