"""Add terminal columns, not cursor positions. Ambiguous width is one."""

import re
import unicodedata as ud


# Match entire escape strings before individual C0/C1 controls. Both
# 7-bit ESC forms and 8-bit introducers are common; CAN and SUB cancel.
_ESC = re.compile(
    r'(?:\x1b\]|\x9d).*?(?:[\x07\x18\x1a\x9c]|\x1b\\|\Z)'  # OSC
    r'|(?:\x1b[PX^_]|[\x90\x98\x9e\x9f]).*?(?:[\x18\x1a\x9c]|\x1b\\|\Z)'
    r'|(?:\x1b\[|\x9b)[0-?]*[ -/]*(?:[@-~\x18\x1a]|\Z)'  # CSI
    r'|\x1b[ -/]*[0-~]|[\x00-\x1f\x7f-\x9f]', re.S,
)

# Approximate emoji-capable bases for VS16 and ZWJ. Bare symbols retain
# their East Asian widths. Regional indicators are counted separately.
_ICON = re.compile(
    r'[\xa9\xae\u203c\u2049\u2122\u2139\u2194-\u2199\u21a9\u21aa'
    r'\u231a\u231b\u2328\u23cf\u23e9-\u23f3\u23f8-\u23fa\u24c2'
    r'\u25aa\u25ab\u25b6\u25c0\u25fb-\u25fe\u2600-\u2604\u260e'
    r'\u2611\u2614\u2615\u2618\u261d\u2620\u2622\u2623\u2626\u262a'
    r'\u262e\u262f\u2638-\u263a\u2640\u2642\u2648-\u2653\u265f\u2660'
    r'\u2663\u2665\u2666\u2668\u267b\u267e\u267f\u2692-\u2697\u2699'
    r'\u269b\u269c\u26a0\u26a1\u26a7\u26aa\u26ab\u26b0\u26b1\u26bd'
    r'\u26be\u26c4\u26c5\u26c8\u26ce\u26cf\u26d1\u26d3\u26d4\u26e9'
    r'\u26ea\u26f0-\u26f5\u26f7-\u26fa\u26fd\u2702\u2705\u2708-\u270d'
    r'\u270f\u2712\u2714\u2716\u271d\u2721\u2728\u2733\u2734\u2744'
    r'\u2747\u274c\u274e\u2753-\u2755\u2757\u2763\u2764\u2795-\u2797'
    r'\u27a1\u27b0\u27bf\u2934\u2935\u2b05-\u2b07\u2b1b\u2b1c\u2b50'
    r'\u2b55\u3030\u303d\u3297\u3299\U0001f004\U0001f0cf\U0001f170'
    r'\U0001f171\U0001f17e\U0001f17f\U0001f18e\U0001f191-\U0001f19a'
    r'\U0001f200-\U0001faff]'
)


def width(text: str) -> int:
    """Estimate printable columns, ignoring layout and cursor controls."""
    text = _ESC.sub('', text)
    if text.isascii():
        return len(text)

    # Keep just one cluster open: a selector or modifier can widen it.
    total = cells = 0
    icon = key = join = virama = False
    base = ''
    for ch in ud.normalize('NFC', text):
        n = ord(ch)
        cat = ud.category(ch)
        if n == 0x200D:
            join = bool(cells) and not virama  # keep the first base width
            continue
        if n == 0x200C:
            join = virama = False
            continue
        if cat in ('Cf', 'Cs', 'Zl', 'Zp') or (
            0x115F <= n <= 0x11FF or 0xD7B0 <= n <= 0xD7FF
            or n in (0x2065, 0x3164, 0xFFA0) or 0xFFF0 <= n <= 0xFFF8
            or 0xE0000 <= n <= 0xE0FFF or 0xFDD0 <= n <= 0xFDEF
            or n & 0xFFFF >= 0xFFFE
        ):
            continue

        skin = 0x1F3FB <= n <= 0x1F3FF
        if cells and n in (0xFF9E, 0xFF9F):  # halfwidth voicing marks
            continue
        if cat[0] == 'M' or skin:
            if (icon and (skin or n == 0xFE0F)
                    or key and n in (0xFE0F, 0x20E3)):
                cells = 2
            if ud.combining(ch) == 9:
                virama = True
            continue

        pict = bool(_ICON.match(ch))
        size = 2 if cat != 'Cn' and ud.east_asian_width(ch) in 'WF' else 1
        if join:
            if icon and pict:
                cells = 2
        elif (virama and base and cat == 'Lo' and
              ud.name(base, '').split(' ', 1)[0] == ud.name(ch, '').split(' ', 1)[0]):
            # Approximate a same-script consonant conjunct.
            cells = max(cells, size)
        else:
            total += cells
            cells = size
        base = ch if cat == 'Lo' else ''
        icon, key = pict, ch in '#*0123456789'
        join = virama = False
    return total + cells
