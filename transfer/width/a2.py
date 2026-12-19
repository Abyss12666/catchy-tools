"""Estimate terminal cells, with narrow ambiguous characters and no cursor motion."""
import re
import unicodedata as ud

# CSI, OSC (also BEL-terminated), other ST-terminated strings, short ESC.
# Strip before clustering: SGR may occur even inside a visible cluster.
_ESCAPE = re.compile(
    r'(?:\x1b\[|\x9b)[0-?]*[ -/]*[@-~]?'
    r'|(?:\x1b\]|\x9d).*?(?:\x07|\x1b\\|\x9c|\Z)'
    r'|(?:\x1b[PX^_]|[\x90\x98\x9e\x9f]).*?(?:\x1b\\|\x9c|\Z)'
    r'|\x1b[ -/]*[0-~]', re.S)


def _picture(n):
    # Approximate Extended_Pictographic for joiners and emoji presentation.
    return (0x1F000 <= n <= 0x1FAFF or 0x2600 <= n <= 0x27BF
            or 0x2194 <= n <= 0x2199 or 0x21A9 <= n <= 0x21AA
            or 0x231A <= n <= 0x231B or 0x23E9 <= n <= 0x23FA
            or 0x25AA <= n <= 0x25AB or 0x25FB <= n <= 0x25FE
            or 0x2934 <= n <= 0x2935 or 0x2B05 <= n <= 0x2B07
            or 0x2B1B <= n <= 0x2B1C
            or n in (169, 174, 0x203C, 0x2049, 0x2122, 0x2139, 0x2328,
                     0x23CF, 0x24C2, 0x25B6, 0x25C0, 0x2B50, 0x2B55,
                     0x3030, 0x303D, 0x3297, 0x3299))


def width(text: str) -> int:
    """Count occupied columns, not the cursor position after printing."""
    total = cells = 0
    base = ''
    picture = join = linker = odd_flag = False
    for ch in _ESCAPE.sub('', text):
        n = ord(ch)
        cat = ud.category(ch)
        if n == 0x200D:
            join = picture
            continue
        if n == 0x200C:
            join = linker = False
            continue
        if cat in ('Cc', 'Cf', 'Cs', 'Zl', 'Zp'):
            continue
        modifier = 0x1F3FB <= n <= 0x1F3FF
        if cat[0] == 'M' or modifier:
            if ((picture and (n == 0xFE0F or modifier))
                    or (n == 0x20E3 and base and base in '#*0123456789')):
                cells = 2
            elif n == 0xFE0E and picture:
                cells = 1
            elif ud.combining(ch) == 9 or 'VIRAMA' in ud.name(ch, ''):
                linker = True
            continue
        # Conjoining Hangul medial and trailing jamo have no extra advance.
        if 0x1160 <= n <= 0x11FF or 0xD7B0 <= n <= 0xD7FF:
            continue
        flag = 0x1F1E6 <= n <= 0x1F1FF
        pic = not flag and _picture(n)
        size = 2 if flag or (cat != 'Cn' and ud.east_asian_width(ch) in 'WF') else 1
        if flag and odd_flag or join and pic:
            cells = 2
        elif (linker and base and cat == ud.category(base) == 'Lo'
              and ud.name(base, '?').split()[0] == ud.name(ch, '!').split()[0]):
            # Indic consonants linked by a virama normally form one cluster.
            cells = max(cells, size)
        else:
            total += cells
            cells = size
        odd_flag = flag and not odd_flag
        base, picture = ch, pic
        join = linker = False
    return total + cells
