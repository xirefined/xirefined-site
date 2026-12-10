"""The pictures at the top of each addon's README: the addon's name as a wordmark, the badges and the buttons.
Writes them into site/art/readme/; the READMEs load them from this repo on GitHub.
  python tools/readme_header.py
The name: the XI button cut from art/wordmark-192.png, then the rest of the name lettered as "refined" is (Nimbus Sans L
Bold Italic, white, dark outline, soft shadow; size and baseline measured from "refined"). imguiscale has no "xi", so
its whole name, without the button. Badges and buttons are SVG, their letters as paths (Nimbus Sans L Bold), so they
look the same on every PC; the buttons are the site's window look (the stripes, the silver frame)."""
import base64, io, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FFXI = os.environ.get('XIREFINED_ROOT') or os.path.dirname(HERE)
EXT = os.path.join(FFXI, 'xihdui', 'fonts', 'out', 'extfonts')
ART = os.path.join(HERE, 'site', 'art')
OUT = os.path.join(ART, 'readme')
os.makedirs(OUT, exist_ok=True)

# ---- the names ----
FONT_IT = os.path.join(EXT, 'NimbusSanL-BoldItal.ttf')
wm = Image.open(os.path.join(ART, 'wordmark-192.png')).convert('RGBA')
H = wm.height
orb = wm.crop((0, 0, 196, H))                    # the XI button (its ink ends at x 194; "refined" starts at 198)
word = wm.crop((198, 0, wm.width, H))
S = 4

def ink(img):
    a = np.asarray(img)[..., 3]; xs = np.where(a.max(0) > 60)[0]; ys = np.where(a.max(1) > 60)[0]
    return xs.min(), xs.max(), ys.min(), ys.max()

def lettered(text, size, w):
    """As rbutton.py's draw_text: shadow, outline, white letters; drawn at 4x, then shrunk."""
    im = Image.new('RGBA', (w * S, H * S))
    f = ImageFont.truetype(FONT_IT, size * S)
    x = -f.getbbox('refined')[0]
    ts = Image.new('RGBA', im.size)
    ImageDraw.Draw(ts).text((x + 3 * S, 4 * S), text, font=f, fill=(10, 10, 30, 170))
    im.alpha_composite(ts.filter(ImageFilter.GaussianBlur(2 * S)))
    ol = Image.new('RGBA', im.size)
    ImageDraw.Draw(ol).text((x, 0), text, font=f, fill=(20, 20, 45, 255), stroke_width=round(2.6 * S), stroke_fill=(20, 20, 45, 255))
    im.alpha_composite(ol)
    ImageDraw.Draw(im).text((x, 0), text, font=f, fill=(255, 255, 255, 255))
    return im.resize((w, H), Image.LANCZOS)

x0, x1, _, y1 = ink(word)
size = next(s for s in range(60, 120) if abs(np.subtract(*ink(lettered('refined', s, 400))[1::-1]) - (x1 - x0)) < 3)
dy = y1 - ink(lettered('refined', size, 400))[3]   # "refined"'s baseline

def name(rest, button=True):
    w = int(ImageFont.truetype(FONT_IT, size).getbbox(rest)[2]) + 40
    t = lettered(rest, size, w)
    t2 = Image.new('RGBA', t.size); t2.alpha_composite(t.crop((0, 0, t.width, t.height - dy)), (0, dy))
    left = orb.width + 2 if button else 0
    out = Image.new('RGBA', (left + t2.width, H))
    if button: out.alpha_composite(orb)
    out.alpha_composite(t2, (left, 0))
    a = np.asarray(out)[..., 3]; xs = np.where(a.max(0) > 8)[0]; ys = np.where(a.max(1) > 8)[0]
    return out.crop((0, 0, xs.max() + 4, H))   # full height: every name at the same scale

MODS = ['xihdui', 'ximap', 'xirange', 'xiperf', 'xiwide', 'imguiscale', 'xikeys']
for m in MODS:
    im = name(m[2:]) if m.startswith('xi') else name(m, button=False)
    im.save(os.path.join(OUT, f'name-{m}.png'), optimize=True)

# ---- the letters as paths ----
FB = TTFont(os.path.join(EXT, 'NimbusSanL-Bold.ttf'))
gs, cmap, hmtx, upm = FB.getGlyphSet(), FB.getBestCmap(), FB['hmtx'], FB['head'].unitsPerEm

def text_path(text, px, x, baseline, track=0.0):
    """The text as one SVG path: size px, from x, on baseline; track adds px after each letter. Returns (d, width)."""
    sc = px / upm; pen = SVGPathPen(gs); cx = 0.0
    for ch in text:
        g = cmap[ord(ch)]
        gs[g].draw(TransformPen(pen, (sc, 0, 0, -sc, x + cx, baseline)))
        cx += hmtx[g][0] * sc + track
    return pen.getCommands(), cx - track

