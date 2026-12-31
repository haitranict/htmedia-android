#!/usr/bin/env python3
# Sinh icon HTMedia: nền vàng gradient + nút play đen bo góc. Xuất master vuông + master tròn (512px).
import sys, os
from PIL import Image, ImageDraw, ImageFilter

out = sys.argv[1] if len(sys.argv) > 1 else "icons_out"
os.makedirs(out, exist_ok=True)
S = 512

def base():
    img = Image.new("RGB", (S, S))
    top, bot = (255, 214, 10), (255, 150, 0)
    px = img.load()
    for y in range(S):
        for x in range(S):
            t = (x * 0.35 + y * 0.65) / S
            px[x, y] = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
    # nút play đen bo góc
    m = Image.new("L", (S, S), 0); d = ImageDraw.Draw(m)
    cx, cy, h = S*0.54, S*0.5, S*0.44; w = h*0.9
    d.polygon([(cx-w*0.55, cy-h/2), (cx-w*0.55, cy+h/2), (cx+w*0.62, cy)], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(S*0.03)).point(lambda v: 255 if v > 128 else 0)
    img = Image.composite(Image.new("RGB", (S, S), (28, 28, 30)), img, m)
    return img

sq = base()
sq.save(os.path.join(out, "master.png"))

# bản tròn
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).ellipse((0, 0, S-1, S-1), fill=255)
rnd = Image.new("RGBA", (S, S), (0, 0, 0, 0))
rnd.paste(sq, (0, 0), mask)
rnd.save(os.path.join(out, "master_round.png"))
print("icons generated in", out)
