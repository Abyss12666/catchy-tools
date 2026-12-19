"""Estimate total terminal columns; controls never move the cursor."""
import re
import unicodedata as ud


# Strip entire control strings before processing marks or joins, since
# color changes and hyperlink boundaries can occur within a cluster.
_ESC = re.compile(
    r'(?:\x1b\]|\x9d).*?(?:\x07|\x1b\\|\x9c|\Z)'
    r'|(?:\x1b[PX^_]|[\x90\x98\x9e\x9f]).*?(?:\x1b\\|\x9c|\Z)'
    r'|(?:\x1b\[|\x9b)[0-?]*[ -/]*(?:[@-~]|\Z)'
    r'|\x1b[ -/]*[0-~]', re.S
)

# Approximate pictographic bases. This affects explicit emoji sequences
# only; a plain symbol retains its East Asian width.
_PIC = re.compile(
    '[©®‼⁉™ℹ↔-↙↩↪⌚⌛⌨⏏⏩-⏳⏸-⏺Ⓜ▪▫▶◀◻-◾☀-➿⤴⤵⬅-⬇⬛⬜⭐⭕〰〽㊗㊙'
    '\U0001f000-\U0001f1e5\U0001f200-\U0001faff]'
)
_KEYS = '#*0123456789'
_LINKERS = ('VIRAMA', 'HALANT', 'COENG', 'PAMAAEH', 'SAKOT', 'KILLER SIGN')


def width(text: str) -> int:
    """Count wide and fullwidth bases as two columns, ambiguous as one."""
    total = cell = 0
    base = ''
    pict = joined = linker = leading = False
    for ch in _ESC.sub('', text):
        cp = ord(ch)
        cat = ud.category(ch)
        if cp == 0x200D:
            joined = pict
            continue
        if cp == 0x200C:
            joined = linker = False
            continue
        if 0x1F3FB <= cp <= 0x1F3FF:
            if pict:
                cell = 2
            continue
        if cat[0] == 'M':
            if cp == 0xFE0F and (pict or base and base in _KEYS):
                cell = 2
            elif cp == 0xFE0E and pict and not joined:
                cell = 1
            elif cp == 0x20E3 and base and base in _KEYS:
                cell = 2
            elif ud.combining(ch) == 9 or ud.name(ch, '').endswith(_LINKERS):
                linker = True
            continue
        if cat in ('Cc', 'Cs', 'Cf', 'Zl', 'Zp') or cp in (0x3164, 0xFFA0):
            continue
        if cat == 'Cn' and (cp & 0xFFFF >= 0xFFFE or 0xFDD0 <= cp < 0xFDF0):
            continue

        # The initial jamo carries the syllable's width. Medials and
        # finals can also extend a precomposed syllable.
        if 0x1160 <= cp <= 0x11FF or 0xD7B0 <= cp <= 0xD7FB:
            leading = False
            continue
        initial = 0x1100 <= cp < 0x1160 or 0xA960 <= cp <= 0xA97C
        picture = bool(_PIC.match(ch))
        n = 2 if cat != 'Cn' and ud.east_asian_width(ch) in 'WF' else 1
        if 0x1F1E6 <= cp <= 0x1F1FF:
            n = 1  # two regional indicators per flag

        conjunct = (linker and base and cat == ud.category(base) == 'Lo'
                    and ud.name(ch, '').partition(' ')[0]
                    == ud.name(base, '').partition(' ')[0])
        if (joined and picture) or (initial and leading) or conjunct:
            cell = max(cell, n)
        else:
            total += cell
            cell = n
        base, pict, leading = ch, picture, initial
        joined = linker = False
    return total + cell
