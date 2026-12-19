def accepted(expected, observed) -> bool:
    from math import copysign, isfinite

    if type(expected) is not list or type(observed) is not list:
        return False
    if not expected or len(expected) != len(observed):
        return False

    # Each observed path must consume one distinct expected row.
    remaining = {}
    for row in expected:
        if type(row) is not dict:
            return False
        path, status, digest = row.get('path'), row.get('status'), row.get('digest')
        if type(path) is not str or not path or path in remaining:
            return False
        if type(status) is not int or status != 200:
            return False
        if type(digest) is not str or not digest:
            return False
        remaining[path] = row

    for row in observed:
        if type(row) is not dict or type(row.get('path')) is not str:
            return False
        match = remaining.pop(row['path'], None)
        if match is None:
            return False

        # Exact type and value equality also enforces the schema on observed.
        pending = [(match, row)]
        while pending:
            left, right = pending.pop()
            kind = type(left)
            if kind is not type(right):
                return False
            if kind is dict:
                if left.keys() != right.keys():
                    return False
                for key in left:
                    if type(key) is not str:
                        return False
                    pending.append((left[key], right[key]))
            elif kind is list:
                if len(left) != len(right):
                    return False
                pending.extend(zip(left, right))
            elif kind is float:
                if not isfinite(left) or left != right:
                    return False
                if left == 0 and copysign(1, left) != copysign(1, right):
                    return False
            elif kind not in (str, int, bool, type(None)) or left != right:
                return False
    return not remaining
