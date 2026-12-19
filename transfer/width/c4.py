"""Approximate visible terminal columns; do not simulate cursor motion."""

import re
import unicodedata as ud


# Consume control strings before stripping standalone control bytes.
_CTL = re.compile(
    r'(?:\x1b\]|\x9d).*?(?:[\x07\x18\x1a\x9c]|\x1b\\|\Z)'
    r'|(?:\x1b[PX^_]|[\x90\x98\x9e\x9f]).*?(?:[\x18\x1a\x9c]|\x1b\\|\Z)'
    r'|(?:\x1b\[|\x9b)[0-?]*[ -/]*(?:[@-~\x18\x1a]|\Z)'
    r'|\x1b[ -/]*(?:[0-~]|\Z)|[\x00-\x1f\x7f-\x9f]', re.S,
)

# Pictographic candidates for emoji presentation, not a blanket width
# override. In particular, bare text-style symbols retain their EAW.
_PICT = re.compile(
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
    """Sum displayed columns with ambiguous characters counted as narrow."""
    text = _CTL.sub('', text)
    if text.isascii():
        return len(text)

    total = cells = 0
    prev = ''
    joined = virama = False
    for ch in ud.normalize('NFC', text):
        n = ord(ch)
        kind = ud.category(ch)
        if n == 0x200D:
            # Virama-linked consonants still advance separately.
            joined = bool(prev) and not virama
            continue
        if n == 0x200C:
            joined = virama = False
            continue
        if (kind in ('Cf', 'Cs', 'Zl', 'Zp')
                or 0x115F <= n <= 0x11FF or 0xD7B0 <= n <= 0xD7FF
                or n in (0x2065, 0x3164, 0xFFA0) or 0xFFF0 <= n <= 0xFFF8
                or 0xE0000 <= n <= 0xE0FFF or 0xFDD0 <= n <= 0xFDEF
                or (n & 0xFFFF) >= 0xFFFE):
            continue
        if prev and n in (0xFF9E, 0xFF9F):
            continue

        # Keep one cluster pending so a modifier can widen it only once.
        skin = 0x1F3FB <= n <= 0x1F3FF
        if skin or kind in ('Mn', 'Me'):
            if ((skin or n == 0xFE0F) and _PICT.match(prev)
                    or n in (0xFE0F, 0x20E3) and prev and prev in '#*0123456789'):
                cells = 2
            virama |= ud.combining(ch) == 9
            continue

        if joined:
            if _PICT.match(prev) and _PICT.match(ch):
                cells = 2
        else:
            total += cells
            # Mc is spacing. Each regional indicator supplies half a flag.
            wide = kind != 'Cn' and ud.east_asian_width(ch) in 'WF'
            cells = 2 if wide and not 0x1F1E6 <= n <= 0x1F1FF else 1
        prev = ch
        joined = virama = False
    return total + cells
