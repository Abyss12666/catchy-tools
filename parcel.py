"""Catchy Parcel. An offline example of checking a release decision."""
from hashlib import sha256
from io import BytesIO
from itertools import product
import re
from zipfile import ZipFile, ZipInfo

Record = tuple[str, int, str]


def valid(record: object) -> bool:
    if type(record) is not tuple or len(record) != 3:
        return False
    name, revision, digest = record
    return (type(name) is str and bool(name.strip())
            and type(revision) is int and revision > 0
            and type(digest) is str and re.fullmatch('[0-9a-f]{64}', digest) is not None)


def local_match(name: str, payload: bytes, receipt: Record) -> bool:
    """Check the file against the record that came with it."""
    return (valid(receipt) and name == receipt[0]
            and sha256(payload).hexdigest() == receipt[2])


def decide(name: str, payload: bytes, receipt: Record | None,
           expected: Record | None) -> str:
    """The caller supplies a separate, current record of the approved release."""
    if not valid(receipt) or not valid(expected):
        return 'HOLD'
    if receipt != expected or not local_match(name, payload, receipt):
        return 'REJECT'
    return 'PASS'


def package(price: str) -> bytes:
    stream = BytesIO()
    entry = ZipInfo('price.txt', (2000, 1, 1, 0, 0, 0))
    entry.create_system = 3
    entry.external_attr = 0o100644 << 16
    with ZipFile(stream, 'w') as archive:
        archive.writestr(entry, (price + '\n').encode('ascii'))
    return stream.getvalue()


def example():
    first = package('10.00')
    second = package('12.00')
    # Decision 3 approves the original bytes again.
    return [('price.zip', data, ('price.zip', rev, sha256(data).hexdigest()))
            for rev, data in enumerate((first, second, first), 1)]


def matrix():
    """File source, receipt, target, ground truth, and three comparisons."""
    versions = example()
    rows = []
    for x, y, z in product(range(1, 4), repeat=3):
        name, data, _ = versions[x - 1]
        receipt = versions[y - 1][2]
        target_name, target_data, expected = versions[z - 1]
        # Compare original bytes directly for the reference answer.
        truth = y == z and name == target_name and data == target_data
        local = local_match(name, data, receipt)
        content = local and receipt[2] == expected[2]
        full = decide(name, data, receipt, expected) == 'PASS'
        rows.append((x, y, z, truth, local, content, full))
    return rows


def distinct(rows):
    versions = example()
    kept = {}
    for row in rows:
        x, y, z = row[:3]
        key = (versions[x - 1][:2], versions[y - 1][2], versions[z - 1][2])
        if key in kept and kept[key][3:] != row[3:]:
            raise ValueError('Different answers for the same input')
        kept.setdefault(key, row)
    return list(kept.values())


def main():
    a, b, c = example()
    print('Catchy Parcel | price.zip | approved prices 10 -> 12 -> 10')
    print('Old ZIP + old record        ', 'PASS' if local_match(*a) else 'REJECT')
    print('Check against decision 2    ', decide(*a, b[2]))
    print('Old record vs decision 3    ', decide(*a, c[2]))
    print('Old ZIP approved again at 3 ', decide(*c, c[2]))
    print('Current record unavailable  ', decide(*a, None))
    print('All records roll back to 1  ', decide(*a, a[2]), '<- blind spot')
    rows = matrix()
    for title, group in [('source combinations', rows), ('distinct inputs', distinct(rows))]:
        print(f'\n{len(group)} {title}')
        valid_count = sum(r[3] for r in group)
        invalid_count = len(group) - valid_count
        for i, label in enumerate(('Local', 'Local + digest', 'Local + full record'), 4):
            wrong = sum(row[i] and not row[3] for row in group)
            missed = sum(not row[i] and row[3] for row in group)
            print(f'{label:20}  false passes {wrong:2}/{invalid_count}  '
                  f'false rejects {missed}/{valid_count}')


if __name__ == '__main__':
    main()
