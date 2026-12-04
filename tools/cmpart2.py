"""The Compare page's pictures, one entry per picture: from xihdui main's tools/asset_registry.py, every tier A or B
piece's checked regions (the game's own texels) are cut from xihdui's built sheets (fonts/out/ui), so each entry is
xihdui's real HD piece. Its stand-in for the game's side is the same picture reduced to the game's size for that piece.
Corrections from the xihdui session's review (2026-11-30) are in OVERRIDE and the notes beside it.
Never: tier C (enlarged from the game), a picture that is not in xihdui's repo, or the crests in the built sheets
(those come from a third-party flag set; xihdui's own crests are ui/art/crests).
Writes site/art/cmp/<key>.png (xihdui's picture only; the game's side comes from screenshots) and site/art/cmp/index.json."""
import os, json, subprocess
import numpy as np
from PIL import Image

FFXI = os.environ.get('XIREFINED_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # (the folder holding the addon repos: this repo's parent)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, 'site', 'art', 'cmp')
X = os.path.join(FFXI, r'xihdui')
UI = os.path.join(X, 'fonts', 'out', 'ui')
ART = os.path.join(X, 'ui', 'art')
src = subprocess.run(['git', '-C', X, 'show', 'main:tools/asset_registry.py'], capture_output=True, text=True, encoding='utf-8').stdout
g = {'__name__': 'registry'}; exec(compile(src, 'asset_registry.py', 'exec'), g)

for f in os.listdir(OUT):                                # start clean: only this script's files stay
    os.remove(os.path.join(OUT, f))

# HD pixels per game texel: ui/hud.py's KINDS draws these at 8x; others are inferred from the regions checked on them
EIGHT = {'parts', 'bars', 'netarrow', 'compassdot', 'itemslot', 'markblue', 'scroll', 'bars_track', 'scroll_track',
         'markers', 'maparrow', 'slant', 'at_open', 'at_close'}
extent = {}
for p_ in g['PIECES']:
    for c in (p_.get('check') or []):
        if c[1]:
            e = extent.setdefault(c[0], [0, 0]); e[0] = max(e[0], c[1][2]); e[1] = max(e[1], c[1][3])
