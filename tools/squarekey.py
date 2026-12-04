"""xikeys' icon: Kenney's Numpad + (CC0) as a square key, redrawn at full size from its own measurements. The source is
a white rounded key with the + cut out (a 128 px palette PNG), so its width, corner radius and the +'s size and stroke
are measured and drawn again as clean shapes, the + whole (xihdui's square_key() cuts its arms to fit).
Writes site/art/xikeys-square.png (128 px), and a preview to the path given, if one is."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
FFXI = os.environ.get('XIREFINED_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # (the folder holding the addon repos: this repo's parent)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE = os.path.join(HERE, 'site')
src = Image.open(os.path.join(FFXI, r'xihdui\ui\prompts\keyboard_numpad_plus.png')).convert('RGBA')
al = np.asarray(src)[..., 3].astype(int)
on = al > 128
ys, xs = np.nonzero(on); t, b, l, r = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
W, H = r - l, b - t
key = on[t:b, l:r]
cr = int(np.argmax(key[:, 0]))                      # the corner radius: rows before the left edge column starts
inner = ~key.copy(); inner[:cr, :] = False; inner[H - cr:, :] = False; inner[:, :2] = False; inner[:, W - 2:] = False
hy, hx = np.nonzero(inner)                          # the + hole
ph, pw = hy.max() - hy.min() + 1, hx.max() - hx.min() + 1
stroke = int(inner[:, hx.min()].sum())              # the horizontal arm's thickness, at its left end
print(f'key {W}x{H}, corner {cr}, + {pw}x{ph}, stroke {stroke}')

K = 16                                              # drawn at 16x the source's pixels, then reduced
S = W * K
img = Image.new('RGBA', (S, S))
d = ImageDraw.Draw(img)
d.rounded_rectangle([0, 0, S - 1, S - 1], radius=cr * K, fill=(255, 255, 255, 255))
hole = Image.new('L', (S, S), 0); hd = ImageDraw.Draw(hole)
cx = cy = S / 2; hw, hh, st = pw * K / 2, ph * K / 2, stroke * K / 2
hd.rectangle([cx - hw, cy - st, cx + hw - 1, cy + st - 1], fill=255)
hd.rectangle([cx - st, cy - hh, cx + st - 1, cy + hh - 1], fill=255)
img.putalpha(Image.fromarray(np.minimum(np.asarray(img.getchannel('A')), 255 - np.asarray(hole)).astype(np.uint8)))
pad = round(S * 0.04)
out = Image.new('RGBA', (S + 2 * pad, S + 2 * pad)); out.alpha_composite(img, (pad, pad))
out.resize((256, 256), Image.LANCZOS).save(os.path.join(SITE, 'art', 'xikeys-square.png'), optimize=True)   # navicons.py and navpicks.py use it
if len(sys.argv) > 1:
    pv = Image.new('RGBA', (560, 300), (49, 48, 90, 255))
    pv.alpha_composite(src.resize((256, 256), Image.NEAREST), (10, 20)); pv.alpha_composite(out.resize((256, 256), Image.LANCZOS), (290, 20))
    pv.save(sys.argv[1])
print('ok')
