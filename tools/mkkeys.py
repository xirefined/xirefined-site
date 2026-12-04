"""The site's + and 5 key icons: xihdui's own (fonts/make_glyph_atlas.py's square_key and fit_key, copied as they are,
on the same Kenney keycaps in ui/prompts), the keys xihdui draws in the game's hints. Each trimmed to its key and saved
at 256 px: site/art/key-plus.png, site/art/key-5.png.  python mkkeys.py"""
import os
import numpy as np
from PIL import Image
FFXI = os.environ.get('XIREFINED_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # (the folder holding the addon repos: this repo's parent)
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(H, 'site', 'art')
P = os.path.join(FFXI, r'xihdui\ui\prompts')
KEY_SIDE = 86

def square_key(im):                                   # make_glyph_atlas.py, as it is
    a = np.asarray(im)
    ys, xs = np.nonzero(a[..., 3] > 20)
    t, b, l, r = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    w, h = r - l, b - t
    k = a[t:b, l:r]
    edge = k[:, 0, 3] > 20
    cr = int(np.argmax(edge)) if edge.any() else w // 6
    mid = (h - 2 * cr)
    keep = w - 2 * cr
    m0 = cr + (mid - keep) // 2
    sq = np.concatenate([k[:cr], k[m0:m0 + keep], k[h - cr:]], axis=0)
    sqi = Image.fromarray(sq, 'RGBA').resize((KEY_SIDE, KEY_SIDE), Image.LANCZOS)
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    out.paste(sqi, ((im.size[0] - KEY_SIDE) // 2, (im.size[1] - KEY_SIDE) // 2))
    return out

def fit_key(im):                                      # make_glyph_atlas.py, as it is
    a = np.asarray(im)
    ys, xs = np.nonzero(a[..., 3] > 20)
    k = Image.fromarray(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 'RGBA').resize((KEY_SIDE, KEY_SIDE), Image.LANCZOS)
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    out.paste(k, ((im.size[0] - KEY_SIDE) // 2, (im.size[1] - KEY_SIDE) // 2))
    return out

for fn, src, name in ((square_key, 'keyboard_numpad_plus', 'key-plus'), (fit_key, 'keyboard_5', 'key-5')):
    k = fn(Image.open(os.path.join(P, src + '.png')).convert('RGBA'))
    k = k.crop(k.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox())
    k.resize((256, 256), Image.LANCZOS).save(os.path.join(OUT, name + '.png'), optimize=True)
    print(name, k.size)
