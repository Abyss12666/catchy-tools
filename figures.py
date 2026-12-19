"""Regenerate the CSV and both SVGs with --write, or check them by default."""
import argparse
import csv
from html import escape
from io import StringIO
from pathlib import Path

import parcel


def table(rows):
    output = StringIO()
    writer = csv.writer(output, lineterminator='\n')
    writer.writerow(['file_source', 'included_record', 'current_decision',
                     'expected_pass', 'local', 'local_plus_digest', 'full_record'])
    writer.writerows([int(n) for n in row] for row in rows)
    return output.getvalue()


def figure(rows, en):
    def label(cn, english):
        return english if en else cn

    title = label('同一份价目表，三次发布决定', 'One price list, three release decisions')
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 500" role="img">',
             f'<title>{title}</title>', '<rect width="840" height="500" fill="#f8f3e7"/>',
             '<g font-family="Arial, Microsoft YaHei, sans-serif" fill="#211d1b">']

    def text(x, y, value, size=17, weight=400, align='start', color='#211d1b'):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                     f'text-anchor="{align}" fill="{color}">{escape(value)}</text>')

    text(22, 37, title, 25, 700)
    text(815, 36, 'CATCHY  /  PARCEL     01', 14, 700, 'end')
    text(22, 69, label('横向看文件来自哪次发布，纵向看随包清单的版本。每格是一种组合。',
                       'Columns show the file source. Rows show the enclosed record. One cell per case.'))
    color = {'OK': '#34302b', 'B': '#a9351e', 'A': '#f2c36a', '-': '#e9e2d6'}
    for panel, price in enumerate(('10', '12', '10'), 1):
        left = 20 + 271 * (panel - 1)
        heading = label(f'批准单 {panel}  /  {price} 元', f'Approval {panel}  /  {price} units')
        text(left + 127, 113, heading, 19, 700, 'middle')
        for j in range(3):
            text(left + 82 + 68 * j, 148, f'ZIP {j + 1}', 16, 600, 'middle')
            text(left + 37, 194 + 54 * j, label(f'单 {j + 1}', f'R{j + 1}'), 16, 600, 'end')
        for x, y, z, truth, local, content, full in rows:
            if z != panel:
                continue
            if truth != full:
                raise ValueError('Unexpected verdict')
            mark = 'OK' if truth else 'B' if content else 'A' if local else '-'
            u, v = left + 49 + 68 * (x - 1), 162 + 54 * (y - 1)
            parts.append(f'<rect x="{u}" y="{v}" width="65" height="51" fill="{color[mark]}"/>')
            text(u + 32, v + 32, mark, 19, 700, 'middle',
                 '#fffbf3' if mark in ('OK', 'B') else '#211d1b')
    notes = [label('正确放行  ·  5', 'All accept correctly  /  5'),
             label('三种方法都拒绝  ·  12', 'All reject correctly  /  12'),
             label('只查随包清单会误放  ·  6', 'Only local check fails  /  6'),
             label('加查当前摘要仍误放  ·  4', 'Digest check also fails  /  4')]
    for i, (mark, value) in enumerate(zip(('OK', '-', 'A', 'B'), notes)):
        u, v = 22 + 404 * (i % 2), 349 + 42 * (i // 2)
        parts.append(f'<rect x="{u}" y="{v}" width="46" height="32" fill="{color[mark]}"/>')
        text(u + 23, v + 22, mark, 16, 700, 'middle',
             '#fffbf3' if mark in ('OK', 'B') else '#211d1b')
        text(u + 59, v + 23, value, 17)
    text(22, 466, label('文件 1 和 3 的字节相同。四个 B 格里，随包清单和当前批准单的编号不同。',
                        'Files 1 and 3 are identical. In each B cell, the two decision numbers differ.'), 17, 600)
    return '\n'.join(parts + ['</g></svg>', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    rows = parcel.matrix()
    for filename, content in [('cases.csv', table(rows)), ('cases.svg', figure(rows, False)),
                              ('cases.en.svg', figure(rows, True))]:
        path = Path(__file__).with_name(filename)
        if args.write:
            path.write_bytes(content.encode())
        elif path.read_text(encoding='utf8') != content:
            raise SystemExit(f'Difference in {filename}')
        print('OK', filename)
