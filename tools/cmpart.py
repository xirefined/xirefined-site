"""Pictures for the Compare page: xihdui's own drawing of each piece that has one, from the repo's ui/art (the
drawings) or xihdui's built UI textures (fonts/out/ui, only files or crops that hold xihdui-drawn pieces alone; nothing
enlarged from the game). Writes site/art/cmp/<key>.png (up to 200 px) and <key>-16.png (the same shrunk to 16 px, the
stand-in for the game's side), and prints the keys."""
import os, json
from PIL import Image

FFXI = os.environ.get('XIREFINED_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # (the folder holding the addon repos: this repo's parent)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, 'site', 'art', 'cmp'); os.makedirs(OUT, exist_ok=True)
X = os.path.join(FFXI, r'xihdui')
ART = os.path.join(X, 'ui', 'art'); UI = os.path.join(X, 'fonts', 'out', 'ui')

# key: (file, crop box as fractions of the picture or None)
SRC = {
  # the drawings named in ASSETS.md's source column
  'playonline': (os.path.join(ART, 'playonline.png'), None), 'question_cg': (os.path.join(ART, 'question_cg.png'), None),
 'orb_green': (os.path.join(ART, 'orb_green.png'), None),
  'metal_ball': (os.path.join(ART, 'metal_ball.png'), None), 'sphere': (os.path.join(ART, 'sphere.png'), None),
  'token': (os.path.join(ART, 'token.png'), None), 'banners': (os.path.join(ART, 'banners.png'), (0, 0, 1, 1 / 13)),
  'logo': (os.path.join(ART, 'logo.png'), None), 'linkpearl': (os.path.join(ART, 'linkpearl.png'), None),
  'info_cg': (os.path.join(ART, 'info_cg.png'), None), 'dots_flat': (os.path.join(ART, 'dots_flat.png'), None),
  'star_flat': (os.path.join(ART, 'star_flat.png'), None), 'se_ball': (os.path.join(ART, 'se_ball.png'), None),
  'orb_arrows': (os.path.join(ART, 'orb_arrows.png'), None), 'globe_cg': (os.path.join(ART, 'globe_cg.png'), None),
  'wakaba': (os.path.join(ART, 'wakaba.png'), None), 'offline_flat': (os.path.join(ART, 'offline_flat.png'), None),
  'mark_petal': (os.path.join(ART, 'mark_petal.png'), None), 'banner_red': (os.path.join(ART, 'banner_red.png'), None),
  'flag_gold': (os.path.join(ART, 'flag_gold.png'), None), 'chest_cg': (os.path.join(ART, 'chest_cg.png'), None),
  'badge_ball': (os.path.join(ART, 'badge_ball.png'), None), 'crests': (os.path.join(ART, 'crests', 'sandoria.png'), None),
  # xihdui's built textures, for pieces drawn in code
  'cursor': (os.path.join(UI, 'cursor.png'), (0, 0, 1, 1 / 3)), 'wedge': (os.path.join(UI, 'wedge.png'), None),
  'locktri': (os.path.join(UI, 'locktri.png'), None), 'corner': (os.path.join(UI, 'corner.png'), None),
  'hline': (os.path.join(UI, 'hline.png'), None), 'netarrow': (os.path.join(UI, 'netarrow.png'), None),
  'buttons': (os.path.join(UI, 'buttons.png'), None), 'titlebutton': (os.path.join(UI, 'titlebutton.png'), (0, 0, 1, 0.5)),
  'slant': (os.path.join(UI, 'slant.png'), None), 'maparrow': (os.path.join(UI, 'maparrow.png'), (0, 0.45, 0.36, 0.95)),
  'markblue': (os.path.join(UI, 'markblue.png'), None), 'itemslot': (os.path.join(UI, 'itemslot.png'), None),
  'tabtri': (os.path.join(UI, 'tabtri.png'), (0, 0, 0.5, 1)), 'compassdot': (os.path.join(UI, 'compassdot.png'), None),
  'bars': (os.path.join(UI, 'bars_clean.png'), (0, 0, 1, 0.17)), 'bars_caps': (os.path.join(UI, 'bars_caps.png'), None),
  'itempearl': (os.path.join(UI, 'itempearl.png'), None),
  'at_open': (os.path.join(UI, 'at_open.png'), None),
}
done = []
for key, (path, box) in SRC.items():
    im = Image.open(path).convert('RGBA')
    if box:
        w, h = im.size
        im = im.crop((round(box[0] * w), round(box[1] * h), round(box[2] * w), round(box[3] * h)))
    bb = im.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox()
    if bb: im = im.crop(bb)
    side = max(im.size); pad = round(side * 0.06)
    sq = Image.new('RGBA', (side + 2 * pad, side + 2 * pad))
    sq.alpha_composite(im, ((sq.width - im.width) // 2, (sq.height - im.height) // 2))
    big = sq.copy(); big.thumbnail((200, 200), Image.LANCZOS); big.save(os.path.join(OUT, key + '.png'), optimize=True)
    # (no 16 px copy: a smaller copy of xihdui's is never shown as the game's; that side comes from screenshots)
    done.append(key)
print(json.dumps(done))
