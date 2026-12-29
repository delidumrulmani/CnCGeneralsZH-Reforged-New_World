# Zero Hour - NewWorld: NWFirtina (155 mm kundağı motorlu obüs), NWKasirga (6x6 çok namlulu roketatar), NWRoket (mermi). Lisans: GPL-3.0-or-later.
# Genel biçim gerçek araçlarındır; ağ ve kaplama bu betikle sıfırdan çizilir, üretici markası yoktur.
# Kullanım: python -I uret_topcu.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü>
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak2 as T
from ortak2 import O, A, Parca, Atlas, teker, Vector, levha

ANA, KOYU, KUM, CIZ, ACIK = (112, 116, 86), (72, 78, 56), (150, 134, 96), (56, 58, 42), (146, 150, 116)


def yz(p, q, ad):
    """(|y|, z) izdüşümü: ön ve arka yüzler."""
    b = len(p.v); p.v += [tuple(c) for c in q]; p.f.append(tuple(range(b, b + len(q)))); p.uv.append([(lambda x, y: (x / O.N, 1 - y / O.N))(*O.ATLAS.px(ad, abs(c[1]), c[2])) for c in q])


def kamuflaj(at, adlar):
    for k in adlar:
        b = at.alan[k]; s = (b[2] - b[0]) / 400; at.leke(k, KOYU, round(3 + 5 * s), 13, 30, 1, .5); at.leke(k, KUM, round(2 + 4 * s), 9, 24, 1, .5)


def izgara(at, ad, x0, x1, y0, y1, n):
    at.kutu(ad, x0, y0, x1, y1, (34, 34, 28), CIZ, 1)
    for i in range(n): t = y0 + (y1 - y0) * (i + .5) / n; at.hat(ad, [(x0 + .1, t), (x1 - .1, t)], (86, 89, 68), 1.1)


# ================================================================ Fırtına
F_KULE, F_YUK, F_TEK, F_R = (-3.6, 0, 7.6), (3.0, 0, 10.7), [9.6, 5.8, 2.0, -1.8, -5.6, -9.4], 1.75
F_BOY = 25.6; F_UC = (F_YUK[0] + F_BOY, 0, F_YUK[2]); PALET_U = 15.0


def firtina_doku(kip):
    at = Atlas(ANA, 155 + len(kip))
    at.ekle('ust', (0, 0, 360, 104), (-15, 15), (0, 8.4), ANA); at.ekle('yan', (0, 106, 360, 176), (-15, 15), (1.4, 7.6), ANA)
    at.ekle('ustk', (0, 178, 260, 270), (-15, 5), (0, 7.0), ANA); at.ekle('yank', (0, 272, 260, 350), (-15, 5), (7.6, 13.8), ANA); at.ekle('alt', (264, 178, 360, 222), (-15, 15), (0, 8.4), (50, 48, 40))
    at.ekle('on', (364, 0, 510, 88), (0, 8.4), (1.4, 7.6), ANA); at.ekle('onk', (364, 90, 510, 176), (0, 7.0), (7.6, 13.8), ANA); at.ekle('arkak', (264, 224, 400, 310), (0, 7.0), (7.6, 13.8), ANA)
    at.ekle('namlu', (0, 352, 260, 384), renk=(104, 108, 80)); at.ekle('palet', (0, 388, 512, 446), renk=(46, 44, 40))
    T.karolar(at, (('takim', (228, 228, 228)), ('metal', (62, 63, 58))), 404, 180, 50); T.karolar(at, (('jant', (100, 104, 76)), ('lastik', (40, 39, 36))), 404, 230, 50)
    T.karolar(at, (('boya', ANA), ('cam', (28, 44, 52)), ('kara', (16, 16, 15)), ('sandik', (98, 101, 75)), ('bayrak', (200, 16, 30)), ('kafes', (34, 34, 28)), ('alev', (0, 0, 0))), 0, 450)
    kamuflaj(at, ('ust', 'yan', 'ustk', 'yank', 'on', 'onk', 'arkak', 'boya'))
    izgara(at, 'ust', 4.6, 8.4, 1.0, 5.2, 9); at.kutu('ust', 9.6, 4.2, 12, 6.6, None, CIZ, 1.2); at.kutu('ust', 9.9, 4.6, 10.8, 6.2, (28, 44, 52)); at.hat('ust', [(8.9, 0), (8.9, 8.2)], CIZ, 1.6); at.hat('ust', [(-14.6, 5.4), (14, 5.4)], CIZ, 1)
    for x in range(-13, 14, 4): at.hat('ust', [(x, 5.5), (x, 8.2)], CIZ, .9)
    for x in (-12.4, -8, -3.6, .8, 5.2, 9.6, 13): at.hat('yan', [(x, 4.9), (x, 7.5)], CIZ, 1.2); at.hat('yan', [(x + .15, 4.9), (x + .15, 7.5)], ACIK, .5)
    at.hat('yan', [(-15, 5.05), (15, 5.05)], CIZ, 1.2); at.hat('yan', [(-15, 7.3), (15, 7.3)], ACIK, .7); at.leke('yan', (140, 124, 92), 9, 10, 22, .5, 6); at.gecis('yan', .74, 1.06)
    at.hat('on', [(0, 3.9), (8.4, 3.9)], CIZ, 1.2); at.kutu('on', 1.8, 2.2, 2.8, 3.2, (40, 40, 34), CIZ); at.gecis('on', .72, 1.08)
    # taret: üst kapaklar, yan kapı ve sandıklar, arka mühimmat kapağı
    at.daire('ustk', -2.2, 3.4, 1.3, (100, 104, 78), CIZ, 1.2); at.daire('ustk', -2.2, 3.4, 1.0, None, ACIK, .6); at.kutu('ustk', -7.2, 1.2, -4.6, 3.6, None, CIZ, 1.2); at.kutu('ustk', -12.6, .3, -9.0, 4.6, None, CIZ, 1.2); at.hat('ustk', [(1.6, 0), (1.6, 5.6)], CIZ, 1.2)
    for x in (-8.2, 0): at.hat('ustk', [(x, 0), (x, 5.7)], CIZ, .9)
    at.kutu('yank', -4.6, 8.2, -1.8, 12.6, (104, 108, 80), CIZ, 1.4); at.kutu('yank', -4.2, 10.2, -3.8, 11.0, (50, 50, 44)); at.hat('yank', [(1.2, 7.8), (1.2, 13.6)], CIZ, 1.2)
    for x in (-8.0, -11.2): at.hat('yank', [(x, 7.8), (x, 13.4)], CIZ, 1.1); at.hat('yank', [(x + .12, 7.8), (x + .12, 13.4)], ACIK, .5)
    at.gecis('yank', .76, 1.08); at.hat('onk', [(1.9, 7.6), (1.9, 13.6)], CIZ, 1.4); at.kutu('onk', 3.0, 11.4, 4.2, 12.4, (28, 44, 52), CIZ, 1); at.gecis('onk', .76, 1.1)
    at.kutu('arkak', 0, 8.2, 2.6, 12.4, (104, 108, 80), CIZ, 1.6); at.hat('arkak', [(0, 10.3), (2.6, 10.3)], CIZ, 1); at.kutu('arkak', 3.4, 8.6, 5.4, 11.6, (92, 96, 70), CIZ, 1.2); at.gecis('arkak', .74, 1.05)
    for u in (.14, .3, .46, .74, .9): at.kutu('namlu', u, 0, u + .018, 1, CIZ)
    for i in range(16):
        a = i / 16; at.kutu('palet', a + .002, .03, a + .043, .97, (72, 69, 62)); at.kutu('palet', a + .010, .12, a + .030, .44, (34, 32, 30)); at.kutu('palet', a + .010, .56, a + .030, .88, (34, 32, 30)); at.hat('palet', [(a + .004, .06), (a + .004, .94)], (120, 114, 100), .9)
    at.kutu('sandik', .04, .04, .96, .96, None, CIZ, 1.2); at.hat('sandik', [(.04, .7), (.96, .7)], CIZ, 1)
    for i in range(12): at.hat('kafes', [(i / 11, 0), (i / 11, 1)], (100, 102, 78), 1.2)
    at.hat('kafes', [(0, .5), (1, .5)], (100, 102, 78), 1.2); T.sus(at); T.bitir(at, 'NWFirtina', kip); return at


