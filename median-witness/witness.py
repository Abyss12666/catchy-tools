"""Decide a median claim with gaps. One read recovers one entire pair."""


def inspect_rows(rows, bp):
    """Each slot is (reference, candidate) or None. Use integer durations."""
    if type(bp) is not int or not 0 <= bp <= 10000:
        raise ValueError("expected basis points between 0 and 10000")
    if not isinstance(rows, (list, tuple)) or not rows:
        raise ValueError("empty or invalid roster")
    a, b = [], []
    for pair in rows:
        if pair is None:
            continue
        if (
            not isinstance(pair, (tuple, list))
            or len(pair) != 2
            or any(type(x) is not int or x < 0 for x in pair)
        ):
            raise ValueError("expected a pair of nonnegative integers or None")
        a.append(pair[0])
        b.append(pair[1])
    a.sort()
    b.sort()
    n = len(rows)
    gaps = n - len(a)
    ranks = ((n - 1) // 2, n // 2)
    # An upper extreme must dominate the sum of two finite central ranks
    # even at one basis point. Unseen rows can outrun any recovered row.
    high = 20001 * (1 + max(a[-1:] + b[-1:], default=0))
    outer = 20001 * high

    def center(values, zeros, cap):
        total = 0
        for rank in ranks:
            index = rank - zeros
            if index >= 0:
                total += values[index] if index < len(values) else cap
        return total

    def settled(k, positive):
        # Grant the best k reveals for the requested verdict, then let
        # every remaining unknown work against that verdict.
        if positive:
            x, y = center(a, gaps - k, high), center(b, k, outer)
        else:
            x, y = center(a, k, outer), center(b, gaps - k, high)
        claim = x > y and y * 10000 <= x * (10000 - bp)
        return claim == positive

    def minimum(positive):
        lo, hi = 0, gaps + 1
        while lo < hi:
            mid = (lo + hi) // 2
            if settled(mid, positive):
                hi = mid
            else:
                lo = mid + 1
        return lo if lo <= gaps else None

    prove, refute = minimum(True), minimum(False)
    status = "proved" if prove == 0 else "refuted" if refute == 0 else "open"
    result = {"status": status, "prove": prove, "refute": refute, "gaps": gaps}
    if status == "open":
        result.update(for_fill=(high, 0), against_fill=(0, high))
    return result


if __name__ == "__main__":
    print(inspect_rows([(8, 5), (8, 5), None, None], 5000))
