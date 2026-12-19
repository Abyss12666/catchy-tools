"""Exploratory probe after reviewing both submissions. No reference label."""
import json
import a
import b
from replay import rows


def signed_zero():
    left, right = rows(), rows()
    left[0]['meta']['offset'] = 0.0
    right[0]['meta']['offset'] = -0.0
    return {arm.__name__: arm.accepted(left, right) for arm in (a, b)}


if __name__ == '__main__':
    print(json.dumps(signed_zero()))
