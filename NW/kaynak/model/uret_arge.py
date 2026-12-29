# Zero Hour - NewWorld: Ar-Ge Merkezi (NWArGe) üreticisi.
# Model ve kaplama tümüyle bu betikle, sıfırdan çizilir; dış varlık yoktur. Lisans: GPL-3.0-or-later. Yazar: Delidumrul.
# Kullanım: python -I uret_arge.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü>
import importlib, math, os, struct, sys, types
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import bpy
from mathutils import Matrix, Vector

EKLENTI, CIKTI = map(os.path.abspath, sys.argv[1:3])
AD = 'NWArGe'
TGA = os.path.join(CIKTI, 'Art', 'Textures', AD + '.tga')

# ---------------------------------------------------------------- kaplama (512x512, 4x4 kare)
S = 128
KARO = {k: i for i, k in enumerate((
    'beton', 'cephe', 'sac', 'cakil', 'cam', 'kapi', 'gunes', 'izgara',
    'takim', 'beyaz', 'celik', 'boru', 'giris', 'serit', 'asfalt', 'siva'))}


def kareler():
    rng = np.random.default_rng(1923)

    def zemin(renk, gurultu=5, leke=7):
        ince = rng.normal(0, gurultu, (S, S, 1))
        kaba = Image.fromarray(rng.integers(0, 255, (8, 8), dtype=np.uint8)).resize((S, S), Image.BICUBIC)
        kaba = (np.asarray(kaba, float)[..., None] / 255 - .5) * 2 * leke
        return Image.fromarray(np.clip(np.array(renk, float) + ince + kaba, 0, 255).astype(np.uint8))

    def karart(im, ust, alt):  # dikey ışık geçişi: sahte ortam gölgesi
        g = np.linspace(ust, alt, S)[:, None, None]
        return Image.fromarray(np.clip(np.asarray(im, float) * g, 0, 255).astype(np.uint8))

    k = {}
    im = zemin((150, 147, 138)); d = ImageDraw.Draw(im)
    for p in (0, 64):
        d.line((p, 0, p, 127), fill=(112, 109, 102), width=2); d.line((0, p, 127, p), fill=(112, 109, 102), width=2)
        d.line((p + 2, 0, p + 2, 127), fill=(168, 165, 156)); d.line((0, p + 2, 127, p + 2), fill=(168, 165, 156))
    k['beton'] = im

    im = zemin((196, 190, 176)); d = ImageDraw.Draw(im)          # iki katlı şerit pencere
    for y in (14, 72):
        d.rectangle((0, y - 3, 127, y - 1), fill=(222, 217, 204))
        d.rectangle((0, y, 127, y + 32), fill=(38, 54, 66))
        d.polygon([(0, y + 14), (0, y), (127, y), (127, y + 5)], fill=(74, 104, 122))
        for x in range(0, 128, 16):
            d.rectangle((x, y, x + 2, y + 32), fill=(146, 142, 132))
        for x, r in ((19, (226, 198, 128)), (83, (208, 178, 110))):
            d.rectangle((x, y + 18, x + 12, y + 31), fill=r)
        d.rectangle((0, y + 33, 127, y + 35), fill=(120, 115, 104))
    d.rectangle((0, 120, 127, 127), fill=(104, 100, 92))
    k['cephe'] = karart(im, 1.06, .84)

    x = np.arange(S); dalga = 1 + .16 * np.sin(x / 8 * 2 * math.pi)
    im = np.asarray(zemin((126, 136, 140), 3), float) * dalga[None, :, None]
    im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.line((0, 0, 127, 0), fill=(88, 95, 98), width=3)
    k['sac'] = im

    im = zemin((122, 119, 112), 11, 9); d = ImageDraw.Draw(im)
    d.line((0, 0, 127, 0), fill=(98, 95, 90), width=2); d.line((0, 0, 0, 127), fill=(98, 95, 90), width=2)
    k['cakil'] = im

    im = karart(zemin((78, 126, 140), 2, 4), 1.35, .72); d = ImageDraw.Draw(im)
    d.polygon([(0, 70), (70, 0), (100, 0), (0, 100)], fill=(142, 184, 192))
    im = im.filter(ImageFilter.GaussianBlur(3)); d = ImageDraw.Draw(im)
    for p in (0, 42, 85, 125):
        d.rectangle((p, 0, p + 2, 127), fill=(58, 66, 70)); d.rectangle((0, p, 127, p + 1), fill=(58, 66, 70))
    k['cam'] = im

    im = zemin((108, 116, 114), 3); d = ImageDraw.Draw(im)
    for y in range(0, 128, 12):
        d.line((0, y, 127, y), fill=(70, 76, 76), width=2); d.line((0, y + 2, 127, y + 2), fill=(142, 150, 146))
    d.rectangle((0, 116, 127, 127), fill=(40, 40, 38))
    for x0 in range(-12, 128, 24):
        d.polygon([(x0, 127), (x0 + 12, 116), (x0 + 24, 116), (x0 + 12, 127)], fill=(214, 172, 44))
    k['kapi'] = im

    im = zemin((26, 44, 84), 3); d = ImageDraw.Draw(im)
    for p in range(0, 128, 16):
        d.line((p, 0, p, 127), fill=(84, 108, 146)); d.line((0, p, 127, p), fill=(84, 108, 146))
    d.rectangle((0, 0, 127, 127), outline=(178, 184, 188), width=4)
    k['gunes'] = im

    im = zemin((162, 164, 160), 3); d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 117, 117), fill=(58, 60, 60))
    for y in range(14, 116, 8):
        d.rectangle((12, y, 115, y + 3), fill=(128, 132, 130))
    k['izgara'] = im

    im = zemin((232, 232, 232), 3, 5); d = ImageDraw.Draw(im)    # takım rengi: nötr açık gri, motor boyar
    for p in (0, 64):
        d.line((p, 0, p, 127), fill=(176, 176, 176), width=2)
    d.line((0, 0, 127, 0), fill=(250, 250, 250), width=3); d.line((0, 126, 127, 126), fill=(160, 160, 160), width=3)
    k['takim'] = im

    k['beyaz'] = zemin((214, 214, 208), 3, 6)
    k['celik'] = zemin((74, 78, 80), 4, 6)
    im = karart(zemin((172, 176, 174), 3), 1.1, .8); d = ImageDraw.Draw(im)
    for y in (4, 64, 122):
        d.line((0, y, 127, y), fill=(112, 116, 116), width=3)
    k['boru'] = im

    im = zemin((190, 184, 170), 3); d = ImageDraw.Draw(im)
    d.rectangle((12, 16, 115, 127), fill=(66, 70, 72)); d.rectangle((18, 22, 61, 127), fill=(66, 112, 126))
    d.rectangle((66, 22, 109, 127), fill=(66, 112, 126)); d.polygon([(18, 74), (61, 30), (61, 52), (18, 96)], fill=(132, 172, 180))
    d.polygon([(66, 74), (109, 30), (109, 52), (66, 96)], fill=(132, 172, 180))
    k['giris'] = im

    im = zemin((206, 166, 44), 4); d = ImageDraw.Draw(im)
    for x0 in range(-128, 128, 32):
        d.polygon([(x0, 127), (x0 + 128, -1), (x0 + 144, -1), (x0 + 16, 127)], fill=(38, 38, 36))
    k['serit'] = im

    im = zemin((82, 82, 80), 7, 6); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 127, 127), outline=(196, 196, 186), width=3)
    k['asfalt'] = im
    k['siva'] = karart(zemin((198, 192, 178), 4), 1.05, .86)

    return k


