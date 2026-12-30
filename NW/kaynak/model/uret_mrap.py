# Zero Hour - NewWorld: kurgusal, markasız mayına dayanıklı 4x4 taşıyıcı (NWMrap) üreticisi.
# Gerçek bir aracın kopyası değildir; model ve kaplama kodla çizilir. Lisans: GPL-3.0-or-later. Yazar: Delidumrul.
# Kullanım: python -I uret_mrap.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü>
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFilter
from mathutils import Vector
import uret_arge as A
from uret_arge import Parca, S

AD = 'NWMrap'
TGA = os.path.join(A.CIKTI, 'Art', 'Textures', AD + '.tga')
KARO = {k: i for i, k in enumerate((
    'boya', 'yan', 'oncam', 'izgara', 'arka', 'tavan', 'alt', 'sandik',
    'takim', 'lastik', 'jant', 'metal', 'kaput', 'tampon', 'zirhcam', 'alev'))}
R, EN = 3.5, 2.7                                               # tekerlek yarıçapı ve eni
TEKER = {'TIRE01': (9.4, 5.15, R), 'TIRE02': (9.4, -5.15, R), 'TIRE03': (-9.0, 5.15, R), 'TIRE04': (-9.0, -5.15, R)}
KULE = (-2.5, 0, 13.6)


