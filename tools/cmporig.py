"""The game's side of each Compare piece: the game's own picture, cut from the texture xihdui's build extracted from the
game (fonts/out/ref/<sheet>.tex, read with xihdui's tools/textures.py) at exactly the texels xihdui's picture was cut
from, at the game's own size, and drawn as the game draws it (the same tint and additive blend as xihdui's side; the
sheet's opaque alpha, 0x88 or 0xff, as opaque). Writes site/art/cmp/<key>-orig.png and marks the entry "orig" in
index.json. A piece whose xihdui picture has no place on a game sheet (xihdui's own drawings: crests, the Locked
triangle, the lettering samples) gets none, and the page shows xihdui's alone.
  python cmporig.py [proof.png]   (after cmpart2.py, cmpextra.py and fontcmp.py)"""
import json, os, re, sys
import numpy as np
from PIL import Image

FFXI = os.environ.get('XIREFINED_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # (the folder holding the addon repos: this repo's parent)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CMP = os.path.join(HERE, 'site', 'art', 'cmp')
X = os.path.join(FFXI, r'xihdui'); REF = os.path.join(X, 'fonts', 'out', 'ref')
sys.path.insert(0, os.path.join(X, 'tools'))
from textures import load

def m2x(*rgb): return tuple(v * 2 / 255 for v in rgb)
TINT = {'buttons': m2x(0x61, 0x61, 0x80), 'chattabs': m2x(0x61, 0x61, 0x80), 'titlebutton': m2x(0x61, 0x61, 0x80),
        'linkpearl': m2x(0x80, 0x68, 0x30), 'itempearl': m2x(0x80, 0x68, 0x30), 'barfill': m2x(0x80, 0x48, 0x58),
        'maparrow': m2x(0x80, 0x31, 0x41)}   # vertex colour 0x80803141 (the xihdui icons session)
ADDITIVE = {'exclaim', 'returnarrow'}
_cache = {}
def sheet(name):
    """the game's sheet, RGBA floats, its alpha as the game draws it: a sheet topping out near 0x80 doubled (0x80 is
    opaque), a full-range sheet as it is (cmpalpha.py treats xihdui's side the same way)"""
    if name not in _cache:
        p = os.path.join(REF, name + '.tex')
        if not os.path.exists(p): _cache[name] = None
        else:
            a = np.asarray(load(p)[0]).astype(np.float32) / 255
            if a[..., 3].max() <= 0x90 / 255: a[..., 3] = np.clip(a[..., 3] * 2, 0, 1)
            _cache[name] = a
    return _cache[name]

def drawn(a, pid):
    """as the game puts it on screen: additive pieces' black is clear; tinted pieces carry their vertex colour"""
    a = a.copy()
    if pid in ADDITIVE:
        k = a[..., :3].max(-1, keepdims=True)
        a = np.concatenate([np.where(k > 0, a[..., :3] / np.maximum(k, 1e-6), 0), k * a[..., 3:]], -1)
    if pid in TINT: a[..., :3] = (a[..., :3] * np.array(TINT[pid])).clip(0, 1)
    return Image.fromarray((a * 255).round().astype(np.uint8), 'RGBA')

