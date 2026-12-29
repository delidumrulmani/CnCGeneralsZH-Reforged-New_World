# Zero Hour - NewWorld: NWUydu (uydu yer istasyonu), NWRayTank (railgun tankı), NWRayKule (railgun savunma kulesi), NWStryker (8x8 top taşıyıcı), NWSentinel (roketli kara dronu).
# Gerçek yapıların ve araçların genel biçiminden kodla çizilir; marka, logo, birlik işareti yoktur. genel/uret_genel.py + unite/ + yerli/ortak2.py üstüne kurulur. Lisans: GPL-3.0-or-later.
# Kullanım: python -I uret_abd2.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü> [model ...]
import math, os, sys
_B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_B] + [os.path.join(_B, '..', k) for k in ('genel', 'unite', 'yerli')]
import uret_genel as G
import ortak2 as T
from ortak2 import O, A, Parca, Atlas, Vector, levha
from uret_genel import dis, yuz, prizma, atlas, bit, izgara, govde, halka, anten, iki, takim, w_, yaz
A.BUTCE.update({'NWUydu': (1100, 1100, 6), 'NWRayTank': (650, 450, 13), 'NWRayKule': (560, 480, 8), 'NWStryker': (720, 480, 17), 'NWSentinel': (420, 380, 10)})
ISTENEN = sys.argv[3:]
S, C, PI = math.sin, math.cos, math.pi


# ================================================================ ortak: iki koşut ray
def raylar(L, x0=3.0, en=1.35, boy=.85, egri=0.0, kirik=False, bag=(6.6, 11.6, 16.6)):
    n = Parca()
    for s in (1, -1):
        x1 = L - (L * .2 if kirik and s < 0 else 0); H = [(en, boy), (en, -boy), (en * .26, -boy), (en * .26, boy)]
        a, b = [(x0, s * y, z) for y, z in H], [(x1, s * y * .86, z * .8 + egri) for y, z in H]; m = ((x0 + x1) / 2, s * en * .63, 0)
        for i in range(4): j = (i + 1) % 4; n.yuz(dis([a[i], a[j], b[j], b[i]], m), 'isik' if i == 2 else 'namlu', None)
        n.yuz(dis(b, m), 'metal')
    for x in bag:
        if x + 1 > L * (.78 if kirik else 1): continue
        r = 1 - (x - x0) / (L - x0) * .14; d = egri * (x - x0) / (L - x0); n.kut(x, x + .8, -(en + .27) * r, (en + .27) * r, -(boy + .27) * r + d, (boy + .27) * r + d, 'metal')
    return n


# ================================================================ Railgun Tank
RT = dict(ana=(150, 138, 108), ciz=(78, 70, 54), namlu=(96, 100, 104), jant=(118, 108, 84), kamuflaj=(((168, 154, 122), 4), ((124, 112, 86), 4)), L=15, Y=7.8, Z=(1.3, 7.6), KX=(-10, 6), KY=6.2, KZ=(6.4, 11.4),
          W=4.9, D=7.5, PD=7.35, zs=4.8, yatik=.12, U=[(14.4, 4.8), (8.6, 6.6), (-13.8, 7.0)], B=[(12.6, 1.6), (-12.8, 1.7), (-13.9, 4.8)], tek=[9.4, 5.8, 2.2, -1.4, -5.0, -8.6], R=1.65, on_t=(12.0, 3.3, 1.65), ar_t=(-12.0, 3.3, 1.6))


