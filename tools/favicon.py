"""The site's favicons from the XI button: rbutton.py's xi-button.png, made from the button sheet the wordmark uses.
Writes site/favicon.ico (16, 32, 48), art/icon-192.png and art/apple-touch-icon.png (180, on the site's ground).
  python favicon.py <xi-button.png> <the site folder>"""
import sys, os
import numpy as np
from PIL import Image

src, site = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGBA')
a = np.asarray(im)[..., 3]
# the ball's own edge (its soft shadow left out), so it fills a tab's tiny square
ys, xs = np.where(a > 128)
l, t, r, b = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
side = max(r - l, b - t)
cx, cy = (l + r) / 2, (t + b) / 2
pad = side * 0.02
box = (round(cx - side / 2 - pad), round(cy - side / 2 - pad), round(cx + side / 2 + pad), round(cy + side / 2 + pad))
ball = im.crop(box)
print('ball', box, ball.size)

ball.resize((48, 48), Image.LANCZOS).save(os.path.join(site, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
ball.resize((192, 192), Image.LANCZOS).save(os.path.join(site, 'art', 'icon-192.png'), optimize=True)
# Apple's home-screen icon: no transparency (it would show black), so the ball on the site's own ground, #0f0d24
apple = Image.new('RGBA', (180, 180), (0x0f, 0x0d, 0x24, 255))
s = 150
apple.alpha_composite(ball.resize((s, s), Image.LANCZOS), ((180 - s) // 2, (180 - s) // 2))
apple.convert('RGB').save(os.path.join(site, 'art', 'apple-touch-icon.png'), optimize=True)
print('ok')
