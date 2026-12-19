"""Approximate display columns, with narrow East Asian ambiguous characters."""
import re
import unicodedata as ud

# Consume control strings before the general two-byte escape alternative.
_escape = re.compile(
    r'(?:\x1b[]P^_X]|[\x90\x98\x9d-\x9f]).*?(?:\x07|\x9c|\x1b\\|\Z)'
    r'|(?:\x1b\[|\x9b)[0-?]*[ -/]*(?:[@-~]|\Z)'
    r'|\x1b[ -/]*[0-~]', re.S
)


def _picture(n):
    # Candidate pictographs for presentation selectors and emoji joins.
    return (n in (0xa9, 0xae, 0x203c, 0x2049, 0x2122, 0x2139, 0x24c2,
                  0x3030, 0x303d, 0x3297, 0x3299)
            or 0x2194 <= n <= 0x21ff or 0x2300 <= n <= 0x23ff
            or 0x25aa <= n <= 0x27ff or 0x2900 <= n <= 0x2bff
            or 0x1f000 <= n <= 0x1faff and not 0x1f1e6 <= n <= 0x1f1ff)


def _script(c):
    return ud.name(c, '').partition(' ')[0]


def width(text: str) -> int:
    """Sum visible cells, ignoring controls rather than simulating a cursor."""
    total = cells = 0
    base = ''
    picture = joined = linker = False
    for c in _escape.sub('', text):
        n = ord(c)
        kind = ud.category(c)
        if c == '\u200d':
            joined = picture
            continue
        if c == '\u200c':
            joined = linker = False
            continue
        if kind in ('Cc', 'Cs', 'Cf', 'Zl', 'Zp'):
            continue
        if kind[0] == 'M' or 0x1f3fb <= n <= 0x1f3ff:
            # Extend the pending cluster, never widen an unrelated letter.
            key = bool(base) and base in '#*0123456789'
            if (c == '\ufe0f' and (picture or key)
                    or c == '\u20e3' and key
                    or 0x1f3fb <= n <= 0x1f3ff and picture):
                cells = 2
            if ud.combining(c) == 9 or 'VIRAMA' in ud.name(c, ''):
                linker = True
            continue
        # Hangul medial and final jamo share the initial's two cells.
        if 0x1160 <= n <= 0x11ff or 0xd7b0 <= n <= 0xd7ff:
            continue
        pict = _picture(n)
        if joined and pict:
            cells = 2
        elif (linker and base and kind == 'Lo' and ud.category(base) == 'Lo'
              and _script(c) == _script(base)):
            cells = max(cells, 1)
        else:
            total += cells
            # Regional indicators contribute one each, two for a flag.
            if kind == 'Cn' or 0x1f1e6 <= n <= 0x1f1ff:
                cells = 1
            else:
                cells = 2 if ud.east_asian_width(c) in ('W', 'F') else 1
        base, picture = c, pict
        joined = linker = False
    return total + cells
