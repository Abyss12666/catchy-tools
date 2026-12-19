"""Score sealed single-choice forecasts offline. Standard library only."""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABELS = {'goal': ('reproduce', 'diagnose', 'compare', 'explain'),
          'next': ('script', 'trace', 'chart', 'demo')}
FIELDS = ('goal', 'next', 'both')


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError('Duplicate JSON key')
    return dict(pairs)


def load(path):
    return json.loads(Path(path).read_bytes(), object_pairs_hook=unique)


def index(rows, fields):
    if not isinstance(rows, list) or not rows:
        raise ValueError('Expected a non-empty array')
    table = {}
    for row in rows:
        if (not isinstance(row, dict) or set(row) != set(fields)
                or any(not isinstance(v, str) or not v.strip() for v in row.values())):
            raise ValueError('Required string fields: ' + ', '.join(fields))
        if row['id'] in table:
            raise ValueError('Duplicate ID')
        for key, allowed in LABELS.items():
            if key in row and row[key] not in allowed:
                raise ValueError('Unknown ' + key)
        table[row['id']] = row
    return table


def value(row, field):
    return (row['goal'], row['next']) if field == 'both' else row[field]


def score(cases, truth, predictions):
    test = index(cases, ['id', 'wish', 'context'])
    labels = index(truth, ['id', 'goal', 'next', 'followup'])
    pred = index(predictions, ['id', 'goal', 'next', 'idea'])
    if not test.keys() == labels.keys() == pred.keys():
        raise ValueError('ID sets differ')
    hits, ceiling, misses = {}, {}, {}
    for field in FIELDS:
        votes = defaultdict(Counter)
        misses[field] = []
        for uid, row in test.items():
            target = value(labels[uid], field)
            votes[row['wish']][target] += 1
            if target != value(pred[uid], field):
                misses[field].append(uid)
        hits[field] = len(test) - len(misses[field])
        ceiling[field] = sum(max(group.values()) for group in votes.values())
    return dict(n=len(test), hits=hits, wish_ceiling=ceiling, misses=misses)


def compare(cases, truth, a, b):
    first, second = (score(cases, truth, rows) for rows in (a, b))
    by_id = {row['id']: row for row in a}
    by_wish = {}
    for item in cases:
        row = by_id[item['id']]
        answers = (row['goal'], row['next'], row['idea'])
        if by_wish.setdefault(item['wish'], answers) != answers:
            raise ValueError('Wish-only forecasts must be identical for identical wishes')
    changes = {}
    for field in FIELDS:
        old, new = (set(r['misses'][field]) for r in (first, second))
        changes[field] = dict(gain=sorted(old - new), loss=sorted(new - old))
    return dict(wish=first, context=second, flips=changes)


def carry(history, scope):
    """One chronological observation per distinct task. Only suggest a format."""
    accepted = []
    for area, fmt, answer in history:
        if fmt not in LABELS['next'] or (answer is not None and type(answer) is not bool):
            raise ValueError('Invalid format or feedback')
        if area != scope or answer is None:
            continue
        if answer:
            accepted.append(fmt)
        else:
            accepted.clear()
    if len(accepted) >= 2 and accepted[-1] == accepted[-2]:
        return accepted[-1]
    return None


def feedback_test():
    # Ordered synthetic probes. Each target is revealed after the prediction.
    rows = [('docs', 'demo', True), ('docs', 'demo', True), ('docs', 'demo', True),
            ('ci', 'trace', True), ('ci', 'trace', True), ('docs', 'demo', True),
            ('docs', 'demo', False), ('docs', 'chart', True), ('docs', 'chart', True),
            ('ci', 'trace', None), ('ci', 'script', True), ('ci', 'script', True)]
    stats = {k: dict(right=0, wrong=0, missed=0, withheld=0, unknown=0)
             for k in ('recent', 'scoped', 'same_area')}
    recent = None
    areas = {}
    for i, (scope, fmt, answer) in enumerate(rows):
        for policy, guess in [('recent', recent), ('same_area', areas.get(scope)),
                              ('scoped', carry(rows[:i], scope))]:
            if answer is None:
                cat = 'unknown'
            elif guess is None:
                cat = 'missed' if answer else 'withheld'
            elif not answer:
                # A rejection only tells us about the rejected option.
                cat = 'wrong' if guess == fmt else 'unknown'
            else:
                cat = 'right' if guess == fmt else 'wrong'
            stats[policy][cat] += 1
        if answer:
            recent = fmt
            areas[scope] = fmt
    return stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cases', type=Path, default=HERE / 'cases.json')
    parser.add_argument('--truth', type=Path, default=HERE / 'truth.json')
    parser.add_argument('--predictions', type=Path)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    if not args.predictions and (args.cases != HERE / 'cases.json' or args.truth != HERE / 'truth.json'):
        parser.error('Supply --predictions with a custom dataset')
    try:
        c, t = load(args.cases), load(args.truth)
        if args.predictions:
            print(json.dumps(score(c, t, load(args.predictions)), indent=2))
            return
        result = compare(c, t, load(HERE / 'wish.json'), load(HERE / 'context.json'))
        if result != load(HERE / 'results.json'):
            raise ValueError('Replay differs from recorded results')
        if args.json:
            print(json.dumps(result, indent=2))
            return
        print('Synthetic tasks:', len(c))
        print('metric      wish  context  gained  lost  wish-only ceiling')
        for key in FIELDS:
            print(f"{key:10} {result['wish']['hits'][key]:5} {result['context']['hits'][key]:8} "
                  f"{len(result['flips'][key]['gain']):7} {len(result['flips'][key]['loss']):5} "
                  f"{result['wish']['wish_ceiling'][key]:18}")
        print('Preference probes:', json.dumps(feedback_test()))
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