def raytank(kip):
    s_ = RT; at = atlas(s_, kip, 511); c = s_['ciz']; a = (186, 172, 138); cam = (28, 44, 52)
    izgara(at, 'ust', -13.0, -9.0, .4, 5.0, 7, c); at.hat('ust', [(8.6, 0), (8.6, 7.4)], c, 1.5); at.daire('ust', 7.0, 1.6, .95, None, c, 1.4); at.hat('ust', [(-13, 5.4), (13, 5.4)], c, 1)
    for x in (-11, -6.6, -2.2, 2.2, 6.6): at.hat('yan', [(x, 3.6), (x, 6.8)], c, 1.2)
    at.hat('yan', [(-15, 3.7), (13, 3.7)], c, 1.2); at.hat('yan', [(-14, 6.3), (9, 6.3)], a, .7); at.daire('on', 5.4, 5.4, .55, (222, 218, 188), c); at.kutu('arka', .4, 3.2, 5.0, 6.0, None, c, 1.4); izgara(at, 'arka', .6, 4.8, 3.4, 5.8, 5, c)
    at.daire('ustk', -2.6, 2.6, 1.2, None, c, 1.4); at.hat('ustk', [(1.6, 0), (1.6, 5)], c, 1.2); at.hat('ustk', [(-6.4, 0), (-6.4, 6)], c, 1.2); at.kutu('onk', 1.6, 9.0, 2.8, 10.0, cam, c, 1)
    for x in (-7.8, -4.4): at.kutu('yank', x - 1.3, 7.6, x + 1.3, 10.0, (88, 92, 92), c, 1.3); at.kutu('yank', x - .9, 8.6, x + .9, 9.1, (110, 190, 255), (30, 60, 140), 1)                 # kondansatör göstergeleri
    O.ATLAS = bit(at, 'NWRayTank', kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; KULE, YUK = (-1.6, 0, 6.6), (2.6, 0, 8.9); L = 16.5; g = govde(s_, kip)
    for s in (1, -1):
        g.kut(12.6, 13.6, s * 5.4, s * 6.6, 5.0, 5.9, 'metal', alt=False); g.kut(13.5, 14.4, s * 1.8, s * 2.5, 2.6, 3.4, 'metal')
        y = s * (s_['PD'] + .12); xs = (-12.4, -7.6, -2.8, 2.0, 6.8) if not kip else (-12.4, -2.8, 6.8)
        for x in xs: g.yuz(dis([(x, y, 3.3), (x + 4.6, y, 3.3), (x + 4.6, y, 6.5), (x, y, 6.5)], (x, 0, 5)), 'sandik')                                                              # yan etek levhaları
    if kip: levha(g, [(6.6, -4.4, 6.7), (3.6, -4.6, 6.7), (3.2, -2.0, 8.0), (6.2, -1.8, 7.8)])
    halka(g, KULE[0], 6.5, 7.0, 4.6); k = Parca()
    prizma(k, [(5.0, 1.6, 7.0), (3.6, 4.6, 6.9), (-1.0, 5.8, 6.9), (-9.4, 5.2, 7.2)], [(3.2, 1.5, 10.0), (2.4, 3.6, 10.3), (-1.4, 4.4, 10.5), (-9.0, 4.2, 10.3)], altta=True)
    k.boru((-4.2, 2.6, 10.4), (-4.2, 2.6, 11.0), 1.2, 1.1, 7, 'metal', None, 'jant'); k.kut(-.6, .7, -3.2, -2.0, 10.3, 11.3, 'boya', alt=False); k.yuz([(.72, -3.1, 10.4), (.72, -2.1, 10.4), (.72, -2.1, 11.2), (.72, -3.1, 11.2)], 'cam')
    if kip != '_E':
        for s in (1, -1): k.boru((-7.8, s * 2.2, 10.3), (-7.8, s * 2.2, 11.4), .9, .9, 6, 'namlu', None, 'isik')
    if not kip: anten(k, -8.6, -3.4, 10.3, 6)
    else: levha(k, [(-3.0, -.4, 10.5), (-5.8, -.8, 10.5), (-6.2, 1.4, 11.8), (-3.6, 1.8, 11.8)])
    q = Parca(); q.kut(-1.8, 3.0, -1.7, 1.7, -1.3, 1.3, 'boya'); n = raylar(L, egri=-.5 if kip else 0, kirik=bool(kip), bag=(6.2, 10.4, 14.2))
    y = lambda z: w_(s_, z) + .06; tg = iki(-13.4, -10.4, 5.2, 6.4, y(5.2) + .1, y(6.4) + .1)[:0] + [[(-9.6, -7.0, 7.03), (-9.6, 7.0, 7.03), (-12.4, 7.0, 7.03), (-12.4, -7.0, 7.03)]]
    tk = [[(-5.6, -3.8, 10.5), (-5.6, 1.0, 10.5), (-6.9, 1.0, 10.46), (-6.9, -3.8, 10.46)]] + [[(-3.2, s * 5.62, 7.4), (-.8, s * 5.76, 7.4), (-1.2, s * 4.72, 9.8), (-3.2, s * 4.66, 9.8)] for s in (1, -1)]
    yaz('NWRayTank', kip, s_, g, k, n, tg, tk, KULE, YUK, (YUK[0] + L + .1, 0, YUK[2]), besik=q, alev=(5.5, 1.4), egik=9, donus=20)


# ================================================================ Railgun Defense: beton kaide, dönen kule, çift ray
def raykule(kip):
    s_ = dict(RT, ana=(146, 144, 134), ciz=(78, 78, 72), KX=(-8, 6), KY=5.6, KZ=(6, 14), L=13, Y=13, Z=(0, 7), kamuflaj=(((164, 160, 146), 3), ((118, 116, 106), 3))); at = atlas(s_, kip, 512); c = s_['ciz']
    for x in (-10, -5, 0, 5, 10): at.hat('ust', [(x, 0), (x, 13)], c, .8)
    at.hat('yan', [(-13, 5.2), (13, 5.2)], (206, 164, 44), 3); at.hat('yan', [(-13, 2.2), (13, 2.2)], c, 1); at.hat('on', [(0, 5.2), (13, 5.2)], (206, 164, 44), 3); at.hat('arka', [(0, 5.2), (13, 5.2)], (206, 164, 44), 3)
    for x in (-5.6, -2.4): at.kutu('yank', x - 1.2, 8.2, x + 1.2, 11.8, (88, 92, 92), c, 1.3); at.kutu('yank', x - .8, 9.8, x + .8, 10.4, (110, 190, 255), (30, 60, 140), 1)
    at.hat('ustk', [(1, 0), (1, 5)], c, 1.2); at.daire('ustk', -3.4, 2.2, 1.0, None, c, 1.3)
    O.ATLAS = bit(at, 'NWRayKule', kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; KULE, YUK, L = (0, 0, 6.2), (1.6, 0, 11.2), 14.0; E = kip == '_E'; g = Parca()
    sek = lambda r, z: [(r * C(PI * (i + .5) / 4), r * S(PI * (i + .5) / 4), z) for i in range(8)]; h = [sek(12.4, 0), sek(12.0, 1.6), sek(8.2, 2.0), sek(6.6, 6.0 if not E else 5.0)]
    for j in range(3):
        for i in range(8): k_ = (i + 1) % 8; q = [h[j][i], h[j][k_], h[j + 1][k_], h[j + 1][i]]; m = sum((Vector(v) for v in q), Vector()) / 4; yuz(g, q, 'ust' if j == 1 else 'yan' if abs(m.y) > abs(m.x) else 'on' if m.x > 0 else 'arka', (0, 0, 1))
    g.kapak(h[3], 'metal')
    for i in range(4): t = PI * (i / 2 + .25); g.kut(10.0 * C(t) - 1.3, 10.0 * C(t) + 1.3, 10.0 * S(t) - 1.3, 10.0 * S(t) + 1.3, 1.7, 4.2 if i != 2 or not kip else 2.6, 'sandik', alt=False)      # güç kutuları
    for s in (1, -1): g.boru((-8.0, s * 5.6, 3.4), (-5.4, s * 1.6, 4.6), .5, .5, 5, 'metal')
    k = Parca(); prizma(k, [(3.4, 1.6, 6.6), (2.4, 3.8, 6.4), (-2.0, 4.4, 6.4), (-7.2, 3.6, 7.6)], [(1.6, 1.8, 12.4), (.8, 3.0, 13.0), (-2.0, 3.6, 13.2), (-6.8, 3.0, 12.4)], altta=True)
    for s in (1, -1):
        if not E: k.boru((-4.8, s * 1.8, 12.7), (-4.8, s * 1.8, 14.2), .9, .9, 6, 'namlu', None, 'isik')
    k.kut(-1.0, .4, -.8, .8, 13.0, 14.2, 'boya', alt=False); k.yuz([(.42, -.7, 13.1), (.42, .7, 13.1), (.42, .7, 14.1), (.42, -.7, 14.1)], 'cam')
    if kip: levha(k, [(-2.6, -3.0, 13.0), (-5.6, -2.8, 12.6), (-5.8, -1.0, 14.0), (-3.0, -1.2, 14.3)])
    q = Parca(); q.kut(-1.6, 3.0, -1.8, 1.8, -1.4, 1.4, 'boya'); n = raylar(L, en=1.5, boy=.95, egri=-.5 if kip else 0, kirik=bool(kip), bag=(5.6, 9.0, 12.2))
    tg = takim([[(-9.0, s * 11.06 * C(PI / 8) * 1.0 + s * .0, .3), (-9.0 + 0, s * 11.06 * C(PI / 8), .3)] for s in ()]); tk = takim([[(-6.4, -2.6, 12.56), (-6.4, 2.6, 12.56), (-6.7, 2.6, 12.52), (-6.7, -2.6, 12.52)]][:0] + [[(-3.2, s * 4.42, 7.4), (-.2, s * 4.42, 7.4), (-.6, s * 3.86, 11.6), (-3.0, s * 3.9, 11.6)] for s in (1, -1)] + [[(-1.4, -2.8, 13.22), (-1.4, 2.8, 13.22), (-3.4, 2.8, 12.98), (-3.4, -2.8, 12.98)]], (KULE[0] - 1.5, 0, 9))
    for i in range(4):
        t = PI * i / 2; u = Vector((-S(t), C(t), 0)); r = Vector((C(t), S(t), 0)); w = [r * (11.62 - z * .18) + u * y_ + Vector((0, 0, z)) for y_, z in ((-3.6, .3), (3.6, .3), (3.6, 1.4), (-3.6, 1.4))]; tg.yuz(dis(w, (0, 0, 1)), 'takim')
    if E:
        T.ekle(g, tg); w = Parca(); m = T.Matrix.Translation(YUK) @ T.don('Y', 16); T.ekle(w, q, m); T.ekle(w, n, m); T.ekle(w, k); T.ekle(w, tk); T.ekle(g, w, T.don('Z', 24, KULE, (-.6, .8, -1.4)) @ T.don('X', 9, KULE)); T.temizle(g)
        r = O.Kurucu('NWRayKule_E', 'NWRayKule_E', [('TURRET', KULE), ('TURRETEL', YUK, 'TURRET'), ('BARREL01', YUK, 'TURRETEL'), ('WEAPONA01', (YUK[0] + L, 0, YUK[2]), 'TURRETEL'), ('SMOKE01', (0, 0, 8)), ('FIRE01', (-3, 2, 7))]); A.ayikla(g, (), 20, .06); r.koy('GOVDE', g); r.yaz(); return
    r = O.Kurucu('NWRayKule' + kip, 'NWRayKule' + kip, [('TURRET', KULE), ('TURRETEL', YUK, 'TURRET'), ('BARREL01', YUK, 'TURRETEL'), ('WEAPONA01', (YUK[0] + L + .1, 0, YUK[2]), 'TURRETEL'), ('SMOKE01', (0, 0, 8)), ('FIRE01', (-3, 2, 7))])
    r.koy('GOVDE', g); r.koy('HOUSECOLOR01', tg); r.koy('TURRET', k, 'TURRET'); r.koy('HOUSECOLOR02', tk, 'TURRET'); r.koy('BESIK', q, 'TURRETEL', dunya=False, taban=-60); r.koy('BARREL01', n, 'BARREL01', dunya=False, taban=-60); r.yaz()


# ================================================================ Stryker M1128: sekiz teker, tepeden kumandalı top
ST = dict(ana=(146, 134, 104), ciz=(76, 68, 52), namlu=(128, 118, 92), jant=(114, 104, 80), kamuflaj=(((166, 152, 120), 4), ((118, 110, 84), 4)), L=16, Y=6.6, Z=(1.8, 9.2), KX=(-6, 5), KY=3.6, KZ=(8.4, 14.0))
ST_X, ST_R, ST_Y = (10.6, 5.2, -3.6, -9.0), 2.0, 5.0
ST_TEK = [(f'TIRE{2 * i + (1 if s > 0 else 2):02d}', x, s) for i, x in enumerate(ST_X) for s in (1, -1)]


def stryker(kip):
    s_ = ST; at = atlas(s_, kip, 1128); c = s_['ciz']; a = (134, 142, 110); cam = (28, 44, 52); E = kip == '_E'
    at.hat('yan', [(-16, 6.2), (14, 6.2)], c, 1.3); at.hat('yan', [(-15, 8.4), (10, 8.4)], a, .7); izgara(at, 'ust', 3.4, 8.6, .6, 4.0, 7, c); at.daire('ust', 7.6, 3.4, .1, c); at.hat('ust', [(10.4, 0), (10.4, 6)], c, 1.4)
    for x in (-12, -7.6, -3.2, 1.2): at.kutu('yan', x - 1.7, 6.6, x + 1.7, 8.2, None, c, 1.1)
    at.daire('ust', -9.8, 2.4, 1.1, None, c, 1.4); at.kutu('arka', 0, 3.0, 3.6, 7.8, None, c, 1.8); at.daire('arka', 5.4, 6.4, .35, (170, 40, 30), c); at.daire('on', 4.6, 6.0, .5, (222, 218, 188), c); at.kutu('onk', .5, 11.4, 1.8, 12.8, cam, c, 1); at.hat('yank', [(-6, 10.6), (4, 10.6)], c, 1.1); at.hat('ustk', [(-1.5, 0), (-1.5, 3)], c, 1.1)
    O.ATLAS = bit(at, 'NWStryker', kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; KULE, YUK = (-2.4, 0, 8.9), (-.6, 0, 12.1); L = 14.4; g = Parca(); ic = (0, 0, 6)
    # gövde: V taban, omuzdan daralan üst (önden arkaya kesitler: x, alt z, omuz z, üst z, alt yarı en, omuz, üst)
    K = [(15.6, 3.9, 5.0, 6.0, 3.4, 4.6, 4.0), (12.4, 2.4, 4.5, 7.9, 3.9, 6.2, 4.7), (-13.6, 2.4, 4.5, 8.9, 3.9, 6.2, 5.0), (-14.6, 3.2, 4.6, 8.7, 3.8, 6.0, 4.9)]
    H = [[(x, w0, z0), (x, w1, z1), (x, w2, z2), (x, -w2, z2), (x, -w1, z1), (x, -w0, z0)] for x, z0, z1, z2, w0, w1, w2 in K]
    for j in range(3):
        for i, ad in enumerate(('yan', 'yan', 'ust', 'yan', 'yan', 'alt')):
            if j == 0 and i == 2: ad = 'on'
            q = [H[j][i], H[j + 1][i], H[j + 1][(i + 1) % 6], H[j][(i + 1) % 6]]; yuz(g, q, ad, ic)
    yuz(g, H[0], 'on', ic); yuz(g, H[3], 'arka', ic)
    for s in (1, -1):
        g.kut(13.6, 14.6, s * 3.0, s * 4.2, 6.4, 7.3, 'metal', alt=False); g.kut(-13.4, -6.4, s * 5.3, s * 6.5, 6.4, 8.0, 'sandik', alt=False)
        if not kip: g.kut(-3.0, 9.0, s * 5.6, s * 6.3, 6.3, 7.3, 'boya', alt=False)                                              # ek zırh şeridi
    g.boru((7.2, 2.8, 8.4), (7.2, 2.8, 9.0), .95, .85, 6, 'metal', None, 'jant')
    if kip: levha(g, [(4.0, -5.0, 8.7), (.6, -5.2, 8.7), (.2, -2.8, 10.0), (3.6, -2.6, 9.9)])
    halka(g, KULE[0], 8.8, 9.5, 2.9); k = Parca()                                                                                # dar kaide + yüksek namlu yuvası
    prizma(k, [(1.4, 1.2, 9.5), (.2, 2.4, 9.5), (-4.6, 2.4, 9.5)], [(.8, 1.1, 11.0), (-.2, 2.0, 11.0), (-4.8, 2.0, 11.2)], altta=True)
    for s in (1, -1): k.kut(-5.4, 1.2, s * 1.35, s * 2.3, 11.0, 13.2, 'boya', alt=False)
    k.kut(-6.2, -4.6, -1.8, 1.8, 11.0, 13.6, 'sandik', alt=False); k.boru((-3.0, -2.6, 11.0), (-3.0, -2.6, 13.6), .5, .5, 5, 'metal', None, 'cam')
    for s in (1, -1):
        for i in (0, 1): k.boru((-.4 - i * .9, s * 2.2, 10.2), (.3 - i * .9, s * 3.0, 10.9), .3, .3, 4, 'metal', None, 'kara')
    if not kip: anten(k, -5.2, 1.2, 13.4, 5)
    q = Parca(); q.kut(-3.8, 2.2, -1.1, 1.1, -.95, .95, 'boya'); n = Parca(); e = -.45 if kip else 0
    n.boru((2.0, 0, 0), (7.0, 0, 0), .66, .58, 6, 'namlu'); n.boru((7.0, 0, 0), (9.2, 0, 0), .9, .86, 6, 'boya', 'metal', 'metal'); n.boru((9.2, 0, 0), (L - 1.6, 0, e), .52, .47, 6, 'namlu'); n.boru((L - 1.7, 0, e), (L, 0, e), .78, .7, 5, 'metal', 'metal', 'kara')
    tg = takim([[(-9.2, -4.0, 8.92), (-9.2, 4.0, 8.92), (-11.4, 4.0, 8.95), (-11.4, -4.0, 8.95)]] + [[(-12.6, s * 6.54, 6.7), (-9.4, s * 6.54, 6.7), (-9.4, s * 6.54, 7.8), (-12.6, s * 6.54, 7.8)] for s in (1, -1)], ic)
    tk = takim([[(-3.8, s * 2.34, 11.6), (-.6, s * 2.34, 11.6), (-.6, s * 2.34, 12.8), (-3.8, s * 2.34, 12.8)] for s in (1, -1)], (KULE[0], 0, 12))
    if E:
        T.ekle(g, tg); g.v = [tuple(T.don('X', -5) @ Vector(v)) for v in g.v]; g.v = [(x, y, z - 1.3) for x, y, z in g.v]
        for ad, x, s in ST_TEK:
            if ad in ('TIRE04', 'TIRE05'): continue
            t = Parca(); t.boru((0, -.8, 0), (0, .8, 0), ST_R, ST_R, 6, 'lastik', None if s > 0 else 'jant', 'jant' if s > 0 else None); T.ekle(g, t, T.Matrix.Translation((x, s * ST_Y, ST_R - .4)))
        w = Parca(); m = T.Matrix.Translation(YUK) @ T.don('Y', 12); T.ekle(w, q, m); T.ekle(w, n, m); T.ekle(w, k); T.ekle(w, tk); T.ekle(g, w, T.don('Z', -30, KULE, (-.8, 1.0, -1.5)) @ T.don('X', 9, KULE)); T.temizle(g); T.yere(g, -.2)
        r = O.Kurucu('NWStryker_E', 'NWStryker_E', [('SMOKE01', (3, 0, 8)), ('SMOKE02', (-6, 1, 8))]); A.ayikla(g, (), 20, .06); r.koy('GOVDE', g); r.yaz(); return
    kem = [('TURRET', KULE), ('TURRETEL', YUK, 'TURRET'), ('BARREL01', YUK, 'TURRETEL'), ('TURRETMS01', (YUK[0] + L + .1, 0, YUK[2]), 'TURRETEL'), ('TURRETFX01', (YUK[0] + L + .1, 0, YUK[2]), 'BARREL01')]
    kem += [(ad, (x, s * ST_Y, ST_R + .02)) for ad, x, s in ST_TEK] + [('SMOKE01', (6, 0, 8.6)), ('SMOKE02', (-9, 1, 8.6)), ('SMOKE03', (-2, -1.5, 13))]
    r = O.Kurucu('NWStryker' + kip, 'NWStryker' + kip, kem); r.koy('GOVDE', g); r.koy('HOUSECOLOR01', tg); r.koy('TURRET', k, 'TURRET'); r.koy('HOUSECOLOR02', tk, 'TURRET'); r.koy('BESIK', q, 'TURRETEL', dunya=False, taban=-60); r.koy('BARREL01', n, 'BARREL01', dunya=False, taban=-60)
    r.koy('TURRETFX01', O.alev_mesh(6.0, 1.7), 'TURRETFX01', dunya=False, mat=r.ates)
    for ad, x, s in ST_TEK: t = Parca(); t.boru((0, -.8, 0), (0, .8, 0), ST_R, ST_R, 7, 'lastik', None if s > 0 else 'jant', 'jant' if s > 0 else None); r.koy(ad, t, ad, dunya=False, taban=-60)
    r.yaz()


# ================================================================ Sentinel: alçak robot şasi, dörtlü roket kutusu
SE = dict(ana=(140, 134, 114), ciz=(72, 68, 56), namlu=(100, 98, 88), jant=(96, 92, 78), kamuflaj=(((160, 152, 128), 3), ((112, 108, 90), 3)), L=9, Y=6, Z=(1, 6), KX=(-4, 4), KY=4, KZ=(5, 12))
SE_TUP = [(s * .85, z) for z in (.8, -.8) for s in (1, -1)]


def sentinel(kip):
    s_ = SE; at = atlas(s_, kip, 77); c = s_['ciz']; at.hat('ust', [(4.6, 0), (4.6, 5)], c, 1.4); izgara(at, 'ust', -7.0, -4.2, .4, 3.0, 5, c); at.hat('yan', [(-9, 3.6), (9, 3.6)], c, 1.4); at.kutu('on', .4, 3.2, 1.8, 4.2, (170, 40, 30), c, 1); at.daire('on', 3.0, 3.6, .5, (222, 218, 188), c)
    at.kutu('sandik', 0, 0, 1, 1, (96, 94, 82), c, 1.4)
    for u in (.27, .73):
        for v in (.27, .73): at.daire('sandik', u, v, .19, (24, 24, 22), (150, 142, 116), 1.2)
    O.ATLAS = bit(at, 'NWSentinel', kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; KULE, YUK = (-.6, 0, 5.4), (-.6, 0, 8.4); g = Parca(); ic = (0, 0, 3.4)
    K = [(8.4, 2.6, 3.4, 2.4), (5.0, 1.6, 5.2, 3.2), (-6.6, 1.6, 5.4, 3.2), (-8.0, 2.4, 4.8, 2.8)]; H = [[(x, w, z0), (x, w, z1), (x, -w, z1), (x, -w, z0)] for x, z0, z1, w in K]
    for j in range(3):
        for i, ad in enumerate(('yan', 'ust', 'yan', 'alt')): yuz(g, [H[j][i], H[j + 1][i], H[j + 1][(i + 1) % 4], H[j][(i + 1) % 4]], ad, ic)
    yuz(g, H[0], 'on', ic); yuz(g, H[3], 'arka', ic)
    for s in (1, -1):                                          # dört ayrı palet ayağı
        for x in (4.8, -4.8):
            y0, y1 = s * 3.6, s * 5.8; pr = [(x + 2.7, 1.5), (x + 1.7, 3.2), (x - 1.7, 3.2), (x - 2.7, 1.5), (x - 1.8, .05), (x + 1.8, .05)]
            for i in range(6): (xa, za), (xb, zb) = pr[i], pr[(i + 1) % 6]; g.yuz(dis([(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], (x, s * 4.7, 1.6)), 'lastik')
            q = [(a, y1, b) for a, b in pr]; g.kapak(dis(q, (x, s * 4.7, 1.6)), 'jant'); g.kut(x - .7, x + .7, s * 3.0, s * 3.8, 1.4, 2.6, 'metal')
    if kip: levha(g, [(3.6, -2.6, 5.4), (1.0, -2.8, 5.5), (.8, -1.2, 6.6), (3.2, -1.0, 6.5)])
    k = Parca(); k.boru((KULE[0], 0, 5.3), (KULE[0], 0, 6.2), 1.9, 1.7, 7, 'metal', None, 'jant'); k.kut(-1.5, .3, -.9, .9, 6.2, 8.2, 'boya')
    for s in (1, -1): k.kut(-1.4, .2, s * 1.75, s * 2.15, 6.6, 9.0, 'metal')
    k.kut(-1.4, .2, -2.1, 2.1, 6.2, 6.8, 'metal'); k.boru((-2.8, 1.5, 6.0), (-2.8, 1.5, 10.8), .16, .12, 4, 'metal'); k.kut(-3.4, -2.2, .9, 2.1, 10.6, 11.6, 'boya'); k.yuz([(-2.18, 1.0, 10.7), (-2.18, 2.0, 10.7), (-2.18, 2.0, 11.5), (-2.18, 1.0, 11.5)], 'cam')      # sensör direği
    b = Parca(); b.kut(-3.0, 3.4, -1.65, 1.65, -1.5, 1.5, 'boya'); u = ((0, 0), (1, 0), (1, 1), (0, 1)); b.yuz([(3.43, -1.6, -1.45), (3.43, 1.6, -1.45), (3.43, 1.6, 1.45), (3.43, -1.6, 1.45)], 'sandik', u)
    b.yuz([(-3.03, 1.6, -1.45), (-3.03, -1.6, -1.45), (-3.03, -1.6, 1.45), (-3.03, 1.6, 1.45)], 'sandik', u); [b.kut(x, x + .5, -1.78, 1.78, -1.62, 1.62, 'metal') for x in (-2.2, 2.0)]
    tg = takim([[(4.2, -2.4, 5.24), (4.2, 2.4, 5.24), (2.2, 2.4, 5.28), (2.2, -2.4, 5.28)]] + [[(-3.4, s * 3.24, 3.9), (3.4, s * 3.24, 3.9), (3.4, s * 3.24, 4.9), (-3.4, s * 3.24, 4.9)] for s in (1, -1)], ic); tb = takim([[(-1.0, s * 1.68, -.8), (1.4, s * 1.68, -.8), (1.4, s * 1.68, .8), (-1.0, s * 1.68, .8)] for s in (1, -1)], (0, 0, 0))
    r = O.Kurucu('NWSentinel' + kip, 'NWSentinel' + kip, [('TURRET', KULE), ('TURRETEL', YUK, 'TURRET')] + [(f'WEAPONA{i:02d}', (YUK[0] + 3.5, y, YUK[2] + z), 'TURRETEL') for i, (y, z) in enumerate(SE_TUP, 1)] + [('SMOKE01', (-3, 0, 5.4)), ('SMOKE02', (3, 1, 5))])
    r.koy('GOVDE', g); r.koy('HOUSECOLOR01', tg); r.koy('TURRET', k, 'TURRET'); r.koy('ROKETUP01', b, 'TURRETEL', dunya=False, taban=-60); r.koy('HOUSECOLOR02', tb, 'TURRETEL', dunya=False); r.yaz()


# ================================================================ uydu yer istasyonu: ışın topunun yerinde, aynı taban (128 x 76)
def uydu_doku(kip):
    BET = (146, 144, 136); at = Atlas(BET, 990 + len(kip)); at.ekle('ust', (0, 0, 300, 180), (-64, 64), (0, 38), (128, 126, 120)); at.ekle('alt', (0, 182, 20, 192), (-64, 64), (0, 38), (90, 88, 84)); at.ekle('yan', (0, 194, 300, 214), (-64, 64), (0, 4), BET)
    at.ekle('kure', (304, 0, 508, 204), renk=(226, 228, 226)); at.ekle('duvar', (0, 218, 300, 290), renk=(172, 170, 160)); at.ekle('cati', (304, 208, 508, 330), renk=(104, 106, 106)); at.ekle('canak', (0, 294, 130, 424), renk=(218, 220, 218)); at.ekle('bilezik', (134, 294, 300, 330), renk=(150, 152, 150))
    T.karolar(at, (('takim', (228, 228, 228)), ('metal', (96, 100, 102)), ('kara', (15, 15, 15)), ('boru', (180, 180, 172)), ('sandik', (120, 124, 112)), ('kafes', (58, 60, 60)), ('isik', (60, 130, 235)), ('cam', (30, 44, 54))), 134, 340, 54, 48, sut=6)
    c = (100, 98, 92)
    for x in range(-60, 65, 10): at.hat('ust', [(x, 0), (x, 38)], c, .8)
    for y in range(0, 39, 9): at.hat('ust', [(-64, y), (64, y)], c, .8)
    at.leke('ust', (84, 82, 78), 16, 8, 24, .45, 6); at.daire('ust', -22, 0, 21, (138, 136, 130), (206, 164, 44), 2.2); at.kutu('ust', 24, 26, 62, 36, (84, 84, 82), (206, 200, 180), 1.4)                             # servis yolu
    at.hat('ust', [(24, 31), (62, 31)], (206, 200, 180), 1)
    for j in range(7):                                         # radom: üçgen panel derzleri
        z = j / 7; at.hat('kure', [(0, z), (1, z)], (182, 186, 186), 1.1)
        for i in range(13): x = (i + (j % 2) * .5) / 12; at.hat('kure', [(x, z), (x + 1 / 24, z + 1 / 7)], (186, 190, 190), 1); at.hat('kure', [(x, z), (x - 1 / 24, z + 1 / 7)], (186, 190, 190), 1)
    at.gecis('kure', .66, 1.05); at.leke('kure', (176, 170, 152), 5, 5, 14, .25, 6)
    for i in range(9): at.kutu('duvar', .04 + i * .105, .42, .1 + i * .105, .72, (40, 56, 66), (120, 118, 108), 1.3)
    at.kutu('duvar', .46, 0, .56, .62, (86, 90, 92), (96, 94, 86), 1.6); at.hat('duvar', [(0, .86), (1, .86)], (206, 164, 44), 2.4); at.hat('duvar', [(0, .12), (1, .12)], (120, 118, 110), 1.2); at.gecis('duvar', .72, 1.05)
    for i in range(1, 8): at.hat('cati', [(i / 8, 0), (i / 8, 1)], (86, 88, 88), 1)
    at.kutu('cati', .1, .15, .3, .45, (74, 76, 78), (56, 58, 58), 1.2); at.daire('cati', .2, .3, .07, (54, 56, 58), (130, 132, 130), 1.3); at.kutu('cati', .62, .55, .88, .85, (74, 76, 78), (56, 58, 58), 1.2)
    for r in (.46, .32, .18): at.daire('canak', .5, .5, r, None, (184, 188, 186), 1.1)
    for i in range(12): t = i * PI / 6; at.hat('canak', [(.5 + .06 * C(t), .5 + .06 * S(t)), (.5 + .47 * C(t), .5 + .47 * S(t))], (190, 194, 192), 1)
    for i in range(24): at.hat('bilezik', [(i / 24, 0), (i / 24, 1)], (112, 114, 112), 1)
    for i in range(9): at.hat('kafes', [(i / 8, 0), (i / 8, 1)], (124, 126, 122), 1.6)
    for i in range(5): at.hat('kafes', [(0, i / 4), (1, i / 4)], (124, 126, 122), 1.2)
    at.kutu('isik', .1, .1, .9, .9, (150, 210, 255)); at.kutu('sandik', .06, .06, .94, .94, None, (80, 82, 74), 1.4); T.sus(at); T.bitir(at, 'NWUydu', kip if kip != '_E' else '_D'); return at


def radom(p, x, y, z, r, n, m, alt=-.95, ust=1.35, kirik=None):
    """Panelli küre; kirik(i, j) doğruysa panel yok (içi karanlık görünür)."""
    ag = [alt + (ust - alt) * j / m for j in range(m + 1)]; h = [[(x + r * C(e) * C(2 * PI * (i + (j % 2) * .5) / n), y + r * C(e) * S(2 * PI * (i + (j % 2) * .5) / n), z + r * S(e)) for i in range(n)] for j, e in enumerate(ag)]
    for j in range(m):
        for i in range(n):
            k = (i + 1) % n; q = [h[j][i], h[j][k], h[j + 1][k], h[j + 1][i]] if j % 2 == 0 else [h[j][i], h[j][k], h[j + 1][(k + 1) % n], h[j + 1][k]]; u = ((i / n, j / m), ((i + 1) / n, j / m), ((i + 1) / n, (j + 1) / m), (i / n, (j + 1) / m))
            if kirik and kirik(i, j): p.yuz([Vector(v) * .97 + Vector((x, y, z)) * .03 for v in q][::-1], 'kara', u) if j < m - 1 else None; continue
            p.yuz(q, 'kure', u)
    if not kirik or not kirik(0, m - 1): p.kapak(h[m], 'boru')


def canak(p, x, y, z, r, yon, kalk, n=10):
    """Çanak anten: direk, taşıyıcı, içbükey yüz, besleme ayağı."""
    d = Vector((C(kalk) * C(yon), C(kalk) * S(yon), S(kalk))); a = d.cross(Vector((0, 0, 1))).normalized(); b = a.cross(d); m = Vector((x, y, z)); c = m - d * r * .32
    p.boru((x, y, .8), (x, y, z - r * .3), r * .16, r * .13, 6, 'metal'); p.boru(tuple(m - d * r * .75), tuple(c), r * .22, r * .22, 6, 'metal', 'metal', None)
    hal = lambda o, q, k: [k + (a * C(2 * PI * i / n) + b * S(2 * PI * i / n)) * q for i in range(n)]; A1, A2 = hal(0, r, m), hal(0, r * .55, m - d * r * .22); uv = lambda i, q: (.5 + .48 * q * C(2 * PI * i / n), .5 + .48 * q * S(2 * PI * i / n))
    for i in range(n):
        j = (i + 1) % n; q = [A1[i], A1[j], A2[j], A2[i]]; u = [uv(i, 1), uv(j, 1), uv(j, .55), uv(i, .55)]; ters = (q[1] - q[0]).cross(q[2] - q[0]).dot(d) < 0
        for t in (0, 1): p.yuz([v - d * .12 * t for v in (q[::-1] if ters ^ bool(t) else q)], 'canak', u[::-1] if ters ^ bool(t) else u)
        q = [A2[i], A2[j], c]; u = [uv(i, .55), uv(j, .55), (.5, .5)]; p.yuz(q[::-1] if ters else q, 'canak', u[::-1] if ters else u)
    for t in (0, 2.1, 4.2): p.boru(tuple(m + (a * C(t) + b * S(t)) * r * .8), tuple(m + d * r * .55), .16, .14, 3, 'metal')
    p.boru(tuple(m + d * r * .5), tuple(m + d * r * .72), r * .09, r * .07, 5, 'metal', 'metal', 'kara')


def uydu(kip):
    O.ATLAS = uydu_doku(kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; D, E = kip == '_D', kip == '_E'; p = Parca(); X, Y = 62, 36
    p.iz([(-X, -Y, .8), (X, -Y, .8), (X, Y, .8), (-X, Y, .8)], 'ust')
    for q in ([(X, -Y, 0), (X, Y, 0), (X, Y, .8), (X, -Y, .8)], [(-X, Y, 0), (-X, -Y, 0), (-X, -Y, .8), (-X, Y, .8)], [(-X, -Y, 0), (X, -Y, 0), (X, -Y, .8), (-X, -Y, .8)], [(X, Y, 0), (-X, Y, 0), (-X, Y, .8), (X, Y, .8)]): p.yuz(q, 'boru')
    # büyük radom: bilezik kaide + küre (yarıçap 17,5; tepe 38)
    cx, r = -22, 17.6; zc = 20.4 if not E else 17.0; p.boru((cx, 0, .8), (cx, 0, 6.4), 16.6, 15.4, 12, 'bilezik')
    b = [(cx + 15.4 * C(2 * PI * i / 12), 15.4 * S(2 * PI * i / 12), 6.4) for i in range(12)]; p.kapak(b, 'cati')
    radom(p, cx, 0, zc, r, 12, 7, kirik=(lambda i, j: (i, j) in ((2, 4), (3, 4), (2, 5))) if D else (lambda i, j: j >= 5 or (i * 7 + j * 3) % 5 == 0 and j > 1) if E else None)
    if D: levha(p, [(-10, 12, 1.0), (-4, 15, 1.0), (-3, 19, 4.6), (-9, 18, 5.0)], 'kure')
    if E: levha(p, [(-8, -14, 1.0), (0, -20, 1.0), (2, -16, 6.0), (-6, -10, 5.4)], 'kure'); levha(p, [(-40, 14, 1.0), (-32, 22, 1.0), (-30, 18, 6.6), (-38, 11, 6.0)], 'kure')
    # denetim binası, çatı donanımı
    h = 12.0 if not E else 6.0; p.kut(0, 34, -16, 8, .8, h, 'duvar', alt=False); p.yuz([(0, -16, h + .03), (34, -16, h + .03), (34, 8, h + .03), (0, 8, h + .03)], 'cati' if not E else 'kara')
    if not E: p.kut(6, 18, -12, 0, h, h + 4.4, 'duvar', alt=False); p.yuz([(6, -12, h + 4.43), (18, -12, h + 4.43), (18, 0, h + 4.43), (6, 0, h + 4.43)], 'cati')
    else: levha(p, [(34, -4, h), (34, 8, h), (31, 8, h + 5), (32, -2, h + 3)], 'duvar'); levha(p, [(4, -10, h + .2), (16, -12, h + .2), (18, -4, h + 5), (7, -2, h + 5.4)], 'cati')
    p.boru((-5.4, -4, 3.4), (0, -4, 3.4), 1.9, 1.9, 6, 'boru')
    # küçük radom, iki çanak, güç kutuları
    p.boru((24, 1, h), (24, 1, h + 2.2), 5.4, 5.0, 9, 'bilezik') if not E else None
    if not E: radom(p, 24, 1, h + 6.4, 6.0, 9, 5, kirik=(lambda i, j: (i, j) in ((6, 3), (7, 3))) if D else None)
    if not E: canak(p, 48, -20, 13.0, 9.0, -.7, .75)
    else: p.boru((48, -20, .8), (49, -20, 6), 1.4, 1.1, 6, 'metal', None, 'kara'); levha(p, [(42, -30, .9), (56, -28, .9), (55, -20, 3.4), (43, -21, 3.8)], 'canak')
    if not (D or E): canak(p, 48, 8, 9.0, 6.0, -.4, .9, 8)
    else: levha(p, [(44, 4, .9), (52, 5, .9), (51, 11, 3.0), (45, 10, 3.2)], 'canak')
    for x in (4, 12, 20): p.kut(x, x + 5.4, 14, 20, .8, 6.2 if not E else 3.2, 'sandik', alt=False)
    for x, y in ((-56, -30), (-56, 30), (57, 30), (57, -32)): p.boru((x, y, .8), (x, y, 13 if not E else 4), .4, .28, 4, 'metal', None, 'isik')
    for x0, x1, y in ((-58, 58, -35), (-58, 18, 35)): p.yuz([(x0, y, .8), (x1, y, .8), (x1, y, 4.6), (x0, y, 4.6)], 'kafes', ((0, 0), (14, 0), (14, 1), (0, 1))) if False else None
    t = Parca(); zt = .86
    if not E:
        for s, y in ((-1, -16.05), (1, 8.05)): q = [(1, y, 9.2), (33, y, 9.2), (33, y, 11.0), (1, y, 11.0)]; t.yuz(q if s < 0 else q[::-1], 'takim')
        t.yuz([(34.05, -15, 9.2), (34.05, 7, 9.2), (34.05, 7, 11.0), (34.05, -15, 11.0)], 'takim')
    for i in range(12):                                        # kaide bileziğinde takım kuşağı
        a, b = 2 * PI * i / 12, 2 * PI * (i + 1) / 12; f = lambda q, z: (cx + (16.62 - (z - .8) * .2) * C(q), (16.62 - (z - .8) * .2) * S(q), z); t.yuz([f(a, 3.4), f(b, 3.4), f(b, 5.0), f(a, 5.0)], 'takim')
    kem = [('ISIK01', (cx, 0, 39.2)), ('ISIK02', (cx + 14, 9, 28)), ('ISIK03', (cx - 14, -9, 28)), ('ISIK04', (24, 1, 25)), ('ISIK05', (51, -22.6, 18)), ('SMOKE01', (cx + 6, 8, 26 if not E else 14)), ('SMOKE02', (14, -6, h + 4)), ('FIRE01', (cx + 6, 10, 24 if not E else 10)), ('FIRE02', (20, -4, h)), ('SPARK01', (48, -20, 8))]
    k = O.Kurucu('NWUydu' + kip, 'NWUydu' + (kip if kip != '_E' else '_D'), kem, taban=20); k.koy('GOVDE', p); k.koy('HOUSECOLOR01', t); k.yaz()


if __name__ == '__main__':
    A.basla()
    for ad, f, kipler in (('NWUydu', uydu, ('', '_D', '_E')), ('NWRayTank', raytank, ('', '_D', '_E')), ('NWRayKule', raykule, ('', '_D', '_E')), ('NWStryker', stryker, ('', '_D', '_E')), ('NWSentinel', sentinel, ('', '_D'))):
        if ISTENEN and ad not in ISTENEN: continue
        for kip in kipler: f(kip)
