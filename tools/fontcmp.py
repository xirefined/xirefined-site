"""Compare pairs for xihdui's lettering, both sides real, laid out alike so the divider lines up letter for letter:
  the game's: the sample words in the game's own letters, each glyph's cell (xihdui's glyph table records it) cut from
    the game's sheet and set side by side as the game sets them (preview_names.py's game_layout), 1 px a texel;
  xihdui's: the same words from its HD letter sheet (fonts/out/xh_glyphs.bin), each letter where the game's sits
    (xihdui's Square Enix spacing, /xh sqex: the game's cell plus the glyph's sqex shift), outlines first then fills,
    6 px a texel.
The game's sheets: sets 0-3 (names, damage, the small font) 51.DAT's font sheet (fonts/measure.py reads it); set 4 (window
titles) menu2fon.tex; sets 5 and 7 (the title screen's buttons, the keyboard) titlelabels.tex. Writes <key>.png and
<key>-orig.png and adds the pieces to site/art/cmp/index.json. Run after cmpart2.py.  python fontcmp.py [proof.png]"""
import json, os, struct, sys
import numpy as np
from PIL import Image

FFXI = os.environ.get('XIREFINED_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # (the folder holding the addon repos: this repo's parent)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CMP = os.path.join(HERE, 'site', 'art', 'cmp')
X = os.path.join(FFXI, r'xihdui'); OUT = os.path.join(X, 'fonts', 'out')
GAME = os.environ.get('XIREFINED_GAME', '')   # (the folder holding the game's SquareEnix folder: set XIREFINED_GAME)
sys.path.insert(0, os.path.join(X, 'fonts')); sys.path.insert(0, os.path.join(X, 'tools'))
from measure import sheet as font_sheet
from textures import load

meta = json.load(open(os.path.join(OUT, 'xh_glyphs.json'), encoding='utf-8'))
b = open(os.path.join(OUT, 'xh_glyphs.bin'), 'rb').read()
assert b[:4] == b'HDG4'
AW, AH, NL, NG, NP = struct.unpack_from('<5I', b, 4); R = int(round(struct.unpack_from('<f', b, 24)[0]))
off = 32 + NG * 52 + NP * 8                       # header, the glyph table (52 bytes each), the kerning pairs
lv = np.frombuffer(b[off:off + AW * AH * 2], np.uint8).reshape(AH, AW, 2).astype(np.float32) / 255
LUM, ALPHA = lv[..., 0], np.clip(lv[..., 1] * 255 / 0x80, 0, 1)   # alpha is stored with 0x80 as opaque, as the game's

def game_sheet(set_no):
    """the game's sheet holding a letter set: (luminance, alpha with the sheet's opaque value as 1)"""
    if set_no <= 3:
        _, rgba = font_sheet(os.path.join(GAME, 'SquareEnix', 'FINAL FANTASY XI', 'ROM', '119', '51.DAT'))
    else:
        rgba = np.asarray(load(os.path.join(OUT, 'ref', {4: 'menu2fon', 5: 'titlelabels', 7: 'titlelabels'}[set_no] + '.tex'))[0]).astype(np.float32)
    a = rgba[..., 3]; amax = max(float(a.max()), 1)
    return rgba[..., :3].mean(-1) / 255, np.clip(a / amax, 0, 1)

# ASSETS.md's piece -> (set, the lines shown, label)
PIECES = {
    'Names over characters, party names': (0, ['Shamarhaan', 'Volker'], 'names'),
    'Damage numbers': (1, ['1234567890'], 'damage'),
    'Menu labels and buttons (the small font), the macro book buttons': (2, ['Equipment Magic Items', 'Linkshell Config'], 'small'),
    'Window titles drawn by xihdui, their digits and punctuation': (4, ['EQUIPMENT', 'STATUS'], 'titles'),
    'Title screen button letters ("Select Character", "Accept")': (5, ['Select Character', 'Accept'], 'buttons'),
    "The software keyboard's letters, accented letters and symbols (the text-input sheet)": (7, ['abcdefg ABCDEFG', '1234567890 !?@'], 'keyboard'),
    "The underscore in the title screen's version": (0, ['30251110_1'], 'underscore'),
}

def glyph(G, ch):
    return G.get(ch) or G.get('p' + ch)               # punctuation the names set keeps as its own glyphs ("p_", "p:")

def pens(G, text):
    """the game's layout, in texels: each cell after the last (a space as wide as the set's space cell, else half a cell)"""
    widths = [g['cell'][2] for g in G.values() if g.get('cell')]
    space = (G[' ']['cell'][2] if ' ' in G and G[' '].get('cell') else round(0.5 * float(np.median(widths))))
    out, pen = [], 0
    for ch in text:
        g = glyph(G, ch)
        if ch == ' ' or g is None or g.get('kind') == 2 or not g.get('cell'): pen += space; continue
        out.append((g, pen)); pen += g['cell'][2]
    return out, pen

