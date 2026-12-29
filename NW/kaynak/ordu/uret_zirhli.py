# Zero Hour - NewWorld: Türkiye'nin paletli araçları: NWM60T (+_D), NWKorkut, NWKaplan. Kodla sıfırdan, yalnız genel siluet; logo, birlik işareti yok.
# Kullanım: python -I uret_zirhli.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü> [M60T|Korkut|Kaplan]      Lisans: GPL-3.0-or-later.
import math, os, sys
_B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_B, os.path.join(_B, '..', 'yerli'), os.path.join(_B, '..', 'unite')]
import ortak2 as T
import ortak as O
import uret_tank as K
from ortak import A, Parca, Atlas
import butce
from ortak2 import levha
from mathutils import Vector

K.ANA, K.KOYU, K.ACIK, K.CIZ, K.KUM = ANA, KOYU, ACIK, CIZ, KUM = (92, 100, 70), (54, 60, 42), (128, 136, 100), (46, 50, 36), (122, 104, 74)
yz = K.yuzde
KULE = (-.6, 0, 7.4); NAMLU = (7.6, 0, 9.35); TEK_X = [9.9, 6.2, 2.5, -1.2, -4.9, -8.6]; TEK_R = 1.78
K.KULE, K.NAMLU = KULE, NAMLU


