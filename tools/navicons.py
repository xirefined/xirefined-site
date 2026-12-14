"""Menu and addon icons chosen by meaning, from xihdui's own pictures (and Kenney's CC0 key prompt for xikeys):
each cropped to its picture, square, 256 px, into site/art/nav/. Prints a labelled preview to the path given;
names after it remake only those icons."""
import os, sys
from PIL import Image, ImageDraw

FFXI = os.environ.get('XIREFINED_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # (the folder holding the addon repos: this repo's parent)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(HERE, 'site'); OUT = os.path.join(SITE, 'art', 'nav'); os.makedirs(OUT, exist_ok=True)
X = os.path.join(FFXI, r'xihdui')
CMP = os.path.join(SITE, 'art', 'cmp')
PICK = {   # name: (source, crop box as fractions or None, why)
    'xihdui': (os.path.join(CMP, 'cursor-0.png'), (0, 0, 0.5, 170 / 512), 'the menu cursor, the gold gem\'s first frame: the game\'s own UI (the user\'s pick, 2026-12-14: the xh button echoed the logo)'),
    'ximap': (os.path.join(X, r'ui\art\globe_cg.png'), None, 'the M globe: the world map'),
    'xirange': (os.path.join(CMP, 'mapheads-0.png'), (0, 0, 1 / 3, 1 / 2), 'a Wide Scan arrow: where your target is (the user\'s pick, 2026-12-14, over the red Locked triangle, which xiwide\'s triangles now resembled)'),
    'xiperf': (os.path.join(CMP, 'statusicons-2.png'), None, 'the pulse line: how the game runs'),
    'xiwide': (os.path.join(CMP, 'triangles-0.png'), 'outward', 'the two white triangles, side by side facing out: the width of the picture (the user\'s pick, 2026-12-14, over the window frame)'),
    'imguiscale': (os.path.join(CMP, 'statusicons-1.png'), None, 'a page: the windows it scales'),
    'xikeys': (os.path.join(SITE, 'art', 'key-plus.png'), None, 'the + key it adds, as xihdui draws it in hints (mkkeys.py)'),
    'home': (os.path.join(CMP, 'flagicons-2.png'), None, 'the gold flag (the user\'s pick, 2026-11-30: the XI button repeated the logo above it)'),
    'addons': (os.path.join(X, r'ui\art\linkpearl.png'), None, 'the linkpearl: the set that goes together'),
    'install': (os.path.join(CMP, 'returnarrow-0.png'), None, 'the cyan Return arrow: put it in (the user\'s pick, 2026-11-30: the CG chest was not stylised like the others)'),
    'setup': (os.path.join(CMP, 'statusicons-0.png'), None, 'the "?": a guided setup'),
    'compare': (os.path.join(X, r'ui\art\orb_arrows.png'), None, 'the two arrows: before and after'),
    'docs': (os.path.join(CMP, 'infoicon-0.png'), None, 'the blue "i": information'),
    'help': (os.path.join(X, r'ui\art\question_cg.png'), None, 'the new adventurer''s "?": asking for help'),
    'trouble': (os.path.join(CMP, 'bangorbs-1.png'), None, 'the red "!" orb: something is wrong'),
    'compat': (os.path.join(SITE, 'art', 'banner_blue.png'), None, 'the blue banner: on the same side'),
    'news': (os.path.join(X, r'ui\art\wakaba.png'), None, "the wakaba mark: the game's sign for new"),
}
tiles = []
ONLY = set(sys.argv[2:])   # names after the preview path: remake only those (the rest keep their files)
for name, (path, box, why) in PICK.items():
    if ONLY and name not in ONLY: continue
    im = Image.open(path).convert('RGBA')
    if im.getchannel('A').getextrema()[1] <= 0x90:      # game-style art: alpha 0x80 is fully opaque on screen
        im.putalpha(im.getchannel('A').point(lambda v: min(255, v * 2)))
    if box == 'outward':      # a sheet's two triangles (left one above, right one below) set side by side, half a width apart
        tight = lambda t: t.crop(t.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox())
        l, r = tight(im.crop((0, 0, im.width, im.height // 2))), tight(im.crop((0, im.height // 2, im.width, im.height)))
        pair = Image.new('RGBA', (l.width + l.width // 2 + r.width, max(l.height, r.height)))
        pair.alpha_composite(l, (0, (pair.height - l.height) // 2)); pair.alpha_composite(r, (pair.width - r.width, (pair.height - r.height) // 2))
        im, box = pair, None
    if box:
        w, h = im.size; im = im.crop((round(box[0] * w), round(box[1] * h), round(box[2] * w), round(box[3] * h)))
    bb = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    if bb: im = im.crop(bb)
    side = max(im.size); pad = round(side * 0.04)
    sq = Image.new('RGBA', (side + 2 * pad, side + 2 * pad)); sq.alpha_composite(im, ((sq.width - im.width) // 2, (sq.height - im.height) // 2))
    sq = sq.resize((256, 256), Image.LANCZOS); sq.save(os.path.join(OUT, name + '.png'), optimize=True)
    t = Image.new('RGBA', (190, 190), (49, 48, 90, 255)); t.alpha_composite(sq.resize((96, 96), Image.LANCZOS), (47, 8))
    d = ImageDraw.Draw(t); d.text((6, 110), name, fill=(242, 200, 100, 255))
    words, line, y = why.split(), '', 128
    for wd in words:
        if len(line + ' ' + wd) > 30: d.text((6, y), line, fill=(255, 255, 255, 255)); y += 13; line = wd
        else: line = (line + ' ' + wd).strip()
    d.text((6, y), line, fill=(255, 255, 255, 255)); tiles.append(t)
sh = Image.new('RGBA', (7 * 190, 3 * 190)); [sh.paste(t, ((i % 7) * 190, (i // 7) * 190)) for i, t in enumerate(tiles)]
sh.save(sys.argv[1]); print('ok', len(tiles))
