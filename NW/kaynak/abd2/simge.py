# Özel Kuvvetler portresi + düğmesi ve Seyir Füzesi Salvosu güç simgesi (kendi çizimimiz). python simge.py <çıktı NWOzelKuvvetResim.tga> <çıktı NWSalvoSimge.tga>. Lisans: GPL-3.0-or-later.
import sys, math
from PIL import Image, ImageDraw, ImageFilter
S = 4
def zemin(w, h, a, b):
    im = Image.new('RGB', (w * S, h * S)); d = ImageDraw.Draw(im)
    for y in range(h * S): k = y / h / S; d.line([(0, y), (w * S, y)], fill=tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3)))
    return im
def parla(im, f, r, renk):
    m = Image.new('L', im.size); f(ImageDraw.Draw(m)); return Image.composite(Image.new('RGB', im.size, renk), im, m.filter(ImageFilter.GaussianBlur(r * S)))
def asker():
    im = zemin(200, 160, (58, 74, 84), (20, 26, 30)); P = lambda *q: [(x * S, y * S) for x, y in q]
    im = parla(im, lambda d: d.ellipse(P((40, 10), (170, 130)), fill=120), 16, (120, 150, 150)); d = ImageDraw.Draw(im); K = (66, 68, 54); Ko = (40, 42, 34); Y = (92, 92, 72)
    d.polygon(P((20, 160), (34, 112), (72, 96), (128, 96), (168, 114), (182, 160)), fill=K, outline=Ko); d.polygon(P((62, 104), (138, 104), (146, 160), (56, 160)), fill=(52, 54, 44), outline=Ko)      # omuzlar, yelek
    for x in (66, 90, 114): d.rectangle(P((x, 126), (x + 19, 154)), fill=Y, outline=Ko, width=S); d.rectangle(P((x, 126), (x + 19, 133)), fill=(74, 74, 58), outline=Ko, width=S)                        # şarjör gözleri
    d.rectangle(P((66, 110), (134, 120)), fill=(74, 74, 58), outline=Ko, width=S)
    d.polygon(P((84, 82), (118, 82), (122, 104), (80, 104)), fill=(34, 34, 30)); d.ellipse(P((74, 34), (128, 98)), fill=(150, 112, 88)); d.polygon(P((75, 66), (127, 66), (120, 92), (101, 102), (82, 92)), fill=(38, 40, 34))      # yüz, maske
    d.pieslice(P((66, 14), (136, 90)), 180, 360, fill=Y, outline=Ko, width=S); d.rectangle(P((66, 50), (136, 57)), fill=Y); d.rectangle(P((66, 55), (136, 59)), fill=Ko); d.rounded_rectangle(P((62, 48), (74, 74)), 4 * S, fill=Ko); d.rounded_rectangle(P((128, 48), (140, 74)), 4 * S, fill=Ko)     # miğfer, kulaklık
    d.rectangle(P((92, 26), (110, 42)), fill=Ko); d.rectangle(P((78, 40), (124, 47)), fill=(30, 32, 28))                                                                                                  # gece görüş
    for x in (90, 112): d.rounded_rectangle(P((x - 9, 40), (x + 9, 66)), 4 * S, fill=(24, 26, 24), outline=(70, 72, 64), width=S); im = parla(im, lambda q, x=x: q.ellipse(P((x - 6, 52), (x + 6, 64)), fill=255), 2.2, (70, 230, 120)); d = ImageDraw.Draw(im); d.ellipse(P((x - 4, 54), (x + 4, 62)), fill=(190, 255, 205))
    d.line(P((40, 156), (160, 92)), fill=(22, 23, 22), width=11 * S); d.line(P((150, 97), (186, 78)), fill=(22, 23, 22), width=5 * S); d.polygon(P((96, 126), (106, 121), (114, 142), (102, 146)), fill=(28, 29, 27)); d.line(P((92, 118), (124, 101)), fill=(48, 50, 46), width=6 * S)      # tüfek
    d.ellipse(P((62, 128), (82, 146)), fill=(48, 48, 42)); d.ellipse(P((118, 106), (138, 124)), fill=(48, 48, 42)); return im
def salvo():
    im = zemin(100, 80, (88, 112, 140), (150, 110, 70)); P = lambda *q: [(x * S, y * S) for x, y in q]; d = ImageDraw.Draw(im); d.rectangle(P((0, 66), (100, 80)), fill=(74, 62, 46))
    for x, r in ((80, 8), (62, 6), (92, 5)):
        for q, b, k in ((1.3, 2, (190, 70, 20)), (.9, 1.2, (255, 160, 50)), (.45, .6, (255, 242, 200))): im = parla(im, lambda d: d.ellipse(P((x - r * q, 68 - r * q * 1.3), (x + r * q, 68 + r * q * .7)), fill=255), b, k)
    for x, y, u in ((14, 14, 1.15), (34, 34, 1), (46, 8, .85), (64, 26, .8)):
        t = .72; c, s = math.cos(t), math.sin(t); R = lambda a, b: (x + (a * c - b * s) * u, y + (a * s + b * c) * u); im = parla(im, lambda d: d.line(P(R(-26, 0), R(-8, 0)), fill=190, width=int(3 * S * u)), 1.6, (235, 235, 230)); im = parla(im, lambda d: d.ellipse(P((R(-9, 0)[0] - 3, R(-9, 0)[1] - 3), (R(-9, 0)[0] + 3, R(-9, 0)[1] + 3)), fill=255), 1, (255, 190, 80))
        d = ImageDraw.Draw(im); d.polygon(P(R(-2, 0), R(-5, -8), R(-1, -8), R(4, 0), R(-1, 8), R(-5, 8)), fill=(150, 154, 156), outline=(50, 52, 54)); d.polygon(P(R(-8, -2.4), R(9, -2.4), R(14, 0), R(9, 2.4), R(-8, 2.4)), fill=(214, 216, 214), outline=(50, 52, 54)); d.polygon(P(R(9, -2.4), R(14, 0), R(9, 2.4)), fill=(170, 60, 44)); d.polygon(P(R(-8, 0), R(-12, -5), R(-8, -5), R(-4, 0)), fill=(130, 134, 136))
    return im
a = asker(); t = Image.new('RGB', (256, 256)); t.paste(a.resize((200, 160), Image.LANCZOS), (0, 0)); t.paste(a.resize((100, 80), Image.LANCZOS), (0, 162)); t.save(sys.argv[1])
t = Image.new('RGB', (128, 128)); t.paste(salvo().resize((100, 80), Image.LANCZOS), (0, 0)); t.save(sys.argv[2])