def cember(z, r, n=10, x0=KULE[0]): return [(x0 + r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]


# ================================================================ M60T: yuvarlak döküm gövde, köşeli ek zırhlı kule
def m_govde(hasar):
    p = Parca(); n = 10
    # tekne: süper elips kesitler, burun yuvarlanarak daralır (düz gölge yok: köşeler paylaşılır)
    p.sar([O.elips(x, zc, w, u, a, n, 2.7) for x, zc, w, u, a in ((15.7, 4.1, 1.9, .8, .8), (14.7, 4.15, 3.9, 1.6, 1.7), (12.2, 4.4, 5.25, 2.55, 2.7), (8.2, 4.5, 5.4, 2.95, 3.0), (-9.6, 4.5, 5.4, 2.95, 3.0), (-14.9, 4.6, 5.3, 2.7, 2.6))], uclar=('boya', False))
    q = O.elips(-14.9, 4.6, 5.3, 2.7, 2.6, n, 2.7); yz(p, q[::-1], 'arka')
    def yari(g):
        g.yuz([(-14.2, 5.35, 6.4), (13.2, 5.35, 6.2), (13.4, 5.35, 1.8), (11, 5.35, .1), (-11, 5.35, .1), (-14.2, 5.35, 1.8)], 'kara', ((0, 1), (1, 1), (1, .3), (.9, 0), (.1, 0), (0, .3)))
        # çamurluk: ince sac, önde aşağı kıvrılır
        Z = [(15.3, 4.9), (13.8, 6.1), (11.4, 6.6), (-15.0, 6.6)]
        for (xa, za), (xb, zb) in zip(Z, Z[1:]): g.iz([(xa, 4.6, za + .25), (xa, 8.3, za), (xb, 8.3, zb), (xb, 4.6, zb + .25)], 'ust')
        g.iz([(15.3, 8.3, 4.9), (15.3, 8.3, 4.5), (13.8, 8.3, 5.5), (-15.0, 8.3, 5.9), (-15.0, 8.3, 6.6), (11.4, 8.3, 6.6), (13.8, 8.3, 6.1)][::-1], 'yan')
        g.kut(3.4, 8.8, 5.9, 8.1, 6.6, 7.8, 'sandik', alt=False); g.kut(-13.8, -5.2, 5.9, 8.1, 6.6, 7.8, 'sandik', alt=False)     # çamurluk üstü sandıklar
        g.kut(13.4, 14.5, 3.5, 4.7, 5.6, 6.6, 'metal', alt=False); g.yuz([(14.52, 3.6, 5.65), (14.52, 4.6, 5.65), (14.52, 4.6, 6.5), (14.52, 3.6, 6.5)], 'jant')
        for x, r, z in ((12.6, 1.5, 3.5), (-12.7, 1.6, 3.7)): g.boru((x, 5.7, z), (x, 7.9, z), r, r, 7, 'lastik', None, 'jant')
    p.simetrik(yari)
    for s in (1, -1):                                          # kısa ön etekler: makaralar açıkta kalır
        if hasar and s > 0: continue
        q = [(4.4, s * 8.5, 3.9), (12.6, s * 8.5, 3.6), (13.4, s * 8.36, 5.5), (4.4, s * 8.36, 5.9)]; p.iz(q if s < 0 else q[::-1], 'yan')
    p.izgara([cember(7.35, 4.7), cember(7.75, 4.7)], 'metal', True)
    if hasar: levha(p, [(-9.0, -4.0, 7.5), (-9.4, -1.0, 7.6), (-12.0, -1.4, 8.8), (-11.6, -3.8, 8.6)])
    return p


def m_kule(hasar):
    """Ok ucu ön zırh, dik yan modüller, uzun kutu arka çıkıntı."""
    p = Parca()
    B = [(9.6, 1.5, 8.3), (6.0, 5.7, 7.8), (-3.4, 6.5, 7.7), (-4.2, 5.5, 7.8), (-12.0, 5.1, 8.4)]; U = [(5.4, 1.5, 11.0), (3.6, 4.0, 11.3), (-3.4, 5.6, 11.4), (-4.2, 5.0, 11.2), (-11.8, 4.7, 11.0)]
    def yari(g):
        yz(g, [B[0], B[1], U[1], U[0]], 'onk')
        for i in (1, 2, 3): g.iz([B[i], B[i + 1], U[i + 1], U[i]], 'yank' if i != 2 else None)
        yz(g, [B[4], (-12.0, 0, 8.4), (-11.8, 0, 11.0), U[4]], 'onk')
        for i in range(4): g.iz([(U[i][0], 0, U[i][2]), U[i], U[i + 1], (U[i + 1][0], 0, U[i + 1][2])], 'ustk')
        for i in range(4): g.iz([(B[i][0], 0, B[i][2]), (B[i + 1][0], 0, B[i + 1][2]), B[i + 1], B[i]], 'alt')
        for i in range(1): g.boru((.6 - i, 5.5, 10.6), (1.6 - i, 6.6, 11.4), .36, .36, 3, 'metal', None, 'kara')
        q = [(-6.0, 5.55, 8.4), (-11.4, 5.3, 8.6), (-11.4, 5.3, 10.6), (-6.0, 5.5, 10.6)]; g.yuz(q[::-1], 'kafes')       # yan sepet
    p.simetrik(yari)
    p.yuz([(9.6, -1.5, 8.3), (9.6, 1.5, 8.3), (5.4, 1.5, 11.0), (5.4, -1.5, 11.0)], 'metal')
    p.kut(-13.9, -12.0, -4.6, 4.6, 8.7, 10.3, 'kafes')         # arka sepet
    p.kut(2.0, 4.2, -3.3, -1.9, 11.2, 12.4, 'boya', alt=False); p.yuz([(4.22, -3.2, 11.3), (4.22, -2.0, 11.3), (4.22, -2.0, 12.3), (4.22, -3.2, 12.3)], 'cam')
    p.boru((-.6, 2.6, 11.3), (-.6, 2.6, 12.3), 1.5, 1.2, 8, 'boya', None, 'jant'); p.boru((-3.8, -2.4, 11.3), (-3.8, -2.4, 11.7), 1.2, 1.1, 7, 'metal', None, 'jant')
    if not hasar: p.kut(-.9, 0, 2.2, 3.0, 12.3, 13.0, 'metal'); p.boru((0, 2.6, 13.0), (3.6, 2.6, 13.1), .16, .12, 4, 'metal', 'metal')
    else: levha(p, [(-1.2, -1.0, 11.5), (-2.2, -3.4, 11.4), (-4.6, -3.0, 12.4), (-3.8, -.8, 12.6)])
    for y, x in ((4.0, -10.6), (-4.0, -10.2)):
        for a in (0, 2.094, 4.189): c = [(x + .1 * math.cos(a + k), y + .1 * math.sin(a + k), 11.0) for k in (0, 2.094)]; p.yuz([*c, (x - 1.0, y, 17.0)], 'metal', ((0, 0), (1, 0), (.5, 1)))
    return p


def m_takim(yer):
    p = Parca()
    for s in (1, -1):
        if yer == 'govde': q = [(-13.6, s * 8.14, 6.75), (-9.6, s * 8.14, 6.75), (-9.6, s * 8.14, 7.65), (-13.6, s * 8.14, 7.65)]
        else: f = lambda x, t: (x, s * ((6.5 - (x + 3.4) * .8 / 9.4) * (1 - t) + (5.6 - (x + 3.4) * 1.6 / 7) * t + .07), 7.75 + 3.6 * t); q = [f(-3.0, .3), f(1.2, .3), f(1.0, .72), f(-3.0, .72)]
        p.yuz(q if s < 0 else q[::-1], 'takim')
    if yer != 'govde': p.yuz([(-7.6, -4.3, 11.19), (-7.6, 4.3, 11.19), (-10.4, 4.2, 11.09), (-10.4, -4.2, 11.09)], 'takim')
    return p


def tekerler(g, xs, r, y, n=7):
    for s in (1, -1):
        for x in xs:
            q = Parca(); h = [(r * math.cos(2 * math.pi * i / n + .39), .85 * s, r * math.sin(2 * math.pi * i / n + .39)) for i in range(n)]; q.kapak(h[::-1] if s > 0 else h, 'jant'); g.kat(q.kaydir((x, s * y, r + .02)))


def m60t(hasar):
    ad = 'NWM60T' + ('_D' if hasar else ''); O.ATLAS = K.kaplama(ad, hasar); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; uc = (NAMLU[0] + 19.9, 0, NAMLU[2])
    kem = [('TURRET', KULE), ('BARREL01', NAMLU, 'TURRET'), ('TURRETMS01', uc, 'TURRET'), ('TURRETFX01', uc, 'BARREL01'), ('SMOKE01', (-11, 0, 7.8)), ('SMOKE02', (-3, 2, 11.5)), ('SMOKE03', (9, -3, 7.2))]
    k = O.Kurucu(ad, ad, kem); g = m_govde(hasar); tekerler(g, TEK_X, TEK_R, 6.85); P = K.palet(1), K.palet(-1)
    k.koy('GOVDE', g, engel=P); k.koy('HOUSECOLOR01', m_takim('govde'))
    k.koy('TREADSL01', P[0], mat=k.palet, engel=(g,)); k.koy('TREADSR01', P[1], mat=k.palet, engel=(g,))
    k.koy('TURRET', m_kule(hasar), 'TURRET'); k.koy('HOUSECOLOR02', m_takim('kule'), 'TURRET')
    k.koy('BARREL01', K.namlu(hasar), 'BARREL01', dunya=False); k.koy('TURRETFX01', O.alev_mesh(6.5, 1.7), 'TURRETFX01', dunya=False, mat=k.ates); k.yaz()


# ================================================================ Korkut ve Kaplan: ortak hafif paletli gövde
def h_govde():
    """Eğik burunlu, alçak zırhlı personel taşıyıcı gövdesi."""
    p = Parca(); W, D, zu = 5.3, 7.7, 7.2
    p.iz([(13.8, -W, 4.6), (13.8, W, 4.6), (7.6, W, zu), (7.6, -W, zu)], 'ust'); p.iz([(7.6, -W, zu), (7.6, W, zu), (-13.4, W, zu), (-13.4, -W, zu)], 'ust')
    for y0, y1 in ((-W, 0), (0, W)):
        yz(p, [(12.2, y0, 1.6), (12.2, y1, 1.6), (13.8, y1, 4.6), (13.8, y0, 4.6)], 'on'); yz(p, [(-13.0, y1, 1.8), (-13.0, y0, 1.8), (-13.4, y0, zu), (-13.4, y1, zu)], 'arka')
    def yari(g):
        g.yuz([(-13.2, W, 5.6), (13.0, W, 5.6), (12.2, W, 1.7), (10, W, .1), (-10, W, .1), (-13.0, W, 1.8)], 'kara', ((0, 1), (1, 1), (1, .3), (.9, 0), (.1, 0), (0, .3)))
        g.iz([(7.6, W, zu), (7.6, D, zu - .5), (-13.4, D, zu - .5), (-13.4, W, zu)], 'ust'); g.iz([(13.8, W, 4.6), (13.2, D, 4.7), (7.6, D, zu - .5), (7.6, W, zu)], 'ust')
        g.iz([(7.6, D, zu - .5), (13.2, D, 4.7), (13.2, D, 3.9), (-13.4, D, 3.9), (-13.4, D, zu - .5)], 'yan')
        yz(g, [(13.5, W, 3.9), (13.2, D, 3.9), (13.2, D, 4.7), (13.8, W, 4.6)], 'on'); yz(g, [(-13.4, D, 3.9), (-13.4, W, 3.9), (-13.4, W, zu), (-13.4, D, zu - .5)], 'arka')
        g.kut(11.4, 12.5, 5.0, 6.4, 5.3, 6.3, 'metal', alt=False); g.yuz([(12.52, 5.1, 5.35), (12.52, 6.3, 5.35), (12.52, 6.3, 6.2), (12.52, 5.1, 6.2)], 'jant')
        for x in (11.6, -11.7): g.boru((x, 5.7, 3.4), (x, 7.6, 3.4), 1.4, 1.4, 6, 'lastik', None, 'jant')
    p.simetrik(yari); return p


H_TEK = [8.4, 4.9, 1.4, -2.1, -5.6, -8.9]


def h_palet(s):
    """Tank paletinin %94 küçüğü: aynı doku akışı."""
    p = K.palet(s); f = .93; p.v = [(x * f, s * (5.3 + (abs(y) - 5.3) * .82), z * .95) for x, y, z in p.v]; return p


def h_takim():
    p = Parca()
    for s in (1, -1):
        for a, b in ((-12.8, -8.8), (4.0, 7.2)): q = [(a, s * 7.76, 4.8), (b, s * 7.76, 4.8), (b, s * 7.76, 6.1), (a, s * 7.76, 6.1)]; p.yuz(q if s < 0 else q[::-1], 'takim')
    p.yuz([(-8.6, -4.6, 7.25), (-8.6, 4.6, 7.25), (-11.2, 4.6, 7.25), (-11.2, -4.6, 7.25)], 'takim'); return p


def ko_kule():
    """Yüksek, kapalı taret; üstte arama radarı."""
    p = Parca(); B = [(4.6, 2.6, 7.7), (2.6, 4.6, 7.7), (-6.6, 4.6, 7.9)]; U = [(3.0, 2.2, 11.6), (1.8, 3.9, 12.2), (-6.2, 3.9, 12.2)]
    def yari(g):
        yz(g, [B[0], B[1], U[1], U[0]], 'onk'); g.iz([B[1], B[2], U[2], U[1]], 'yank'); yz(g, [B[2], (-6.6, 0, 7.9), (-6.2, 0, 12.2), U[2]], 'onk')
        for i in range(2): g.iz([(U[i][0], 0, U[i][2]), U[i], U[i + 1], (U[i + 1][0], 0, U[i + 1][2])], 'ustk')
        g.kut(-5.6, -1.6, 4.6, 5.8, 8.4, 11.0, 'sandik')       # mühimmat kutuları
        g.boru((1.4, 4.1, 11.0), (2.2, 5.0, 11.7), .28, .28, 3, 'metal', None, 'kara')
    p.simetrik(yari); p.yuz([(4.6, -2.6, 7.7), (4.6, 2.6, 7.7), (3.0, 2.2, 11.6), (3.0, -2.2, 11.6)], 'boya')
    p.boru((-3.4, 0, 12.2), (-3.4, 0, 13.4), .7, .6, 6, 'metal')
    p.kut(-4.2, -2.6, -3.0, 3.0, 13.4, 15.2, 'boya'); p.yuz([(-2.58, -2.8, 13.55), (-2.58, 2.8, 13.55), (-2.58, 2.8, 15.05), (-2.58, -2.8, 15.05)], 'kafes')
    p.kut(.2, 1.8, 1.4, 2.8, 12.2, 13.5, 'boya', alt=False); p.yuz([(1.82, 1.5, 12.3), (1.82, 2.7, 12.3), (1.82, 2.7, 13.4), (1.82, 1.5, 13.4)], 'cam')
    return p


KO_K, KO_Y, KO_N = (-1.0, 0, 7.5), (3.2, 0, 9.8), 14.6         # taret, yunuslama ekseni, namlu boyu


def ko_top():
    p = Parca()
    p.sar([[(x, y, z) for y, z in ((w, -h), (w, h), (-w, h), (-w, -h))] for x, w, h in ((2.4, 1.5, .7), (-.4, 1.9, 1.3))], 'boya', duz=True, uclar=('metal', False))
    for y in (.62, -.62): p.boru((2.2, y, 0), (KO_N - 1.2, y, 0), .3, .24, 5, 'namlu'); p.boru((KO_N - 1.2, y, 0), (KO_N, y, 0), .42, .42, 5, 'metal', 'metal', 'kara')
    return p


def korkut():
    ad = 'NWKorkut'; O.ATLAS = K.kaplama(ad, False); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}
    kem = [('TURRET', KO_K), ('TURRETEL', KO_Y, 'TURRET'), ('MUZZLE01', (KO_Y[0] + KO_N, .62, KO_Y[2]), 'TURRETEL'), ('MUZZLE02', (KO_Y[0] + KO_N, -.62, KO_Y[2]), 'TURRETEL'), ('MUZZLEFX01', (KO_Y[0] + KO_N, .62, KO_Y[2]), 'TURRETEL'), ('MUZZLEFX02', (KO_Y[0] + KO_N, -.62, KO_Y[2]), 'TURRETEL'), ('SMOKE01', (-9, 0, 7.4)), ('SMOKE02', (-2, 1, 12)), ('SMOKE03', (7, -2, 7.4))]
    k = O.Kurucu(ad, ad, kem); g = h_govde(); g.izgara([cember(7.15, 4.3, 9, KO_K[0]), cember(7.75, 4.3, 9, KO_K[0])], 'metal', True); tekerler(g, H_TEK, 1.62, 6.6); P = h_palet(1), h_palet(-1)
    k.koy('GOVDE', g, engel=P); k.koy('HOUSECOLOR01', h_takim()); k.koy('TREADSL01', P[0], mat=k.palet, engel=(g,)); k.koy('TREADSR01', P[1], mat=k.palet, engel=(g,))
    k.koy('TURRET', ko_kule(), 'TURRET'); k.koy('TOP', ko_top(), 'TURRETEL', dunya=False, taban=-60)
    for i in (1, 2): k.koy(f'MUZZLEFX0{i}', O.alev_mesh(4.2, .9, 2), f'MUZZLEFX0{i}', dunya=False, mat=k.ates)
    k.yaz()