idx_path = os.path.join(CMP, 'index.json'); idx = json.load(open(idx_path, encoding='utf-8'))
made, none = [], []
SRC = re.compile(r'fonts\\out\\ui\\(\w+)\.png(?: texels \((\d+), (\d+), (\d+), (\d+)\))?')
for piece, items in idx.items():
    for it in items:
        if it['key'].startswith('font'): continue            # the lettering: fontcmp.py makes both its sides
        it.pop('orig', None)
        key = it['key']; pid = key.rsplit('-', 1)[0]
        if 'Locked' in (it.get('label') or ''): none.append((key, 'xihdui\'s own triangle, tinted')); continue
        # xihdui's crests are its own drawings (ui/art/crests); the game's are its crest textures (the registry's CRESTS:
        # bcre, scre, ...) and, on the nameplate sheet, three cells (the registry's nationcrests checks)
        CREST_TEX = {'bastok': 'bcre', 'sandoria': 'scre', 'windurst': 'wcre', 'jeuno': 'jcre', 'ahturhgan': 'acre'}
        NAMEPLATE = {'sandoria': (128, 0, 160, 32), 'bastok': (160, 0, 192, 32), 'windurst': (192, 0, 224, 32)}
        cm = re.search(r'ui\\art\\crests\\(\w+)\.png', it.get('src', ''))
        if cm and pid == 'crests' and cm.group(1) in CREST_TEX:
            m = re.match(r'(.*)', f'fonts\\out\\ui\\{CREST_TEX[cm.group(1)]}.png'); m = SRC.search(m.group(1))
        elif cm and pid == 'nationcrests' and cm.group(1) in NAMEPLATE:
            m = SRC.search('fonts\\out\\ui\\ustatshd.png texels (%d, %d, %d, %d)' % NAMEPLATE[cm.group(1)])
        else:
            m = SRC.search(it.get('src', ''))
        if not m: none.append((key, it.get('src', '')[:60])); continue
        name = m.group(1)
        if name.endswith('_track'): name = name[:-6]        # xihdui's track is cut from the game's bars / scroll sheet
        g = sheet(name)
        if g is None: none.append((key, f'no game sheet {name}.tex')); continue
        if pid == 'bigfont':
            # the same rows as xihdui's (its sheet is twice the game's, cell for cell), cut into the same lines
            bands = {'bigfont-0': [(0, 32), (32, 64), (128, 160)], 'bigfont-1': [(160, 192), (192, 224)], 'bigfont-2': [(800, 832), (832, 864)]}[key]
            a = np.concatenate([g[y0:y1, x:x + 512] for y0, y1 in bands for x in (0, 512)], 0)
        elif m.group(2):
            x0, y0, x1, y1 = map(int, m.group(2, 3, 4, 5)); a = g[y0:y1, x0:x1]
        else:
            a = g
        if pid == 'signs':                     # the two signs alone, as on xihdui's side (the dots and logo beside them left out)
            pass
        im = drawn(a, pid)
        if im.getchannel('A').getbbox() is None: none.append((key, 'empty on the game sheet')); continue
        if list(im.size) != list(it['game']):
            if m.group(2) and pid != 'bigfont': none.append((key, f'size {im.size} is not the game size {it["game"]}')); continue
            it['game'] = list(im.size)                       # a whole sheet: its real size is the game's size
        it['src'] = it['src'].split(' | game:')[0] + f' | game: fonts\\out\\ref\\{name}.tex' + (f' texels {m.group(2, 3, 4, 5)}'.replace("'", '') if m.group(2) else ' (whole)')
        im.save(os.path.join(CMP, key + '-orig.png'), optimize=True)
        it['orig'] = True; made.append((key, im))
json.dump(idx, open(idx_path, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(made), 'game originals;', len(none), 'without one:')
for k, why in none: print('  ', k, '-', why)
if len(sys.argv) > 1:                          # a proof sheet: each game original beside xihdui's, at the same size
    rows = []
    for key, im in made:
        hd = Image.open(os.path.join(CMP, key + '.png')).convert('RGBA')
        z = max(1, min(8, 240 // max(im.size)))
        gw, gh = im.width * z, im.height * z
        hd = hd.resize((gw, gh), Image.LANCZOS); g2 = im.resize((gw, gh), Image.NEAREST)
        rows.append((key, g2, hd))
    W = 20 + max(r[1].width * 2 + 30 for r in rows); H = sum(r[1].height + 26 for r in rows) + 10
    pv = Image.new('RGBA', (min(W, 1800), H), (49, 48, 90, 255)); y = 6
    from PIL import ImageDraw
    d = ImageDraw.Draw(pv)
    for key, g2, hd in rows:
        d.text((10, y), key, fill=(242, 200, 100, 255)); y += 14
        pv.alpha_composite(g2, (10, y)); pv.alpha_composite(hd, (20 + g2.width, y)); y += g2.height + 12
    pv.save(sys.argv[1])
