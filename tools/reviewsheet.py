"""A review sheet of every Compare entry, for checking that each piece shows the right picture: numbered tiles
(xihdui's picture, the entry's name, the game's size) in PNG pages, and a markdown list with each entry's source.
  python reviewsheet.py <out dir>"""
import os, sys, json, re, textwrap
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
CMP = os.path.join(HERE, 'site', 'art', 'cmp')
idx = json.load(open(os.path.join(CMP, 'index.json'), encoding='utf-8'))
snap = json.load(open(os.path.join(HERE, 'site', 'snapshot.json'), encoding='utf-8'))
t = snap['repos']['xihdui']['files']['ASSETS.md']
a = t.index('## Tier table'); b = t.index('\n## ', a + 5)
rows = [[x.strip() for x in l.strip('|').split('|')] for l in t[a:b].split('### ')[0].split('\n') if l.startswith('|')][2:]
# the page's fallbacks for pieces without a registry picture (index.html's CMP_PIECE and the source column)
html = open(os.path.join(HERE, 'site', 'index.html'), encoding='utf-8').read()
fallback = re.findall(r"\[/(.+?)/, '(\w+)'\]", html[html.index('const CMP_PIECE'):html.index('const ART_HAVE')])
entries = []
for r in rows:
    tier, piece, made, src = r[0].replace('*', ''), r[1], r[2], r[5] if len(r) > 5 else ''
    items = idx.get(piece)
    if items:
        for it in items:
            entries.append((tier, piece + (': ' + it['label'] if it['label'] and len(items) > 1 else ''), it['key'] + '.png',
                            '%dx%d' % tuple(it['game']), it['src']))
        continue
    key = next((k for pat, k in fallback if re.search(pat.replace('\\/', '/'), piece)), None)
    if not key:
        for m in re.findall(r'ui\\art\\([\w\\]+?)(?:\.png)?(?:,|$|\s)', src):
            k = 'badge_ball' if m == 'badges' else m
            if os.path.exists(os.path.join(CMP, k + '.png')): key = k; break
    if key and os.path.exists(os.path.join(CMP, key + '.png')):
        entries.append((tier, piece, key + '.png', 'not recorded', 'fallback: cmpart.py (' + key + ')'))
    else:
        why = 'lettering' if made == 'font' else 'enlarged from the game (tier C)' if tier == 'C' else 'no picture'
        entries.append((tier, piece, None, '', why))

font = ImageFont.truetype('arial.ttf', 13); small = ImageFont.truetype('arial.ttf', 11)
pics = [e for e in entries if e[2]]
TW, TH, COLS, PER = 200, 230, 6, 36
for page in range(0, len(pics), PER):
    chunk = pics[page:page + PER]
    sheet = Image.new('RGB', (COLS * TW, ((len(chunk) + COLS - 1) // COLS) * TH), (40, 36, 80))
    d = ImageDraw.Draw(sheet)
    for n, (tier, name, f, size, src) in enumerate(chunk):
        x, y = (n % COLS) * TW, (n // COLS) * TH
        # a checker under the picture, so transparent parts read
        for cy in range(0, 150, 10):
            for cx in range(0, 190, 10):
                d.rectangle([x + 5 + cx, y + 5 + cy, x + 14 + cx, y + 14 + cy], fill=(70, 66, 110) if (cx + cy) // 10 % 2 else (56, 52, 96))
        im = Image.open(os.path.join(CMP, f)).convert('RGBA'); im.thumbnail((186, 146), Image.LANCZOS)
        sheet.paste(im, (x + 5 + (190 - im.width) // 2, y + 5 + (150 - im.height) // 2), im)
        d.text((x + 5, y + 158), f'#{page + n + 1}  {tier}  {size}', font=font, fill=(242, 200, 100))
        for k, line in enumerate(textwrap.wrap(name, 30)[:4]):
            d.text((x + 5, y + 174 + k * 13), line, font=small, fill=(255, 255, 255))
    sheet.save(os.path.join(OUT, f'compare-review-{page // PER + 1}.png'), optimize=True)
lines = ['# Compare entries for review', '',
         'Every entry on the wireframe\'s Compare page: the picture shown on xihdui\'s side (cut from xihdui main\'s built textures at the region tools/asset_registry.py checks), and the game size its stand-in uses. '
         'Numbers match the tiles in compare-review-*.png. Entries with no picture are listed at the end with the reason.', '',
         '| # | Tier | Entry | Game size | Cut from |', '|---|---|---|---|---|']
for n, (tier, name, f, size, src) in enumerate(pics):
    lines.append(f'| {n + 1} | {tier} | {name} | {size} | {src} |')
lines += ['', '## Without a picture', '', '| Tier | Piece | Why |', '|---|---|---|']
for tier, name, f, size, why in entries:
    if not f: lines.append(f'| {tier} | {name} | {why} |')
open(os.path.join(OUT, 'compare-review.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print(len(entries), 'entries,', len(pics), 'with pictures,', (len(pics) + PER - 1) // PER, 'sheets')
