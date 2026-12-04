"""The site's pill button (the nine-sliced menu button) from a 64x render of xihdui main's ui/buttons.py: the long pill
on the sheet's third row, in the colour the game puts on screen (texel x 2 x #616180), its two round ends kept and a
short middle the page stretches.  python mkpill.py <sheet64.png> <out pill.png> [preview.png]"""
import sys
import numpy as np
from PIL import Image
big = np.asarray(Image.open(sys.argv[1]).convert('RGBA'), np.float32) / 255
band = big[2048:3000, :]                           # the third row: a long pill
a = band[..., 3] > 0.5
ys, xs = np.where(a)
pill = band[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
pill[..., :3] = (pill[..., :3] * np.array([0x61, 0x61, 0x80]) * 2 / 255).clip(0, 1)
pim = Image.fromarray((pill * 255).round().astype(np.uint8), 'RGBA')
h = 96
pim = pim.resize((round(pim.width * h / pim.height), h), Image.LANCZOS)
cap = h // 2 + 4
mid = pim.crop((pim.width // 2 - 8, 0, pim.width // 2 + 8, h))
out = Image.new('RGBA', (cap * 2 + 16, h))
out.paste(pim.crop((0, 0, cap, h)), (0, 0)); out.paste(mid, (cap, 0)); out.paste(pim.crop((pim.width - cap, 0, pim.width, h)), (cap + 16, 0))
out.save(sys.argv[2], optimize=True)
if len(sys.argv) > 3:
    old = Image.open(sys.argv[2].replace('pill.png', 'pill-old.png')).convert('RGBA') if False else None
    pv = Image.new('RGBA', (pim.width + 20, h * 2 + 30), (49, 48, 90, 255)); pv.alpha_composite(pim, (10, 10)); pv.alpha_composite(out, (10, h + 20)); pv.save(sys.argv[3])
print('pill', out.size, 'from', pim.size)
