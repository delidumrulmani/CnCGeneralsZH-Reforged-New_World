# Zero Hour - NewWorld: Ar-Ge Merkezi'nin hasarlı (NWArGe_D) ve yıkık (NWArGe_E) sürümleri.
# uret_arge.py'nin geometrisi ve kareleri üzerine kodla işlenir; dış varlık yoktur. Lisans: GPL-3.0-or-later. Yazar: Delidumrul.
# Kullanım: python -I uret_hasar.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü>
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFilter
from mathutils import Euler, Matrix, Vector
import uret_arge as A
from uret_arge import Parca, cember, S

TGA = os.path.join(A.CIKTI, 'Art', 'Textures', 'NWArGe_D.tga')
# Hasar atlasında iki kare başka işe yarar: 'serit' = moloz, 'giris' = yanmış iç mekân.
MOLOZ, IC = 'serit', 'giris'


def kaplama():
    rng = np.random.default_rng(1881)
    k = A.kareler()

    def leke(n, r0, r1, bulanik):
        m = Image.new('L', (S, S), 0); d = ImageDraw.Draw(m)
        for _ in range(n):
            x, y, r = rng.uniform(0, S), rng.uniform(0, S), rng.uniform(r0, r1)
            d.ellipse((x - r, y - r, x + r, y + r), fill=int(rng.uniform(120, 235)))
        return m.filter(ImageFilter.GaussianBlur(bulanik))

    def catlak(im, n, renk):
        d = ImageDraw.Draw(im)
        for _ in range(n):
            x, y, a = rng.uniform(0, S), rng.uniform(0, S), rng.uniform(0, 2 * math.pi)
            for _ in range(7):
                a += rng.normal(0, .6); x2, y2 = x + 9 * math.cos(a), y + 9 * math.sin(a)
                d.line((x, y, x2, y2), fill=renk); x, y = x2, y2

    is_rengi = Image.new('RGB', (S, S), (24, 21, 18))
    for ad in ('beton', 'cephe', 'sac', 'cakil', 'cam', 'kapi', 'gunes', 'izgara', 'asfalt', 'siva'):
        im = k[ad]
        catlak(im, 5, tuple(int(c * .45) for c in im.resize((1, 1)).getpixel((0, 0))))
        k[ad] = Image.composite(is_rengi, im, leke(5, 8, 22, 7).point(lambda v: int(v * .8)))
    for ad in ('beyaz', 'celik', 'boru'):                      # küçük parçalara gerildiği için tek geniş leke
        k[ad] = Image.composite(is_rengi, k[ad], leke(2, 30, 45, 18).point(lambda v: int(v * .55)))
    # takım rengi okunur kalmalı: yalnız hafif is
    k['takim'] = Image.composite(Image.new('RGB', (S, S), (110, 108, 104)), k['takim'], leke(4, 6, 14, 6).point(lambda v: int(v * .7)))

    d = ImageDraw.Draw(k['cephe'])                             # patlamış pencereler
    for y in (14, 72):
        for x in range(0, 128, 16):
            if rng.random() < .55:
                d.rectangle((x + 3, y, x + 15, y + 32), fill=(13, 12, 12))
                for _ in range(2):
                    p = x + 3 + rng.uniform(0, 9); d.polygon([(p, y + 32), (p + 3, y + 32), (p + 1, y + 32 - rng.uniform(5, 15))], fill=(82, 104, 112))
    d = ImageDraw.Draw(k['cam'])
    for x in (3, 45, 88):
        for y in (3, 45, 88):
            if rng.random() < .5:
                p = [(x + 19 + r * math.cos(a), y + 19 + r * math.sin(a)) for a, r in ((i * math.pi / 5, rng.uniform(8, 19)) for i in range(10))]
                d.polygon(p, fill=(14, 15, 16))

    im = Image.fromarray(np.clip(rng.normal(74, 12, (S, S, 1)) * np.array((1, .97, .9)), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for _ in range(150):                                       # moloz: kırık beton, tuğla, demir
        x, y, r = rng.uniform(0, S), rng.uniform(0, S), rng.uniform(2, 9); t = rng.uniform(80, 180)
        c = (t, t * .97, t * .9) if rng.random() < .8 else (t * .9, t * .52, t * .4)
        p = [(x + r * rng.uniform(.6, 1) * math.cos(a), y + r * rng.uniform(.6, 1) * math.sin(a)) for a in np.arange(5) * 1.257 + rng.uniform(0, 1)]
        d.polygon([(a + 1.5, b + 2) for a, b in p], fill=(34, 32, 29)); d.polygon(p, fill=tuple(map(int, c)))
    for _ in range(9):
        x, y, a = rng.uniform(0, S), rng.uniform(0, S), rng.uniform(0, 3.1)
        d.line((x, y, x + 22 * math.cos(a), y + 22 * math.sin(a)), fill=(98, 62, 42))
    k[MOLOZ] = im
    im = Image.fromarray(np.clip(rng.normal(30, 5, (S, S, 1)) * np.array((1, .93, .86)), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for p in (40, 84):
        d.rectangle((0, p, 127, p + 4), fill=(58, 53, 47)); d.rectangle((p, 0, p + 3, 127), fill=(50, 46, 41))
    k[IC] = im
    A.atlas_yaz(k, A.KARO, TGA)


# ---------------------------------------------------------------- parçalar
def birim_ciz(p, uclar, kesir, karo, uv_y=(0, 1), ters=False):
    """Üstü kırık duvar dizisi: uclar=[(x, y, ztaban, ztavan)], tavan boyu kesir[i] kadar ayakta."""
    n = len(uclar) - 1
    for i in range(n):
        (xa, ya, z0, z1), (xb, yb, _, _) = uclar[i], uclar[i + 1]
        ha, hb = kesir[i], kesir[i + 1]
        q = [(xa, ya, z0), (xb, yb, z0), (xb, yb, z0 + (z1 - z0) * hb), (xa, ya, z0 + (z1 - z0) * ha)]
        s0, s1 = (i % 3) / 3, (i % 3 + 1) / 3
        uv = [(s0, 0), (s1, 0), (s1, hb), (s0, ha)]
        if ters:
            q, uv = q[::-1], uv[::-1]
        p.yuz(q, karo, uv)


def kirik_duvar(p, a, b, z0, z1, kesir, karo, kalin=1.2, ic=IC, uc=False):
    """a→b dış yüzü sağda kalan (dıştan saat yönü tersine) kalın kırık duvar."""
    a, b = Vector(a), Vector(b); n = len(kesir) - 1
    yon = (b - a).normalized(); icd = Vector((-yon.y, yon.x)) * kalin
    dis = [(*a.lerp(b, i / n), z0, z1) for i in range(n + 1)]
    iclik = [(x + icd.x, y + icd.y, u, v) for x, y, u, v in dis]
    birim_ciz(p, dis, kesir, karo)
    birim_ciz(p, iclik, kesir, ic, ters=True)
    ust = lambda q, h: (q[0], q[1], q[2] + (q[3] - q[2]) * h)
    for i in range(n):                                         # kırık kesit
        p.dort(ust(dis[i], kesir[i]), ust(dis[i + 1], kesir[i + 1]), ust(iclik[i + 1], kesir[i + 1]), ust(iclik[i], kesir[i]), MOLOZ)
    for i, j, k in ((dis[0], iclik[0], kesir[0]), (iclik[n], dis[n], kesir[n])) if uc else ():
        p.dort((*j[:3],), (*i[:3],), ust(i, k), ust(j, k), MOLOZ)


def yigin(p, rng, cx, cy, rx, ry, h, z=1.25, n=5):
    """Alçak moloz tepesi; yumuşak gölgeli iki halka + tepe."""
    r = lambda k, zz: [(cx + rx * k * rng.uniform(.8, 1.15) * math.cos(2 * math.pi * i / n), cy + ry * k * rng.uniform(.8, 1.15) * math.sin(2 * math.pi * i / n), zz * rng.uniform(.75, 1.2) + z if zz else z - .3) for i in range(n)]
    dis, orta = r(1, 0), r(.55, h * .7)
    p.izgara([dis, orta], MOLOZ, True)
    for i in range(n):
        p.yuz([orta[i], orta[(i + 1) % n], (cx, cy, z + h)], MOLOZ, ((0, 0), (1, 0), (.5, 1)))


def levha(p, yer, boy, aci, karo, kenar=MOLOZ):
    """Serbest dönmüş ince kutu (düşmüş döşeme/panel). aci: derece."""
    m = Matrix.Translation(yer) @ Euler([math.radians(q) for q in aci]).to_matrix().to_4x4()
    x, y, z = (b / 2 for b in boy)
    k = lambda *q: m @ Vector(q)
    p.dort(k(-x, -y, z), k(x, -y, z), k(x, y, z), k(-x, y, z), karo)
    p.dort(k(-x, y, -z), k(x, y, -z), k(x, -y, -z), k(-x, -y, -z), karo)
    for a, b in (((-x, -y), (x, -y)), ((x, -y), (x, y)), ((x, y), (-x, y)), ((-x, y), (-x, -y))):
        p.dort(k(*a, -z), k(*b, -z), k(*b, z), k(*a, z), kenar)


def delik(p, rng, merkez, u, v, ru, rv, n=5):
    """Yüzeye 0,15 birim kala çizilen kırık ağızlı, içi karanlık delik. u×v dışa bakar."""
    c, u, v = Vector(merkez), Vector(u), Vector(v); d = u.cross(v).normalized()
    r = [rng.uniform(.75, 1.1) for _ in range(n)]
    h = lambda k, o: [c + u * ru * k * r[i] * math.cos(2 * math.pi * i / n) + v * rv * k * r[i] * math.sin(2 * math.pi * i / n) + d * o for i in range(n)]
    ic, dis = h(.78, .15), h(1.0, .02)
    for i in range(n):
        j = (i + 1) % n
        p.yuz([c + d * .15, ic[i], ic[j]], IC, ((.5, .5), (.5 + .5 * math.cos(2 * math.pi * i / n), .5 + .5 * math.sin(2 * math.pi * i / n)), (.5 + .5 * math.cos(2 * math.pi * j / n), .5 + .5 * math.sin(2 * math.pi * j / n))))
        p.dort(ic[i], dis[i], dis[j], ic[j], MOLOZ)


def tasi(p, m, ilk=0, son=None):
    """Köşeleri yerinde dönüştürür (katı hareket: yüz yönü bozulmaz)."""
    for i in range(ilk, len(p.v) if son is None else son):
        p.v[i] = tuple(m @ Vector(p.v[i]))


def bolge(p, kutu, m):
    """Tümü kutu içinde kalan yüzleri m ile taşır (m=None: siler)."""
    x0, x1, y0, y1, z0, z1 = kutu
    icte = lambda q: x0 <= q[0] <= x1 and y0 <= q[1] <= y1 and z0 <= q[2] <= z1
    secili = [all(icte(p.v[i]) for i in f) for f in p.f]
    if m is None:
        p.f, p.uv = [f for f, s in zip(p.f, secili) if not s], [u for u, s in zip(p.uv, secili) if not s]
        kalan = sorted({i for f in p.f for i in f}); yeni = {e: n for n, e in enumerate(kalan)}
        p.v, p.f = [p.v[i] for i in kalan], [tuple(yeni[i] for i in f) for f in p.f]
    else:
        for i in {i for f, s in zip(p.f, secili) if s for i in f}:
            p.v[i] = tuple(m @ Vector(p.v[i]))
    assert any(secili)


def etrafinda(yer, *don):
    return Matrix.Translation(yer) @ Euler([math.radians(q) for q in don]).to_matrix().to_4x4() @ Matrix.Translation(-Vector(yer))


# ---------------------------------------------------------------- D: hasarlı
def govde_d():
    rng = np.random.default_rng(7)
    p = A.govde()
    bolge(p, (21.5, 52.5, .1, 21.5, 1.47, 1.6), None)                       # şeritler silinmiş
    bolge(p, (-23.1, -15.3, -30.1, -23.4, 20.9, 25.5), None)                # iki güneş paneli kopmuş
    bolge(p, (-6.1, 1.7, -21.1, -14.4, 20.9, 25.5), etrafinda((-2, -18, 21), 24, 0, 16))
    bolge(p, (-44.1, -36.9, -19.1, -11.9, 20.9, 25.6), etrafinda((-40, -15, 21), 0, 14, 20))
    bolge(p, (28.8, 46.1, 2.9, 19.1, 4.7, 8.1), etrafinda((34, 11, 4.8), -16, 20, 0))   # maket yana yatmış
    bolge(p, (50.5, 53.7, 36, 38, 1.1, 14), etrafinda((53, 37, 1.2), 22, -10, 0))
    delik(p, rng, (-22, -34, 12), (1, 0, 0), (0, 0, 1), 8, 7)
    delik(p, rng, (-50, -16, 9), (0, -1, 0), (0, 0, 1), 6, 5.5)
    delik(p, rng, (-28, 30.0, 18.35), (1, 0, 0), (0, .75, -.66), 7, 4.5)
    f = math.pi / 4
    for i, z, r in ((6, 22, 5), (7, 11, 4.2)):                # kule cephesi
        a = i * f; c = Vector((18, -13, z)) + Vector((math.cos(a), math.sin(a), 0)) * 15 * math.cos(math.pi / 8)
        delik(p, rng, c, (-math.sin(a), math.cos(a), 0), (0, 0, 1), r, r * 1.1)
    for q in ((-22, -37, 10, 3.2, 2.6), (-53, -16, 3.0, 7, 2.2), (8, -31, 6, 4, 2.4), (12, 24, 3.5, 6, 1.8)):
        yigin(p, rng, *q)
    levha(p, (-10, -37.4, 2.2), (7, 4, .7), (24, 8, 20), 'cephe')
    bolge(p, (50.5, 53.7, -38, 0, 1.1, 14), None)                           # iki direk yok
    levha(p, (-31, 1, 21.9), (5, 3, .5), (12, 18, 50), 'cakil')
    return p


def bant_d():
    p = A.takim_bant()
    bolge(p, (30 - .1, 45.1, -21.1, -4.9, 8.9, 10.3), etrafinda((45, -13, 9), 3, 5, 0))   # saçak çökük
    m = etrafinda((-23, -34.6, 24), 9, 0, 0)
    bolge(p, (-34, -13, -34.7, -34.5, 20.9, 24.1), m)
    return p


def canak_d():
    p = A.canak()
    tasi(p, etrafinda((0, 0, 3), 0, 16, 0), 20)                             # kaide dışındakiler öne düşmüş
    return p


# ---------------------------------------------------------------- E: yıkık
def govde_e():
    rng = np.random.default_rng(23)
    p = Parca()
    prof = lambda *q: list(q)
    p.kutu(-56, 56, -40, 40, -3, 1.2, 'beton', 'beton', 28)
    # laboratuvar: iç zemin + kırık dış duvarlar
    p.dort((-49, -33, 1.6), (3, -33, 1.6), (3, 7, 1.6), (-49, 7, 1.6), IC, 3, 2)
    kirik_duvar(p, (-50, -34), (4, -34), 1.2, 22, prof(.95, .5, .15, .3, .4), 'cephe')
    kirik_duvar(p, (4, -34), (4, 8), 1.2, 22, prof(.4, .1, .35, .3), 'cephe')
    kirik_duvar(p, (4, 8), (-50, 8), 1.2, 22, prof(.3, .5, .35, .75, 1.0), 'cephe')
    kirik_duvar(p, (-50, 8), (-50, -34), 1.2, 22, prof(1.0, .55, .7, .95), 'cephe')
    levha(p, (-39, 1, 15.8), (17, 11, .9), (-7, 14, 0), 'cakil')            # köşede asılı döşeme
    levha(p, (-34, -20, 9.5), (24, 21, 1), (9, 30, 4), 'cakil')
    levha(p, (-8, -14, 4.6), (18, 23, 1), (-9, 9, 8), 'cakil')
    levha(p, (-13, -20, 6.5), (7.6, 6.5, .4), (22, 14, 30), 'gunes')
    levha(p, (-22, -2, 5.5), (7, 7, 4.5), (18, -10, 24), 'izgara', 'izgara')
    for q in ((-22, -14, 17, 13, 5.5), (-3, 0, 8, 7, 3.6), (-18, -37, 13, 3.2, 3.2), (6, -33, 7, 5, 2.8)):
        yigin(p, rng, *q)
    # hangar: yan duvarlar, iki ayakta kemer dilimi, çökük sac
    p.dort((-49, 13, 1.5), (7, 13, 1.5), (7, 35, 1.5), (-49, 35, 1.5), IC, 3, 1)
    kirik_duvar(p, (-50, 12), (8, 12), 1.2, 11, prof(1, .9, .4, .15), 'siva', .8, uc=True)
    kirik_duvar(p, (8, 36), (-50, 36), 1.2, 11, prof(.7, .3, .8, 1), 'siva', .8, uc=True)
    yay = [(24 - 12 * math.cos(math.pi * i / 5), 9 + 9.6 * math.sin(math.pi * i / 5)) for i in range(6)]
    for i in range(5):                                         # arka alınlık + ayakta kalan tonoz (çift yüz)
        (ya, za), (yb, zb) = yay[i], yay[i + 1]
        x1 = (-29, -34, -27, -37, -31, -35); a0, a1 = x1[i], x1[i + 1]
        q = [(-50, ya, za), (a0, ya, za), (a1, yb, zb), (-50, yb, zb)]
        uv = ((0, 0), (1, 0), (1, 1), (0, 1))
        p.yuz(q, 'sac', uv); alt = [Vector(c) - Vector((0, 0, .3)) for c in q]; p.yuz(alt[::-1], IC, uv[::-1])
        p.dort(alt[1], alt[2], q[2], q[1], 'celik')
        u = [(-50, yb, 1.2), (-50, ya, 1.2), (-50, ya, za), (-50, yb, zb)]
        t = [((c[1] - 12) / 24, min(1, (c[2] - 1.2) / 18)) for c in u]
        p.yuz(u, 'siva', t); p.yuz([Vector(c) + Vector((.4, 0, 0)) for c in u[::-1]], IC, t[::-1])
    for x, s in ((-19, 6), (-5, 3)):                   # çıplak kaburgalar
        for i in range(s - 1):
            (ya, za), (yb, zb) = yay[i], yay[i + 1]
            for o, n in ((.5, 1), (-.5, -1)):
                q = [(x + o, ya, za), (x + o, yb, zb), (x + o, yb + (24 - yb) * .09, zb - .9), (x + o, ya + (24 - ya) * .09, za - .9)]
                p.yuz(q[::-1] if n > 0 else q, 'celik')
            p.dort((x - .5, ya, za), (x + .5, ya, za), (x + .5, yb, zb), (x - .5, yb, zb), 'celik')
            c, e = (ya + (24 - ya) * .09, za - .9), (yb + (24 - yb) * .09, zb - .9)
            p.dort((x + .5, *c), (x - .5, *c), (x - .5, *e), (x + .5, *e), 'celik')
    levha(p, (-20, 25, 5), (17, 15, .4), (12, -14, 10), 'sac', 'celik')
    levha(p, (-3, 26, 3.6), (13, 12, .4), (-14, 8, -22), 'sac', 'celik')
    levha(p, (14, 25, 2.1), (11, 17, .5), (3, 5, 14), 'kapi', 'celik')
    yigin(p, rng, -10, 24, 12, 8, 2.8)
    # kule: taş taban + kırık cam gövde
    f = math.pi / 8
    a, b = cember(18, -13, 16, 1.2, 8, f), cember(18, -13, 16, 5, 8, f)
    ks = [.75, 1, .9, .45, .15, .1, .2, .5]
    for i in range(8):
        j = (i + 1) % 8
        p.dort(a[i], a[j], b[j], b[i], 'siva')
        p.yuz([(18, -13, 5), b[i], b[j]], IC, ((.5, 1), (0, 0), (1, 0)))
        kirik_duvar(p, cember(18, -13, 15, 0, 8, f)[i][:2], cember(18, -13, 15, 0, 8, f)[j][:2], 5, 26, [ks[i], ks[j]], 'cam', .6)
    levha(p, (15, -10, 11), (19, 19, 1.2), (14, -22, 20), 'beyaz')          # içine çökmüş kat
    yigin(p, rng, 16, -15, 11, 11, 4.5, 4.8)
    # giriş holü
    kirik_duvar(p, (30, -20), (41, -20), 1.2, 9, prof(.8, .35), 'siva', .8)
    kirik_duvar(p, (41, -20), (41, -6), 1.2, 9, prof(.35, .1, .6), 'siva', .8)
    kirik_duvar(p, (41, -6), (30, -6), 1.2, 9, prof(.6, .9), 'siva', .8)
    # tanklar: biri yırtık dip, biri devrik
    p.izgara([cember(18, 29, 4, 1.2, 6), [(x, y, 5 + 3 * math.sin(i * 1.9)) for i, (x, y, _) in enumerate(cember(18, 29, 4, 0, 6))]], 'boru', True)
    ic = [(x, y, 5 + 3 * math.sin(i * 1.9)) for i, (x, y, _) in enumerate(cember(18, 29, 4, 0, 6))]
    p.izgara([ic, cember(18, 29, 3.6, 1.3, 6)], IC, True)
    i0 = len(p.v)
    p.izgara([cember(0, 0, 4, 0, 6), cember(0, 0, 4, 13.8, 6), cember(0, 0, 2.4, 16.2, 6)], 'boru', True)
    for i in range(6):
        c0, c1 = cember(0, 0, 2.4, 16.2, 6), cember(0, 0, 4, 0, 6)
        p.yuz([(0, 0, 16.9), c0[i], c0[(i + 1) % 6]], 'beyaz', ((.5, 1), (0, 0), (1, 0)))
        p.yuz([(0, 0, 0), c1[(i + 1) % 6], c1[i]], IC, ((.5, 1), (0, 0), (1, 0)))
    tasi(p, Matrix.Translation((29, 28, 4.9)) @ Euler((math.radians(-4), math.radians(88), math.radians(-16))).to_matrix().to_4x4(), i0)
    # deneme alanı: çatlak zemin, devrik direkler, yere düşmüş çanak
    p.dort((22, 2, 1.45), (52, 2, 1.45), (52, 20, 1.45), (22, 20, 1.45), 'asfalt', 2)
    delik(p, rng, (39, 11, 1.47), (1, 0, 0), (0, 1, 0), 8, 6)
    for x, y, r in ((53, -37, (0, 84, 160)),):
        i0 = len(p.v)
        p.kutu(x - .4, x + .4, y - .4, y + .4, 1.2, 13, 'celik', alt=True)
        p.kutu(x - 2.4, x + .6, y - .9, y + .9, 13, 13.8, 'beyaz', 'celik', alt=True)
        tasi(p, etrafinda((x, y, 1.9), *r), i0)
    c = A.canak(); i0 = len(p.v)
    p.v += c.v; p.f += [tuple(i + i0 for i in q) for q in c.f]; p.uv += c.uv
    tasi(p, Matrix.Translation((30, -31, 5.2)) @ Euler((math.radians(35), math.radians(-70), math.radians(200))).to_matrix().to_4x4(), i0)
    return p


def bant_e():
    """HOUSECOLOR01: ayakta kalan köşede korkuluk, düşmüş bant ve saçak parçaları."""
    p = Parca()
    p.kutu(-50.7, -46, 5.0, 8.7, 20.6, 24, 'takim', 'takim', alt=True)
    levha(p, (-50.6, -31, 21), (.7, 9, 3), (4, 0, 0), 'takim', 'takim')
    levha(p, (-20, -37.8, 3.4), (18, .8, 3), (28, 6, 5), 'takim', 'takim')
    levha(p, (8, -4, 5), (.8, 15, 3), (10, 34, 24), 'takim', 'takim')
    levha(p, (37, -13, 4.2), (14, 15, 1), (6, 17, -5), 'takim', 'takim')
    yay = [(24 - 12.7 * math.cos(math.pi * i / 8), 9 + 10.2 * math.sin(math.pi * i / 8)) for i in range(9)]
    for i in range(3):                                         # hangar kemerinin sol ayağı
        (ya, za), (yb, zb) = yay[i], yay[i + 1]
        p.dort((3, ya, za), (9, ya, za), (9, yb, zb), (3, yb, zb), 'takim')
        ic = lambda y, z: (y + (24 - y) * .16, z - 1.4 * (z - 9) / 10)
        p.dort((9, ya, za), (9, *ic(ya, za)), (9, *ic(yb, zb)), (9, yb, zb), 'takim')
        p.dort((9, *ic(ya, za)), (3, *ic(ya, za)), (3, *ic(yb, zb)), (9, *ic(yb, zb)), 'takim')
        p.dort((3, *ic(ya, za)), (3, ya, za), (3, yb, zb), (3, *ic(yb, zb)), 'takim')
    return p


def yildiz_e():
    """HOUSECOLOR02: kule çatısının yıldızı, eğik düşmüş."""
    p = A.takim_yildiz()
    bz = [(x, y, 31.4) for x, y, _ in (p.v[i] for f in p.f[::2] for i in f[:1])]
    m = Matrix.Translation((17, -13, 15.5)) @ Euler((math.radians(16), math.radians(-26), math.radians(12))).to_matrix().to_4x4() @ Matrix.Scale(.86, 4) @ Matrix.Translation((-18, 13, -31.5))
    for i in range(16):                                        # altı da görünür: kapat
        p.yuz([(18, -13, 31.4), bz[(i + 1) % 16], bz[i]], 'takim', ((.5, 1), (.05, .1), (.95, .1)))
    tasi(p, m)
    return p


def main():
    A.basla(); kaplama()
    A.temiz_sahne()
    mat = A.malzeme('NWArGe_D', bpy.data.images.load(TGA))
    for ad, q in (('BINA', govde_d()), ('HOUSECOLOR01', bant_d()), ('HOUSECOLOR02', A.takim_yildiz())):
        A.nesne(ad, A.ayikla(q, esik=.05, bas=ad), mat)
    rig = A.kemikler('NWArGe_D', [('ANTEN', (-40, 0, 31))] + A.KEMIK)
    A.bagla(A.nesne('CANAK', A.ayikla(canak_d(), esik=.02, bas='CANAK'), mat), rig, 'ANTEN')
    A.dondur(rig, 'NWArGe_D')
    A.disa_aktar('NWArGe_D', 'HAM')

    A.temiz_sahne()
    mat = A.malzeme('NWArGe_E', bpy.data.images.load(TGA))
    for ad, q in (('BINA', govde_e()), ('HOUSECOLOR01', bant_e()), ('HOUSECOLOR02', yildiz_e())):
        A.nesne(ad, A.ayikla(q, esik=.05, bas=ad), mat)
    yer = {'Smoke01': (-22, -14, 7), 'Smoke02': (18, -13, 12), 'Smoke03': (-10, 24, 5), 'Fire01': (-6, -10, 6), 'Fire02': (-24, 22, 5), 'Sparks01': (22, 29, 6), 'Sparks02': (39, 11, 2)}
    A.kemikler('NWArGe_E', [(ad, yer.get(ad, v)) for ad, v in A.KEMIK])
    A.disa_aktar('NWArGe_E', 'HM')


if __name__ == '__main__':
    main()
