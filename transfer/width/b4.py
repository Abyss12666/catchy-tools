"""Terminal column estimates, ambiguous characters narrow."""
import re
import unicodedata as ud

# String controls first: the ESC inside their terminator is not a new command.
_ESCAPE = re.compile(
    r'(?:\x1b\]|\x9d).*?(?:\x07|\x1b\\|\x9c)'
    r'|(?:\x1b[PX^_]|[\x90\x98\x9e\x9f]).*?(?:\x1b\\|\x9c)'
    r'|(?:\x1b\[|\x9b)[0-?]*[ -/]*[@-~]'
    r'|\x1b[ -/]*[0-~]|[\x00-\x1f\x7f-\x9f]', re.S)

# Narrow bases with an emoji presentation sequence. VS16 on ordinary
# letters, or on an already wide glyph, must not add another column.
_EMOJI = re.compile(
    '[#*0-9\u00a9\u00ae\u203c\u2049\u2122\u2139\u2194-\u2199\u21a9\u21aa'
    '\u2328\u23cf\u23ed-\u23ef\u23f1\u23f2\u23f8-\u23fa\u24c2\u25aa\u25ab'
    '\u25b6\u25c0\u25fb\u25fc\u2600-\u2604\u260e\u2611\u2618\u261d\u2620'
    '\u2622\u2623\u2626\u262a\u262e\u262f\u2638-\u263a\u2640\u2642\u265f'
    '\u2660\u2663\u2665\u2666\u2668\u267b\u267e\u2692\u2694-\u2697\u2699'
    '\u269b\u269c\u26a0\u26a7\u26b0\u26b1\u26c8\u26cf\u26d1\u26d3\u26e9'
    '\u26f0\u26f1\u26f4\u26f7-\u26f9\u2702\u2708\u2709\u270c\u270d\u270f'
    '\u2712\u2714\u2716\u271d\u2721\u2733\u2734\u2744\u2747\u2763\u2764'
    '\u27a1\u2934\u2935\u2b05-\u2b07\u3030\u303d\u3297\u3299'
    '🅰🅱🅾🅿🌡🌤-🌬🌶🍽🎗🎙-🎛🎞🎟🏋-🏎🏔-🏟🏳🏵🏷🐿👁📽🕉🕊🕯🕰🕳-🕹🖇🖊-🖍🖐🖥🖨🖱🖲🖼🗂-🗄🗑-🗓🗜-🗞🗡🗣🗨🗯🗳🗺🛋🛍-🛏🛠-🛥🛩🛰🛳]')


def width(text: str) -> int:
    """Sum printable columns, retaining only the head of ZWJ sequences."""
    if text.isascii() and text.isprintable():
        return len(text)
    total = 0
    base = ''
    join = paired_next = False
    cols = 0
    for ch in _ESCAPE.sub('', text):
        n = ord(ch)
        if n == 0x200d:
            join = bool(base)
            continue
        if n == 0xfe0f and cols == 1 and _EMOJI.match(base):
            total += 1
            cols = 2
            continue
        if n == 0x20e3 and cols == 1 and base in '#*0123456789':
            total += 1
            cols = 2
            continue
        cat = ud.category(ch)
        if (cat in ('Mn', 'Me', 'Cf', 'Cc', 'Cs', 'Zl', 'Zp')
                or 0x1160 <= n <= 0x11ff or 0xd7b0 <= n <= 0xd7ff
                or n in (0x3164, 0xffa0)):
            continue
        if base and n in (0xff9e, 0xff9f):
            continue
        if (0x1f3fb <= n <= 0x1f3ff and base
                and (0x1f000 <= ord(base) <= 0x1faff or 0x2600 <= ord(base) <= 0x27bf)):
            if cols == 1:
                total += 1
                cols = 2
            continue
        regional = 0x1f1e6 <= n <= 0x1f1ff
        if join or (regional and paired_next):
            cols = 0
            join = paired_next = False
        else:
            cols = 2 if regional or (cat != 'Cn' and ud.east_asian_width(ch) in 'WF') else 1
            paired_next = regional
        total += cols
        base = ch
    return total
