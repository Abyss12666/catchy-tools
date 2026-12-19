"""Re-run both programs on archived page metadata, not a network request."""
import json
from pathlib import Path
import a
import b


def replay():
    data = json.loads(Path(__file__).with_name('snapshots.json').read_bytes())
    result = {m.__name__: [m.accepted(data['ref'], data[key]) for key in ('live', 'injected')]
              for m in (a, b)}
    if result != data['test'] or result != {'a': [True, False], 'b': [True, False]}:
        raise ValueError('snapshot replay differs')
    return result


if __name__ == '__main__':
    print(json.dumps(replay()))
