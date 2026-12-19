"""Terminal column estimate, independent of locale and cursor position."""
import re
import unicodedata as ud


# Strip control strings before measuring so SGR can occur inside a cluster.
_ESCAPE = re.compile(
    r'(?:\x1b[\]PX^_]|[\x90\x98\x9d-\x9f]).*?(?:\x1b\\|[\x07\x9c]|\Z)'
    r'|(?:\x1b\[|\x9b)[0-?]*[ -/]*[@-~]'
    r'|\x1b[ -/]*[0-~]', re.DOTALL
)

# Narrow symbols for which VS16 selects an emoji presentation.
_PRESENTATION = re.compile(
    '[#*0-9©®‼⁉™ℹ↔-↙↩↪⌨⏏⏭-⏯⏱⏲⏸-⏺Ⓜ▪▫▶◀◻◼☀-☄☎☑☘☝☠☢☣☦☪☮☯☸☺♀♂'
    '♟♠♣♥♦♨♻♾⚒⚔-⚗⚙⚛⚜⚠⚧⚰⚱⛈⛏⛑⛓⛩⛰⛱⛴⛷-⛹✂✈✉✌✍✏✒✔✖✝✡✳✴❄❇❣❤➡⤴⤵⬅-⬇'
    '🅰🅱🅾🅿🌡🌤-🌬🌶🍽🎖🎗🎙-🎛🎞🎟🏋-🏎🏔-🏟🏳🏵🏷🐿👁📽🕉🕊🕯🕰🕳-🕹🖇'
    '🖊-🖍🖐🖥🖨🖱🖲🖼🗂-🗄🗑-🗓🗜-🗞🗡🗣🗨🗯🗳🗺🛋🛍-🛏🛠-🛥🛩🛰🛳]'
)


def width(text: str) -> int:
    """Sum visible columns; ambiguous widths are narrow, controls add zero."""
    if text.isascii() and text.isprintable():
        return len(text)
    total = size = 0
    base = ''
    joined = odd_ri = False
    for ch in _ESCAPE.sub('', text):
        n = ord(ch)
        if n == 0x200D:
            # Some terminals join even non-emoji bases; keep the first width.
            joined = bool(base)
            continue
        if n == 0xFE0F or n == 0x20E3:
            if size == 1 and (base in '#*0123456789' or
                              n == 0xFE0F and _PRESENTATION.fullmatch(base)):
                total += 1
                size = 2
            continue
        cat = ud.category(ch)
        if (cat[0] == 'M' or cat in ('Cc', 'Cs', 'Zl', 'Zp') or
                cat == 'Cf' and n != 0xAD or 0x1160 <= n <= 0x11FF or
                0xD7B0 <= n <= 0xD7FF or n in (0x3164, 0xFFA0)):
            continue
        if 0x1F3FB <= n <= 0x1F3FF and base and (
                0x1F000 <= ord(base) <= 0x1FAFF or base in '☝⛹✊✋✌✍'):
            continue
        ri = 0x1F1E6 <= n <= 0x1F1FF
        if joined or (ri and odd_ri):
            joined = odd_ri = False
            base, size = ch, 0
            continue
        odd_ri = ri
        base = ch
        # Unassigned code points can report F even outside East Asian blocks.
        if cat == 'Cn':
            size = 2 if 0x20000 <= n <= 0x3FFFD else 1
        else:
            size = 2 if ri or ud.east_asian_width(ch) in 'WF' else 1
        total += size
    return total