def kaplama():
    rng = np.random.default_rng(1920)
    ana, koyu, acik = (108, 112, 88), (70, 73, 57), (138, 142, 114)

    def zemin(renk, g=4, leke=6):
        kaba = Image.fromarray(rng.integers(0, 255, (6, 6), dtype=np.uint8)).resize((S, S), Image.BICUBIC)
        a = np.array(renk, float) + rng.normal(0, g, (S, S, 1)) + (np.asarray(kaba, float)[..., None] / 255 - .5) * 2 * leke
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

    def toz(im, guc=.55):                                      # alta doğru toz
        m = Image.fromarray((np.clip(np.linspace(-.7, 1, S), 0, 1)[:, None] * 255 * guc * np.ones((1, S))).astype(np.uint8))
        return Image.composite(Image.new('RGB', (S, S), (142, 126, 96)), im, m)

    def percin(d, noktalar):
        for x, y in noktalar:
            d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=koyu); d.point((x - 1, y - 1), fill=acik)

    def cam(d, k):
        x0, y0, x1, y1 = k
        d.rectangle((x0 - 4, y0 - 4, x1 + 4, y1 + 4), fill=koyu); d.rectangle((x0 - 3, y0 - 3, x1 + 3, y1 + 3), fill=(92, 96, 76))
        d.rectangle(k, fill=(24, 34, 38)); w, h = x1 - x0, y1 - y0
        d.polygon([(x0, y0 + h * .7), (x0 + w * .55, y0), (x0 + w * .8, y0), (x0, y1)], fill=(70, 92, 98))

    def panel(d, k):
        d.rectangle(k, outline=koyu); d.line((k[0] + 1, k[1] + 1, k[2] - 1, k[1] + 1), fill=acik); d.line((k[0] + 1, k[1] + 1, k[0] + 1, k[3] - 1), fill=acik)

    k = {}
    im = zemin(ana); d = ImageDraw.Draw(im); panel(d, (3, 3, 124, 124)); percin(d, [(x, y) for x in range(10, 125, 18) for y in (9, 118)]); k['boya'] = im
    # yan: x soldan sağa araç arkasından önüne; y üst = tavan kenarı
    im = zemin(ana); d = ImageDraw.Draw(im)
    for x in (10, 38, 66):
        cam(d, (x, 26, x + 19, 58)); d.ellipse((x + 6, 70, x + 13, 77), fill=(20, 20, 18), outline=koyu)
    cam(d, (99, 24, 121, 60)); panel(d, (92, 8, 126, 122)); d.rectangle((95, 78, 101, 81), fill=(36, 36, 32))
    percin(d, [(x, 12) for x in range(6, 90, 12)] + [(x, 92) for x in range(6, 90, 12)]); d.line((0, 98, 90, 98), fill=koyu)
    k['yan'] = toz(im, .3)
    im = zemin(koyu); d = ImageDraw.Draw(im)
    for x0, x1 in ((8, 59), (68, 119)):
        d.rectangle((x0, 14, x1, 112), fill=(26, 38, 44)); d.polygon([(x0, 80), (x0 + 40, 14), (x1, 14), (x0, 104)], fill=(76, 100, 108))
    d.line((30, 118, 56, 60), fill=(16, 16, 16), width=2); d.line((90, 118, 116, 60), fill=(16, 16, 16), width=2); k['oncam'] = im
    im = zemin(ana); d = ImageDraw.Draw(im); d.rectangle((36, 22, 91, 108), fill=(28, 28, 25))
    for x in range(40, 90, 8):
        d.rectangle((x, 24, x + 3, 106), fill=(84, 87, 68))
    for x in (17, 110):
        d.ellipse((x - 11, 44, x + 11, 80), fill=(40, 40, 36)); d.ellipse((x - 8, 48, x + 8, 76), fill=(222, 218, 190)); d.rectangle((x - 9, 90, x + 9, 98), fill=(206, 128, 40))
    k['izgara'] = toz(im, .35)
    im = zemin(ana); d = ImageDraw.Draw(im); panel(d, (24, 8, 103, 122)); cam(d, (52, 24, 75, 48)); d.rectangle((86, 62, 96, 66), fill=(34, 34, 30))
    for y in (22, 96):
        d.rectangle((17, y, 26, y + 8), fill=koyu)
    for x in (9, 118):
        d.rectangle((x - 5, 92, x + 5, 102), fill=(150, 34, 26)); d.rectangle((x - 5, 104, x + 5, 110), fill=(206, 128, 40))
    k['arka'] = toz(im, .5)
    im = zemin(ana); d = ImageDraw.Draw(im); panel(d, (6, 6, 121, 121))
    for x in (12, 86):
        for y in (14, 78):
            d.rectangle((x, y, x + 30, y + 34), fill=(94, 98, 77), outline=koyu); d.line((x + 1, y + 1, x + 29, y + 1), fill=acik); d.rectangle((x + 12, y + 14, x + 18, y + 18), fill=koyu)
    k['tavan'] = im
    k['alt'] = toz(zemin((52, 50, 44), 5), .5)
    im = zemin((98, 102, 80)); d = ImageDraw.Draw(im); panel(d, (4, 4, 123, 123)); d.line((4, 40, 123, 40), fill=koyu, width=2)
    for x in (28, 94):
        d.rectangle((x, 34, x + 7, 52), fill=(48, 49, 40))
    k['sandik'] = toz(im, .7)
    im = zemin((232, 232, 232), 3, 5); d = ImageDraw.Draw(im); d.rectangle((0, 0, 127, 127), outline=(172, 172, 172), width=3); k['takim'] = im
    im = zemin((44, 43, 40), 4); d = ImageDraw.Draw(im)        # diş deseni
    for y in range(0, 128, 32):
        d.polygon([(0, y), (58, y + 10), (58, y + 22), (0, y + 12)], fill=(24, 23, 22)); d.polygon([(127, y + 16), (69, y + 26), (69, y + 38), (127, y + 28)], fill=(24, 23, 22))
    k['lastik'] = Image.composite(Image.new('RGB', (S, S), (128, 114, 88)), im, Image.new('L', (S, S), 46))
    im = zemin((46, 45, 42), 3); d = ImageDraw.Draw(im); d.ellipse((4, 4, 123, 123), outline=(62, 60, 56), width=2)
    d.ellipse((28, 28, 99, 99), fill=(92, 96, 76), outline=(30, 30, 28), width=3); d.ellipse((50, 50, 77, 77), fill=(66, 69, 54), outline=koyu)
    for i in range(8):
        x, y = 64 + 25 * math.cos(i * math.pi / 4), 64 + 25 * math.sin(i * math.pi / 4); d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(28, 28, 26))
    k['jant'] = im
    k['metal'] = zemin((58, 60, 58), 4)
    im = zemin(ana); d = ImageDraw.Draw(im); panel(d, (4, 4, 123, 123)); d.rectangle((40, 40, 88, 100), fill=koyu)
    for y in range(44, 98, 8):
        d.rectangle((42, y, 86, y + 3), fill=(30, 31, 26))
    k['kaput'] = im
    im = zemin((66, 68, 56)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 127, 127), outline=(40, 41, 34), width=4)
    for x in (30, 90):
        d.ellipse((x, 54, x + 12, 74), fill=(20, 20, 18))
    k['tampon'] = toz(im, .6)
    im = zemin(koyu); d = ImageDraw.Draw(im); d.rectangle((16, 16, 111, 111), fill=(26, 38, 44)); d.polygon([(16, 84), (84, 16), (111, 16), (16, 111)], fill=(76, 100, 108)); k['zirhcam'] = im
    y, x = np.mgrid[0:S, 0:S]; r = np.hypot((x - 64) / 62, (y - 64) / 62)   # toplamalı karışım: kenar siyah = saydam
    g = np.clip(1 - r, 0, 1)[..., None]
    k['alev'] = Image.fromarray(np.clip(g ** np.array((.8, 1.4, 3.0)) * (320, 260, 220) * (g > 0), 0, 255).astype(np.uint8))
    A.atlas_yaz(k, KARO, TGA)


