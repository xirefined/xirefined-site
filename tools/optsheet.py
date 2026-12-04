"""Options for one menu button's icon, each shown as the menu draws it: the site's pill (its nine-slice), the icon at
24 px, the label in the menu font with its outline, between its neighbours in the menu.
python optsheet.py <out.png> <label> <above-icon:above-label> <below-icon:below-label> <name=icon> ...  (icon '' = none)"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = os.path.join(H, 'site', 'art')
FONT = os.path.join(H, 'site', 'fonts', 'texgyreheros-bolditalic.otf'); S = 3
pill = Image.open(os.path.join(A, 'pill.png')).convert('RGBA')

def pill_img(w, h=38):
    w, h = w * S, h * S; src_cap, cap = 52, 20 * S
    left = pill.crop((0, 0, src_cap, pill.height)).resize((cap, h), Image.LANCZOS)
    right = pill.crop((pill.width - src_cap, 0, pill.width, pill.height)).resize((cap, h), Image.LANCZOS)
    mid = pill.crop((src_cap, 0, pill.width - src_cap, pill.height)).resize((max(1, w - 2 * cap), h), Image.LANCZOS)
    out = Image.new('RGBA', (w, h)); out.alpha_composite(left, (0, 0)); out.alpha_composite(mid, (cap, 0)); out.alpha_composite(right, (w - cap, 0))
    return out

def button(icon, label, w=196):
    b = pill_img(w); f = ImageFont.truetype(FONT, 16 * S); x = 24 * S
    if icon:
        ic = Image.open(os.path.join(A, icon)).convert('RGBA'); ic.thumbnail((24 * S, 24 * S), Image.LANCZOS)
        y = (b.height - ic.height) // 2
        sh = Image.new('RGBA', b.size); sh.alpha_composite(ic, (x - 4 * S, y + S))
        shadow = Image.new('RGBA', b.size, (0, 0, 0, 0)); shadow.putalpha(sh.getchannel('A').point(lambda v: v // 2))
        b.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(S))); b.alpha_composite(ic, (x - 4 * S, y)); x += 28 * S
    ImageDraw.Draw(b).text((x, (b.height - 16 * S) // 2 - S), label, font=f, fill=(255, 255, 255, 255), stroke_width=S, stroke_fill=(20, 20, 45, 255))
    return b

out, label, above, below = sys.argv[1:5]; opts = [a.split('=', 1) for a in sys.argv[5:]]
lab = ImageFont.truetype(r'C:\Windows\Fonts\segoeui.ttf', 15 * S)
col_w, col_h = 250 * S, 190 * S
sheet = Image.new('RGBA', (col_w * len(opts), col_h), (15, 13, 36, 255))
for i, (name, icon) in enumerate(opts):
    x0 = i * col_w
    win = Image.new('RGBA', (col_w - 16 * S, col_h - 34 * S))
    for yy in range(0, win.height, 4 * S):
        ImageDraw.Draw(win).rectangle([0, yy, win.width, yy + 2 * S - 1], fill=(0x31, 0x30, 0x5a, 255)); ImageDraw.Draw(win).rectangle([0, yy + 2 * S, win.width, yy + 4 * S - 1], fill=(0x20, 0x18, 0x4a, 255))
    for j, (ic, lb) in enumerate((above.split(':', 1), (icon, label), below.split(':', 1))):
        win.alpha_composite(button(ic, lb), (18 * S, (12 + 46 * j) * S))
    m = Image.new('L', win.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, win.width - 1, win.height - 1], radius=12 * S, fill=255)
    sheet.paste(win, (x0 + 8 * S, 30 * S), m)
    ImageDraw.Draw(sheet).rounded_rectangle([x0 + 8 * S, 30 * S, x0 + 8 * S + win.width - 1, 30 * S + win.height - 1], radius=12 * S, outline=(0xc4, 0xc4, 0xd6, 255), width=S)
    ImageDraw.Draw(sheet).text((x0 + 10 * S, 6 * S), name, font=lab, fill=(0xec, 0xc8, 0x65, 255))
sheet.save(out); print(sheet.size)