KA_K = (-3.0, 0, 7.2); KA_F = [(-1.6, s * 3.1, 10.6 + z) for z in (.75, -.75) for s in (1, -1)]


def ka_kule():
    """Alçak kule, iki yanında ikişer tanksavar füze kovanı."""
    p = Parca(); B = [(3.2, 2.0, 7.4), (1.6, 3.2, 7.4), (-4.6, 3.2, 7.4)]; U = [(1.8, 1.4, 10.2), (.8, 2.2, 10.4), (-4.0, 2.2, 10.4)]
    def yari(g):
        yz(g, [B[0], B[1], U[1], U[0]], 'onk'); g.iz([B[1], B[2], U[2], U[1]], 'yank'); yz(g, [B[2], (-4.6, 0, 7.4), (-4.0, 0, 10.4), U[2]], 'onk')
        for i in range(2): g.iz([(U[i][0], 0, U[i][2]), U[i], U[i + 1], (U[i + 1][0], 0, U[i + 1][2])], 'ustk')
        g.kut(-4.4, 4.2, 2.4, 3.8, 9.2, 12.0)                  # kovan
        for z in (9.95, 11.3):
            for x, d in ((4.22, 1), (-4.42, -1)): q = [(x, 3.1 - d * .55, z - .6), (x, 3.1 + d * .55, z - .6), (x, 3.1 + d * .55, z + .6), (x, 3.1 - d * .55, z + .6)]; g.yuz(q, 'kara' if d > 0 else 'jant')
        g.yuz([(4.2, 3.84, 10.4), (3.0, 3.84, 10.4), (3.0, 3.84, 11.0), (4.2, 3.84, 11.0)], 'metal')
    p.simetrik(yari); p.yuz([(3.2, -2.0, 7.4), (3.2, 2.0, 7.4), (1.8, 1.4, 10.2), (1.8, -1.4, 10.2)], 'boya')
    p.kut(-1.6, .2, -.9, .9, 10.4, 12.2, 'boya', alt=False); p.yuz([(.22, -.75, 10.9), (.22, .75, 10.9), (.22, .75, 12.0), (.22, -.75, 12.0)], 'cam')
    p.boru((3.0, 0, 8.6), (7.0, 0, 8.7), .18, .13, 4, 'metal', 'metal'); return p