# ---------------------------------------------------------------- geometri
def silindir(p, a, b, ra, rb, n, karo, uc=None):
    """a→b eksenli silindir; uc: b ucu (ve verilirse a ucu) kapağının karosu."""
    a, b = Vector(a), Vector(b); d = (b - a).normalized()
    u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0))).normalized(); w = d.cross(u)
    h = lambda c, r: [c + (u * math.cos(2 * math.pi * i / n) + w * math.sin(2 * math.pi * i / n)) * r for i in range(n)]
    A_, B_ = h(a, ra), h(b, rb)
    p.izgara([A_, B_], karo, True)
    if uc:
        kapak(p, B_, uc)


def kapak(p, halka, karo):
    n = len(halka)
    p.yuz(halka, karo, [(.5 + .5 * math.cos(2 * math.pi * i / n), .5 + .5 * math.sin(2 * math.pi * i / n)) for i in range(n)])


def govde():
    p = Parca()
    # kesitler: x, sonra yarım profil (y, z): V dip, tekerlek yuvası, yan alt, yan üst, tavan
    dip = [(1.4, 3.2), (3.5, 6.2), (3.7, 7.35)]
    kes = [(-14.5, dip + [(6.4, 7.4), (6.4, 9.2), (5.3, 13.6)]),
           (3.2, dip + [(6.4, 7.4), (6.4, 9.2), (5.3, 13.6)]),
           (6.4, dip + [(6.4, 7.4), (6.4, 9.2), (5.7, 10.5)]),
           (14.6, [(1.4, 4.4), (3.3, 6.4), (3.6, 7.35), (6.0, 7.4), (6.0, 8.6), (5.0, 9.8)])]
    seritler = [('alt', 'alt', 'alt', 'boya', 'yan', 'tavan'),
                ('alt', 'alt', 'alt', 'boya', 'boya', 'oncam'),
                ('alt', 'alt', 'alt', 'boya', 'boya', 'kaput')]
    for (xa, a), (xb, b), karo in zip(kes, kes[1:], seritler):
        for i in range(5):
            (ya, za), (yb, zb), (yc, zc), (yd, zd) = a[i], b[i], b[i + 1], a[i + 1]
            p.dort((xa, -ya, za), (xb, -yb, zb), (xb, -yc, zc), (xa, -yd, zd), karo[i])
            q, uv = [(xb, yb, zb), (xa, ya, za), (xa, yd, zd), (xb, yc, zc)], ((1, 0), (0, 0), (0, 1), (1, 1))
            p.yuz(q, karo[i], uv)                              # sol yan: kapı yine önde kalsın
        (ya, za), (yb, zb) = a[5], b[5]
        if karo[5] == 'oncam':
            p.dort((xb, -yb, zb), (xb, yb, zb), (xa, ya, za), (xa, -ya, za), karo[5])
        else:
            p.dort((xa, -ya, za), (xb, -yb, zb), (xb, yb, zb), (xa, ya, za), karo[5])
        p.dort((xa, a[0][0], a[0][1]), (xb, b[0][0], b[0][1]), (xb, -b[0][0], b[0][1]), (xa, -a[0][0], a[0][1]), 'alt')
    for (x, prof), yon in ((kes[-1], 1), (kes[0], -1)):        # ön ve arka alın
        z0, z1 = (7.35, 9.8) if yon > 0 else (7.35, 13.6)
        for i in range(5):
            (ya, za), (yb, zb) = prof[i], prof[i + 1]
            q = [(x, -ya, za), (x, ya, za), (x, yb, zb), (x, -yb, zb)]
            ust = i >= 3; w = 6.4
            uv = [(c[1] / w / 2 + .5, (c[2] - z0) / (z1 - z0)) if ust else (c[1] / w / 2 + .5, (c[2] - 3) / 5) for c in q]
            uv = [(min(1, max(0, s if yon > 0 else 1 - s)), min(1, max(0, t))) for s, t in uv]
            p.yuz(q if yon > 0 else q[::-1], ('izgara' if yon > 0 else 'arka') if ust else 'alt', uv if yon > 0 else uv[::-1])
    # tamponlar, dingiller
    p.kutu(14.4, 16.2, -6.2, 6.2, 4.4, 7.4, 'tampon', 'metal', alt=True)
    p.kutu(-16, -14.4, -5.9, 5.9, 5.2, 7.2, 'tampon', 'metal', alt=True)
    for x in (9.4, -9.0):
        p.kutu(x - .6, x + .6, -4, 4, R - .6, R + .6, 'metal', 'metal')
    # basamak ve sandıklar (tekerlekler arası)
    for s in (1, -1):
        y0, y1 = sorted((3.6 * s, 6.5 * s))
        p.kutu(-4.6, -.4, y0, y1, 4.0, 7.4, 'sandik', None, alt=True)
        p.kutu(-.2, 3.0, y0, y1, 4.0, 4.6, 'metal', 'metal', alt=True)
        # çamurluk etekleri: tekerlek üstünü kapatır
        for x in (9.4, -9.0):
            y = 6.45 * s if x < 0 else 6.25 * s
            for a, b in ((-4.4, -2.6), (2.6, 4.4)):
                q = [(x + a, y, 7.5), (x + b, y, 7.5), (x + (b if a < 0 else 4.7), y, 6.6 if a < 0 else 5.0), (x + (-4.7 if a < 0 else a), y, 5.0 if a < 0 else 6.6)]
                q2 = q[::-1] if s < 0 else q
                q2 = [(c[0], c[1] + .03 * s, c[2]) for c in q2]
                p.yuz(q2, 'metal'); p.yuz([(c[0], c[1] - .06 * s, c[2]) for c in q2[::-1]], 'metal')
        # ayna
        p.kutu(5.9, 6.5, *sorted((6.6 * s, 7.8 * s)), 10.6, 12.6, 'metal', 'metal', alt=True)
    # stepne arkada, sağda; bidon solda
    silindir(p, (-14.5, -2.9, 10.4), (-16.6, -2.9, 10.4), 2.7, 2.7, 7, 'lastik', 'jant')
    p.kutu(-16.2, -14.5, 2.0, 4.6, 7.6, 10.2, 'sandik', 'sandik', alt=True)
    # tavan: kule halkası, telsiz kutusu, anten, far çubuğu
    halka = A.cember(KULE[0], 0, 2.6, 13.6, 8), A.cember(KULE[0], 0, 2.4, 14.1, 8)
    p.izgara(halka, 'metal', True); kapak(p, halka[1], 'metal')
    p.kutu(-13.4, -10.2, -3.6, 3.6, 13.6, 14.7, 'sandik', 'tavan')
    p.kutu(2.0, 2.9, -3.8, 3.8, 13.6, 14.4, 'metal', 'metal')
    for a in range(3):
        c = [(-12.8 + .12 * math.cos(a * 2.094 + k), 4.4 + .12 * math.sin(a * 2.094 + k), 13.5) for k in (0, 2.094)]
        p.yuz([*c, (-13.6, 4.4, 20)], 'metal', ((0, 0), (1, 0), (.5, 1)))
    # ön koruma demiri
    for y in (-3.4, 3.4):
        p.kutu(16.2, 16.6, y - .3, y + .3, 5, 10.2, 'metal', 'metal')
    p.kutu(16.1, 16.7, -4.6, 4.6, 9.2, 9.7, 'metal', 'metal', alt=True)
    return p


