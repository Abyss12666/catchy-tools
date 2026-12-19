"""Build the two bilingual vector figures from the verified summary."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / 'summary.json').read_bytes())
R = DATA['rounds']
N = DATA['hold_n']
INK, GREEN, HOT = '#102927', '#007461', '#be431a'
PALE, MINT = '#aed0c9', '#c5fb67'


def start(title, height, bg):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 {height}" role="img" aria-label="{title}">',
            f'<title>{title}</title><rect width="520" height="{height}" fill="{bg}"/>',
            '<g font-family="Arial, Microsoft YaHei, sans-serif" font-size="18">']


def label(x, y, text, color, align='middle', size=18, weight=500):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{align}">{text}</text>'


def line(x1, y1, x2, y2, color, width=1, dash='none'):
    return f'<line x1="{x1}" x2="{x2}" y1="{y1}" y2="{y2}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>'


def timeline(en):
    vals = [r['hold'][-1] for r in R]
    title = ('Matches on the same test set' if en else '同一组测试中，结果与预期一致的条数') + ': ' + ', '.join(map(str, vals))
    parts = start(title, 304, '#102c2b')
    lo, hi = (min(vals) // 5 - 1)*5, (max(vals)//5+2)*5
    y = lambda v: round(249 - (v-lo)*195/(hi-lo), 2)
    parts.append(label(5, 21, ('Tests passed' if en else '通过数') + f' / {N}', PALE, 'start'))
    parts.append(label(510, 21, 'unicode-width   ·   Rust', PALE, 'end', 17))
    for v in range(lo, hi+1, 5):
        parts.extend([label(42, y(v)+6, v, PALE, 'end'), line(53, y(v), 509, y(v), '#3c5956', 1, '4 4')])
    pts = [(85+i*129, y(v)) for i, v in enumerate(vals)]
    for x, py in pts:
        parts.append(line(x, 54, x, 249, '#2c4846'))
    for a, b in zip(pts, pts[1:]):
        parts.append(line(*a, *b, MINT, 3))
    for i, (x, py) in enumerate(pts):
        parts.extend([f'<circle cx="{x}" cy="{py}" r="7" fill="{MINT}" stroke="#102c2b" stroke-width="3"/>',
                      label(x, py-17, vals[i], '#f3ffe9', size=28, weight=700),
                      label(x, 284, ('V' if en else '版本 ')+str(i+1), PALE, size=19)])
    return '\n'.join(parts+['</g></svg>\n'])


def changes(en):
    parts = start('Gains and losses' if en else '改对与改错的条数', 223, '#f6f7f2')
    hi = max(1, max(max(pair) for pair in DATA['changes']))
    parts.append(label(210, 26, 'Lost' if en else '改错', HOT, 'end', 19, 700))
    parts.append(label(345, 26, 'Fixed' if en else '改对', GREEN, 'start', 19, 700))
    for i, (good, bad) in enumerate(DATA['changes']):
        y = 62+49*i
        parts.append(label(0, y+6, f'V{i+1} → {i+2}', INK, 'start'))
        parts.append(line(86, y, 475, y, '#dce2de'))
        for count, sign, color in ((bad, -1, HOT), (good, 1, GREEN)):
            end = 280 + sign * 170*count/hi
            parts.append(line(280, y, end, y, color, 18))
            parts.append(label(end+sign*10, y+7, count, color, 'start' if sign==1 else 'end', 21, 700))
    parts.extend([line(280, 37, 280, 182, INK),label(280, 212, ('Tests' if en else '测试条数') + f'  /  {N}', INK)])
    return '\n'.join(parts+['</g></svg>\n'])


if __name__ == '__main__':
    for lang in ['zh', 'en']:
        for fig in (timeline, changes):
            (ROOT / f'{fig.__name__}-{lang}.svg').write_bytes(fig(lang == 'en').encode())
