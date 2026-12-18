"""Catchy Median Witness command line. A valid decision, including open, exits 0."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from witness import inspect_rows


def main(args):
    try:
        source, threshold = args
        if not threshold.isascii() or not threshold.isdecimal():
            raise ValueError('basis points must be an integer')
        data = sys.stdin.buffer.read() if source == '-' else Path(source).read_bytes()
        rows = json.loads(data.decode('utf-8-sig'))
        answer = inspect_rows(rows, int(threshold))
        try:
            print(json.dumps(answer))
        except ValueError:
            print('Result exceeds the integer conversion limit. Use inspect_rows() directly.', file=sys.stderr)
            return 2
    except (ValueError, OSError, RecursionError):
        print('Usage: python median_cli.py PAIRS.json BASIS_POINTS (0..10000). Use - for stdin.', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
