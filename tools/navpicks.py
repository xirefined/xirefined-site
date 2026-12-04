"""The xihdui session's icon picks (2026-11-30), cut from xihdui main's built sheets (fonts/out/ui), into site/art/nav2/.
Regions are game texels; scale is HD pixels per texel. Prints a preview to the path given."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw

FFXI = os.environ.get('XIREFINED_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # (the folder holding the addon repos: this repo's parent)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(HERE, 'site'); OUT = os.path.join(SITE, 'art', 'nav2'); os.makedirs(OUT, exist_ok=True)
X = os.path.join(FFXI, r'xihdui'); UI = os.path.join(X, r'fonts\out\ui')
def m2x(*c): return np.array([v * 2 / 255 for v in c])
MENU, SAMPLE_LS = m2x(0x61, 0x61, 0x80), m2x(0x80, 0x68, 0x30)
PICK = {  # name: (file, region in texels or None, scale, tint, why)
    'xihdui': (os.path.join(SITE, 'art', 'badge-xihdui.png'), None, 1, None, 'the xh button (the cursor was too faint at menu size)'),
    'ximap': ('ustatshd', (64, 96, 96, 128), 4, None, 'the M globe'),
    'xirange': ('parts', (39, 49, 62, 62), 8, None, 'the large red target flag'),
    'xiperf': ('netarrow', (0, 26, 16, 32), 8, None, 'the network arrow'),
    'xiwide': ('corner', None, 4, None, 'a window corner: the frame and shape of the screen'),
    'imguiscale': ('buttons', (0, 0, 16, 16), 4, MENU, 'the round menu button, in the game\'s colour'),
    'xikeys': (os.path.join(SITE, 'art', 'xikeys-square.png'), None, 1, None, 'the Numpad + keycap (Kenney, CC0)'),
    'home': (os.path.join(SITE, 'art', 'xi-button.png'), None, 1, None, 'the XI button'),
    'addons': ('ustatshd', (96, 64, 128, 96), 4, None, 'the three blue dots'),
    'install': ('ustatshd', (128, 32, 160, 64), 4, None, 'the chest'),
    'setup': ('ustatshd', (224, 96, 256, 128), 4, None, 'the two arrows in a ball'),
    'compare': ('ustatshd', (32, 160, 64, 192), 4, None, 'the blue "i"'),
    'docs': (os.path.join(SITE, 'art', 'cmp', 'statusicons-1.png'), None, 1, None, 'a page'),
    'help': (os.path.join(SITE, 'art', 'cmp', 'question-0.png'), None, 1, None, 'the new adventurer''s "?"'),
    'compat': ('ustatshd', (0, 64, 32, 96), 4, SAMPLE_LS, 'the linkpearl, in a sample linkshell colour'),
    'news': ('ustatshd', (192, 64, 224, 96), 4, None, 'the yellow star'),
}
tiles = []
for name, (src, region, S, tint, why) in PICK.items():
    path = src if os.path.isabs(src) else os.path.join(UI, src + '.png')
    im = Image.open(path).convert('RGBA')
    if region == 'frame':                                  # one cursor frame: the right half of the first row
        w, h = im.size; im = im.crop((w // 2, 0, w, h // 3))
    elif region:
        im = im.crop(tuple(v * S for v in region))
    if tint is not None:
        a = np.asarray(im).astype(np.float32) / 255; a[..., :3] = (a[..., :3] * tint).clip(0, 1)
        im = Image.fromarray((a * 255).round().astype(np.uint8), 'RGBA')
    if im.getchannel('A').getextrema()[1] <= 0x90:      # a game-style cut: alpha 0x80 is fully opaque on screen
        im.putalpha(im.getchannel('A').point(lambda v: min(255, v * 2)))
    bb = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    if bb: im = im.crop(bb)
    side = max(im.size); pad = round(side * 0.04)
    sq = Image.new('RGBA', (side + 2 * pad, side + 2 * pad)); sq.alpha_composite(im, ((sq.width - im.width) // 2, (sq.height - im.height) // 2))
    sq = sq.resize((256, 256), Image.LANCZOS); sq.save(os.path.join(OUT, name + '.png'), optimize=True)
    t = Image.new('RGBA', (190, 170), (49, 48, 90, 255)); t.alpha_composite(sq.resize((96, 96), Image.LANCZOS), (47, 8))
    d = ImageDraw.Draw(t); d.text((6, 110), name, fill=(242, 200, 100, 255)); d.text((6, 126), why[:32], fill=(255, 255, 255, 255)); d.text((6, 140), why[32:64], fill=(255, 255, 255, 255))
    tiles.append(t)
sh = Image.new('RGBA', (7 * 190, 2 * 170)); [sh.paste(t, ((i % 7) * 190, (i // 7) * 170)) for i, t in enumerate(tiles)]
sh.save(sys.argv[1]); print('ok')
