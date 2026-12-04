"""Both sides of a Compare pair shown at the opacity the game draws them with. The game's sheets come in two kinds:
most top out near 0x80 (0x66-0x88), which the game doubles (0x80 is opaque); a few use the full range (0xff) as is.
xihdui's replacement for a sheet is drawn the same way as the game's, so its crop follows the game sheet's kind:
doubled when the game's tops out at 0x90 or below, left as it is otherwise. A crop with no game sheet (xihdui's own
drawings) is doubled when it tops out at 0x90 or below itself.
Each file is handled once: alphadone.json records its name and the result's hash, and a file whose hash matches is
left alone (a crop cut again has a new hash). Not: the game's side (-orig: cmporig.py applies the same rule), the
lettering (font*), additive pieces (exclaim, returnarrow: their alpha comes from brightness).
  python cmpalpha.py  (after cmpart2.py and cmpextra.py)"""
import glob, hashlib, json, os, re, sys
import numpy as np
from PIL import Image
FFXI = os.environ.get('XIREFINED_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # (the folder holding the addon repos: this repo's parent)
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = os.path.join(H, 'site', 'art', 'cmp'); REC = os.path.join(H, 'tools', 'alphadone.json')
sys.path.insert(0, os.path.join(FFXI, r'xihdui\tools'))
from textures import load
rec = json.load(open(REC)) if os.path.exists(REC) else {}
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
idx = json.load(open(os.path.join(C, 'index.json'), encoding='utf-8'))
sheet_of = {}
for its in idx.values():
    for it in its:
        m = re.search(r'fonts.out.ui.(\w+)\.png', it.get('src', ''))
        if m: sheet_of[it['key'] + '.png'] = m.group(1).replace('_track', '')
_gmax = {}
def game_max(name):
    if name not in _gmax:
        p = os.path.join(FFXI, rf'xihdui\fonts\out\ref\{name}.tex')
        _gmax[name] = int(np.asarray(load(p)[0])[..., 3].max()) if os.path.exists(p) else None
    return _gmax[name]
doubled = kept = 0
for f in sorted(glob.glob(os.path.join(C, '*.png'))):
    b = os.path.basename(f)
    if b.endswith('-orig.png') or b.startswith(('font', 'exclaim', 'returnarrow')): continue
    if rec.get(b) == sha(f): continue
    im = Image.open(f).convert('RGBA'); mx = im.getchannel('A').getextrema()[1]
    g = game_max(sheet_of[b]) if b in sheet_of else None
    if (g if g is not None else mx) <= 0x90:
        im.putalpha(im.getchannel('A').point(lambda v: min(255, v * 2))); im.save(f, optimize=True); doubled += 1
    else: kept += 1
    rec[b] = sha(f)
json.dump(rec, open(REC, 'w'), indent=0, sort_keys=True)
print('doubled', doubled, '| full range, kept as is', kept, '|', len(rec), 'in the record')
