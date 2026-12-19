"""Use canonical JSON for whole rows, not a set of individual field values."""
from collections import Counter
import json


def equal_rows(left, right):
    """Compare lists of decoded finite JSON values, ignoring only outer order and key order.

    Rejecting invalid inputs or duplicates by business key is the caller’s job.
    This is a local comparison, not a portable signing format. -0.0 and 0.0 differ.
    """
    def counts(rows):
        return Counter(json.dumps(x, sort_keys=True, allow_nan=False) for x in rows)
    return counts(left) == counts(right)