def ka_takim():
    p = Parca()
    for s in (1, -1): q = [(-4.0, s * 3.86, 9.5), (-1.2, s * 3.86, 9.5), (-1.2, s * 3.86, 11.7), (-4.0, s * 3.86, 11.7)]; p.yuz(q if s < 0 else q[::-1], 'takim')
    return p


def kaplan():
    ad = 'NWKaplan'; O.ATLAS = K.kaplama(ad, False); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}
    kem = [('TURRET', KA_K)] + [(f'WEAPONA0{i}', (4.4, y, z), 'TURRET') for i, (x, y, z) in enumerate(((0, 3.1, 11.3), (0, -3.1, 11.3), (0, 3.1, 9.95)), 1)] + [('SMOKE01', (-9, 0, 7.4)), ('SMOKE02', (-3, 1, 10)), ('SMOKE03', (7, -2, 7.4))]
    k = O.Kurucu(ad, ad, kem); g = h_govde(); g.izgara([cember(7.15, 3.4, 8, KA_K[0]), cember(7.5, 3.4, 8, KA_K[0])], 'metal', True); tekerler(g, H_TEK, 1.62, 6.6); P = h_palet(1), h_palet(-1)
    k.koy('GOVDE', g, engel=P); k.koy('HOUSECOLOR01', h_takim()); k.koy('TREADSL01', P[0], mat=k.palet, engel=(g,)); k.koy('TREADSR01', P[1], mat=k.palet, engel=(g,))
    k.koy('TURRET', ka_kule(), 'TURRET'); k.koy('HOUSECOLOR02', ka_takim(), 'TURRET'); k.yaz()


if __name__ == '__main__':
    A.basla(); s = sys.argv[3] if len(sys.argv) > 3 else ''
    if s in ('', 'M60T'): m60t(False); m60t(True)
    if s in ('', 'Korkut'): korkut()
    if s in ('', 'Kaplan'): kaplan()