def takim():
    """HOUSECOLOR01: kaput ortası, yan kuşak, arka tavan şeridi (gövdeden 0,06 birim dışarıda)."""
    p = Parca(); e = .06
    for s in (1, -1):
        for xa, xb, za, zb, ya, yb in ((-14.4, 6.3, 7.7, 8.9, 6.4, 6.4), (6.5, 14.5, 7.7, 8.6, 6.4, 6.0)):
            q = [(xa, s * (ya + e), za), (xb, s * (yb + e), za), (xb, s * (yb + e), zb if xb < 7 else 8.4), (xa, s * (ya + e), zb)]
            p.yuz(q if s < 0 else q[::-1], 'takim')
    z = lambda x: 10.5 + (9.8 - 10.5) * (x - 6.4) / 8.2 + e
    for y0, y1 in ((-4.6, -2.8), (2.8, 4.6)):
        p.dort((6.9, y0, z(6.9)), (14.2, y0, z(14.2)), (14.2, y1, z(14.2)), (6.9, y1, z(6.9)), 'takim')
    p.dort((-9.7, -4.9, 13.6 + e), (-7.2, -4.9, 13.6 + e), (-7.2, 4.9, 13.6 + e), (-9.7, 4.9, 13.6 + e), 'takim')
    return p


def tekerlek(s):
    """Dingil Y ekseninde; dış yüz s yönünde. Dönüş Rotate_Y ile gelir (W3DTruckDraw)."""
    p = Parca(); n = 9; h = EN / 2
    c = lambda y, r: [(r * math.cos(2 * math.pi * i / n) * 1, y * s, r * math.sin(2 * math.pi * i / n) * -s) for i in range(n)]
    dis, sirt_d, sirt_i = c(h, R * .84), c(h - .45, R), c(-h, R)
    p.izgara([sirt_i, sirt_d], 'lastik', True)
    b = len(p.v); p.v += sirt_d + dis                         # yanak ve jant: tek karo, kutupsal uv
    uv = lambda k, i: (.5 + .5 * k * math.cos(2 * math.pi * i / n), .5 + .5 * k * math.sin(2 * math.pi * i / n))
    for r, ka, kb in ((0, 1, .84),):
        for i in range(n):
            j = i + 1
            p.f.append((b + r * n + i, b + r * n + j % n, b + (r + 1) * n + j % n, b + (r + 1) * n + i))
            p.uv.append([p._uv('jant', *q) for q in (uv(ka, i), uv(ka, j), uv(kb, j), uv(kb, i))])
    p.f.append(tuple(range(b + n, b + 2 * n))); p.uv.append([p._uv('jant', *uv(.84, i)) for i in range(n)])
    return p


