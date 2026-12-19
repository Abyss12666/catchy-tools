"""Terminal columns, not a cursor simulation: tabs and line breaks add zero."""

import re
import unicodedata as ud


# Control strings must be recognized before removing their introducers.
_CONTROL = re.compile(
    r"(?:\x1b\]|\x9d).*?(?:\x07|\x1b\\|\x9c|\Z)"  # OSC
    r"|(?:\x1b[PX^_]|[\x90\x98\x9e\x9f]).*?(?:\x1b\\|\x9c|\Z)"
    r"|(?:\x1b\[|\x9b)[0-?]*[ -/]*(?:[@-~]|\Z)"  # CSI
    r"|\x1b[ -/]*[0-~]"
    r"|[\x00-\x1f\x7f-\x9f]",
    re.DOTALL,
)

# Approximate pictographs for presentation and joining only. Bare text
# symbols still get their ordinary East Asian width. Exclude flag letters.
_PICTURE = re.compile(
    r"[\xa9\xae\u203c\u2049\u2122\u2139\u2194-\u2199\u21a9\u21aa"
    r"\u231a\u231b\u2328\u2388\u23cf\u23e9-\u23f3\u23f8-\u23fa\u24c2"
    r"\u25aa\u25ab\u25b6\u25c0\u25fb-\u25fe\u2600-\u27bf\u2934\u2935"
    r"\u2b05-\u2b07\u2b1b\u2b1c\u2b50\u2b55\u3030\u303d\u3297\u3299"
    r"\U0001f000-\U0001f1e5\U0001f200-\U0001faff]"
)


def width(text: str) -> int:
    """Estimate total printable columns with ambiguous characters narrow."""
    total = cells = 0
    picture = key = joined = linker = False
    script = ''
    for ch in ud.normalize('NFC', _CONTROL.sub('', text)):
        cp = ord(ch)
        cat = ud.category(ch)
        if cp == 0x200D:  # ZWJ only joins pictographs or a linked conjunct
            joined = picture
            continue
        if cp == 0x200C:
            joined = linker = False
            continue
        if cat in ('Cf', 'Cc', 'Cs', 'Zl', 'Zp') or (
            0x1160 <= cp <= 0x11FF or 0xD7B0 <= cp <= 0xD7FF
            or cp in (0x115F, 0x3164, 0xFFA0) or 0xE0000 <= cp <= 0xE0FFF
            or 0xFDD0 <= cp <= 0xFDEF or cp & 0xFFFF >= 0xFFFE
        ):
            continue

        # Keep the current cluster pending: a later selector, keycap or
        # skin modifier can widen it, but never adds another glyph.
        if cat.startswith('M') or 0x1F3FB <= cp <= 0x1F3FF:
            if (cp == 0xFE0F and (picture or key)
                    or cp == 0x20E3 and key
                    or 0x1F3FB <= cp <= 0x1F3FF and picture):
                cells = 2
            if ud.combining(ch) == 9:  # virama
                linker = True
            continue

        pict = bool(_PICTURE.match(ch))
        # Use the first name component as a cheap script approximation.
        lang = ud.name(ch, '').partition(' ')[0] if cat == 'Lo' else ''
        size = 2 if cat != 'Cn' and ud.east_asian_width(ch) in ('W', 'F') else 1
        if joined and pict:
            cells = 2
        elif linker and lang and lang == script:
            cells = max(cells, size)
        else:
            total += cells
            cells = size  # one per regional indicator, two per flag
        picture = pict
        key = ch in '#*0123456789'
        script = lang
        joined = linker = False
    return total + cells
