"""Recreate a faulty decision in memory. Do not edit the real checker."""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify import compare, exact_review, require


def main():
    old_accepted = new_rejected = 0
    for n in (5, 6, 7, 9, 13, 16):
        names = [f'test_{i}' for i in range(n)]
        plan = dict(scope='sample', source=hashlib.sha256(b'sample').hexdigest(), tests=names)
        for i, missing in enumerate(names):
            rows = [[name, 'pass'] for name in names[:i] + names[i+1:]]
            result = compare(plan, dict(plan, tests=rows))
            require(exact_review(result, missing, False), 'Valid review rejected')
            faulty = dict(result, verdict='match')  # keep the right name but flip the decision
            old_accepted += faulty['missing'] == [missing]
            new_rejected += not exact_review(faulty, missing, False)
    require((old_accepted, new_rejected) == (56, 56), 'Unexpected negative control')
    print(f'Wrong verdicts | names alone accepted {old_accepted} | full check rejected {new_rejected}')


if __name__ == '__main__':
    main()
