"""The round menu button from a fresh render of xihdui main's ui/buttons.py (K=64, the round piece is its own lit sphere),
lettered like the logo (Nimbus Sans L Bold Italic, white, dark outline, soft shadow). Writes, into OUT:
  badge-<addon>.png (128 px, the short name), wordmark-192.png / wordmark-96.png (XI button + "refined").
  python rbutton.py <sheet64.png> <out dir>"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FFXI = os.environ.get('XIREFINED_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # (the folder holding the addon repos: this repo's parent)
SHEET, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(FFXI, r'xihdui\fonts\out\extfonts\NimbusSanL-BoldItal.ttf')
K, SIZE = 64, 1024
big = np.asarray(Image.open(SHEET).convert('RGBA'), np.float32) / 255
piece = big[: 14 * K, : 14 * K].copy()                 # the round piece: centre (7, 7), radius 7 texels
yy, xx = np.mgrid[0:piece.shape[0], 0:piece.shape[1]]
dist = np.hypot((xx + 0.5) / K - 7.0, (yy + 0.5) / K - 7.0) - 7.0
piece[..., 3] = np.clip(0.5 - dist * K, 0, 1)          # the body alone, a true circle
rgb = (piece[..., :3] * np.array([0x61, 0x61, 0x80]) * 2 / 255).clip(0, 1)   # on screen: texel x 2 x #616180
btn = Image.fromarray((np.dstack([rgb, piece[..., 3:]]) * 255).round().astype(np.uint8), 'RGBA')

def lettered(text, size_frac, centre_on_x=False):
    """The button on a see-through square, a soft shadow under it, and the letters (as make_logo.py draws them)."""
    im = Image.new('RGBA', (SIZE, SIZE))
    m = int(SIZE * 0.06); bs = SIZE - 2 * m
    sa = Image.new('L', (SIZE, SIZE), 0)
    ImageDraw.Draw(sa).ellipse([m, m + SIZE * 0.022, m + bs, m + bs + SIZE * 0.022], fill=150)
    sh = Image.new('RGBA', (SIZE, SIZE), (5, 5, 20, 0)); sh.putalpha(sa.filter(ImageFilter.GaussianBlur(SIZE * 0.025)))
    im.alpha_composite(sh)
    im.alpha_composite(btn.resize((bs, bs), Image.LANCZOS), (m, m))
    fnt = ImageFont.truetype(FONT, int(bs * size_frac))
    l, t, r, b = fnt.getbbox(text)
    if centre_on_x: _, t, _, b = fnt.getbbox('x')
    x, y = SIZE / 2 - (l + r) / 2, SIZE / 2 - (t + b) / 2
    draw_text(im, (x, y), text, fnt)
    return im, fnt, (x, y), m, bs

def draw_text(im, xy, text, fnt):
    x, y = xy
    ts = Image.new('RGBA', im.size)
    ImageDraw.Draw(ts).text((x + SIZE * 0.016, y + SIZE * 0.02), text, font=fnt, fill=(10, 10, 30, 170))
    im.alpha_composite(ts.filter(ImageFilter.GaussianBlur(SIZE * 0.01)))
    ol = Image.new('RGBA', im.size)
    ImageDraw.Draw(ol).text((x, y), text, font=fnt, fill=(20, 20, 45, 255), stroke_width=int(SIZE * 0.013), stroke_fill=(20, 20, 45, 255))
    im.alpha_composite(ol)
    ImageDraw.Draw(im).text((x, y), text, font=fnt, fill=(255, 255, 255, 255))

# the addon buttons
for mod, txt in {'xihdui': 'xh', 'ximap': 'xm', 'xirange': 'xr', 'xiperf': 'xp', 'xiwide': 'xw', 'imguiscale': 'ig', 'xikeys': 'xk'}.items():
    im, *_ = lettered(txt, 0.50, centre_on_x=True)
    im.resize((256, 256), Image.LANCZOS).save(os.path.join(OUT, f'badge-{mod}.png'), optimize=True)

# the wordmark: the XI button (the logo's letter size: 0.45 of the button), then "refined" on the same baseline
im, fnt, (x, y), m, bs = lettered('XI', 0.45)
im.resize((256, 256), Image.LANCZOS).save(os.path.join(OUT, 'xi-button.png'), optimize=True)   # the XI button alone
a = np.asarray(im)[..., 3]; ys = np.where(a.max(1) > 8)[0]
top, bot = ys.min(), ys.max() + 1
word = 'refined'; gap = SIZE * 0.035
wb = fnt.getbbox(word)
W = int(m + bs + gap + wb[2] + SIZE * 0.05)
wm = Image.new('RGBA', (W, SIZE)); wm.alpha_composite(im, (0, 0))
draw_text(wm, (m + bs + gap - wb[0], y), word, fnt)
wm = wm.crop((0, top, W, bot))
for hgt in (192, 96):
    wm.resize((round(wm.width * hgt / wm.height), hgt), Image.LANCZOS).save(os.path.join(OUT, f'wordmark-{hgt}.png'), optimize=True)
print('ok', OUT)
