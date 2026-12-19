"""Estimate terminal cells without emulating cursor motion."""
import re
import unicodedata as ud

# CSI, OSC, DCS, SOS, PM, APC and short escapes (including charset shifts).
_ESCAPE = re.compile(
    r'(?:\x1b\[|\x9b)[0-?]*[ -/]*[@-~]'
    r'|(?:\x1b\]|\x9d).*?(?:\x07|\x1b\\|\x9c|\Z)'
    r'|(?:\x1b[PX^_]|[\x90\x98\x9e\x9f]).*?(?:\x1b\\|\x9c|\Z)'
    r'|\x1b[ -/]*[0-~]', re.S)

# Narrow symbols with emoji presentation sequences, not arbitrary VS16 text.
_EMOJI = re.compile(
    r'[#*0-9\xa9\xae\u203c\u2049\u2122\u2139\u2194-\u2199\u21a9\u21aa'
    r'\u2328\u23cf\u23ed-\u23ef\u23f1\u23f2\u23f8-\u23fa\u24c2'
    r'\u25aa\u25ab\u25b6\u25c0\u25fb\u25fc\u2600-\u2604\u260e\u2611'
    r'\u2618\u261d\u2620\u2622\u2623\u2626\u262a\u262e\u262f\u2638-\u263a'
    r'\u2640\u2642\u265f\u2660\u2663\u2665\u2666\u2668\u267b\u267e'
    r'\u2692-\u2697\u2699\u269b\u269c\u26a0\u26a7\u26b0\u26b1\u26c8'
    r'\u26cf\u26d1\u26d3\u26e9\u26f0\u26f1\u26f4\u26f7-\u26f9'
    r'\u2702\u2708-\u270d\u270f\u2712\u2714\u2716\u271d\u2721\u2733\u2734'
    r'\u2744\u2747\u2763\u2764\u27a1\u2934\u2935\u2b05-\u2b07'
    r'\U0001f170\U0001f171\U0001f17e\U0001f17f\U0001f321-\U0001f6ff]')


def width(text: str) -> int:
    total = cells = 0
    base = ''
    joined = regional = linker = False
    for ch in _ESCAPE.sub('', text):
        cp = ord(ch)
        if ch == '\u200d':
            joined = bool(base)
            continue
        if ch == '\ufe0f' or ch == '\u20e3':
            if cells == 1 and (_EMOJI.match(base) if ch == '\ufe0f'
                               else base in '#*0123456789'):
                cells = 2
            continue
        if 0x1f3fb <= cp <= 0x1f3ff and base and (
                0x1f300 <= ord(base) <= 0x1faff or _EMOJI.match(base)
                and ord(base) >= 0x2600 or base in '\u270a\u270b'):
            cells = 2
            continue
        cat = ud.category(ch)
        if cat.startswith('M'):
            if ud.combining(ch) == 9:
                linker = True
            continue
        if cat in ('Cc', 'Cf', 'Cs', 'Zl', 'Zp'):
            if cp == 0x200c:
                linker = False
            continue
        if (0x1160 <= cp <= 0x11ff or 0xd7b0 <= cp <= 0xd7ff
                or cp in (0x3164, 0xffa0, 0xff9e, 0xff9f)):
            continue
        flag = 0x1f1e6 <= cp <= 0x1f1ff
        # Keep the first base's width across a join. Pair consecutive flags.
        if joined or (regional and flag) or (linker and base and cat == 'Lo'):
            joined = regional = linker = False
            continue
        total += cells
        base = ch
        linker = False
        regional = flag
        cells = 2 if flag or (cat != 'Cn' and ud.east_asian_width(ch) in 'WF') else 1
    return total + cells