def scale_of(sheet, hdw):
    if sheet in EIGHT: return 8
    if sheet in extent:
        w = 1
        while w < extent[sheet][0]: w *= 2
        return max(1, hdw // w)
    return 4

# how the game colours a piece as it draws it (MODULATE2X: texel x 2 x the vertex colour)
def m2x(*rgb): return tuple(v * 2 / 255 for v in rgb)
MENU = m2x(0x61, 0x61, 0x80)                             # the menu buttons, tabs and title buttons
LOCKED = m2x(0x80, 0x21, 0x21)                           # the Locked triangles
SAMPLE_LS = m2x(0x80, 0x68, 0x30)                        # a sample linkshell colour (each linkshell has its own)
SAMPLE_HP = m2x(0x80, 0x48, 0x58)                        # a sample HP bar colour (each bar has its own)
TINT = {'buttons': (MENU, ''), 'chattabs': (MENU, ''), 'titlebutton': (MENU, ''),
        'linkpearl': (SAMPLE_LS, 'tinted with a sample linkshell colour'), 'itempearl': (SAMPLE_LS, 'tinted with a sample linkshell colour'),
        'barfill': (SAMPLE_HP, 'tinted as a sample HP bar'),
        # the map's player arrowhead: the game draws its cell with vertex colour 0x80803141 (the xihdui icons session, 2026-11-30)
        'maparrow': (m2x(0x80, 0x31, 0x41), 'in the red the game draws it')}
ADDITIVE = {'exclaim', 'returnarrow'}                    # drawn added onto what is behind: black is clear

def cell(sheet, region, label='', S=None, game=None, path=None):
    return dict(sheet=sheet, region=region, label=label, S=S, game=game, path=path)
def grid(sheet, x0, y0, cols, rows, size, labels, S=None):
    return [cell(sheet, (x0 + c * size, y0 + r * size, x0 + (c + 1) * size, y0 + (r + 1) * size), labels[r * cols + c], S)
            for r in range(rows) for c in range(cols) if labels[r * cols + c]]
CRESTS = [('Bastok', 'bastok'), ("San d'Oria", 'sandoria'), ('Windurst', 'windurst'), ('Jeuno', 'jeuno'), ('Aht Urhgan', 'ahturhgan')]
BANNERS = ['Rise of the Zilart', 'Chains of Promathia', 'Treasures of Aht Urhgan', 'Wings of the Goddess', 'A Crystalline Prophecy',
           "A Moogle Kupo d'Etat", 'A Shantotto Ascension', 'Vision of Abyssea', 'Scars of Abyssea', 'Heroes of Abyssea', 'Seekers of Adoulin']
PROMPTS = os.path.join(X, 'ui', 'prompts')
OVERRIDE = {
    # xihdui's own crests (ui/art/crests); the built sheets' crests are a third party's and never shown
    'crests': [cell(None, None, n, game=(32, 32), path=os.path.join(ART, 'crests', f + '.png')) for n, f in CRESTS],
    'nationcrests': [cell(None, None, n, game=(32, 32), path=os.path.join(ART, 'crests', f + '.png')) for n, f in (CRESTS[1], CRESTS[0], CRESTS[2])],
    'flags': [cell('parts', (39, 35, 60, 47), 'small'), cell('parts', (39, 49, 62, 62), 'large')],       # without the neighbour at 30-37
    'banners': [cell('banners1', (0, y, 240, y + 48), BANNERS[k]) for k, y in enumerate(range(0, 240, 48))]
               + [cell('banners2', (0, y, 240, y + 48), BANNERS[5 + k]) for k, y in enumerate(range(0, 240, 48))]
               + [cell('banners3', (0, 0, 240, 48), BANNERS[10])]
               + [cell('banners4', (0, 0, 240, 48), "Rhapsodies of Vana'diel", S=4), cell('banners4', (0, 64, 240, 112), 'The Voracious Resurgence', S=4)],
    'badges': grid('itemgenr', 0, 0, 2, 2, 16, ['Aug', 'Rare', 'Ex', 'Tmp'], S=4) + grid('itm2genr', 0, 0, 2, 2, 16, ['Alt', '', '', ''], S=4),
    'brackets': [cell('at_open', (0, 0, 4, 8), 'open'), cell('at_close', (4, 0, 8, 8), 'close')],        # half a ball each
    'triangles': [cell('wordtool', (240, 80, 256, 108), 'submenu', S=4),
                  cell(None, None, 'Locked (red, as the game tints it)', game=(16, 16), path=os.path.join(UI, 'locktri.png'))],
    'netarrow': [cell('netarrow', (0, 26, 16, 32), '')],                                                   # the arrow alone
    'prompts': [cell(None, None, n, game=(16, 16), path=os.path.join(PROMPTS, f + '.png')) for n, f in
                [('Xbox A', 'xbox_button_a'), ('PlayStation cross', 'playstation_button_cross'), ('Xbox B', 'xbox_button_b'),
                 ('PlayStation circle', 'playstation_button_circle'), ('Numpad +', 'keyboard_numpad_plus'), ('5', 'keyboard_5')]],
}
# lettering from xihdui's built atlases (a sample of each; checked by eye 2026-11-30: none of these crops holds an
# enlarged game cell). Not: georun (among the game's own Japanese labels), titlelabels (the file holds another sheet),
# musicnote (its registry cell shows another icon)
OVERRIDE.update({
    'bigfont': [cell('bigfont', (0, 0, 256, 10), 'its first two rows (Latin)', S=16)],
    'charinfo': [cell('charinfo', (0, 0, 256, 31), 'Hume, Elvaan, Mithra', S=4), cell('charinfo', (0, 31, 180, 62), 'Tarutaru, Galka', S=4)],   # not the signs (tier C)
    'menu2fon': [cell('menu2fon', (0, 19, 256, 256), '', S=4)],
    'prevnext': [cell('parts', (0, 34, 40, 64), '')],
    'compassletters': [cell('compass', None, '', S=4)],
    'copyright': [cell('titlwin', (0, 10, 490, 198), '', S=2)],
    'musicnote': [cell('icons128', (80, 48, 96, 64), '', S=8)],          # icons128 is 128x64 texels, built at 8x
})
FONT_OK = {'bigfont', 'charinfo', 'menu2fon', 'prevnext', 'compassletters', 'copyright', 'musicnote'}
LOCKED_KEYS = set()
NAMES = {
    'bangorbs': ['green "!"', 'red "!"'], 'teammarks': ['petal', 'snowflake', 'moon'], 'teambanners': ['red', 'blue'],
    'flagicons': ['tan', 'silver', 'gold'], 'chattabs': ['wide', 'narrow'], 'trim': ['top and bottom', 'through the titles'],
    'corners': ['corner', 'faded corner'], 'barfill': ['fill', 'track'], 'scrollbar': ['thumb', 'track'],
    'mapballs': ['pink', 'purple', 'pale green', 'green', 'red (the player\'s ball, with the arrowhead on its edge)'],
    'dayballs': ['blue (Watersday)', 'green (Windsday)', 'red (Firesday)', 'light blue (Iceday)', 'white (Lightsday)',
                 'yellow (Earthsday)', 'dark (Darksday)', 'pink (Lightningday)'],
}
SKIP = {'sides', 'conquestballs', 'prompts'}       # prompts: new with xihdui, nothing of the game's to compare                        # the built side pieces are empty; no cut of the conquest balls

def specs_for(p):
    if p['id'] in OVERRIDE:
        return OVERRIDE[p['id']]
    checks = [c for c in (p.get('check') or []) if c[2].startswith('art')]
    area = lambda c: ((c[1][2] - c[1][0]) * (c[1][3] - c[1][1])) if c[1] else 10 ** 9
    if any(c[0] in ('ustatshd', 'icons128') for c in checks):     # the nameplate icons, also small: keep the largest
        big = max(area(c) for c in checks)
        checks = [c for c in checks if area(c) == big]
    out = []
    for c in checks:
        hd = c[3] if len(c) > 3 and c[3] else c[0]
        if hd != c[0] and not hd.endswith('_track'):
            continue
        reg = c[1]
        if p['id'] in ('mapballs', 'dayballs') and reg:          # a row of balls, 16 texels each
            for y in range(reg[1], reg[3], 16):
                for x in range(reg[0], reg[2], 16):
                    out.append(cell(hd, (x, y, min(reg[2], x + 16), min(reg[3], y + 16))))
        else:
            out.append(cell(hd, reg))
    if p['id'] == 'mapballs':                                  # redrawn by xihdui; the registry adds this check
        out.append(cell('markers', (48, 21, 54, 27), 'small red dot'))
    return out

manifest = {}
n_files = 0
for p in g['PIECES']:
    if p['tier'] not in ('A', 'B') or (p['made'] == 'font' and p['id'] not in FONT_OK) or p['id'] in SKIP:
        continue
    if p['made'] == 'provided' and p['repo'] == 'no':       # a picture that is not in xihdui's repo (licensed, or Square Enix's)
        continue
    items = []
    for i, s in enumerate(specs_for(p)):
        path = s['path'] or os.path.join(UI, s['sheet'] + '.png')
        if not os.path.exists(path):
            continue
        im = Image.open(path).convert('RGBA')
        if s['region']:
            S = s['S'] or scale_of(s['sheet'], im.width)
            im = im.crop(tuple(v * S for v in s['region']))
            gw, gh = s['region'][2] - s['region'][0], s['region'][3] - s['region'][1]
            where = f"{os.path.relpath(path, X)} texels {s['region']} at {S}x"
        else:
            S = s['S'] or (scale_of(s['sheet'], im.width) if s['sheet'] else None)
            gw, gh = s['game'] or (im.width // S, im.height // S)
            where = os.path.relpath(path, X) + ' (whole)'
        a = np.asarray(im).astype(np.float32) / 255
        if p['id'] in ADDITIVE:                                   # black is clear: brightness becomes coverage
            k = a[..., :3].max(-1, keepdims=True)
            a = np.concatenate([np.where(k > 0, a[..., :3] / np.maximum(k, 1e-6), 0), k * a[..., 3:]], -1)
            where += ', added onto the background'
        tint, why = TINT.get(p['id'], (None, ''))
        if 'Locked' in (s['label'] or ''):
            tint, why = LOCKED, 'tinted red as the game draws it'
        if tint:
            a[..., :3] = (a[..., :3] * np.array(tint)).clip(0, 1)
            where += ', ' + (why or 'in the colour the game draws it')
        pic = Image.fromarray((a * 255).round().astype(np.uint8), 'RGBA')
        if pic.getchannel('A').getbbox() is None:
            continue
        key = f"{p['id']}-{i}"
        hdpic = pic.copy()
        if max(hdpic.size) > 1024: hdpic.thumbnail((1024, 1024), Image.LANCZOS)
        hdpic.save(os.path.join(OUT, key + '.png'), optimize=True)
        # (no smaller copy is written: the game's side is only ever a crop of the maintainer's xihdui-off screenshot)
        n_files += 2
        names = NAMES.get(p['id'])
        label = s['label'] or (names[len(items)] if names and len(items) < len(names) else '')
        items.append({'key': key, 'label': label, 'game': [gw, gh], 'hd': list(hdpic.size), 'src': where})
    if len(items) > 1:
        for n, it in enumerate(items):
            it['label'] = it['label'] or str(n + 1)
    if items:
        manifest[p['piece']] = items
json.dump(manifest, open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(len(manifest), 'pieces,', sum(len(v) for v in manifest.values()), 'entries,', n_files, 'files')
