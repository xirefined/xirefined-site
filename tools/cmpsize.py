"""For every Compare pair: the drawn shape's box on each side, in game texels (xihdui's measured at its own scale), and
how far apart they are. Lists the pairs whose shapes differ in size or place by more than a texel or 10%."""
import json, os
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = os.path.join(H, 'site', 'art', 'cmp')
idx = json.load(open(os.path.join(C, 'index.json'), encoding='utf-8'))
def box(p, thr=0.25):
    a = np.asarray(Image.open(p).convert('RGBA'))[..., 3] / 255.0
    ys, xs = np.nonzero(a > thr)
    return (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1, a.shape[1], a.shape[0]) if len(xs) else None
rows = []
for piece, its in idx.items():
    for it in its:
        if not it.get('orig') or it['key'].startswith('font'): continue
        g, h = box(os.path.join(C, it['key'] + '-orig.png')), box(os.path.join(C, it['key'] + '.png'))
        if not g or not h: continue
        s = h[4] / g[4]                                   # xihdui px per game texel
        hb = [v / s for v in h[:4]]
        gw, gh, hw, hh = g[2] - g[0], g[3] - g[1], hb[2] - hb[0], hb[3] - hb[1]
        dw, dh = hw - gw, hh - gh
        off = max(abs(hb[0] - g[0]), abs(hb[1] - g[1]), abs(hb[2] - g[2]), abs(hb[3] - g[3]))
        big = max(abs(dw) / max(gw, 1), abs(dh) / max(gh, 1))
        if off > 1.0 and big > 0.10:
            rows.append((it['key'], round(gw, 1), round(gh, 1), round(hw, 1), round(hh, 1), round(big * 100), round(off, 1)))
rows.sort(key=lambda r: -r[5])
print('%-22s %-12s %-14s %s' % ('piece', 'game w x h', 'xihdui w x h', 'size off %, edge off (texels)'))
for r in rows: print('%-22s %-12s %-14s %s%%, %s' % (r[0], f'{r[1]}x{r[2]}', f'{r[3]}x{r[4]}', r[5], r[6]))
print(len(rows), 'pairs differ')
