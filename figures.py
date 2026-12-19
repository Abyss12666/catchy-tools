from pathlib import Path
import csv
from html import escape
import sys
from windows import windows

BASE = Path(__file__).parent


def draw(english):
    def lang(cn, en):
        return en if english else cn

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 530" role="img">',
           '<title>' + lang('十二组计时与五百毫秒内的模拟交付', 'Twelve timings and modeled output in 500 ms') + '</title>',
           '<rect width="820" height="530" fill="#f8f3e7"/>',
           '<g font-family="Arial,Microsoft YaHei,sans-serif" fill="#211d1b">']

    def text(x, y, value, size=15, anchor='start', color='#211d1b'):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}">{escape(str(value))}</text>')

    def line(x, y, u, v, color='#d7cdbb', width=1):
        svg.append(f'<path d="M{x},{y} L{u},{v}" stroke="{color}" stroke-width="{width}"/>')

    with (BASE / 'pairs.csv').open(encoding='ascii') as f:
        pairs = list(csv.DictReader(f))
    dark, vermilion = '#282321', '#b8321e'
    text(23, 31, lang('实测  /  每组核对耗时（毫秒）', 'Measured time per run (ms)'), 20)
    text(530, 30, lang('● 逐条核对', '● Full check'), 16, color=dark)
    text(680, 30, lang('● 复用', '● Reuse'), 16, color=vermilion)
    data = [int(row[col])/1e6 for row in pairs for col in ('full_ns', 'reuse_ns')]
    top = max(data) * 1.05
    step = top / 5
    def project(value):
        return 210 - 145 * value / top
    for i in range(6):
        mark = i * step
        y = project(mark)
        line(56, y, 800, y)
        text(46, y + 5, f'{mark:.1f}', 13, 'end')
    for index, row in enumerate(pairs):
        x = 86 + index * 62
        a, b = [int(row[col])/1e6 for col in ('full_ns', 'reuse_ns')]
        line(x, project(a), x, project(b), '#958772', 2)
        for time, color, dy in [(a, dark, -10 if a >= b else 20), (b, vermilion, 20 if a >= b else -10)]:
            y = project(time)
            svg.append(f'<circle cx="{x}" cy="{y:.2f}" r="5" fill="{color}"/>')
            text(x, y+dy, f'{time:.1f}', 14, 'middle', color)
        text(x, 245, f'{index+1:02}', 14, 'middle')
    line(20, 255, 800, 255, '#211d1b')
    text(23, 287, lang('模拟  /  限时 500 毫秒，按整组交付（批）', 'Model / batches released in 500 ms, whole runs only'), 19)
    text(23, 316, lang('每个格子换一次起点，沿用上图计时。数字为新增批数。', 'Each column starts at a different run above. Cells show extra batches.'), 15)
    items = list(windows())
    for k in range(12):
        text(267+45*k, 349, f'{k+1:02}', 14, 'middle')
    for i, name in enumerate([lang('开场排满队', 'Backlog'), lang('每 80 ms 来一组', 'Arrivals every 80 ms'), lang('取餐每组 100 ms', '100 ms pickup')]):
        y = 357+41*i
        text(23, y+24, name, 16)
        for _, n, a, b in items[i*12:(i+1)*12]:
            x = 267+45*(n-1)
            shade = ('#f3c6b6' if b < a else '#e8dfd1' if b == a
                     else '#f2c09a' if b-a < 120 else '#b8321e')
            svg.append(f'<rect x="{x-21}" y="{y}" width="43" height="38" fill="{shade}"/>')
            text(x, y+24, str(b-a), 15, 'middle', '#fff' if b-a >= 120 else '#211d1b')
    text(23, 510, lang('12 个起点共用同一批数据。截止时刻完成也计入。', '12 rotations reuse the same data. Finishing at the deadline counts.'), 15)
    return ('\n'.join(svg) + '</g></svg>\n').encode()


if __name__ == '__main__':
    for name, english in [('times.svg', False), ('times.en.svg', True)]:
        art = draw(english)
        if sys.argv[1:] == ['--write']:
            (BASE / name).write_bytes(art)
        if art != (BASE / name).read_bytes():
            raise SystemExit(f'Different figure: {name}')
        print(name, 'OK')