def silah(p, z, y=0.0):
    p.kutu(-1.6, 1.8, y - .45, y + .45, z - .5, z + .5, 'metal', 'metal', alt=True)
    silindir(p, (1.8, y, z), (7.2, y, z), .24, .2, 4, 'metal')
    p.kutu(-.9, .6, y + .45, y + 1.35, z - .7, z + .3, 'sandik', 'sandik', alt=True)


def zirh(p):
    """Nişancısız, açık üstlü siperlik: iki yüzlü beş levha."""
    kose = [(2.0, -1.0), (2.0, 1.0), (.6, 2.3), (-2.0, 2.3), (-2.0, -2.3), (.6, -2.3)]
    for i, karo in ((0, 'zirhcam'), (1, 'boya'), (2, 'zirhcam'), (4, 'zirhcam'), (5, 'boya')):
        a, b = kose[i], kose[(i + 1) % 6]
        z0, z1 = (.5, 2.7) if i else (.5, 1.3)
        p.dort((*a, z0), (*b, z0), (*b, z1), (*a, z1), karo if i else 'boya'); a, b = [(x * .985, y * .985) for x, y in (a, b)]
        p.dort((*b, z0), (*a, z0), (*a, z1), (*b, z1), 'metal')


def kule1():
    p = Parca()
    p.kutu(-1.0, 1.0, -.8, .8, .4, 1.3, 'metal', 'metal'); zirh(p); silah(p, 1.9)
    return p


