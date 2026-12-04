"""Audit of the Compare entries: duplicates (the same pictures as another entry), size at the game's scale, and how much
xihdui's picture differs from the game's at the game's size (how much there is to see). Writes cmpaudit.json."""
import hashlib, json, os
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = os.path.join(H, 'site', 'art', 'cmp')
idx = json.load(open(os.path.join(C, 'index.json'), encoding='utf-8'))
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16] if os.path.exists(p) else None
rows, seen = [], {}
for piece, its in idx.items():
    for it in its:
        k = it['key']; hd, og = os.path.join(C, k + '.png'), os.path.join(C, k + '-orig.png')
        sig = (sha(hd), sha(og))
        dup = seen.get(sig); seen.setdefault(sig, k)
        gw, gh = it['game']
        diff = None
        if it.get('orig') and os.path.exists(og):
            # xihdui's at the game's size against the game's: premultiplied mean difference (0-255)
            g = np.asarray(Image.open(og).convert('RGBA')).astype(np.float32) / 255
            h = np.asarray(Image.open(hd).convert('RGBA').resize((g.shape[1], g.shape[0]), Image.BOX)).astype(np.float32) / 255
            pm = lambda a: np.dstack([a[..., :3] * a[..., 3:], a[..., 3:]])
            m = (g[..., 3] > 0.05) | (h[..., 3] > 0.05)
            diff = float(np.abs(pm(g) - pm(h))[m].mean() * 255) if m.any() else 0.0
        rows.append(dict(piece=piece, key=k, label=it.get('label', ''), game=[gw, gh], orig=bool(it.get('orig')), dup_of=dup, diff=diff))
json.dump(rows, open(os.path.join(H, 'cmpaudit.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(rows), 'entries')
print('DUPLICATES:'); [print('  ', r['key'], '=', r['dup_of']) for r in rows if r['dup_of']]
print('TINY (both sides under 10 texels):'); [print('  ', r['key'], r['game']) for r in rows if max(r['game']) < 10]
print('LITTLE TO SEE (mean difference under 4 of 255 at the game size):'); [print('   %-18s %5.1f %s' % (r['key'], r['diff'], r['game'])) for r in rows if r['diff'] is not None and r['diff'] < 4]
print('NO GAME SIDE:'); [print('  ', r['key']) for r in rows if not r['orig']]
