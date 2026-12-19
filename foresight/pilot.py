"""Append-only local forecast and feedback CLI. Python 3.12+, standard library."""
import argparse
import json
import sqlite3
import sys
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

APP_ID = 0x50494C31  # PIL1
OUTCOMES = ('creative', 'first_draft', 'rework')
ANSWERS = ('yes', 'no', 'unknown')


class Invalid(Exception):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message):
        # argparse errors can include private free-text values.
        self.exit(2, 'Invalid arguments. See --help for syntax and allowed values.\n')


def stamp(text):
    dt = datetime.fromisoformat(text)
    if dt.tzinfo is None:
        raise ValueError('timezone required')
    return dt.astimezone(UTC).isoformat(timespec='microseconds')


def minutes(text):
    if text == 'unknown':
        return None
    value = int(text)
    if not 0 <= value < 2**63:
        raise ValueError('invalid minutes')
    return value


def arguments(argv):
    parser = Parser(allow_abbrev=False)
    parser.add_argument('--db', type=Path, required=True)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('status', allow_abbrev=False)
    reg = sub.add_parser('register', allow_abbrev=False)
    res = sub.add_parser('resolve', allow_abbrev=False)
    for cmd, fields in ((reg, ('id', 'scope', 'prediction', 'evidence')), (res, ('id', 'source'))):
        for name in fields:
            cmd.add_argument('--' + name, type=str.strip, required=True)
    reg.add_argument('--due-at', type=stamp, required=True)
    reg.add_argument('--imported-at', type=stamp, help='original registration time')
    res.add_argument('--observed-at', type=stamp, required=True)
    res.add_argument('--verdict', choices=('hit', 'miss', 'unknown'), default='unknown')
    for name in OUTCOMES:
        res.add_argument('--' + name.replace('_', '-'), choices=ANSWERS, default='unknown')
    res.add_argument('--explore-minutes', type=minutes)
    flags = [v.partition('=')[0] for v in argv if v.startswith('--')]
    if len(flags) != len(set(flags)):
        raise Invalid('Provide each option only once.')
    args = parser.parse_args(argv)
    for value in vars(args).values():
        if isinstance(value, str) and (not value or not value.isprintable()):
            raise Invalid('Expected a nonempty, single-line value.')
    return args


def check_database(db, create):
    marker = db.execute('PRAGMA application_id').fetchone()[0]
    if marker == APP_ID:
        return
    if not create or marker or db.execute('SELECT 1 FROM sqlite_schema LIMIT 1').fetchone():
        raise Invalid('Expected a dedicated pilot database.')
    db.execute('''CREATE TABLE forecast(
        id TEXT PRIMARY KEY NOT NULL, scope TEXT NOT NULL, prediction TEXT NOT NULL,
        evidence TEXT NOT NULL, registered_at TEXT NOT NULL, due_at TEXT NOT NULL,
        entered_at TEXT NOT NULL, cohort TEXT NOT NULL)''')
    db.execute('''CREATE TABLE feedback(
        id TEXT PRIMARY KEY NOT NULL REFERENCES forecast(id), source TEXT NOT NULL,
        observed_at TEXT NOT NULL, resolved_at TEXT NOT NULL, verdict TEXT NOT NULL,
        creative TEXT NOT NULL, first_draft TEXT NOT NULL, rework TEXT NOT NULL,
        explore_minutes INTEGER)''')
    db.execute(f'PRAGMA application_id = {APP_ID}')


def register(db, args, now):
    start = args.imported_at or now
    if start > now or start >= args.due_at:
        raise Invalid('Registration must precede the deadline and cannot be in the future.')
    cohort = 'imported' if args.imported_at else 'prospective'
    db.execute('INSERT INTO forecast VALUES (?,?,?,?,?,?,?,?)',
               (args.id, args.scope, args.prediction, args.evidence, start, args.due_at, now, cohort))
    return {'id': args.id, 'cohort': cohort, 'registered_at': start, 'due_at': args.due_at}


def resolve(db, args, now):
    row = db.execute('SELECT registered_at, due_at FROM forecast WHERE id=?', (args.id,)).fetchone()
    if not row:
        raise Invalid('Unregistered ID.')
    if not row['registered_at'] <= args.observed_at <= now:
        raise Invalid('Feedback must fall between registration and the current time.')
    if args.observed_at > row['due_at'] and args.verdict != 'unknown':
        raise Invalid('Late feedback requires an unknown verdict.')
    db.execute('INSERT INTO feedback VALUES (?,?,?,?,?,?,?,?,?)',
               (args.id, args.source, args.observed_at, now, args.verdict, args.creative,
                args.first_draft, args.rework, args.explore_minutes))
    return {'id': args.id, 'verdict': args.verdict, 'resolved_at': now}


def summarize(db, cohort, now):
    groups = {k: [] for k in ('pending', 'expired', 'no_feedback', 'hit', 'miss', 'unknown')}
    metrics = {k: dict.fromkeys(ANSWERS, 0) for k in OUTCOMES}
    durations = []
    rows = db.execute('''SELECT id, due_at, verdict, creative, first_draft, rework, explore_minutes
                         FROM forecast LEFT JOIN feedback USING(id) WHERE cohort=? ORDER BY id''',
                      (cohort,))
    for row in rows:
        key = row['verdict']
        if key is None:
            groups['no_feedback'].append(row['id'])
            key = 'expired' if now > row['due_at'] else 'pending'
        groups[key].append(row['id'])
        for metric in OUTCOMES:
            metrics[metric][row[metric] or 'unknown'] += 1
        if row['explore_minutes'] is not None:
            durations.append(row['explore_minutes'])
    counts = {key: len(values) for key, values in groups.items()}
    scored = counts['hit'] + counts['miss']
    total = scored + counts['unknown'] + counts['no_feedback']
    groups['summary'] = {
        **counts, **metrics, 'total': total, 'scored': scored,
        'hit_rate': counts['hit'] / scored if scored else None,
        'explore_minutes': {'known': len(durations), 'unknown': total - len(durations),
                            'mean': sum(durations) / len(durations) if durations else None},
    }
    return groups


def execute(args):
    mode = {'status': 'ro', 'resolve': 'rw', 'register': 'rwc'}[args.command]
    uri = args.db.resolve().as_uri() + '?mode=' + mode
    with closing(sqlite3.connect(uri, uri=True)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('BEGIN' if mode == 'ro' else 'BEGIN IMMEDIATE')
        check_database(db, mode == 'rwc')
        now = datetime.now(UTC).isoformat(timespec='microseconds')
        if args.command == 'register':
            return register(db, args, now)
        if args.command == 'resolve':
            return resolve(db, args, now)
        return {'as_of': now, 'prospective': summarize(db, 'prospective', now),
                'imported': summarize(db, 'imported', now)}


def main(argv):
    try:
        result = execute(arguments(argv))
    except Invalid as exc:
        print(exc, file=sys.stderr)
        return 2
    except sqlite3.IntegrityError:
        print('Duplicate ID or existing feedback. No overwrite.', file=sys.stderr)
        return 2
    except (sqlite3.Error, OSError, OverflowError, ValueError):
        print('Check database path, availability, format and input range.', file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
