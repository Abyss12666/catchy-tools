"""Aggregate private, manually verified records. No data leaves this computer."""
import argparse
import json
from pathlib import Path


def report(records):
    if not isinstance(records, list):
        raise ValueError('expected a JSON array')
    result = {k: dict(accepted=0, rework=0, pending=0, revisions=0)
              for k in ('ask', 'draft')}
    seen = set()
    for r in records:
        if not isinstance(r, dict) or not all(isinstance(r.get(k), str) and r[k].strip()
                                              for k in ('id', 'arm', 'evidence')):
            raise ValueError('missing id, arm or evidence')
        if r['id'] in seen or r['arm'] not in result:
            raise ValueError('duplicate ID or unknown arm')
        seen.add(r['id'])
        arm = result[r['arm']]
        label = r.get('result', 'pending')
        if label == 'pending':
            if 'feedback' in r or 'revisions' in r:
                raise ValueError('pending entry has outcome fields')
        else:
            if label not in ('accepted', 'rework') or not isinstance(r.get('feedback'), str) or not r['feedback'].strip():
                raise ValueError('need a result and a feedback reference')
            revisions = r.get('revisions')
            if type(revisions) is not int or revisions < 0 or (revisions == 0) != (label == 'accepted'):
                raise ValueError('inconsistent revision count')
            arm['revisions'] += revisions
        arm[label] += 1
    for arm in result.values():
        n = arm['accepted'] + arm['rework']
        arm['first_pass_rate'] = arm['accepted'] / n if n else None
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('records', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(report(json.loads(args.records.read_bytes())), indent=2))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