def over(lum, alpha, x, y, l, a):
    h, w = a.shape; x, y = int(round(x)), int(round(y))
    if x < 0 or y < 0 or y + h > alpha.shape[0] or x + w > alpha.shape[1]: return
    ca, cl = alpha[y:y + h, x:x + w], lum[y:y + h, x:x + w]
    cl[:] = (l * a + cl * ca * (1 - a)) / np.maximum(a + ca * (1 - a), 1e-6); ca[:] = a + ca * (1 - a)

def render(set_no, lines):
    G = meta['glyphs_by_set'][set_no]
    gs = [g for g in G.values() if g.get('cell') and g['cell'][3]]
    above = max(g['base'] for g in gs) + 3            # room over the baseline for the tallest letter (and xihdui's outline)
    below = max(g['cell'][3] - g['base'] for g in gs) + 3
    lh = int(np.ceil(above + below))
    lays = [pens(G, t) for t in lines]
    W = max(w for _, w in lays) + 8; H = lh * len(lines) + 4
    gl, ga = game_sheet(set_no)
    g_l, g_a = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
    h_l, h_a = np.zeros((H * R, W * R), np.float32), np.zeros((H * R, W * R), np.float32)
    for n, (ps, _) in enumerate(lays):
        line_base = 2 + n * lh + above                # this line's baseline, in texels
        for g, p in ps:                               # the game's: its cell on the baseline (each glyph's base: its baseline in its cell)
            cx, cy, cw, ch_ = g['cell']
            over(g_l, g_a, 4 + p, int(round(line_base - g['base'])), gl[cy:cy + ch_, cx:cx + cw], ga[cy:cy + ch_, cx:cx + cw])
        for layer in ('ink', 'fill'):                 # xihdui's: each letter where the game's sits, outlines first
            for g, p in ps:
                if not g.get(layer): continue
                sx, sy, sw, sh = g[layer]
                x = (4 + p + (g.get('sqex') or 0)) * R - g['ox']
                y = (line_base - g['base']) * R + g['base'] * R - g['oy']    # the glyph's own baseline on the line's
                over(h_l, h_a, x, y, LUM[sy:sy + sh, sx:sx + sw], ALPHA[sy:sy + sh, sx:sx + sw])
    # trimmed to the ink of either side, in whole texels, the same box for both
    ys, xs = np.nonzero((g_a > 0.02) | (h_a.reshape(H, R, W, R).max((1, 3)) > 0.02))
    x0, x1, y0, y1 = max(0, xs.min() - 1), min(W, xs.max() + 2), max(0, ys.min() - 1), min(H, ys.max() + 2)
    game = Image.fromarray((np.dstack([g_l, g_l, g_l, g_a])[y0:y1, x0:x1] * 255).round().astype(np.uint8), 'RGBA')
    hd = Image.fromarray((np.dstack([h_l, h_l, h_l, h_a])[y0 * R:y1 * R, x0 * R:x1 * R] * 255).round().astype(np.uint8), 'RGBA')
    return game, hd

idx_path = os.path.join(CMP, 'index.json'); idx = json.load(open(idx_path, encoding='utf-8'))
made = []
for piece, (set_no, lines, key) in PIECES.items():
    game, hd = render(set_no, lines)
    k = f'font{key}-0'
    # every letter must have its game cell, or the game's side would not be the same words: then xihdui's alone
    G = meta['glyphs_by_set'][set_no]
    whole = all(ch == ' ' or ((glyph(G, ch) or {}).get('cell') or [0, 0, 0, 0])[2] > 0 for t in lines for ch in t)
    hd.save(os.path.join(CMP, k + '.png'), optimize=True)
    if whole: game.save(os.path.join(CMP, k + '-orig.png'), optimize=True)
    else:
        try: os.remove(os.path.join(CMP, k + '-orig.png'))
        except OSError: pass
        print(k, ': a letter has no game cell, so no game side')
    src = {0: '51.DAT', 1: '51.DAT', 2: '51.DAT', 4: 'menu2fon.tex', 5: 'titlelabels.tex', 7: 'titlelabels.tex'}[set_no]
    idx[piece] = [{'key': k, 'label': ' / '.join(lines), 'game': [game.width, game.height], 'hd': [hd.width, hd.height], 'orig': whole,
                   'src': f'fonts\\out\\xh_glyphs.bin, letter set {set_no}, each letter where the game\'s sits (Square Enix spacing)'
                          + (f' | game: the same words in the game\'s own letters, from {src}' if whole else '')}]
    made.append((k, game, hd)); print(k, 'game', game.size, 'xihdui', hd.size)
json.dump(idx, open(idx_path, 'w', encoding='utf-8'), ensure_ascii=False)
if len(sys.argv) > 1:
    W = max(hd.width for _, _, hd in made) + 20; H = sum(hd.height * 2 + 40 for _, _, hd in made)
    pv = Image.new('RGBA', (W, H), (49, 48, 90, 255)); y = 10
    for k, game, hd in made:
        pv.alpha_composite(game.resize(hd.size, Image.NEAREST), (10, y)); y += hd.height + 6
        pv.alpha_composite(hd, (10, y)); y += hd.height + 34
    pv.save(sys.argv[1])