ICONS = {   # GitHub's Octicons (MIT), 16x16
    'download': 'M2.75 14A1.75 1.75 0 0 1 1 12.25v-2.5a.75.75 0 0 1 1.5 0v2.5c0 .14.11.25.25.25h10.5a.25.25 0 0 0 .25-.25v-2.5a.75.75 0 0 1 1.5 0v2.5A1.75 1.75 0 0 1 13.25 14ZM7.25 7.69V1.75a.75.75 0 0 1 1.5 0v5.94l1.97-1.97a.75.75 0 1 1 1.06 1.06l-3.25 3.25a.75.75 0 0 1-1.06 0L4.22 6.78a.75.75 0 0 1 1.06-1.06Z',
    'globe': 'M8 0a8 8 0 1 1 0 16A8 8 0 0 1 8 0ZM5.78 8.75a9.64 9.64 0 0 0 1.36 4.72h1.72a9.6 9.6 0 0 0 1.36-4.72Zm4.44 0a11 11 0 0 1-1.07 4.48 6.5 6.5 0 0 0 3.32-4.48Zm-4.44-1.5h4.44a9.6 9.6 0 0 0-1.36-4.71H7.14a9.6 9.6 0 0 0-1.36 4.71Zm-1.5 0a11 11 0 0 1 1.07-4.48 6.5 6.5 0 0 0-3.32 4.48Zm-2.25 1.5a6.5 6.5 0 0 0 3.32 4.48 11 11 0 0 1-1.07-4.48Zm9.69-1.5h2.25a6.5 6.5 0 0 0-3.32-4.48 11 11 0 0 1 1.07 4.48Z',
    'history': 'm.43 7.74 1.6-1.6a.25.25 0 0 1 .43.17V7.5h.03a6.5 6.5 0 1 1 1.62 4.84.75.75 0 0 1 1.13-.98A5 5 0 1 0 3.94 7.5h1.31a.25.25 0 0 1 .18.43l-2.47 2.47a.25.25 0 0 1-.36 0L.43 8.1a.25.25 0 0 1 0-.36ZM7.75 4a.75.75 0 0 1 .75.75v2.94l1.78 1.78a.75.75 0 1 1-1.06 1.06l-2-2A.75.75 0 0 1 7 8V4.75A.75.75 0 0 1 7.75 4Z',
    'issue': 'M8 9.5a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3ZM8 0a8 8 0 1 1 0 16A8 8 0 0 1 8 0ZM1.5 8a6.5 6.5 0 1 0 13 0 6.5 6.5 0 0 0-13 0Z',
}
STRIPES = ('<pattern id="s" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#31305a"/>'
           '<rect y="2" width="4" height="2" fill="#20184a"/></pattern>')

def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" '
            f'role="img" aria-label="{label}"><title>{label}</title>{body}</svg>\n')

def button(fn, label, icon, gold=False):
    h, px, track, pad, gap, isz = 34, 12.5, 0.9, 16, 8, 15
    d, tw = text_path(label.upper(), px, 0, 0, track)
    w = pad + isz + gap + tw + pad
    r = h / 2; fg = '#ecc865' if gold else '#ffffff'; edge = '#ecc865' if gold else '#c4c4d6'; ring = '#8a7434' if gold else '#6d6b93'
    tx, base = pad + isz + gap, h / 2 + px * 0.36
    d, _ = text_path(label.upper(), px, tx, base, track)
    body = (f'<defs>{STRIPES}</defs>'
            f'<rect x=".5" y=".5" width="{w - 1:g}" height="{h - 1:g}" rx="{r - .5:g}" fill="url(#s)" stroke="{edge}"/>'
            f'<rect x="2.5" y="2.5" width="{w - 5:g}" height="{h - 5:g}" rx="{r - 2.5:g}" fill="none" stroke="#20184a" stroke-width="2"/>'
            f'<rect x="3.5" y="3.5" width="{w - 7:g}" height="{h - 7:g}" rx="{r - 3.5:g}" fill="none" stroke="{ring}"/>'
            f'<g transform="translate({pad},{(h - isz) / 2:g}) scale({isz / 16:g})"><path d="{ICONS[icon]}" fill="{fg}"/></g>'
            f'<path d="{d}" fill="#14142d" transform="translate(0,1)"/><path d="{d}" fill="{fg}"/>')
    open(os.path.join(OUT, fn), 'w', encoding='utf-8', newline='\n').write(svg(round(w, 1), h, body, label))

def badge(fn, label, value=None, vfill='#6d6b93', logo=False):
    h, px, pad = 22, 11.5, 7
    base = h / 2 + px * 0.36
    lx = pad + (16 if logo else 0)
    d1, w1 = text_path(label, px, lx, base)
    lw = lx + w1 + pad
    body = ''
    if logo:
        b = orb.resize((28, 28), Image.LANCZOS); buf = io.BytesIO(); b.save(buf, 'PNG')
        body += f'<image x="{pad - 2}" y="4" width="14" height="14" href="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"/>'
    w = lw
    shapes = f'<rect width="{lw:g}" height="{h}" fill="#31305a"/>'
    if value:
        d2, w2 = text_path(value, px, lw + pad, base); w = lw + pad + w2 + pad
        shapes += f'<rect x="{lw:g}" width="{w - lw:g}" height="{h}" fill="{vfill}"/>'
        body += f'<path d="{d2}" fill="#fff"/>'
    w = round(w, 1)
    full = (f'<clipPath id="c"><rect width="{w:g}" height="{h}" rx="3"/></clipPath><g clip-path="url(#c)">{shapes}</g>'
            f'<path d="{d1}" fill="#fff"/>' + body)
    open(os.path.join(OUT, fn), 'w', encoding='utf-8', newline='\n').write(svg(w, h, full, f'{label}: {value}' if value else label))

badge('badge-ffxi.svg', 'FINAL FANTASY XI', logo=True)
badge('badge-ashita.svg', 'Ashita', 'v4')
badge('badge-windower.svg', 'Windower', '4')
badge('badge-mit.svg', 'License', 'MIT', vfill='#a8873a')
button('button-download.svg', 'Download', 'download', gold=True)
button('button-website.svg', 'Website', 'globe')
button('button-changelog.svg', 'Changelog', 'history')
button('button-bug.svg', 'Report a bug', 'issue')
print('wrote', sorted(os.listdir(OUT)))
