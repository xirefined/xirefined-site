"""Each Compare pair's opacity: the game sheet's raw opaque value, and the most opaque pixel shown on each side."""
import sys, json, re, os
import numpy as np
from PIL import Image
FFXI = os.environ.get('XIREFINED_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # (the folder holding the addon repos: this repo's parent)
sys.path.insert(0, os.path.join(FFXI, r'xihdui\tools'))
from textures import load
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = os.path.join(H, 'site', 'art', 'cmp')
idx = json.load(open(os.path.join(C, 'index.json'), encoding='utf-8'))
for p, its in idx.items():
    for it in its:
        if not it.get('orig'): continue
        m = re.search(r'game: fonts.out.ref.(\w+)\.tex', it['src'])
        g = int(np.asarray(load(os.path.join(FFXI, rf'xihdui\fonts\out\ref\{m.group(1)}.tex'))[0])[..., 3].max()) if m else None
        h = int(np.asarray(Image.open(os.path.join(C, it['key'] + '.png')).convert('RGBA'))[..., 3].max())
        o = int(np.asarray(Image.open(os.path.join(C, it['key'] + '-orig.png')).convert('RGBA'))[..., 3].max())
        if abs(h - o) > 12 or h < 240:
            print(it['key'], '| game sheet raw opaque', g, '| xihdui side max', h, '| game side max', o)