def f_govde(kip):
    p = Parca(); W, D, zu = 5.3, 8.0, 7.4
    p.iz([(14.4, -W, 4.2), (14.4, W, 4.2), (8.9, W, zu), (8.9, -W, zu)], 'ust'); p.iz([(8.9, -W, zu), (8.9, W, zu), (-14.6, W, zu), (-14.6, -W, zu)], 'ust')
    for y0, y1 in ((-W, 0), (0, W)):
        yz(p, [(13.0, y0, 1.7), (13.0, y1, 1.7), (14.4, y1, 4.2), (14.4, y0, 4.2)], 'on'); yz(p, [(-14.0, y1, 1.9), (-14.0, y0, 1.9), (-14.6, y0, zu), (-14.6, y1, zu)], 'on')
    p.iz([(13.0, W, 1.7), (13.0, -W, 1.7), (-14.0, -W, 1.9), (-14.0, W, 1.9)], 'alt')
    p.kut(-14.9, -14.55, -2.2, 2.2, 3.0, 6.8, 'sandik'); p.kut(-15.6, -14.6, -.5, .5, 2.4, 3.2, 'metal')                        # arka kapı, çeki kancası
    def yari(g):
        g.yuz([(-14.6, W, 5.2), (14.0, W, 5.2), (13.0, W, 1.7), (10.6, W, .1), (-10.6, W, .1), (-14.0, W, 1.9)], 'kara', ((0, 1), (1, 1), (1, .3), (.9, 0), (.1, 0), (0, .3)))
        g.iz([(8.9, W, zu), (8.9, D, zu - .2), (-14.6, D, zu - .2), (-14.6, W, zu)], 'ust'); g.iz([(14.0, W, 5.3), (14.0, D, 5.2), (8.9, D, zu - .2), (8.9, W, zu)], 'ust'); g.iz([(14.4, W, 4.2), (14.0, W, 5.3), (8.9, W, zu)], 'yan')
        g.iz([(8.9, D, zu - .2), (14.0, D, 5.2), (14.0, D, 4.9), (-14.6, D, 4.9), (-14.6, D, zu - .2)], 'yan'); g.iz([(14.0, W, 4.9), (-14.6, W, 4.9), (-14.6, D, 4.9), (14.0, D, 4.9)], 'alt')
        yz(g, [(14.0, W, 4.9), (14.0, D, 4.9), (14.0, D, 5.2), (14.0, W, 5.3)], 'on'); yz(g, [(-14.6, D, 4.9), (-14.6, W, 4.9), (-14.6, W, zu), (-14.6, D, zu - .2)], 'on')
        g.kut(12.2, 13.3, 6.0, 7.4, 5.4, 6.6, 'metal', alt=False); g.yuz([(13.32, 6.1, 5.5), (13.32, 7.3, 5.5), (13.32, 7.3, 6.5), (13.32, 6.1, 6.5)], 'jant'); g.kut(13.4, 14.6, 2.2, 2.9, 2.2, 3.2, 'metal')
        g.kut(-14.2, -9.8, 6.2, 7.9, 7.2, 8.2, 'sandik', alt=False)
        for x in (11.9, -12.2): g.boru((x, 5.7, 3.4), (x, 7.7, 3.4), 1.45, 1.45, 6, 'lastik', None, 'jant')
    p.simetrik(yari); n = 8; h = lambda z, r: [(F_KULE[0] + r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]; p.izgara([h(7.35, 5.0), h(7.9, 5.0)], 'metal', True)
    if not kip: [T.levha(p, [(11.6, a, 5.8), (11.6, b, 5.8), (11.6, b, 9.4), (11.6, a, 9.4)], arka='metal') for a, b in ((-1.7, -1.2), (1.2, 1.7))]; p.kut(11.2, 12.0, -1.7, 1.7, 9.2, 9.6, 'metal', alt=False)   # yol kilidi
    else: levha(p, [(7.8, -4.6, 7.5), (7.2, -1.6, 7.6), (5.0, -2.0, 9.0), (5.4, -4.9, 8.8)])
    return p


def yol():
    y = []
    def yay(cx, cz, r, a0, a1, n):
        for i in range(n + 1): a = math.radians(a0 + (a1 - a0) * i / n); y.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    yay(-12.2, 3.4, 1.75, 235, 95, 3); yay(11.9, 3.4, 1.75, 85, -50, 3); return y + [(10.4, .02), (-10.2, .02)]


def palet(s):
    p = Parca(); Y = yol(); n = len(Y); a = O.ATLAS.alan['palet']; v0, v1 = 1 - (a[3] - 1) / O.N, 1 - (a[1] + 1) / O.N; u = [0]
    for i in range(n): u.append(u[-1] + math.dist(Y[i], Y[(i + 1) % n]))
    tam = round(u[-1] / PALET_U * 16) / 16; u = [k / u[-1] * tam for k in u]; ic = []
    for x, z in Y: d = Vector((x - max(-12.2, min(11.9, x)) * .98, z - 3.3)); d.normalize(); ic.append((x - d.x * .42, z - d.y * .42))
    yi, yd = s * 5.3, s * 7.85; vk = v0 + (v1 - v0) * .1
    for i in range(n):
        k = (i + 1) % n; (xa, za), (xb, zb), (ia, ja), (ib, jb) = Y[i], Y[k], ic[i], ic[k]
        for q, uv in (([(xa, yi, za), (xb, yi, zb), (xb, yd, zb), (xa, yd, za)], [(u[i], v0), (u[i + 1], v0), (u[i + 1], v1), (u[i], v1)]), ([(xa, yd, za), (xb, yd, zb), (ib, yd, jb), (ia, yd, ja)], [(u[i], v0), (u[i + 1], v0), (u[i + 1], vk), (u[i], vk)])):
            if s < 0: q, uv = q[::-1], uv[::-1]
            b = len(p.v); p.v += q; p.f.append(tuple(range(b, b + 4))); p.uv.append(uv)
    return p


def f_tekerlek(s):
    """Dış yüz diski; dönmediği için gövdeye katılır (12 çizim çağrısı eksik)."""
    p = Parca(); r = [(F_R * math.cos(math.pi * i / 3.5 + .39), .9 * s, F_R * math.sin(math.pi * i / 3.5 + .39)) for i in range(7)]; p.kapak(r[::-1] if s > 0 else r, 'jant'); return p


def f_kule(kip):
    p = Parca()
    B = [(4.4, 2.0, 8.2), (2.4, 5.9, 7.9), (.6, 6.7, 7.9), (-13.8, 6.7, 7.9)]; U = [(2.2, 2.0, 13.0), (1.2, 4.9, 13.2), (0, 5.6, 13.3), (-13.6, 5.6, 13.1)]
    def yari(g):
        yz(g, [B[0], B[1], U[1], U[0]], 'onk')
        for i in (1, 2): g.iz([B[i], B[i + 1], U[i + 1], U[i]], 'yank')
        yz(g, [B[3], (-13.8, 0, 7.9), (-13.6, 0, 13.1), U[3]], 'arkak')
        for i in range(3): g.iz([(U[i][0], 0, U[i][2]), U[i], U[i + 1], (U[i + 1][0], 0, U[i + 1][2])], 'ustk')
        for i in range(3): g.iz([(B[i][0], 0, B[i][2]), (B[i + 1][0], 0, B[i + 1][2]), B[i + 1], B[i]], 'alt')
        if not (kip == '_E'): g.kut(-12.8, -8.6, 6.0, 7.7, 8.8, 11.2, 'sandik'); g.kut(-7.6, -5.2, 6.0, 7.3, 8.8, 10.4, 'sandik')                  # yan sandıklar
        for i in (0, 2): g.boru((1.6 - i * .5, 5.4 + i * .3, 12.0), (2.4 - i * .5, 6.0 + i * .3, 12.8), .28, .28, 3, 'metal', None, 'kara')
    p.simetrik(yari); p.yuz([(4.4, -2.0, 8.2), (4.4, 2.0, 8.2), (2.2, 2.0, 13.0), (2.2, -2.0, 13.0)], 'metal')
    p.boru((-2.2, 3.4, 13.2), (-2.2, 3.4, 13.7), 1.25, 1.15, 8, 'metal', None, 'jant'); p.kut(-.9, .6, -4.3, -3.0, 13.1, 14.3, 'boya', alt=False); p.yuz([(.62, -4.2, 13.2), (.62, -3.1, 13.2), (.62, -3.1, 14.2), (.62, -4.2, 14.2)], 'cam')
    p.kut(-14.6, -13.7, -4.8, 4.8, 8.0, 8.6, 'kafes')
    if not kip: p.kut(-2.7, -1.9, 3.1, 3.7, 13.7, 14.4, 'metal'); p.boru((-2.6, 3.4, 14.6), (1.4, 3.4, 14.7), .17, .12, 4, 'metal', 'metal'); p.kut(-2.8, -1.8, 3.7, 4.4, 14.2, 14.9, 'sandik')
    else: levha(p, [(-4.4, -.4, 13.3), (-7.0, -.8, 13.3), (-7.4, 1.8, 14.7), (-4.8, 2.2, 14.8)]); levha(p, [(-10.0, 6.0, 11.6), (-12.4, 6.0, 11.6), (-12.8, 7.6, 13.0), (-10.6, 7.6, 12.6)])
    for y, x in ((4.8, -12.8), (-4.8, -12.4)):
        for a in (0, 2.094, 4.189): c = [(x + .1 * math.cos(a + k), y + .1 * math.sin(a + k), 13.0) for k in (0, 2.094)]; p.yuz([*c, (x - 1.0, y, 19.0)], 'metal', ((0, 0), (1, 0), (.5, 1)))
    for s in (1, -1):                                          # bayrak: iki yan yüzde
        f = lambda x, z: (x, s * (6.7 - 1.1 * (z - 7.9) / 5.3 + .06), z); q = [f(.3, 11.0), f(-1.4 - .0, 11.0), f(-1.4, 12.1), f(.3, 12.1)]; uv = ((0, 0), (1, 0), (1, 1), (0, 1)) if s > 0 else ((1, 0), (0, 0), (0, 1), (1, 1)); p.yuz(q if s > 0 else q[::-1], 'bayrak', uv if s > 0 else uv[::-1])
    return p


def f_besik():
    """Yunuslayan kalkan (geri tepmez)."""
    p = Parca(); p.sar([[(x, y, z) for y, z in ((w, -h), (w, h * .5), (w * .6, h), (-w * .6, h), (-w, h * .5), (-w, -h))] for x, w, h in ((3.4, 1.0, .95), (1.0, 1.75, 1.5), (-2.2, 1.75, 1.5))], 'boya', duz=True, uclar=('metal', False))
    p.boru((1.0, 0, 1.4), (5.6, 0, 1.15), .34, .3, 4, 'metal', None, 'kara'); return p


def f_namlu(kip):
    p = Parca(); e = -.5 if kip else 0; L = F_BOY
    p.boru((3.2, 0, 0), (11.8, 0, 0), .78, .68, 6, 'namlu'); p.boru((11.8, 0, 0), (15.4, 0, 0), 1.04, 1.0, 6, 'boya', 'metal', 'metal'); p.boru((15.4, 0, 0), (L - 2.4, 0, e), .64, .54, 6, 'namlu')
    for a, b in ((L - 2.5, L - 1.9), (L - 1.1, L - .4)): p.boru((a, 0, e), (b, 0, e), .95, .95, 5, 'metal', 'metal', 'metal')       # çift bölmeli alev gizleyen
    p.boru((L - 1.9, 0, e), (L, 0, e), .5, .5, 4, 'metal', None, 'kara'); return p


def f_takim(yer):
    p = Parca()
    for s in (1, -1):
        if yer == 'govde': q = [(x, s * 8.05, z) for x, z in ((-13.6, 5.4), (-9.2, 5.4), (-9.2, 6.9), (-13.6, 6.9))]; q2 = [(x, s * 8.05, z) for x, z in ((3.8, 5.4), (8.2, 5.4), (8.2, 6.9), (3.8, 6.9))]
        else: f = lambda x, z: (x, s * (6.7 - 1.1 * (z - 7.9) / 5.3 + .06), z); q = [f(-13.2, 11.6), f(-8.6, 11.6), f(-8.6, 12.8), f(-13.2, 12.8)]; q2 = None
        for w in (q, q2):
            if w: p.yuz(w if s < 0 else w[::-1], 'takim')
    if yer != 'govde': p.yuz([(-9.2, -4.4, 13.28), (-9.2, 4.4, 13.28), (-12.6, 4.4, 13.22), (-12.6, -4.4, 13.22)], 'takim')
    return p


F_KEMIK = [('TURRET', F_KULE), ('TURRETEL', F_YUK, 'TURRET'), ('BARREL01', F_YUK, 'TURRETEL'), ('TURRETMS01', F_UC, 'TURRETEL'), ('TURRETFX01', F_UC, 'BARREL01')]
F_KEMIK += [(f'WHEEL_{h}{i:02d}', (x, s * 6.65, F_R + .02)) for h, s in (('L', 1), ('R', -1)) for i, x in enumerate(F_TEK, 1)] + [('SMOKE01', (6.4, 2, 7.6)), ('SMOKE02', (-6, 1, 13.4)), ('SMOKE03', (-12, -2, 8))]


def firtina(kip):
    ad = 'NWFirtina'; O.ATLAS = firtina_doku(kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}
    if kip == '_E':                                            # taret kayık, namlu yere düşük, sağ palet sıyrık
        g = f_govde(kip); T.ekle(g, f_takim('govde'))
        for s in (1, -1):
            for x in F_TEK[(0 if s > 0 else 1):]: T.ekle(g, f_tekerlek(s), T.Matrix.Translation((x, s * 6.65, F_R - (.0 if s > 0 else .5))))
        b = O.ATLAS.alan['palet']; g.yuz([(-13, -9.6, .15), (4, -10.4, .15), (4, -8.1, .2), (-13, -7.3, .2)], 'metal')
        n = Parca(); m = T.Matrix.Translation(F_YUK) @ T.don('Y', 13); T.ekle(n, f_besik(), m); T.ekle(n, f_namlu(kip), m); T.ekle(n, f_kule(kip)); T.ekle(n, f_takim('kule'))
        T.ekle(g, n, T.don('Z', -28, F_KULE, (-1.0, 1.2, -.1)) @ T.don('X', 7, F_KULE)); T.temizle(g)
        k = O.Kurucu(ad + kip, ad + kip, [('SMOKE01', (0, 0, 9)), ('SMOKE02', (-8, 2, 9))]); P = palet(1); A.ayikla(g, (P,), 20, .06); k.koy('GOVDE', g, engel=(P,)); k.koy('TREADSL01', P, mat=k.palet); k.yaz(); return   # enkaz: yatık durur, küçük ayrıntı atılır
    k = O.Kurucu(ad + kip, ad + kip, F_KEMIK); g = f_govde(kip); P = palet(1), palet(-1)
    for s in (1, -1):
        for x in F_TEK: g.kat(f_tekerlek(s).kaydir((x, s * 6.65, F_R + .02)))
    k.koy('GOVDE', g, engel=P); k.koy('HOUSECOLOR01', f_takim('govde')); k.koy('TREADSL01', P[0], mat=k.palet, engel=(g,)); k.koy('TREADSR01', P[1], mat=k.palet, engel=(g,))
    k.koy('TURRET', f_kule(kip), 'TURRET'); k.koy('HOUSECOLOR02', f_takim('kule'), 'TURRET'); k.koy('BESIK', f_besik(), 'TURRETEL', dunya=False, taban=-60); k.koy('BARREL01', f_namlu(kip), 'BARREL01', dunya=False, taban=-60)
    k.koy('TURRETFX01', O.alev_mesh(8.5, 2.2), 'TURRETFX01', dunya=False, mat=k.ates); k.yaz()


# ================================================================ Kasırga
R_KULE, R_YUK, R_R = (-9.0, 0, 5.4), (-13.2, 0, 7.2), 2.25
R_TEK = [('TIRE01', 11.6, 1), ('TIRE02', 11.6, -1), ('TIRE03', -8.4, 1), ('TIRE04', -8.4, -1), ('TIRE05', -13.6, 1), ('TIRE06', -13.6, -1)]
R_NAM = [(y, z) for z in (3.35, 1.15) for y in (1.25, -1.25)]   # yunuslama eksenine göre namlu eksenleri
R_X0, R_X1 = -3.4, 19.0                                        # namlu demeti (eksene göre)


def kasirga_doku(kip):
    at = Atlas(ANA, 300 + len(kip)); u = (-18, 18)
    at.ekle('ust', (0, 0, 400, 78), u, (0, 5.4), ANA); at.ekle('yan', (0, 80, 400, 200), u, (2.0, 13.0), ANA); at.ekle('alt', (0, 202, 200, 232), u, (0, 5.4), (46, 45, 40)); at.ekle('on', (404, 0, 510, 116), (0, 5.2), (2.0, 13.0), ANA)
    at.ekle('tup', (0, 236, 400, 276), renk=(108, 112, 84)); at.ekle('kafa', (404, 120, 510, 226), renk=(70, 74, 56))
    T.karolar(at, (('takim', (228, 228, 228)), ('metal', (62, 63, 58)), ('jant', (100, 104, 76)), ('lastik', (38, 37, 35)), ('boya', ANA), ('cam', (28, 44, 52)), ('kara', (16, 16, 15)), ('sandik', (98, 101, 75)), ('bayrak', (200, 16, 30)), ('kafes', (34, 34, 28)), ('fuze', (176, 172, 150)), ('serit', (196, 160, 60))), 0, 282)
    kamuflaj(at, ('ust', 'yan', 'on', 'boya')); at.leke('tup', KOYU, 7, 10, 24, 1, .5); at.leke('tup', KUM, 5, 8, 18, 1, .5)
    cam, cer = (28, 42, 50), CIZ                               # kabin: kapı, camlar, ızgara
    at.cok('yan', [(16.9, 8.4), (16.4, 11.4), (14.0, 11.4), (14.0, 8.4)], cam, cer, 1.4); at.cok('yan', [(13.4, 8.4), (13.4, 11.4), (11.6, 11.4), (11.6, 8.4)], cam, cer, 1.4); at.cok('yan', [(16.4, 9.0), (15.6, 11.2), (15.0, 11.2), (15.9, 8.8)], (86, 116, 126))
    at.hat('yan', [(13.7, 4.4), (13.7, 12.2)], cer, 1.4); at.hat('yan', [(10.8, 4.4), (10.8, 12.4)], cer, 1.6); at.kutu('yan', 14.2, 7.4, 14.9, 7.7, (40, 40, 36)); at.kutu('yan', 6.2, 5.2, 9.6, 9.2, None, cer, 1.2)
    for i in range(5): at.hat('yan', [(6.5, 5.8 + i * .7), (9.3, 5.8 + i * .7)], (70, 74, 56), 1.2)
    for x in (4.6, 1.2, -2.2, -5.6, -11, -16): at.hat('yan', [(x, 3.6), (x, 6.6)], cer, 1.1)
    at.leke('yan', (140, 124, 92), 8, 9, 20, .5, 6); at.gecis('yan', .74, 1.06)
    at.kutu('on', 0, 8.6, 4.2, 11.6, cam, cer, 1.6); at.hat('on', [(0, 8.6), (0, 11.6)], cer, 2.4); at.cok('on', [(1.0, 8.8), (2.4, 11.4), (3.1, 11.4), (1.8, 8.8)], (86, 116, 126)); at.kutu('on', 0, 5.4, 2.6, 7.6, (34, 34, 28), cer, 1.2)
    for i in range(5): at.hat('on', [(0, 5.7 + i * .42), (2.5, 5.7 + i * .42)], (90, 94, 70), 1.2)
    at.daire('on', 3.9, 5.0, .55, (222, 218, 188), cer, 1.2); at.kutu('on', 0, 3.4, 4.8, 4.2, (60, 61, 54), cer, 1); at.gecis('on', .76, 1.06)
    at.hat('ust', [(10.8, 0), (10.8, 5)], cer, 1.4); at.kutu('ust', 12.6, 1.0, 14.6, 3.2, None, cer, 1.2)
    for u0 in (.03, .22, .41, .60, .79, .96): at.kutu('tup', u0, 0, u0 + .014, 1, CIZ)
    # demetin ön/arka yüzü: tek namlu ağzı karosu, dört kez kullanılır
    at.kutu('kafa', .03, .03, .97, .97, (100, 104, 78), CIZ, 1.6); at.daire('kafa', .5, .5, .43, (52, 54, 44), CIZ, 1.2); at.daire('kafa', .5, .5, .37, (14, 14, 13))
    at.kutu('sandik', .04, .04, .96, .96, None, CIZ, 1.2); at.hat('sandik', [(.04, .7), (.96, .7)], CIZ, 1)
    for i in range(12): at.hat('kafes', [(i / 11, 0), (i / 11, 1)], (100, 102, 78), 1.2)
    at.hat('kafes', [(0, .5), (1, .5)], (100, 102, 78), 1.2); T.sus(at); T.bitir(at, 'NWKasirga', kip); return at


def r_govde(kip):
    p = Parca()
    # kabin: düz burunlu, hafif eğik cam
    K = [(17.0, 3.4), (17.2, 8.3), (16.4, 11.8), (15.8, 12.4), (10.6, 12.4), (10.4, 3.9)]; w = 4.6
    for y0, y1 in ((-w, 0), (0, w)):
        for a, b in ((0, 1), (1, 2), (2, 3)): yz(p, [(K[a][0], y0, K[a][1]), (K[a][0], y1, K[a][1]), (K[b][0], y1, K[b][1]), (K[b][0], y0, K[b][1])], 'on')
    p.iz([(15.8, -w, 12.4), (15.8, w, 12.4), (10.6, w, 12.4), (10.6, -w, 12.4)], 'ust'); p.yuz([(10.4, w, 3.9), (10.4, -w, 3.9), (10.6, -w, 12.4), (10.6, w, 12.4)], 'boya')
    for s in (1, -1): q = [(x, s * w, z) for x, z in K]; p.iz(q if s < 0 else q[::-1], 'yan')
    p.kut(13.0, 14.4, 1.4, 2.6, 12.4, 12.9, 'boya', alt=False); p.kut(16.8, 17.7, -4.7, 4.7, 3.2, 4.4, 'metal')                 # tavan kapağı, tampon
    # kabin arkası: jeneratör ve bilgisayar kabini
    p.kut(5.8, 9.9, -4.3, 4.3, 5.0, 9.6); p.kut(6.6, 9.2, -3.4, 3.4, 9.6, 10.2, 'kafes', alt=False)
    p.kut(-17.6, 10.6, -1.7, 1.7, 3.2, 4.8, 'metal'); p.kut(-17.4, 5.6, -4.4, 4.4, 4.8, 5.35)                                  # şasi, platform
    p.kut(-17.7, -17.35, -4.4, 4.4, 3.6, 5.0, 'metal')
    def yari(g):
        g.kut(-4.6, 4.8, 2.6, 4.5, 2.7, 4.7); g.kut(.4, 4.4, 4.5, 4.8, 3.0, 4.4, 'sandik')                                     # yan sandıklar
        g.kut(9.4, 14.0, 3.3, 4.75, 4.7, 5.2, 'metal'); g.kut(-16.6, -5.4, 3.3, 4.75, 4.6, 4.85, 'metal')                      # çamurluklar
        for x in (4.9, -17.0): g.kut(x - .5, x + .5, 4.4, 5.3, .8, 4.6, 'metal')   # dengeleme ayakları
        T.levha(g, [(17.4, 4.7, 8.2), (17.4, 5.6, 8.2), (17.4, 5.6, 10.2), (17.4, 4.7, 10.2)], arka='cam')                                                                         # ayna
    p.simetrik(yari)
    for x in (11.6, -8.4, -13.6): p.kut(x - .35, x + .35, -3.4, 3.4, 1.9, 2.6, 'metal')                                       # dingiller
    n = 8; h = lambda z, r: [(R_KULE[0] + r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]; p.izgara([h(5.3, 3.6), h(5.9, 3.6)], 'metal', True)
    p.yuz([(17.22, -.9 - 3, 6.4), (17.22, .9 - 3, 6.4), (17.22, .9 - 3, 7.6), (17.22, -.9 - 3, 7.6)], 'bayrak')
    for s in (1, -1):
        q = [(9.4, s * 4.36, 7.6), (7.2, s * 4.36, 7.6), (7.2, s * 4.36, 9.05), (9.4, s * 4.36, 9.05)]; uv = ((0, 0), (1, 0), (1, 1), (0, 1)) if s > 0 else ((1, 0), (0, 0), (0, 1), (1, 1)); p.yuz(q if s > 0 else q[::-1], 'bayrak', uv if s > 0 else uv[::-1])
    if kip: levha(p, [(15.0, 1.2, 12.5), (11.8, .8, 12.5), (11.4, 3.6, 13.8), (14.4, 4.0, 14.0)]); levha(p, [(9.0, -4.4, 6.0), (6.2, -4.4, 6.0), (5.8, -6.2, 7.2), (8.8, -6.0, 7.6)])
    return p


def r_kule():
    """Dönen platform + çatal; yunuslama ekseni R_YUK."""
    p = Parca(); n = 10; h = lambda z, r: [(R_KULE[0] + r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]; p.kapak(h(6.3, 3.4), 'boya'); p.izgara([h(5.85, 3.4), h(6.3, 3.4)], 'metal', True)
    for s in (1, -1):
        q = [(-14.4, 5.9), (-7.0, 5.9), (-8.2, 6.6), (-12.2, 8.0), (-14.0, 8.0)]; a = [(x, s * 3.35, z) for x, z in q]; b = [(x, s * 2.85, z) for x, z in q]
        p.iz(a if s < 0 else a[::-1], 'yan'); p.iz(b if s > 0 else b[::-1], 'yan')
        for i in range(5):
            k = (i + 1) % 5; w = [a[i], b[i], b[k], a[k]]; nrm = (Vector(w[1]) - Vector(w[0])).cross(Vector(w[2]) - Vector(w[0])); mrk = Vector((-11, s * 3.1, 6.7)); w = w if nrm.dot(Vector(w[0]) - mrk) > 0 else w[::-1]; p.yuz(w, 'metal')
    p.kut(-13.6, -12.8, -2.9, 2.9, 6.8, 7.6, 'metal'); p.kut(-9.6, -6.6, 1.4, 3.0, 6.3, 8.0, 'sandik', alt=False); p.boru((-7.6, 0, 6.3), (-5.0, 0, 7.4), .4, .3, 6, 'metal', None, 'metal'); return p


def r_demet(kip):
    """Dört namlulu demet, yunuslama eksenine göre."""
    p = Parca(); X0, X1 = R_X0, R_X1
    for i, (y, z) in enumerate(R_NAM):
        if kip and i == 1: p.boru((X0, y, z), (X1 - 6.5, y - .2, z + .4), .98, .98, 9, 'tup', 'kafa', 'kara'); continue
        p.boru((X0, y, z), (X1, y, z), .98, .98, 9, 'tup', None, None)
        for x, s in ((X1 + .02, 1), (X0 - .02, -1)): q = [(x, y - s * 1.12, z - 1.02), (x, y + s * 1.12, z - 1.02), (x, y + s * 1.12, z + 1.02), (x, y - s * 1.12, z + 1.02)]; p.yuz(q, 'kafa')
    for x in (X0, X0 + 5.2, X0 + 12.4, X1 - 1.0):     # bağ çemberleri
        if kip and x > 11: continue
        p.kut(x, x + .9, -2.5, 2.5, .0, 4.5, 'boya')
    p.kut(X0 + .6, X1 - 1.4, -1.9, 1.9, -.35, .15, 'metal'); p.kut(X0 + 4, X1 - 5, -.3, .3, 4.4, 4.75, 'metal')
    p.boru((3.0, 0, -.3), (7.0, 0, -1.0), .3, .3, 6, 'metal'); return p


def r_takim(yer):
    p = Parca()
    for s in (1, -1):
        if yer == 'govde': W = [[(x, s * 4.65, z) for x, z in ((10.9, 4.6), (16.6, 4.6), (16.6, 6.0), (10.9, 6.0))], [(x, s * 4.46, z) for x, z in ((-17.0, 4.85), (-6.0, 4.85), (-6.0, 5.32), (-17.0, 5.32))]]
        else: W = [[(x, s * 2.55, z) for x, z in ((R_X0 + 5.2, .3), (R_X0 + 6.1, .3), (R_X0 + 6.1, 4.2), (R_X0 + 5.2, 4.2))], [(x, s * 2.55, z) for x, z in ((R_X0, .3), (R_X0 + .9, .3), (R_X0 + .9, 4.2), (R_X0, 4.2))]]
        for w in W: p.yuz(w if s < 0 else w[::-1], 'takim')
    if yer == 'govde': p.yuz([(12.4, -4.2, 12.44), (12.4, 4.2, 12.44), (11.0, 4.2, 12.44), (11.0, -4.2, 12.44)], 'takim')
    else: p.yuz([(9.0, -2.1, 4.52 - .0), (9.0, -.4, 4.52), (2.4, -.4, 4.52), (2.4, -2.1, 4.52)], 'takim'); p.yuz([(9.0, .4, 4.52), (9.0, 2.1, 4.52), (2.4, 2.1, 4.52), (2.4, .4, 4.52)], 'takim')
    return p


def r_tekerlek(s):
    p = Parca(); p.boru((0, -.95, 0), (0, .95, 0), R_R, R_R, 7, 'lastik', None if s > 0 else 'jant', 'jant' if s > 0 else None); return p


def roket_ucu():
    p = Parca(); p.boru((.5, 0, 0), (2.2, 0, 0), .66, 0, 6, 'serit'); return p          # gerisi namlunun içinde


R_KEMIK = [('TURRET', R_KULE), ('TURRETEL', R_YUK, 'TURRET')] + [(f'WEAPONA{i:02d}', (R_YUK[0] + R_X1 - 1.6, y, R_YUK[2] + z), 'TURRETEL') for i, (y, z) in enumerate(R_NAM, 1)]
R_KEMIK += [(a, (x, s * 3.85, R_R + .02)) for a, x, s in R_TEK] + [('SMOKE01', (8, 0, 10)), ('SMOKE02', (-8, 1, 8)), ('SMOKE03', (13, -2, 12.4))]


def kasirga(kip):
    ad = 'NWKasirga'; O.ATLAS = kasirga_doku(kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}
    if kip == '_E':
        g = r_govde(kip); T.ekle(g, r_takim('govde')); g.v = [tuple(T.don('X', -5) @ Vector(c)) for c in g.v]; T.yere(g, .1); g.v = [(x, y, z - .3) for x, y, z in g.v]
        for (a, x, s), d in zip(R_TEK, (0, 62, 0, 0, 70, 0)):
            if a == 'TIRE04': continue
            T.ekle(g, r_tekerlek(s), T.Matrix.Translation((x + (1.5 if d else 0), s * (3.85 + d * .045), 1.1 if d else R_R - .4)) @ T.don('X', d * s))
        n = Parca(); T.ekle(n, r_kule()); q = r_demet(kip); T.ekle(q, r_takim('demet')); T.ekle(n, q, T.Matrix.Translation(R_YUK) @ T.don('Y', -9)); T.ekle(g, n, T.don('Z', 21, R_KULE, (0, .6, -.9)) @ T.don('X', -8, R_KULE)); T.temizle(g)
        k = O.Kurucu(ad + kip, ad + kip, [('SMOKE01', (10, 0, 9)), ('SMOKE02', (-9, 1, 7))]); A.ayikla(g, (), 20, .06); k.koy('GOVDE', g); k.yaz(); return
    k = O.Kurucu(ad + kip, ad + kip, R_KEMIK); k.koy('GOVDE', r_govde(kip)); k.koy('HOUSECOLOR01', r_takim('govde')); k.koy('TURRET', r_kule(), 'TURRET'); k.koy('DEMET', r_demet(kip), 'TURRETEL', dunya=False); k.koy('HOUSECOLOR02', r_takim('demet'), 'TURRETEL', dunya=False)
    for a, x, s in R_TEK: k.koy(a, r_tekerlek(s), a, dunya=False)
    for i in range(1, 5): k.koy(f'WEAPONA{i:02d}', roket_ucu(), f'WEAPONA{i:02d}', dunya=False)
    k.yaz()


def roket():
    """Uçan mermi; NWKasirga dokusunu kullanır."""
    O.ATLAS = kasirga_doku(''); p = Parca(); p.boru((-6, 0, 0), (3.6, 0, 0), .62, .62, 8, 'fuze', 'kara'); p.boru((3.6, 0, 0), (6.4, 0, 0), .62, .05, 8, 'serit'); p.boru((2.6, 0, 0), (3.0, 0, 0), .66, .66, 8, 'metal')
    for a in range(4):
        t = a * math.pi / 2 + .785; c, s = math.cos(t), math.sin(t); q = [(-3.8, .55 * c, .55 * s), (-6, .55 * c, .55 * s), (-6.3, 1.8 * c, 1.8 * s), (-5.2, 1.8 * c, 1.8 * s)]; p.yuz(q, 'metal'); p.yuz(q[::-1], 'metal')
    k = O.Kurucu('NWRoket', 'NWKasirga', [('EGZOZ', (-6, 0, 0))]); k.koy('GOVDE', p); k.yaz()


if __name__ == '__main__':
    A.basla()
    for kip in ('', '_D', '_E'): firtina(kip); kasirga(kip)
    roket()
