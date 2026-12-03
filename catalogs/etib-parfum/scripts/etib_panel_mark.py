"""ETIB brand pattern for the bottle panels (same as on the websites): rows of «E» monograms with diamonds alternating with
«ETIB PARFUM» between thin stripes, every other text row shifted by half a tile. White, low opacity, drawn on the
graphite panel BEHIND the bottle. make(path, wpt, hpt, fonts) writes an RGBA PNG at 600 dpi."""
from PIL import Image, ImageDraw, ImageFont
import os

def make(out, wpt, hpt, fonts, tile_w=100.0, alpha=0.10, dpi=600):
    if os.path.exists(out): return out
    k = dpi / 72.0; W, H = round(wpt * k), round(hpt * k)
    tw = tile_w * k; th = tw * 120 / 140; s = tw / 140                       # tile 140x120 in site units
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    fE = ImageFont.truetype(f'{fonts}/CormorantGaramond-SemiBold.ttf', round(13 * s))
    fT = ImageFont.truetype(f'{fonts}/Montserrat-Bold.ttf', round(8.6 * s))
    lw = max(1, round(0.8 * s))
    def mono(x, y):
        r = 9 * s; d.ellipse((x - r, y - r, x + r, y + r), outline=255, width=lw)
        d.text((x, y + 0.5 * s), 'E', font=fE, fill=255, anchor='mm')
    def dia(x, y):
        d.polygon([(x, y - 4 * s), (x + 3 * s, y), (x, y + 4 * s), (x - 3 * s, y)], fill=255)
    def sig(cx, y):
        txt = 'ETIB PARFUM'; sp = 2.4 * s
        ws = [d.textlength(ch, font=fT) for ch in txt]; tot = sum(ws) + sp * (len(txt) - 1); x = cx - tot / 2
        for ch, w_ in zip(txt, ws):
            d.text((x, y), ch, font=fT, fill=255, anchor='lm'); x += w_ + sp
        d.line((cx - 64 * s, y, cx - 52 * s, y), fill=255, width=lw); d.line((cx + 52 * s, y, cx + 64 * s, y), fill=255, width=lw)
    ny, nx = int(H / th) + 2, int(W / tw) + 2
    for j in range(-1, ny):
        for i in range(-1, nx):
            ox, oy = i * tw, j * th
            for x in (0, 140): mono(ox + x * s, oy + 15 * s)
            dia(ox + 70 * s, oy + 15 * s)
            sig(ox + 70 * s, oy + 45 * s)
            mono(ox + 70 * s, oy + 75 * s)
            for x in (0, 140): dia(ox + x * s, oy + 75 * s)
            for x in (0, 140): sig(ox + x * s, oy + 105 * s)
    a = im.point(lambda v: round(v * alpha))
    rgba = Image.new('RGBA', (W, H), (255, 255, 255, 0)); rgba.putalpha(a)
    rgba.save(out); return out