def atlas_yaz(k, sira, yol):
    atlas = Image.new('RGB', (4 * S, 4 * S))
    for ad, i in sira.items():
        atlas.paste(k[ad], (i % 4 * S, i // 4 * S))
    atlas.save(yol)            # 24 bit, sıkıştırmasız, alt satırdan başlar


def kaplama():
    atlas_yaz(kareler(), KARO, TGA)


# ---------------------------------------------------------------- geometri
class Parca:
    def __init__(self):
        self.v, self.f, self.uv = [], [], []

    @staticmethod
    def _uv(karo, s, t):
        i, pay = KARO[karo], 1.5 / S       # komşu karoya taşmayı önleyen pay
        s, t = pay + s * (1 - 2 * pay), pay + t * (1 - 2 * pay)
        return ((i % 4 + s) / 4, 1 - (i // 4 + 1 - t) / 4)

    def yuz(self, noktalar, karo, uv=None):
        uv = uv or ((0, 0), (1, 0), (1, 1), (0, 1))[:len(noktalar)]
        b = len(self.v)
        self.v += [tuple(p) for p in noktalar]
        self.f.append(tuple(range(b, b + len(noktalar))))
        self.uv.append([self._uv(karo, *c) for c in uv])

    def dort(self, a, b, c, d, karo, nu=1, nv=1):  # dıştan bakınca saat yönü tersine
        a, b, c, d = map(Vector, (a, b, c, d))
        def p(s, t): return a.lerp(b, s).lerp(d.lerp(c, s), t)
        for j in range(nv):
            for i in range(nu):
                self.yuz([p(i / nu, j / nv), p((i + 1) / nu, j / nv), p((i + 1) / nu, (j + 1) / nv), p(i / nu, (j + 1) / nv)], karo)

    def izgara(self, satirlar, karo, kapali=False):
        """Kaynaklı (yumuşak gölgeli) yüzey; uv aynalanır ki ortak köşeler bölünmesin."""
        b, n = len(self.v), len(satirlar[0])
        for r in satirlar:
            self.v += [tuple(p) for p in r]
        for j in range(len(satirlar) - 1):
            for i in range(n if kapali else n - 1):
                k = (i + 1) % n
                self.f.append((b + j * n + i, b + j * n + k, b + (j + 1) * n + k, b + (j + 1) * n + i))
                s0, s1, t0, t1 = i % 2, (i + 1) % 2, j % 2, (j + 1) % 2
                self.uv.append([self._uv(karo, *c) for c in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))])

    def kutu(self, x0, x1, y0, y1, z0, z1, yan, ust=None, adim=None, alt=False):
        nx = max(1, round((x1 - x0) / adim)) if adim else 1
        ny = max(1, round((y1 - y0) / adim)) if adim else 1
        self.dort((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), yan, ny)
        self.dort((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1), yan, ny)
        self.dort((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), yan, nx)
        self.dort((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1), yan, nx)
        if ust:
            self.dort((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), ust, nx, ny)
        if alt:
            self.dort((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0), yan)


def cember(cx, cy, r, z, n, faz=0.0):
    return [(cx + r * math.cos(faz + 2 * math.pi * i / n), cy + r * math.sin(faz + 2 * math.pi * i / n), z) for i in range(n)]


def govde():
    p = Parca()
    # kaide: etek yere 3 birim gömülür (eğimli arazi)
    p.kutu(-56, 56, -40, 40, -3, 1.2, 'beton', 'beton', 28)
    # ana laboratuvar bloğu
    p.kutu(-50, 4, -34, 8, 1.2, 22, 'cephe', None, 21)
    p.dort((-49, -33, 21), (3, -33, 21), (3, 7, 21), (-49, 7, 21), 'cakil', 3, 2)
    for a, b in (((-49, -33), (-49, 7)), ((-49, 7), (3, 7)), ((3, 7), (3, -33)), ((3, -33), (-49, -33))):
        p.dort((*a, 21), (*b, 21), (*b, 24), (*a, 24), 'siva')  # korkuluk iç yüzü
    # çatı donanımı
    for x, y in ((-44, -29), (-44, -19), (-34, -29)):
        p.kutu(x, x + 7, y, y + 7, 21, 25.5, 'izgara', 'izgara')
    p.kutu(-31, -13, -8, -5, 21.6, 23.2, 'boru', 'boru', 9)
    for i in range(3):                                         # güneş panelleri (güneye eğik)
        for j in range(2):
            x, y = -23 + i * 8.5, -30 + j * 9
            p.dort((x, y, 21.6), (x + 7.6, y, 21.6), (x + 7.6, y + 6.5, 25.4), (x, y + 6.5, 25.4), 'gunes')
            p.dort((x + 7.6, y + 6.5, 21), (x, y + 6.5, 21), (x, y + 6.5, 25.4), (x + 7.6, y + 6.5, 25.4), 'celik')
            p.yuz([(x + 7.6, y, 21), (x + 7.6, y + 6.5, 21), (x + 7.6, y + 6.5, 25.4)], 'celik')
            p.yuz([(x, y + 6.5, 21), (x, y, 21), (x, y + 6.5, 25.4)], 'celik')
    # anten direği (çanak ayrı parça)
    p.izgara([cember(-40, 0, 2.6, 21, 8), cember(-40, 0, 1.5, 31, 8)], 'celik', True)
    # deneme hangarı: beşik tonoz, kapı +X
    y0, y1, x0, x1, zd, r = 12, 36, -50, 8, 9, 12
    yay = [(24 - r * math.cos(math.pi * i / 8), zd + round(.8 * r * math.sin(math.pi * i / 8), 6)) for i in range(9)]
    p.dort((x0, y0, 1.2), (x1, y0, 1.2), (x1, y0, zd), (x0, y0, zd), 'siva', 3)
    p.dort((x1, y1, 1.2), (x0, y1, 1.2), (x0, y1, zd), (x1, y1, zd), 'siva', 3)
    p.izgara([[(x, y, z) for x in (x0, -30.7, -11.3, x1)] for y, z in yay], 'sac')
    for x, yon in ((x1, 1), (x0, -1)):
        for i in range(8):
            (ya, za), (yb, zb) = yay[i], yay[i + 1]
            pts = [(x, ya, zd), (x, yb, zd), (x, yb, zb), (x, ya, za)]
            pts = [q for n, q in enumerate(pts) if q not in pts[:n]]
            uv = [((q[1] - y0) / 24, (q[2] - zd) / 10) for q in pts]
            if yon < 0:
                pts, uv = pts[::-1], uv[::-1]
            p.yuz(pts, 'siva', uv)
    p.dort((x0, y1, 1.2), (x0, y0, 1.2), (x0, y0, zd), (x0, y1, zd), 'siva', 2)
    p.dort((x1, y0, 1.2), (x1, y1, 1.2), (x1, y1, zd), (x1, y0, zd), 'siva', 2)
    p.dort((x1 + .4, 15, 1.2), (x1 + .4, 33, 1.2), (x1 + .4, 33, 13), (x1 + .4, 15, 13), 'kapi', 2)
    # sekizgen kule: cam gövde + taş taban
    f = math.pi / 8
    for za, zb, ra, karo in ((1.2, 5, 16, 'siva'), (5, 17, 15, 'cam'), (17, 29, 15, 'cam')):
        a, b = cember(18, -13, ra, za, 8, f), cember(18, -13, ra, zb, 8, f)
        for i in range(8):
            j = (i + 1) % 8
            p.dort(a[i], a[j], b[j], b[i], karo)
    tac = cember(18, -13, 16, 5, 8, f)
    ic = cember(18, -13, 15, 5, 8, f)
    for i in range(8):
        j = (i + 1) % 8
        p.dort(tac[i], tac[j], ic[j], ic[i], 'siva')
    ust = cember(18, -13, 16.5, 31.5, 8, f)
    for i in range(8):
        p.yuz([(18, -13, 31.5), ust[i], ust[(i + 1) % 8]], 'beyaz', ((.5, .5), (0, 0), (1, 0)))
    # giriş holü ve saçak (+X yüzü)
    p.kutu(30, 41, -20, -6, 1.2, 9, 'siva', 'beyaz')
    p.dort((41.2, -18, 1.2), (41.2, -8, 1.2), (41.2, -8, 8), (41.2, -18, 8), 'giris')
    # gaz tankları
    for x in (18, 28):
        h = [cember(x, 29, 4, 1.2, 7), cember(x, 29, 4, 8, 7), cember(x, 29, 4, 15, 7), cember(x, 29, 2.4, 17.4, 7)]
        p.izgara(h, 'boru', True)
        u = h[-1]
        for i in range(7):
            p.yuz([(x, 29, 18.1), u[i], u[(i + 1) % 7]], 'beyaz', ((.5, 1), (0, 0), (1, 0)))
    p.kutu(20, 26, 28.2, 29.8, 11, 12.4, 'boru', 'boru', alt=True)
    # deneme alanı ve sergideki özgün delta kanatlı maket
    p.dort((22, 2, 1.45), (52, 2, 1.45), (52, 20, 1.45), (22, 20, 1.45), 'asfalt', 2)
    for a, b in ((0.6, 2), (20, 21.4)):
        p.dort((22, a, 1.5), (52, a, 1.5), (52, b, 1.5), (22, b, 1.5), 'serit', 3)
    p.kutu(35, 38, 9.8, 12.2, 1.45, 5, 'celik')
    burun, sol, sag, kuy = (46, 11, 6), (29, 19, 5.6), (29, 3, 5.6), (30, 11, 6)
    sirt, karin = (34, 11, 8), (34, 11, 4.8)
    for a, b in ((burun, sol), (sol, kuy), (kuy, sag), (sag, burun)):
        p.yuz([a, b, sirt], 'beyaz', ((0, 0), (1, 0), (.5, 1)))
        p.yuz([b, a, karin], 'celik', ((0, 0), (1, 0), (.5, 1)))
    # aydınlatma direkleri
    for x, y in ((53, -37), (53, 37), (53, -1)):
        p.kutu(x - .4, x + .4, y - .4, y + .4, 1.2, 13, 'celik')
        p.kutu(x - 2.4, x + .6, y - .9, y + .9, 13, 13.8, 'beyaz', 'celik', alt=True)
    return p


def takim_bant():
    """HOUSECOLOR01: korkuluk bandı, hangar kapı kemeri, saçak, kule kuşağı."""
    p = Parca()
    d, i = (-50.6, 4.6, -34.6, 8.6), (-49, 3, -33, 7)
    p.kutu(d[0], d[1], d[2], d[3], 21, 24, 'takim', None, 18, )
    do, ic = [(d[0], d[2]), (d[1], d[2]), (d[1], d[3]), (d[0], d[3])], [(i[0], i[2]), (i[1], i[2]), (i[1], i[3]), (i[0], i[3])]
    for n in range(4):
        m = (n + 1) % 4
        p.dort((*do[n], 24), (*do[m], 24), (*ic[m], 24), (*ic[n], 24), 'takim', 2)
    kemer = lambda r, x: [(x, 24 - r * math.cos(math.pi * n / 8), 9 + .8 * r * math.sin(math.pi * n / 8)) for n in range(9)]
    a, b, c = kemer(12.7, 3), kemer(12.7, 9), kemer(10.6, 9)
    for n in range(8):
        p.dort(a[n], b[n], b[n + 1], a[n + 1], 'takim')
        p.dort(c[n], c[n + 1], b[n + 1], b[n], 'takim')
    p.kutu(30, 45, -21, -5, 9, 10.2, 'takim', 'takim', alt=True)
    f = math.pi / 8
    a, b = cember(18, -13, 16.5, 28, 8, f), cember(18, -13, 16.5, 31.5, 8, f)
    g = cember(18, -13, 15, 28, 8, f)
    for n in range(8):
        m = (n + 1) % 8
        p.dort(a[n], a[m], b[m], b[n], 'takim')
        p.dort(g[n], g[m], a[m], a[n], 'takim')
    return p


def takim_yildiz():
    """HOUSECOLOR02: kule çatısında sekiz köşeli geometrik yıldız."""
    p = Parca()
    n, dis, ic = 16, 14.0, 14.0 * math.cos(math.pi / 4) / math.cos(math.pi / 8)
    def nokta(k, z):
        r = dis if k % 2 == 0 else ic
        return (18 + r * math.cos(2 * math.pi * k / n), -13 + r * math.sin(2 * math.pi * k / n), z)
    for k in range(n):
        p.dort(nokta(k, 31.5), nokta(k + 1, 31.5), nokta(k + 1, 33), nokta(k, 33), 'takim')
        p.yuz([(18, -13, 35), nokta(k, 33), nokta(k + 1, 33)], 'takim', ((.5, 1), (.05, .1), (.95, .1)))
    return p


def canak():
    """CANAK: ANTEN kemiğine göre yerel; +X'e ve yukarı bakar, Z çevresinde döner."""
    p = Parca()
    p.kutu(-1.6, 1.6, -1.6, 1.6, 0, 3, 'celik', 'celik')
    eg = Matrix.Translation((0, 0, 4.5)) @ Matrix.Rotation(math.radians(55), 4, 'Y')
    h = [[eg @ Vector(q) for q in cember(0, 0, r, z, 7)] for r, z in ((1.2, 0), (4.6, 1.0), (7.5, 3.0))]
    p.izgara(h, 'beyaz', True)                                 # iç (çukur) yüz: sarım ters çevrilir
    p.f = [t[::-1] if len(t) == 4 and n >= 5 else t for n, t in enumerate(p.f)]
    p.uv = [t[::-1] if n >= 5 else t for n, t in enumerate(p.uv)]
    p.izgara([[q + eg.to_3x3() @ Vector((0, 0, -.15)) for q in r] for r in h], 'beyaz', True)
    p.yuz([q for q in h[0]], 'celik', [(.5 + .5 * math.cos(2 * math.pi * i / 7), .5 + .5 * math.sin(2 * math.pi * i / 7)) for i in range(7)])
    p.yuz([q - eg.to_3x3() @ Vector((0, 0, .15)) for q in reversed(h[0])], 'celik', [(.5 + .5 * math.cos(2 * math.pi * i / 7), .5 + .5 * math.sin(2 * math.pi * i / 7)) for i in range(7)])
    uc = eg @ Vector((0, 0, 7))
    for i in (0, 2, 5):
        a = h[1][i]; yan = Vector((0, 0, .35))
        p.yuz([a - yan, a + yan, uc], 'celik'); p.yuz([a + yan, a - yan, uc], 'celik')
    return p


# ---------------------------------------------------------------- sahne
def malzeme(ad, resim):
    m = bpy.data.materials.new(ad)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = resim
    m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Emission Color'].default_value = (0, 0, 0, 1)
    b.inputs['Specular IOR Level'].default_value = 0
    m.material_type = 'VERTEX_MATERIAL'
    m.diffuse_color = m.ambient = (1, 1, 1, 1)
    m.specular = (0, 0, 0)
    return m


def nesne(ad, parca, mat):
    me = bpy.data.meshes.new(ad)
    me.from_pydata(parca.v, [], parca.f)
    uv = me.uv_layers.new(name='UVMap')
    n = 0
    for liste in parca.uv:
        for c in liste:
            uv.data[n].uv = c; n += 1
    me.materials.append(mat)
    me.object_type = 'MESH'; me.casts_shadow = True
    o = bpy.data.objects.new(ad, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def kemikler(ad, liste):
    """liste: (ad, dünya yeri[, üst kemik])"""
    arm = bpy.data.armatures.new(ad); rig = bpy.data.objects.new(ad, arm)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    for kad, yer, *ust in liste:                               # +Y'ye bakan kemik = birim dönüş
        k = arm.edit_bones.new(kad); k.head = yer; k.tail = Vector(yer) + Vector((0, 1, 0))
        if ust:
            k.parent = arm.edit_bones[ust[0]]
    bpy.ops.object.mode_set(mode='OBJECT')
    return rig


def bagla(o, rig, kemik):
    o.parent, o.parent_type, o.parent_bone = rig, 'BONE', kemik
    o.matrix_parent_inverse = Matrix.Translation((0, -1, 0))   # Blender kemik ucuna bağlar
    return o


def dondur(rig, ad):
    """ANTEN: 6 saniyede bir tur."""
    k = rig.pose.bones['ANTEN']; k.rotation_mode = 'QUATERNION'
    for kare in range(0, 181):
        a = math.pi * kare / 180
        k.rotation_quaternion = (math.cos(a), 0, 0, math.sin(a))
        k.keyframe_insert('rotation_quaternion', frame=kare)
    rig.animation_data.action.name = ad


def basla():
    for d in ('Art/Textures', 'Art/W3D', 'kaynak'):
        os.makedirs(os.path.join(CIKTI, d), exist_ok=True)
    # Eklenti 'bl_ext' adıyla yüklenir: böylece içindeki ağ güncelleyicisi hiç kaydedilmez.
    for ad in ('bl_ext', 'bl_ext.nw'):
        sys.modules.setdefault(ad, types.ModuleType(ad)); sys.modules[ad].__path__ = []
    sys.modules['bl_ext.nw'].__path__ = [EKLENTI]


def temiz_sahne():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not hasattr(bpy.types.Material, 'material_type'):       # sınıflar sahne sıfırlanınca kayıtlı kalır
        importlib.import_module('bl_ext.nw.io_mesh_w3d').register()
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end, sc.render.fps = 0, 180, 30


# Çizim bütçesi: (sağlam ve hasarlı üçgen, enkaz üçgen, ayrı mesh). Mesh sınırı oyunun benzer aracının çizim çağrısı sayısıdır:
# tank Crusader 13, roketatar SCUD 26, taşıyıcı Humvee 13, Apache Comanche 8, Cobra (4 ayrı füze) bombalı Helix 11, uçak Thunderbolt 9.
BUTCE = {'NWTank': (650, 450, 13), 'NWFirtina': (650, 450, 13), 'NWKasirga': (650, 450, 26), 'NWMrap': (650, 450, 13), 'NWApache': (700, 450, 8), 'NWCobra': (700, 450, 11),
         'NWF16': (500, 450, 9), 'NWKizilelma': (500, 450, 9), 'NWTB2': (500, 450, 9), 'NWArGe': (900, 900, 9), 'NWRoket': (100, 100, 1)}


def butce_denetle(ad, b):
    """Yazılan W3D'nin MESH_HEADER3 toplamı bütçeyi aşarsa üretim durur."""
    ucgen = mesh = i = 0
    while i < len(b):
        t, u = struct.unpack_from('<II', b, i)
        if t == 0:                                             # MESH; ilk alt parça MESH_HEADER3
            assert struct.unpack_from('<I', b, i + 8)[0] == 0x1F
            ucgen += struct.unpack_from('<I', b, i + 56)[0]; mesh += 1
        i += 8 + (u & 0x7fffffff)
    kok, _, ek = ad.partition('_'); sinir, enkaz, cizim = BUTCE[kok]; sinir = enkaz if ek == 'E' else sinir
    print(f'butce: {ad} üçgen {ucgen}/{sinir} mesh {mesh}/{cizim}')
    if ucgen > sinir or mesh > cizim:
        raise SystemExit(f'BÜTÇE AŞILDI: {ad} üçgen {ucgen}/{sinir}, mesh {mesh}/{cizim}')


def ayikla(p, engel=(), taban=5, esik=.004, bas=None):
    """Oyun kamerasından hiç görünmeyen yüzleri atar (iç içe geçen parçalar, araç altı). taban: en alçak bakış açısı (derece);
    engel: birlikte duran öbür parçalar. Dönen parçaya yalnız kendisi verilir."""
    from mathutils.bvhtree import BVHTree
    v, f = [Vector(c) for c in p.v], [tuple(q) for q in p.f]
    for e in engel:
        n = len(v); v += [Vector(c) for c in e.v]; f += [tuple(i + n for i in q) for q in e.f]
    agac = BVHTree.FromPolygons(v, [(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)])   # örnekler de aynı üçgenlerden: bükük dörtgen kendini örtmesin
    yon = [Vector((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h))) for d in range(taban, 86, 16) for h in [math.radians(d)] for a in [2 * math.pi * k / 16 + d for k in range(16)]] + [Vector((0, 0, 1))]
    kf, ku = [], []
    for q, uv in zip(p.f, p.uv):
        c = [v[i] for i in q]; n = sum(((c[i] - c[0]).cross(c[i + 1] - c[0]) for i in range(1, len(c) - 1)), Vector()); alan = n.length / 2
        if alan < 1e-6: continue
        n.normalize(); ornek = []
        for i in range(1, len(c) - 1):
            u = (c[0], c[i], c[i + 1]); m = min(9, 2 + int(math.sqrt((u[1] - u[0]).cross(u[2] - u[0]).length) / 1.2))   # büyük yüzde sık örnek
            ornek += [(u[0] * (a + 1/3) + u[1] * (b + 1/3) + u[2] * (m - a - b - 2/3)) / m for a in range(m) for b in range(m - a)]
        gor = top = 0
        for d in yon:
            k = n.dot(d); top += 1
            if k > .02: gor += k * sum(agac.ray_cast(x + n * .01, d)[0] is None for x in ornek) / len(ornek)
        if gor * alan / top > esik: kf.append(q); ku.append(uv)
    if bas: print('  ayıkla', bas, sum(len(q) - 2 for q in p.f), '->', sum(len(q) - 2 for q in kf))
    kalan = sorted({i for q in kf for i in q}); yer = {e: n for n, e in enumerate(kalan)}
    p.v, p.f, p.uv = [p.v[i] for i in kalan], [tuple(yer[i] for i in q) for q in kf], ku
    return p


def disa_aktar(ad, kip):
    w3d = os.path.join(CIKTI, 'Art', 'W3D', ad + '.w3d')
    bpy.context.scene.frame_set(0)
    bpy.context.preferences.filepaths.save_version = 0
    blend = os.path.join(CIKTI, 'kaynak', ad + '.blend')
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)   # önce yer belli olsun: paketlenen dokunun yolu göreli yazılır
    bpy.ops.file.make_paths_relative(); bpy.ops.file.pack_all()
    for r in bpy.data.images:                                   # paketli kopya mutlak yolu ayrıca saklar: göreli yaz
        r.filepath = r.filepath_raw = '//../Art/Textures/' + r.name
        for k in r.packed_files: k.filepath = r.filepath
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    s = bpy.ops.export_mesh.westwood_w3d(filepath=w3d, file_format='W3D', export_mode=kip, animation_compression='U')
    # Eklenti HIERARCHY parçasına 'alt parça var' bitini koymuyor; motorun ChunkSaveClass'ı koyar. Eşitle.
    b = bytearray(open(w3d, 'rb').read())
    n = i = 0
    while i < len(b):
        t, u = struct.unpack_from('<II', b, i)
        if t == 0x100:
            b[i + 7] |= 0x80; n += 1
        i += 8 + (u & 0x7fffffff)
    assert n == 1
    open(w3d, 'wb').write(b)
    print('disa aktarim:', ad, s, len(b))
    butce_denetle(ad, b)


# Duman/ateş adları INI ParticleSysBone ile, Exit* OpenContain::exitObjectViaDoor ile eşleşir.
KEMIK = [('Smoke01', (-30, -12, 23)), ('Smoke02', (18, -13, 33)), ('Smoke03', (-20, 24, 18)),
         ('Fire01', (-12, -20, 22)), ('Fire02', (-34, 24, 17)), ('Sparks01', (28, 29, 16)), ('Sparks02', (37, 11, 7)),
         ('ExitStart', (38, -13, 1.2)), ('ExitEnd', (68, -13, 0))]


def main():
    basla(); kaplama(); temiz_sahne()
    mat = malzeme(AD, bpy.data.images.load(TGA))
    for ad, q in (('BINA', govde()), ('HOUSECOLOR01', takim_bant()), ('HOUSECOLOR02', takim_yildiz())):
        nesne(ad, ayikla(q, esik=.03, bas=ad), mat)
    rig = kemikler(AD, [('ANTEN', (-40, 0, 31))] + KEMIK)
    bagla(nesne('CANAK', ayikla(canak(), esik=.02, bas='CANAK'), mat), rig, 'ANTEN')
    dondur(rig, AD)
    disa_aktar(AD, 'HAM')


if __name__ == '__main__':
    main()
