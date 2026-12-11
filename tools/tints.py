"""How the game colours each Compare piece as it draws it: the vertex colour, measured by the xihdui icons session from
303 captures (2026-11-30; tools/probe.py). On screen, colour = texel x vertex colour x 2, alpha = texel x vertex alpha x 2.
The doubling of alpha is done elsewhere (cmpalpha.py for xihdui's side, cmporig.py for the game's), so here alpha is
scaled by vertex alpha / 0x80. Both sides of a pair get the same tint, so the pair matches the screen.
TINTS: key -> [(region in game texels or None for the whole piece, rgb, vertex alpha)], later entries over earlier ones."""
import numpy as np

TINTS = {
    'buttons-0': [(None, 0x616180, 0xa9)],                       # the menu pills (the pressed third row is 613c20; normal shown)
    'titlebutton-0': [(None, 0x616180, 0xa9)],
    'chattabs-0': [(None, 0x616169, 0x91)], 'chattabs-1': [(None, 0x616169, 0x91)],
    'barfill-0': [(None, 0x612121, 0xa9)],                       # the HP fill (MP and TP fills use other colours)
    'mpbar-0': [(None, 0x494921, 0xa9)],
    'redcorner-0': [(None, 0x806161, 0x91)],
    'scrollbar-1': [(None, 0x804141, 0x91)],                     # the scroll track (scroll 58,0)
    'compassletters-0': [(None, 0x616161, 0xc0), ((0, 0, 16, 16), 0x804141, 0xc0)],   # E S W grey; N red
    'maparrow-0': [(None, 0x803141, 0x80)],                      # the player's point
    # the Wide Scan arrow's frames, blue (the icons session, 2026-12-01: ximap /xm status and the capture scan; 2080a0 also
    # seen, c02080f0 the common case). Its cell 1,41-21,64 is also the player's point: here the main picture's arrow frame
    'mapheads-0': [(None, 0x2080f0, 0xc0)],
    'linkpearl-0': [(None, 0xd4a0a0, 0x80)], 'itempearl-0': [(None, 0xd4a0a0, 0x80)],  # a linkshell colour seen in game
    'flags-1': [(None, 0x805020, 0xc0)],                         # the large red flag (parts 42,51,60,60)
    'triangles-1': [(None, 0x802121, 0x91)],                     # the Locked triangles
}

def apply(key, a, S):
    """a: float RGBA (H, W, 4), S pixels per game texel. Tinted in place where the key has a tint; returns a note."""
    t = TINTS.get(key)
    if not t: return ''
    src = a.copy()                                               # every entry tints the untinted texels
    for region, rgb, va in t:
        c = np.array([(rgb >> 16) & 255, (rgb >> 8) & 255, rgb & 255], np.float32) * 2 / 255
        if region:
            x0, y0, x1, y1 = (int(round(v * S)) for v in region); sl = (slice(y0, y1), slice(x0, x1))
        else:
            sl = (slice(None), slice(None))
        a[sl + (slice(0, 3),)] = (src[sl][..., :3] * c).clip(0, 1)
        a[sl + (3,)] = (src[sl][..., 3] * va / 0x80).clip(0, 1)
    return 'in the colours the game draws it'
