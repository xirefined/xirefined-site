"""Compare pairs cut by hand from xihdui's built sheets, for pieces the registry gives no place for, and the big font cut
again so it can be read. Each: xihdui's picture, and the same reduced to the game's size. Adds to (or replaces in)
site/art/cmp/index.json. Run after cmpart2.py, before cmpalpha.py.  python cmpextra.py [preview.png]"""
import json, os, sys
import numpy as np
from PIL import Image

FFXI = os.environ.get('XIREFINED_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # (the folder holding the addon repos: this repo's parent)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CMP = os.path.join(HERE, 'site', 'art', 'cmp')
UI = os.path.join(FFXI, r'xihdui\fonts\out\ui')

def shrink(hd, S):
    """the game's size: premultiplied, each texel the mean of its S x S pixels"""
    a = np.asarray(hd.convert('RGBA')).astype(np.float32) / 255
    h, w = a.shape[0] // S, a.shape[1] // S; a = a[:h * S, :w * S]
    pm = (a[..., :3] * a[..., 3:]).reshape(h, S, w, S, 3).mean((1, 3)); al = a[..., 3].reshape(h, S, w, S).mean((1, 3))
    return Image.fromarray((np.dstack([pm / np.maximum(al[..., None], 1e-6), al]) * 255).round().astype(np.uint8), 'RGBA')

def keep_shapes(im, n):
    """only the n largest shapes (a faint stray mark beside them, left from the sheet's neighbours, is dropped)"""
    a = np.asarray(im).copy(); m = a[..., 3] > 40
    lab = np.zeros(m.shape, np.int32); sizes = [0]; k = 0
    for y, x in zip(*np.nonzero(m)):
        if lab[y, x]: continue
        k += 1; stack = [(y, x)]; lab[y, x] = k; cnt = 0
        while stack:
            cy, cx = stack.pop(); cnt += 1
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = cy + dy, cx + dx
                if 0 <= yy < m.shape[0] and 0 <= xx < m.shape[1] and m[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = k; stack.append((yy, xx))
        sizes.append(cnt)
    big = sorted(range(1, k + 1), key=lambda i: -sizes[i])[:n]
    keep = np.isin(lab, big)
    # the shapes' soft edges too: whatever lies within 3 px of a kept shape
    from PIL import ImageFilter
    near = np.asarray(Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
    a[~near] = 0
    return Image.fromarray(a, 'RGBA')

def wrap(sheet, bands, width, S):
    """rows of the sheet (y0, y1 in px), each cut into pieces `width` px wide and stacked: a long line made a block"""
    pieces = []
    for y0, y1, x0, x1 in bands:
        for x in range(x0, x1, width): pieces.append(sheet.crop((x, y0, min(x + width, x1), y1)))
    H = sum(p.height for p in pieces); out = Image.new('RGBA', (width, H)); y = 0
    for p in pieces: out.alpha_composite(p, (0, y)); y += p.height
    h = (out.height // S) * S
    return out.crop((0, 0, width, h))

idx_path = os.path.join(CMP, 'index.json'); idx = json.load(open(idx_path, encoding='utf-8'))
made = []
def add(piece, items):
    idx[piece] = []
    for key, label, hd, S, src in items:
        game = shrink(hd, S); hd = hd.crop((0, 0, game.width * S, game.height * S))
        hd.save(os.path.join(CMP, key + '.png'), optimize=True)   # xihdui's only: no smaller copy (never a stand-in "before")
        idx[piece].append({'key': key, 'label': label, 'game': [game.width, game.height], 'hd': [hd.width, hd.height], 'src': src})
        made.append((key, hd, game)); print(key, hd.size, game.size)

# the male and female signs on the window title sheet: menu2fon texels (114, 0)-(162, 18), at 4x
m2 = Image.open(os.path.join(UI, 'menu2fon.png')).convert('RGBA'); S = m2.width // 256
add('Male and female signs on the window title sheet',
    [('signs-0', '', keep_shapes(m2.crop((114 * S, 0, 162 * S, 18 * S)), 2), S, f'fonts\\out\\ui\\menu2fon.png texels (114, 0, 162, 18) at {S}x, the two signs alone')])

# the conquest map's region balls: the small icon sheet's cells (0, 32) grey and (64, 32) tan, 16 texels, at 8x
ic = Image.open(os.path.join(UI, 'icons128.png')).convert('RGBA'); S = ic.width // 128
add("The conquest map's region balls (a grey and a tan one on the small icon sheet)",
    [(f'conquestballs-{n}', lab, ic.crop((x * S, y * S, (x + 16) * S, (y + 16) * S)), S, f'fonts\\out\\ui\\icons128.png texels ({x}, {y}, {x + 16}, {y + 16}) at {S}x')
     for n, (lab, x, y) in enumerate((('grey', 0, 32), ('tan', 64, 32)))])

# the big font: the game's sheet is 2048 wide (fonts/out/ref/bigfont.tex), xihdui's twice that; a row is one long
# line, so a few rows are cut into pieces and stacked, to be read: Latin (punctuation and digits, lower case,
# capitals), kana, and kanji. (cmporig.py cuts the game's the same way, from the same rows.)
bf = Image.open(os.path.join(UI, 'bigfont.png')).convert('RGBA'); S = bf.width // 2048
W = 512 * S                                                       # a quarter of a row a line
add("The big font's letters (chat log, Help line; Latin, kana, kanji)", [
    ('bigfont-0', 'Latin', wrap(bf, [(0, 64, 0, 2048), (64, 128, 0, 2048), (256, 320, 0, 2048)], W, S), S,
     f'fonts\\out\\ui\\bigfont.png, three rows of Latin (texels y 0-64, 128-160, x 0-1024), at {S}x, cut into lines'),
    ('bigfont-1', 'kana', wrap(bf, [(320, 384, 0, 2048), (384, 448, 0, 2048)], W, S), S, f'fonts\\out\\ui\\bigfont.png, two rows of kana (texels y 160-224, x 0-1024), at {S}x, cut into lines'),
    ('bigfont-2', 'kanji', wrap(bf, [(1600, 1664, 0, 2048), (1664, 1728, 0, 2048)], W, S), S, f'fonts\\out\\ui\\bigfont.png, two rows of kanji (texels y 800-864, x 0-1024), at {S}x, cut into lines'),
])
json.dump(idx, open(idx_path, 'w', encoding='utf-8'), ensure_ascii=False)
if len(sys.argv) > 1:
    Wd = max(hd.width + g.width * S + 60 for _, hd, g in made); H = sum(max(hd.height, g.height * 4) + 30 for _, hd, g in made)
    pv = Image.new('RGBA', (Wd, H), (49, 48, 90, 255)); y = 10
    for k, hd, g in made:
        z = hd.width // g.width
        pv.alpha_composite(g.resize((g.width * z, g.height * z), Image.BILINEAR), (10, y)); pv.alpha_composite(hd, (g.width * z + 40, y))
        y += hd.height + 30
    pv.save(sys.argv[1])
