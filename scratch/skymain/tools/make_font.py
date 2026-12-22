"""HUD font atlas from Oswald (OFL): python3 tools/make_font.py"""
import json, os
from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); S = 64; F = ImageFont.truetype(os.path.join(R, "tools/fonts/Oswald-Medium.ttf"), S); W, H, P = 1024, 512, 4
im = Image.new("L", (W, H)); d = ImageDraw.Draw(im); x = y = P; rowh = 0; G = []
for c in map(chr, range(32, 127)):
    l, t, r, b = d.textbbox((0, 0), c, font=F); w, h = r - l, b - t
    if x + w + P > W: x, y, rowh = P, y + rowh + P, 0
    if w > 0 and h > 0: d.text((x - l, y - t), c, font=F, fill=255)
    G.append([x, y, w, h, l, t, F.getlength(c)]); x += w + P; rowh = max(rowh, h)
os.makedirs(os.path.join(R, "assets/ui"), exist_ok=True); im.crop((0, 0, W, H)).save(os.path.join(R, "assets/ui/font.png")); json.dump(dict(size=S, w=W, h=H, glyphs=G), open(os.path.join(R, "assets/ui/font.json"), "w")); print("rows end", y + rowh)
