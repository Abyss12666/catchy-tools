"""Run three local examples. Only the last one needs Node.js."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(folder, args, expected=0):
    result = subprocess.run(args, cwd=ROOT / folder, capture_output=True, timeout=30)
    if result.returncode != expected:
        raise SystemExit(f'Unexpected exit code {result.returncode} in {folder}')
    return result.stdout.decode('utf-8')


def main():
    python = [sys.executable, '-B', '-I', '-S']
    first, second = [json.loads(line) for line in run('suite-check', python + ['demo.py']).splitlines()]
    for i, record in enumerate((first, second), 1):
        print(f"Run {i} | passed={record['passed']} | {record['verdict']}")
    for key in ('missing', 'extra'):
        print(key, ', '.join(x.split('.')[-1] for x in second[key]))
    answer = json.loads(run('median-witness', python + ['median_cli.py', 'synthetic/sample.json', '5000']))
    print(f"Median | {answer['status']} | prove={answer['prove']} | refute={answer['refute']}")
    node = shutil.which('node')
    if not node:
        print('Receipt example skipped. Use Node.js 26 or open receipt-lab/index.html.')
        return
    rec = json.loads(run('receipt-lab', [node, 'verify.mjs', 'synthetic/plan.json', 'synthetic/swap.json', '19'], 1))
    print('Receipts |', rec['code'], '|', ', '.join(rec['rows']))


if __name__ == '__main__':
    main()
