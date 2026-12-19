"""Compare output formats on cases where both forecasts got the goal right."""
import argparse
import json
from pathlib import Path

from blind import expand
from foresight import HERE, compare, load


def compare_formats(cases, truth, wish, context):
    report = compare(cases, truth, wish, context)
    a, b = (report[arm]['misses'] for arm in ('wish', 'context'))
    ids = {row['id'] for row in cases}
    matched = ids.difference(a['goal'], b['goal'])
    left = matched.difference(a['next'])
    right = matched.difference(b['next'])
    return {
        'total': len(ids), 'matched': len(matched),
        'wish': len(left), 'context': len(right),
        'both': sorted(left & right), 'neither': sorted(matched - left - right),
        'wish_only': sorted(left - right), 'context_only': sorted(right - left),
        'excluded': sorted(ids - matched),
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('cases', 'truth', 'wish', 'context'):
        default = HERE / (name + '.json') if name in ('cases', 'truth') else None
        parser.add_argument('--' + name, type=Path, default=default)
    parser.add_argument('--blind', action='store_true',
                        help='Inputs use masked IDs from blind.py prepare')
    inputs = vars(parser.parse_args())
    masked = inputs.pop('blind')
    if masked and (inputs['wish'] is None or inputs['context'] is None):
        parser.error('--blind requires both --wish and --context reply files')
    try:
        data = {k: load(path or HERE / (k + '.json')) for k, path in inputs.items()}
        if masked:
            for arm in ('wish', 'context'):
                data[arm] = expand(data['cases'], arm, data[arm])
        print(json.dumps(compare_formats(**data), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
