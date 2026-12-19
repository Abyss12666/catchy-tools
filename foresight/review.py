"""Compare two reviewers' frozen guesses against manually coded feedback."""
import argparse
import json
from pathlib import Path


METHODS = ('basic', 'walk')


def _label(value):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError('Use a nonempty label without surrounding spaces')
    return value


def _by_sample(rows, columns):
    if not isinstance(rows, list):
        raise ValueError('Expected a list of records')
    out = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != {'sample', *columns}:
            raise ValueError('Wrong record fields')
        key = _label(row['sample'])
        if key in out:
            raise ValueError('Duplicate sample: use one ID per draft')
        out[key] = row
    return out


def _labels(values):
    if not isinstance(values, list):
        raise ValueError('Expected a list of issue labels')
    codes = {_label(value) for value in values}
    if len(codes) != len(values):
        raise ValueError('Duplicate issue label')
    return codes


def compare(guesses, feedback):
    """Match only within a draft. Silence is not a rejection or a success."""
    drafts = _by_sample(guesses, METHODS)
    notes = _by_sample(feedback, ('asked', 'rejected'))
    if not drafts or not drafts.keys() >= notes.keys():
        raise ValueError('Feedback must refer to known drafts')
    result = {m: dict(matched=0, contradicted=0, unconfirmed=0,
                      abstained=0, missed_requests=0) for m in METHODS}
    pending = []
    for sample, row in drafts.items():
        for method in METHODS:
            if row[method] is not None:
                _label(row[method])
        if sample not in notes:
            pending.append(sample)
            continue
        asked = _labels(notes[sample]['asked'])
        rejected = _labels(notes[sample]['rejected'])
        if not (asked or rejected) or asked & rejected:
            raise ValueError('Feedback must be substantive and consistent')
        for method in METHODS:
            guess = row[method]
            if guess is None:
                key = 'abstained'
            elif guess in asked:
                key = 'matched'
            elif guess in rejected:
                key = 'contradicted'
            else:
                key = 'unconfirmed'
            result[method][key] += 1
            result[method]['missed_requests'] += len(asked - {guess})
    return dict(reviewed=len(notes), pending=pending, **result)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('guesses', type=Path)
    args.add_argument('feedback', type=Path)
    paths = args.parse_args()
    try:
        print(json.dumps(compare(json.loads(paths.guesses.read_bytes()),
                                 json.loads(paths.feedback.read_bytes())), indent=2))
    except (OSError, ValueError) as error:
        args.error(str(error))


if __name__ == '__main__':
    main()
