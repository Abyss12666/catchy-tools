"""Generate evaluator inputs, score masked replies or tally local blind picks."""
import argparse
import json
from pathlib import Path
import random

from foresight import HERE, load, index, score


def prepare(cases, arm):
    if arm not in ('wish', 'context'):
        raise ValueError('Invalid arm')
    groups = {}
    for row in index(cases, ['id', 'wish', 'context']).values():
        groups.setdefault(row['wish' if arm == 'wish' else 'id'], []).append(row)
    groups = list(groups.values())
    random.Random(948).shuffle(groups)
    inputs, mapping = [], {}
    for i, group in enumerate(groups, 1):
        uid = f't{i:02d}'
        query = dict(id=uid, wish=group[0]['wish'])
        if arm == 'context':
            query['context'] = group[0]['context']
        inputs.append(query)
        mapping[uid] = [row['id'] for row in group]
    return inputs, mapping


def expand(cases, arm, replies):
    mapping = prepare(cases, arm)[1]
    pred = index(replies, ['id', 'goal', 'next', 'idea'])
    if pred.keys() != mapping.keys():
        raise ValueError('Missing or extra predictions')
    rows = {i: dict(pred[uid], id=i) for uid, ids in mapping.items() for i in ids}
    return [rows[row['id']] for row in cases]


def tally(votes):
    ids = {r['id'] for r in load(HERE / 'cases.json')}
    names = {'a': 'wish', 'b': 'context', 'neither': 'neither'}
    counts = dict.fromkeys(names.values(), 0)
    if not isinstance(votes, list) or not votes:
        raise ValueError('Expected non-empty votes array')
    for row in votes:
        if (not isinstance(row, dict) or set(row) != {'id', 'choice', 'order'}
                or row['order'] not in (['a', 'b'], ['b', 'a'])
                or not isinstance(row['id'], str) or row['id'] not in ids
                or not isinstance(row['choice'], str) or row['choice'] not in names):
            raise ValueError('Invalid or duplicated vote')
        ids.remove(row['id'])
        counts[names[row['choice']]] += 1
    return counts


def split_votes(votes):
    """Keep the revealed walkthrough out of the other preference counts."""
    total = tally(votes)
    sample = [row for row in votes if row['id'] == 'c09']
    example = tally(sample) if sample else dict.fromkeys(total, 0)
    other = {k: v - example[k] for k, v in total.items()}
    return {'example': example, 'other': other}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest='cmd', required=True)
    votes = cmd.add_parser('votes')
    votes.add_argument('file', type=Path)
    votes.add_argument('--split', action='store_true', help='Report the c09 walkthrough separately')
    for name in ('prepare', 'score'):
        sub = cmd.add_parser(name)
        sub.add_argument('arm', choices=('wish', 'context'))
        sub.add_argument('file', type=Path)
        sub.add_argument('--cases', type=Path, default=HERE / 'cases.json')
        if name == 'score':
            sub.add_argument('--truth', type=Path, default=HERE / 'truth.json')
    args = parser.parse_args()
    try:
        if args.cmd == 'votes':
            count = split_votes if args.split else tally
            print(json.dumps(count(load(args.file))))
            return
        cases = load(args.cases)
        if args.cmd == 'prepare':
            data = prepare(cases, args.arm)[0]
            with args.file.open('x', encoding='utf8', newline='\n') as target:
                json.dump(data, target, ensure_ascii=False, indent=2)
            print(len(data), 'prompts written')
        else:
            rows = expand(cases, args.arm, load(args.file))
            print(json.dumps(score(cases, load(args.truth), rows), indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
