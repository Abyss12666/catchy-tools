from math import isfinite as _isfinite


def _index(rows):
    if type(rows) is not list or not rows:
        return None
    result = {}
    for row in rows:
        if type(row) is not dict:
            return None
        path = row.get('path')
        status = row.get('status')
        digest = row.get('digest')
        if type(path) is not str or not path or path in result:
            return None
        if type(status) is not int or status != 200:
            return None
        if type(digest) is not str or not digest:
            return None
        result[path] = row
    return result


def _same_json(left, right):
    # Iterative descent keeps the comparison independent of recursion limits.
    pending = [(left, right)]
    active = set()
    leave = object()
    while pending:
        a, b = pending.pop()
        if a is leave:
            active.remove(b)
            continue
        kind = type(a)
        if kind is not type(b):
            return False
        if kind is dict or kind is list:
            pair = (id(a), id(b))
            if pair in active or len(a) != len(b):
                return False
            active.add(pair)
            pending.append((leave, pair))
            if kind is list:
                pending.extend(zip(a, b))
            else:
                if any(type(k) is not str for k in a):
                    return False
                if any(type(k) is not str for k in b) or a.keys() != b.keys():
                    return False
                pending.extend((v, b[k]) for k, v in a.items())
        elif kind is float:
            if not _isfinite(a) or a != b:
                return False
        elif a is not None and (kind not in (str, bool, int) or a != b):
            return False
    return True


def accepted(expected, observed) -> bool:
    left = _index(expected)
    right = _index(observed)
    return (left is not None and right is not None
            and left.keys() == right.keys()
            and all(_same_json(row, right[path]) for path, row in left.items()))
