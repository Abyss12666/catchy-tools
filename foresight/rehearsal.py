"""Compare local workflow trials. Python 3.12+, no external dependencies."""

import argparse
import hashlib
import json
import math
from pathlib import Path


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('duplicate key')
    return obj


def text(value):
    return value.strip() if isinstance(value, str) else ''


def number(value):
    return type(value) is int or (isinstance(value, float) and math.isfinite(value))


def digest(plan, name, trial=None):
    """Read only nonempty files under the plan directory. Never return file data."""
    name = text(name).replace('\\', '/')
    if not name or name.startswith('/') or ':' in name or '..' in name.split('/'):
        return None
    path = plan.parent
    try:
        for part in Path(name).parts:
            path /= part
            if path.is_symlink() or path.is_junction():
                return None
        path = path.resolve(strict=True)
        if not path.is_relative_to(plan.parent) or not path.is_file() or path.samefile(plan):
            return None
        if trial is not None and 'key' in trial:
            key = text(trial['key'])
            raw = path.read_bytes()
            obj = json.loads(raw.decode('utf-8-sig'), object_pairs_hook=unique_object)
            observed = obj.get(key) if isinstance(obj, dict) and key else None
            if not number(observed) or observed != trial.get('value'):
                return None
            return hashlib.sha256(raw).digest()
        if path.stat().st_size:
            with path.open('rb') as source:
                return hashlib.file_digest(source, 'sha256').digest()
    except (OSError, RuntimeError, ValueError):
        return None
    return None


def evaluate(row, plan, seen):
    """Return the failure codes and whether the measured result improved."""
    if not isinstance(row, dict):
        return ['invalid_task'], False
    errors = []
    for field in ('id', 'task', 'metric', 'idea', 'counterexample', 'rollback'):
        if not text(row.get(field)):
            errors.append(f'missing_{field}')
    for field in ('id', 'task'):
        key = ' '.join(text(row.get(field)).casefold().split())
        if key:
            if (field, key) in seen:
                errors.append(f'duplicate_{field}')
            seen.add((field, key))

    baseline, candidate = row.get('baseline'), row.get('candidate')
    if not isinstance(baseline, dict) or not isinstance(candidate, dict):
        return errors + ['invalid_trial'], False
    if candidate.get('passed', True) is not True:
        errors.append('candidate_failed')
    before = digest(plan, baseline.get('evidence'), baseline)
    after = digest(plan, candidate.get('evidence'), candidate)
    artifact = digest(plan, row.get('artifact'))
    for field, data in [('baseline', before), ('candidate', after), ('artifact', artifact)]:
        if not data:
            errors.append(f'invalid_{field}_file')
    if before and before in (after, artifact):
        errors.append('baseline_reused')
    if before and after:
        pair = frozenset((before, after))
        if pair in seen:
            errors.append('duplicate_evidence')
        seen.add(pair)

    direction = row.get('direction')
    old, new, target = baseline.get('value'), candidate.get('value'), row.get('target')
    if direction not in ('lower', 'higher') or not all(map(number, (old, new, target))):
        return errors + ['invalid_measurement'], False
    improved = new < old if direction == 'lower' else new > old
    reached = new <= target if direction == 'lower' else new >= target
    if not improved:
        errors.append('no_improvement')
    valid_improvement = not errors
    if not reached:
        errors.append('target_missed')
    return errors, valid_improvement


def rehearse(plan):
    result = dict(ok=False, total=0, passed=0, failed=0, improved=0,
                  adoption='unknown', human_visual='unknown', issues=[])
    try:
        plan = Path(plan)
        if plan.drive.startswith('\\\\') or str(plan).startswith('//'):
            raise ValueError('network path')
        plan = plan.resolve(strict=True)
        if not plan.is_file():
            raise ValueError('missing plan')
        obj = json.loads(plan.read_text(encoding='utf-8-sig'), object_pairs_hook=unique_object)
        tasks = obj.get('tasks') if isinstance(obj, dict) else None
        if not isinstance(tasks, list) or not tasks:
            raise ValueError('invalid tasks')
    except (OSError, RuntimeError, ValueError):
        result['issues'].append({'task': 0, 'code': 'invalid_plan'})
        return result
    seen = set()
    result['total'] = len(tasks)
    for index, row in enumerate(tasks, 1):
        codes, improved = evaluate(row, plan, seen)
        result['improved'] += int(improved)
        result['failed' if codes else 'passed'] += 1
        result['issues'].extend({'task': index, 'code': code} for code in codes)
    result['ok'] = not result['failed']
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path)
    result = rehearse(parser.parse_args().plan)
    print(json.dumps(result, separators=(',', ':')))
    return 2 if not result['total'] else int(not result['ok'])


if __name__ == '__main__':
    raise SystemExit(main())
