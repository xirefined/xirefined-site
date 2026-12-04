"""Prepare the wireframe's files: the suite's own drawings scaled down, the button pill, the free menu font,
and a snapshot of each repo's main branch (README, CHANGELOG, a few docs) for the page to fall back on."""
import os, json, re, subprocess, glob
import numpy as np
from PIL import Image

FFXI = os.environ.get('XIREFINED_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # (the folder holding the addon repos: this repo's parent)
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site')
FF = FFXI
os.makedirs(os.path.join(OUT, 'art'), exist_ok=True)

# 1. the logo
logo = Image.open(os.path.join(FF, '.github', 'logo', 'xirefined-logo-512.png'))
logo.resize((256, 256), Image.LANCZOS).save(os.path.join(OUT, 'art', 'logo-256.png'), optimize=True)
logo.resize((96, 96), Image.LANCZOS).save(os.path.join(OUT, 'art', 'logo-96.png'), optimize=True)

# 2. xihdui's own drawings (no game texture): each at 160 px, and at 16 px (the size a game icon is) for the stand-ins
ART = os.path.join(FF, 'xihdui', 'ui', 'art')
ICONS = ['globe_cg', 'linkpearl', 'info_cg', 'question_cg', 'orb_green', 'orb_red', 'flag_gold', 'flag_silver',
         'flag_tan', 'star_flat', 'banner_blue', 'banner_red', 'mark_moon', 'mark_petal', 'mark_snow', 'wakaba',
         'dots_flat']
for n in ICONS:
    im = Image.open(os.path.join(ART, n + '.png')).convert('RGBA')
    bb = im.getchannel('A').getbbox()
    side = max(bb[2] - bb[0], bb[3] - bb[1])
    cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    pad = side * 0.06
    box = (int(cx - side / 2 - pad), int(cy - side / 2 - pad), int(cx + side / 2 + pad), int(cy + side / 2 + pad))
    sq = im.crop(box)                            # outside the picture: transparent
    sq.resize((160, 160), Image.LANCZOS).save(os.path.join(OUT, 'art', n + '.png'), optimize=True)
    sq.resize((16, 16), Image.BOX).save(os.path.join(OUT, 'art', n + '-16.png'), optimize=True)

# 3. the menu button pill, from the button model's sheet (make_logo.py's), in the colour the game puts on screen
sheet = sorted(glob.glob(os.path.join(FF, '.github', 'logo', 'work', 'buttons_x64_*.png')), key=os.path.getmtime)[-1]
big = np.asarray(Image.open(sheet).convert('RGBA'), np.float32) / 255
band = big[2048:3000, :]                         # the third row: a long pill
a = band[..., 3] > 0.5
ys, xs = np.where(a)
pill = band[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
pill[..., :3] = (pill[..., :3] * np.array([0x61, 0x61, 0x80]) * 2 / 255).clip(0, 1)
pim = Image.fromarray((pill * 255).round().astype(np.uint8), 'RGBA')
h = 96
pim = pim.resize((round(pim.width * h / pim.height), h), Image.LANCZOS)
# keep the two caps and a short middle (the page stretches the middle)
cap = h // 2 + 4
mid = pim.crop((pim.width // 2 - 8, 0, pim.width // 2 + 8, h))
out = Image.new('RGBA', (cap * 2 + 16, h))
out.paste(pim.crop((0, 0, cap, h)), (0, 0)); out.paste(mid, (cap, 0)); out.paste(pim.crop((pim.width - cap, 0, pim.width, h)), (cap + 16, 0))
out.save(os.path.join(OUT, 'art', 'pill.png'), optimize=True)
print('pill', out.size, 'cap', cap)

# 4. the free stand-in for the menu font (TeX Gyre Heros Bold Italic, GUST licence; ships with xihdui)
import shutil
os.makedirs(os.path.join(OUT, 'fonts'), exist_ok=True)
shutil.copy(os.path.join(FF, 'xihdui', 'fonts', 'free', 'texgyreheros-bolditalic.otf'), os.path.join(OUT, 'fonts'))
shutil.copy(os.path.join(FF, 'xihdui', 'fonts', 'free', 'GUST-FONT-LICENSE.txt'), os.path.join(OUT, 'fonts'))

# 5. the snapshot of main
def show(repo, path):
    r = subprocess.run(['git', '-C', os.path.join(FF, repo), 'show', 'main:' + path], capture_output=True)
    return r.stdout.decode('utf-8') if r.returncode == 0 else None

def head(repo):
    r = subprocess.run(['git', '-C', os.path.join(FF, repo), 'log', '-1', '--format=%h|%cd|%s', '--date=short', 'main'],
                       capture_output=True, text=True, encoding='utf-8')
    h, d, s = r.stdout.strip().split('|', 2)
    return {'sha': h, 'date': d, 'subject': s}

def changelog_top(text, n=5):
    parts = re.split(r'(?m)^(?=## )', text)
    return parts[0] + ''.join(parts[1:n + 1])

MODS = ['xihdui', 'ximap', 'xirange', 'xiperf', 'xiwide', 'imguiscale', 'xikeys']
snap = {'taken': '2026-11-29', 'repos': {}}
for m in MODS:
    d = {'head': head(m), 'files': {}}
    d['files']['README.md'] = show(m, 'README.md')
    cl = show(m, 'CHANGELOG.md')
    d['files']['CHANGELOG.md'] = changelog_top(cl) if cl else None
    for extra in ['docs/commands.md', 'docs/features.md', 'ASSETS.md']:
        if m == 'xihdui' or extra == 'docs/commands.md':
            t = show(m, extra)
            if t: d['files'][extra] = t
    snap['repos'][m] = d
snap['repos']['.github'] = {'head': head('.github'), 'files': {'README.md': show('.github', 'README.md')}}
with open(os.path.join(OUT, 'snapshot.json'), 'w', encoding='utf-8') as f:
    json.dump(snap, f, ensure_ascii=False)
print('snapshot', os.path.getsize(os.path.join(OUT, 'snapshot.json')))
for m in MODS: print(m, snap['repos'][m]['head'], list(snap['repos'][m]['files']))
