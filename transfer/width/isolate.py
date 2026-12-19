"""Post-hoc only: toggle the two edits in C3, never choose a winner."""
import csv
import io
import runpy
import sys
import tempfile
from pathlib import Path
from reproduce import ROOT, read, check, score


def probe():
    mark = ('        if cells and n in (0xFF9E, 0xFF9F):  # halfwidth voicing marks\n'
            '            continue\n')
    c2, c3 = [(ROOT / name).read_text('utf8') for name in ('c2.py', 'c3.py')]
    anchor = "        if cat[0] == 'M' or skin:\n"
    check(c3.count(mark) == c2.count(anchor) == 1, 'source changed')
    programs = [c2, c2.replace(anchor, mark + anchor), c3.replace(mark, ''), c3]
    out = io.StringIO()
    wr = csv.writer(out, lineterminator='\n')
    wr.writerow(['id', 'expected', 'v2', 'marks_only', 'join_only', 'v3'])
    with tempfile.TemporaryDirectory() as folder:
        functions = []
        for i, code in enumerate(programs):
            file = Path(folder, str(i)+'.py')
            file.write_text(code, encoding='utf8')
            functions.append(runpy.run_path(str(file))['width'])
        for key, text, expected in read('rows.json'):
            if key.split(':')[0] in ('rich', 'ansi', 'rust'):
                wr.writerow([key, expected, *[score(fn, text) for fn in functions]])
    return out.getvalue()


if __name__ == '__main__':
    table = probe()
    if sys.argv[1:] == ['--write']:
        (ROOT / 'probe.csv').write_bytes(table.encode())
    check(table.encode() == (ROOT / 'probe.csv').read_bytes(), 'probe changed')
    for prefix in ('rich', 'ansi', 'rust'):
        rows = [r for r in csv.DictReader(io.StringIO(table)) if r['id'].startswith(prefix + ':')]
        print(prefix, len(rows), {k: sum(r[k] == r['expected'] for r in rows)
                                  for k in ('v2', 'marks_only', 'join_only', 'v3')})