def kule2():
    """Yükseltilmiş kule: aynı silah + sağda ikili fırlatıcı."""
    p = kule1()
    p.kutu(-1.4, 1.2, -3.7, -2.4, 1.3, 1.7, 'metal', 'metal', alt=True)
    for y in (-3.45, -2.65):
        silindir(p, (-2.4, y, 2.2), (3.0, y, 2.2), .44, .44, 5, 'boya', 'alt')
    return p


def takim_kule():
    p = Parca(); p.kutu(-1.6, 1.4, -3.95, -2.2, 2.62, 2.9, 'takim', 'takim', alt=True)
    return p


def alev():
    """Üç kesişen çift yüzlü kare, toplamalı karışım; namlu ucundan +X'e."""
    p = Parca(); d = Vector((1, 0, 0))
    for i in range(3):
        a = math.pi * i / 3; u = Vector((0, math.cos(a), math.sin(a))) * 1.1
        q = [-u, d * 4 - u, d * 4 + u, u]
        p.yuz(q, 'alev'); p.yuz(q[::-1], 'alev')
    return p


# Ad kaynağı: W3DTruckDraw alanları, Humvee Draw bloğu, OpenContain (FirePoint/Exit*), TransitionDamageFX (Smoke).
def kemik_listesi():
    k = [(ad, yer) for ad, yer in TEKER.items()]
    kx, _, kz = KULE
    for ad, uc, alev_ad in (('TURRET', 'MUZZLE01', 'MUZZLEFX01'), ('TURRETUP01', 'MUZZLEUP01', 'MUZZLEFXUP01')):
        k += [(ad, KULE), (uc, (kx + 7.3, 0, kz + 1.9), ad), (alev_ad, (kx + 7.3, 0, kz + 1.9), ad)]
    k += [('WEAPONB01', (kx + 3.2, -3.05, kz + 2.2), 'TURRETUP01')]
    for i, (x, y) in enumerate(((-3, 6.2), (-3, -6.2), (-9, 6.2), (-9, -6.2), (-14, 0)), 1):
        k.append((f'FIREPOINT{i:02d}', (x, y, 11.3)))
    for i, (a, b) in enumerate((((-15, 0), (-27, 0)), ((4, 5), (4, 16)), ((4, -5), (4, -16))), 1):
        k += [(f'EXITSTART{i:02d}', (*a, 0)), (f'EXITEND{i:02d}', (*b, 0))]
    return k + [('SMOKE01', (10.5, 0, 10.4)), ('SMOKE02', (-10, 3, 13.8)), ('SMOKE03', (2, -5, 10.5))]


def main():
    A.basla(); kaplama(); A.KARO.clear(); A.KARO.update(KARO)
    A.temiz_sahne()
    resim = bpy.data.images.load(TGA)
    mat = A.malzeme(AD, resim)
    ates = A.malzeme('NWMrapAlev', resim); ates.shader.src_blend = '1'; ates.shader.dest_blend = '1'; ates.shader.depth_mask = '0'
    ates.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, 1, 1, 1)
    g = A.ayikla(govde(), bas='GOVDE')
    g.dort((-14.5, 6.3, 7.3), (14.6, 5.9, 7.3), (14.6, -5.9, 7.3), (-14.5, -6.3, 7.3), 'alt')   # tek dip levhası: gölge delik görünmesin
    A.nesne('GOVDE', g, mat); A.nesne('HOUSECOLOR01', takim(), mat)
    rig = A.kemikler(AD, kemik_listesi())
    for ad, (x, y, z) in TEKER.items():
        A.bagla(A.nesne(ad, tekerlek(1 if y > 0 else -1), mat), rig, ad)
    A.bagla(A.nesne('TURRET', A.ayikla(kule1(), bas='TURRET'), mat), rig, 'TURRET')
    A.bagla(A.nesne('TURRETUP01', A.ayikla(kule2(), bas='TURRETUP01'), mat), rig, 'TURRETUP01')
    A.bagla(A.nesne('HOUSECOLOR03', takim_kule(), mat), rig, 'TURRETUP01')
    for ad in ('MUZZLEFX01', 'MUZZLEFXUP01'):
        o = A.bagla(A.nesne(ad, alev(), ates), rig, ad); o.data.casts_shadow = False
    A.disa_aktar(AD, 'HM')


if __name__ == '__main__':
    main()
