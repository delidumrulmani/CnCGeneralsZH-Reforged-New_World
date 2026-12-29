# Zero Hour - NewWorld: NWF14 (Tomcat sınıfı), NWF18 (Hornet sınıfı), NWYf (elmas kanatlı, V kuyruklu gizli avcı), NWHercules (M88 sınıfı kurtarma aracı).
# Gerçek araçların genel biçiminden kodla çizilir; marka, logo, birlik işareti yoktur. unite/, genel/ ve yerli/ortak2.py üstüne kurulur. Lisans: GPL-3.0-or-later.
# Kullanım: python -I uret_model.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü> [model ...]
import math, os, sys
_B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_B] + [os.path.join(_B, '..', k) for k in ('unite', 'genel', 'yerli')]
ISTENEN = sys.argv[3:]; sys.argv[3:] = []
import bpy
import uret_genel as G, uret_f16 as F
from ortak2 import O, A, Parca, Atlas, Vector, levha
A.BUTCE.update({'NWF14': (680, 450, 11), 'NWF18': (640, 450, 11), 'NWYf': (520, 450, 9), 'NWHercules': (850, 450, 13)})
elips, sekiz = O.elips, O.sekiz
X, YM, ZA = (-21.6, 21.6), (0, 14.6), (1.6, 14.0)


# ================================================================ jetlerin ortak kaplaması
def jet_doku(ad, hasar, ust, alt, koyu, ciz, acik, tohum, cizim, cam):
    at = Atlas(ust, tohum)
    at.ekle('ust', (0, 0, 512, 172), X, YM, ust); at.ekle('alt', (0, 172, 512, 270), X, YM, alt); at.ekle('yan', (0, 272, 512, 404), X, ZA, ust)
    for i, (k, r) in enumerate((('takim', (226, 226, 226)), ('metal', (96, 98, 100)), ('lastik', (38, 37, 36)), ('jant', (150, 152, 150)), ('nozul', (78, 73, 68)), ('kara', (18, 19, 21)), ('govdegri', alt), ('kapakic', (198, 200, 196)))):
        at.ekle(k, (i * 64, 408, i * 64 + 62, 456), renk=r)
    at.ekle('fuze', (0, 460, 190, 510), renk=(196, 198, 196)); at.ekle('alev', (194, 460, 340, 510), renk=(0, 0, 0)); at.ekle('kanatcik', (344, 460, 400, 510), renk=(160, 164, 166)); at.ekle('boya', (404, 460, 508, 510), renk=ust)
    for k in ('ust', 'yan'): at.leke(k, koyu, 9, 26, 58, .75, 5); at.leke(k, acik, 5, 16, 36, .35, 6)
    cizim(at, ciz, acik, koyu)
    (x0, x1, zt) = cam; kc, cer = (24, 34, 42), koyu           # kabin camı: üst ve yan izdüşümde
    at.cok('yan', [(x0, zt - 2.2), (x0 - 1.4, zt - 1.4), ((x0 + x1) / 2 + 1, zt + .2), ((x0 + x1) / 2 - 1, zt + .2), (x1, zt - .9), (x1, zt - 1.9), ((x0 + x1) / 2, zt - 2.1)], kc, cer, 1.3)
    at.cok('yan', [(x0 - 1.6, zt - 1.5), ((x0 + x1) / 2 + 1, zt - .3), ((x0 + x1) / 2, zt - .5), (x0 - 2.4, zt - 1.6)], (110, 140, 152))
    at.cok('ust', [(x0, 0), (x0 - 1.2, .7), ((x0 + x1) / 2, 1.05), (x1, .75), (x1, 0)], kc, cer, 1.3); at.cok('ust', [(x0 - 1.6, .1), (x0 - 2.6, .6), ((x0 + x1) / 2 + .6, .7), ((x0 + x1) / 2 + .4, .15)], (92, 122, 136))
    for t in (.42, .7): x = x0 + (x1 - x0) * t; at.hat('ust', [(x, 0), (x, 1.1)], cer, 2); at.hat('yan', [(x + .2, zt - 2.2), (x, zt + .3)], cer, 2)
    at.gecis('yan', .84, 1.08); at.hat('takim', [(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)], (176, 176, 176), 2)
    for i in range(8): at.hat('nozul', [(i / 8, 0), (i / 8, 1)], (44, 40, 38), 2)
    at.hat('nozul', [(0, .5), (1, .5)], (118, 108, 98), 2); at.daire('jant', .5, .5, .45, (92, 94, 94), (60, 60, 60), 1); at.daire('jant', .5, .5, .16, (200, 200, 196))
    at.kutu('fuze', .72, 0, .80, 1, (150, 128, 52)); at.kutu('fuze', .45, 0, .50, 1, (92, 84, 60)); at.kutu('fuze', .93, 0, 1, 1, (54, 58, 62)); at.kutu('metal', .1, .1, .9, .9, None, (70, 72, 74), 1)
    O.alev_ciz(at, 'alev'); at.bitir(os.path.join(A.CIKTI, 'Art', 'Textures', ad + '.tga'), hasar=hasar); return at


def halka(x, r, y, z, n=7): return [(x, y + r * math.cos(2 * math.pi * (i + .5) / n), z + r * math.sin(2 * math.pi * (i + .5) / n)) for i in range(n)]
def kabin(p, noktalar, zb): p.sar([[(x, w * math.cos(math.pi * i / 4), zb + (zt - zb) * math.sin(math.pi * i / 4)) for i in range(5)] for x, w, zt in noktalar], kapali=False)
def sac(g, q, karo): g.yuz(q, karo); g.yuz(q[::-1], karo)
def tank(g, x0, x1, y, z, r):
    f = math.pi / 6
    g.boru((x0 + 2.2, y, z), (x0, y, z), r, 0, 5, 'govdegri', faz=f); g.boru((x0 + 2.2, y, z), (x1 - 2.4, y, z), r, r, 5, 'govdegri', faz=f); g.boru((x1 - 2.4, y, z), (x1, y, z), r, 0, 5, 'govdegri', faz=f)


def kop(p, sinir, y2, xs=-11):
    """Sağ (-Y) kanat ucu kopar: sinir ötesindeki köşeler kırık hatta çekilir."""
    v = []
    for i, (x, y, z) in enumerate(p.v):
        if y < -sinir and x > xs and z < 7.5: f = (i * 37 % 11) / 11; v.append((x * .6 - 2.2 - .7 * f, -y2 - 1.1 * f, z * .5 + 2.9))
        else: v.append((x, y, z))
    p.v = v; f, u = [], []
    for a, b in zip(p.f, p.uv):
        q = [Vector(p.v[i]) for i in a]; n = sum(((q[i] - q[0]).cross(q[i + 1] - q[0]) for i in range(1, len(q) - 1)), Vector())
        if n.length > .02: f.append(a); u.append(b)
    p.f, p.uv = f, u


def yirtik(p, yerler):
    for x, y, z in yerler: q = [(x, y, z), (x - 2.4, y + .5, z + 1.0), (x - 2.0, y + 1.9, z + .7), (x - .2, y + 1.6, z - .1)]; p.yuz(q, 'metal'); p.yuz(q[::-1], 'kara')


def teker(on, arka):
    p = Parca(); (x, z), (ax, ay, az) = on, arka
    p.boru((x, 0, z), (x + .4, 0, .75), .17, .14, 5, 'metal'); O.teker(p, (x + .4, 0, .72), .72, .7, 5)
    for s in (1, -1):
        p.boru((ax, s * ay, az), (ax - .5, s * (ay + .9), 1.0), .22, .18, 5, 'metal'); O.teker(p, (ax - .5, s * (ay + 1.1), .95), .95, .65, 5)
        q = [(ax - 1.8, s * ay, az), (ax + 1.8, s * ay, az), (ax + 1.5, s * (ay + .9), az - 1.2), (ax - 1.6, s * (ay + .9), az - 1.2)]; p.yuz(q, 'kapakic'); p.yuz(q[::-1], 'kapakic')
    return p


def bant(kuyruk, kanat, sirt, hasar):
    """Takım rengi. kuyruk: (kok, uc, kalın, z0, z1) dikey kanat; kanat: (kok, uc, kalın, ya, yb); sirt: iki uç (x, w, z)."""
    p = Parca(); e = .06
    if kuyruk:
        kok, uc, (h0, h1), z0, z1 = kuyruk
        for s in (1, -1):
            if hasar and s < 0: continue
            for t in (1, -1):
                q = []
                for z, a in ((z0, .08), (z0, .92), (z1, .92), (z1, .08)):
                    f = (z - kok[3]) / (uc[3] - kok[3]); le, te, y = (kok[i] + (uc[i] - kok[i]) * f for i in (0, 1, 2)); q.append((le + (te - le) * a, s * y + t * ((h0 + (h1 - h0) * f) / 2 + e), z))
                p.yuz(G.dis(q, (q[0][0], q[0][1] - t * 5, q[0][2])), 'takim')
    if kanat:
        kok, uc, (h0, h1), ya, yb = kanat
        for s in (1, -1):
            if hasar and s < 0: continue
            for a0, a1 in ((.06, .35), (.35, .94)):
                q = []
                for y, a in ((ya, a0), (ya, a1), (yb, a1), (yb, a0)):
                    f = (y - kok[2]) / (uc[2] - kok[2]); le, te, z = (kok[i] + (uc[i] - kok[i]) * f for i in (0, 1, 3)); h = (h0 + (h1 - h0) * f) / 2 * (a / .35 if a <= .35 else (1 - a) / .65); q.append((le + (te - le) * a, s * y, z + h + e))
                p.yuz(G.dis(q, (q[0][0], q[0][1], -50)), 'takim')
    if sirt: (a, w, z), (b, v, y) = sirt; p.yuz([(a, -w, z), (a, w, z), (b, v, y), (b, -v, y)], 'takim')
    return p


def jet_yaz(ad, doku, govde, takim, dis_takimi, fuzeler, alevler, kem, tanklar=None, alev=(-7.5, 1.0), fz=6.4):
    O.ATLAS = doku; O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}
    kem = [(f'WEAPONA{i:02d}', y) for i, y in enumerate(fuzeler, 1)] + [(f'BURNERFX0{i}', y) for i, y in enumerate(alevler, 1)] + [(f'ENGINE0{i}', (y[0] - .6, y[1], y[2])) for i, y in enumerate(alevler, 1)] + kem
    k = O.Kurucu(ad, ad, kem, taban=-30); k.koy('GOVDE', govde()); k.koy('HOUSECOLOR01', takim()); k.koy('LANDINGGEAR', dis_takimi())
    if tanklar:
        k.koy('TANKUP01', tanklar())
        for i, (x, y, z) in enumerate(fuzeler, 1): p = Parca(); F.fuze(p, x, y, z, fz, .28, .8); k.koy(f'WEAPONA{i:02d}', p, f'WEAPONA{i:02d}')
    for i in range(1, len(alevler) + 1): k.koy(f'BURNERFX0{i}', O.alev_mesh(*alev), f'BURNERFX0{i}', dunya=False, mat=k.ates)
    k.yaz()


# ================================================================ F-14: iki ayrı motor yuvası, düz karın, geniş açılı kanat, çift dikey kuyruk
KN14, KU14 = (1.6, -4.8, 5.2, 6.0), (-5.6, -8.6, 14.3, 5.9)
DK14 = ((-9.2, -15.6, 3.2, 6.1), (-13.4, -16.8, 3.9, 12.0), (.42, .16))


def f14_ciz(at, c, acik, koyu):
    for a in ('ust', 'alt'):
        at.hat(a, [(KN14[0] - 4.6, 5.6), (KU14[0] - 1.9, 14.0)], c, 1.3); at.hat(a, [(KN14[0] - 1.2, 5.6), (KU14[0] - .6, 14.0)], c, 1)
        for y in (7, 9, 11, 13): at.hat(a, [(1.6 - (y - 5.2) * .79 - .9, y), (1.6 - (y - 5.2) * .79 - 3.8, y)], c, .7)
        for x in (17, 13.6, 4.4, 1, -3, -7, -11, -14.4): at.hat(a, [(x, 0), (x, 4.6 if x < 5 else 1.5)], c, .8)
        at.hat(a, [(8, 1.6), (-15, 1.6)], c, .8); at.hat(a, [(7, 4.6), (-14.6, 4.5)], c, .8); at.hat(a, [(-12.6, 4.8), (-16.4, 8.4)], c, .8)
        at.cok(a, [(9.4, 1.6), (2.2, 6.2), (1.4, 6.2), (8.2, 1.6)], acik)
    at.cok('ust', [(21.6, 0), (18.4, 0), (18.4, 3), (21.6, 3)], koyu); at.cok('yan', [(21.6, 2), (18.4, 2), (18.4, 9), (21.6, 9)], koyu)
    for x in (16.8, 12.8, 5, 1, -3, -7, -11): at.hat('yan', [(x, 3), (x, 6.6)], c, .8)
    at.hat('yan', [(18, 5.3), (-15, 5.3)], c, .7); at.hat('yan', [(-14.4, 6.6), (-15.6, 11.4)], c, 1.5); at.hat('yan', [(-10.6, 8.2), (-16, 8.2)], c, .7); at.cok('yan', [(-9.4, 6.1), (-13.4, 12), (-14, 12), (-10.4, 6.1)], acik)


def f14_govde(hasar):
    p = Parca(); p.sar([elips(*k, n=8, us=2.2) for k in ((21.3, 5.1, .05, .05, .05), (17.4, 5.25, .92, .85, .85), (12.4, 5.45, 1.38, 1.25, 1.35), (5.4, 5.55, 1.6, 1.35, 1.3), (-3, 5.5, 1.5, .95, .5))])
    kabin(p, ((15.4, .12, 6.3), (12.4, 1.0, 7.75), (9.4, 1.12, 8.35), (5.6, 1.0, 7.9), (-4, .6, 6.5)), 5.9)
    p.iz([(6.4, -2.2, 6.15), (6.4, 2.2, 6.15), (-12.4, 2.4, 6.1), (-12.4, -2.4, 6.1)], 'ust'); p.iz([(-12.4, -2.4, 6.1), (-12.4, 2.4, 6.1), (-17.6, 1.1, 5.5), (-17.6, -1.1, 5.5)], 'ust')
    p.iz([(4.4, 2.2, 4.7), (4.4, -2.2, 4.7), (-13, -2.4, 4.7), (-13, 2.4, 4.7)], 'alt'); p.iz([(-13, 2.4, 4.7), (-13, -2.4, 4.7), (-17.6, -1.1, 5.5), (-17.6, 1.1, 5.5)], 'alt')
    y = 3.35
    for s in (1, -1):
        h = lambda x, w, zb, zt, c, e=0: [(x + e * (z - zb), s * y + b, z) for x, b, z in sekiz(x, w, zb, zt, c)]
        p.sar([h(6.6, 1.35, 3.0, 6.0, .25, .35), h(1, 1.4, 3.05, 6.2, .5), h(-10, 1.42, 3.1, 6.15, .85)], uclar=('kara', False)); p.sar([h(-10, 1.42, 3.1, 6.15, .85), h(-14.6, 1.15, 3.5, 5.9, .72)])
        r = [(-14.6, s * y + 1.12 * math.cos(2 * math.pi * i / 7), 4.7 + 1.12 * math.sin(2 * math.pi * i / 7)) for i in range(7)]; q = [(-17.4, s * y + .86 * math.cos(2 * math.pi * i / 7), 4.7 + .86 * math.sin(2 * math.pi * i / 7)) for i in range(7)]
        p.sar([r, q], 'nozul'); p.kapak([(x + .2, b, z) for x, b, z in q][::-1], 'kara')
    def yari(g):
        g.kanat((9.6, -4.8, 1.5, 6.05), (1.7, -5.0, 6.2, 6.0), (.6, .5), kapat=False); g.kanat(KN14, KU14, (.5, .14))
        g.kanat((-12.2, -17.4, 4.3, 5.0), (-16.4, -19.6, 9.0, 4.8), (.36, .12), kapat=False); g.kanat(*DK14, 'yan', dikey=True)
        sac(g, [(-9.4, 4.0, 3.4), (-13.4, 4.0, 3.5), (-13.2, 4.7, 2.2), (-10.8, 4.7, 2.2)], 'govdegri')
        for a in (5.9,): sac(g, [(2.6, a, 5.8), (-3.0, a, 5.8), (-2.4, a, 4.6), (2.0, a, 4.6)], 'govdegri')
    p.simetrik(yari)
    if hasar: kop(p, 8.6, 8.2, -10.5); yirtik(p, ((2, -2.6, 6.3), (-6, 1.6, 6.3), (-9.5, -4.4, 6.0)))
    return p


FZ14 = [(-2.8, 5.9, 4.35), (-2.8, -5.9, 4.35), (-1.6, .95, 4.05), (-1.6, -.95, 4.05), (-8.6, 0, 4.05)]
def f14(hasar):
    ad = 'NWF14' + ('_D' if hasar else ''); at = jet_doku(ad, hasar, (138, 146, 152), (176, 182, 184), (104, 112, 120), (82, 90, 97), (166, 172, 176), 1414, f14_ciz, (15.4, 4.8, 8.2))
    def tk():
        p = Parca()
        for s in (1, -1): tank(p, -3.4, 6.2, s * 3.35, 2.35, .72)
        return p
    jet_yaz(ad, at, lambda: f14_govde(hasar), lambda: bant((*DK14, 9.2, 11.4), (KN14, KU14, (.5, .14), 11.2, 13.0), ((2.6, .5, 7.35), (-3.4, .4, 6.68)), hasar), lambda: teker((11.2, 4.2), (-4.2, 3.4, 3.2)), FZ14, [(-17.2, 3.35, 4.7), (-17.2, -3.35, 4.7)],
            [('WINGTIP01', (-7.6, 14.3, 5.9)), ('WINGTIP02', (-7.6, -14.3, 5.9)), ('SMOKE01', (-9, 0, 6.6)), ('SMOKE02', (-2, 1.6, 6.8)), ('SMOKE03', (-13, -3, 6.2)), ('FLARE01', (-17, 0, 5.2)), ('FLARE02', (-16, 1.4, 5)), ('FLARE03', (-16, -1.4, 5)), ('COCKPIT01', (9, 0, 7.8))], tk, (-7.0, .9))


# ================================================================ F-18: uzun kök uzantısı, kare kanat, dışa yatık çift kuyruk
KN18, KU18 = (2.4, -6.8, 1.9, 5.95), (-2.2, -6.7, 11.3, 5.85)
DK18 = ((-6.4, -12.6, 1.75, 6.6), (-11.0, -14.4, 4.3, 11.9), (.4, .15))


def f18_ciz(at, c, acik, koyu):
    for a in ('ust', 'alt'):
        at.hat(a, [(-4.9, 2.4), (-5.0, 11)], c, 1.4); at.hat(a, [(1.0, 2.4), (-3.2, 11)], c, 1.2)
        for y in (4.4, 7.4): at.hat(a, [(1.8 - (y - 1.9) * .49, y), (-6.8, y)], c, .9)
        for x in (17.2, 13.6, 3.6, 0, -4, -8.4, -12): at.hat(a, [(x, 0), (x, 2.2)], c, .8)
        at.hat(a, [(12, 1.3), (-15, 1.2)], c, .8); at.hat(a, [(-12, 2.2), (-16.6, 6.8)], c, .8); at.hat(a, [(10.6, 1.4), (4, 3.3)], c, .9)
    at.cok('ust', [(21.6, 0), (17.6, 0), (17.6, 3), (21.6, 3)], koyu); at.cok('yan', [(21.6, 2), (17.6, 2), (17.6, 9), (21.6, 9)], koyu)
    for x in (15.6, 11.8, 3.4, -.6, -4.6, -8.6, -12.2): at.hat('yan', [(x, 3), (x, 7)], c, .8)
    at.hat('yan', [(17, 5.4), (-15, 5.4)], c, .7); at.hat('yan', [(-11.6, 7), (-13.4, 11.6)], c, 1.5); at.hat('yan', [(-8, 8.6), (-13.6, 8.6)], c, .7); at.cok('yan', [(-6.6, 6.6), (-11, 11.9), (-11.7, 11.9), (-7.6, 6.6)], acik)


def f18_govde(hasar):
    p = Parca(); p.sar([elips(*k, n=8, us=2.2) for k in ((20.2, 5.0, .05, .05, .05), (16.4, 5.2, .9, .85, .85), (11.6, 5.45, 1.32, 1.2, 1.35), (4.6, 5.55, 1.6, 1.35, 1.45), (-5, 5.5, 2.05, 1.3, 1.5), (-13.6, 5.35, 1.95, 1.15, 1.15))])
    kabin(p, ((14.2, .12, 6.3), (11.4, 1.0, 7.8), (8.8, 1.1, 8.4), (5.2, .95, 7.7), (-9, .5, 6.75)), 5.9)
    for s in (1, -1):
        h = lambda x, w, zb, zt, c, y, e=0: [(x + e * (z - zb), s * y + b, z) for x, b, z in sekiz(x, w, zb, zt, c)]
        p.sar([h(3.0, .85, 3.3, 5.7, .25, 2.05, .3), h(-2, .95, 3.4, 5.8, .4, 1.9), h(-11, .7, 4.0, 5.6, .4, 1.4)], uclar=('kara', False))
        r = [(-13.6, s * .98 + .96 * math.cos(2 * math.pi * i / 7), 5.35 + 1.0 * math.sin(2 * math.pi * i / 7)) for i in range(7)]; q = [(-16.6, s * .98 + .74 * math.cos(2 * math.pi * i / 7), 5.3 + .74 * math.sin(2 * math.pi * i / 7)) for i in range(7)]
        p.sar([r, q], 'nozul'); p.kapak([(x + .2, b, z) for x, b, z in q][::-1], 'kara')
    def yari(g):
        ek = [(12.0, 1.2, 6.0), (6.6, 2.2, 6.1), (4.0, 3.5, 6.1), (1.6, 3.6, 6.05), (1.6, 1.3, 6.25)]; g.iz(ek[::-1], 'ust'); g.iz([(x, y, z - .18) for x, y, z in ek], 'alt')       # kök uzantısı
        g.kanat(KN18, KU18, (.55, .16)); g.kanat((-11.4, -16.4, 1.8, 5.2), (-16.2, -18.9, 7.7, 5.0), (.36, .12), kapat=False); g.kanat(*DK18, 'yan', dikey=True)
        for y in (5.3, 8.1): a = (y - 5.3) * .5; sac(g, [(.2 - a, y, 5.8), (-5.6, y, 5.8), (-5.0, y, 4.7), (-.6 - a, y, 4.7)], 'govdegri')
    p.simetrik(yari); F.fuze(p, -7.4, 11.55, 5.85, 6.6, .26)
    if not hasar: F.fuze(p, -7.4, -11.55, 5.85, 6.6, .26)
    if hasar: kop(p, 8.4, 7.4, -10.4); yirtik(p, ((1.4, -2.2, 6.6), (-6, 1.4, 6.6), (-9.8, -2.4, 6.4)))
    return p


FZ18 = [(-5.2, 5.3, 4.4), (-5.2, -5.3, 4.4), (-6.0, 8.1, 4.4), (-6.0, -8.1, 4.4), (-5.6, 0, 3.55)]
def f18(hasar):
    ad = 'NWF18' + ('_D' if hasar else ''); at = jet_doku(ad, hasar, (118, 130, 144), (164, 172, 180), (88, 100, 114), (68, 78, 90), (150, 160, 170), 1818, f18_ciz, (14.2, 4.6, 8.3))
    def tk():
        p = Parca()
        for s in (1, -1): tank(p, -7.0, 3.4, s * 3.3, 3.7, .78); sac(p, [(.6, s * 3.3, 5.8), (-4.6, s * 3.3, 5.8), (-4.2, s * 3.3, 4.3), (.2, s * 3.3, 4.3)], 'govdegri')
        return p
    jet_yaz(ad, at, lambda: f18_govde(hasar), lambda: bant((*DK18, 9.0, 11.3), (KN18, KU18, (.55, .16), 8.6, 10.4), ((2.6, .42, 7.45), (-6, .36, 6.98)), hasar), lambda: teker((10.2, 4.2), (-3.6, 1.9, 3.8)), FZ18, [(-16.4, .98, 5.3), (-16.4, -.98, 5.3)],
            [('WINGTIP01', (-7, 11.5, 5.85)), ('WINGTIP02', (-7, -11.5, 5.85)), ('SMOKE01', (-9, 0, 6.9)), ('SMOKE02', (-2, 1.6, 6.8)), ('SMOKE03', (-12, -1, 6.4)), ('FLARE01', (-15, 0, 4.2)), ('FLARE02', (-15, 1.6, 5)), ('FLARE03', (-15, -1.6, 5)), ('COCKPIT01', (8.6, 0, 7.8))], tk, (-7.0, .78))


# ================================================================ YF: elmas kanat, geniş V kuyruk, uzun yassı burun
KNY, KUY = (4.6, -12.8, 2.2, 5.0), (-4.2, -6.2, 12.9, 5.0)
DKY = ((-9.4, -16.8, 3.0, 5.6), (-15.6, -17.4, 8.4, 11.2), (.4, .14))


def yf_ciz(at, c, acik, koyu):
    for a in ('ust', 'alt'):
        at.hat(a, [(3.4, 2.4), (-4.4, 12.4)], c, 1.2); at.hat(a, [(-11.4, 2.6), (-5.6, 12.4)], c, 1.3); at.hat(a, [(-3.6, 2.4), (-4.4, 11)], c, .7); at.hat(a, [(-8.8, 6), (-1.0, 6)], c, .8)
        for x0 in (15.6, 5.4, -.6, -7): at.hat(a, [(x0, 0), (x0 - .8, .8), (x0, 1.6), (x0 - .8, 2.4)], c, .8)        # testere dişi panel ağızları
        at.hat(a, [(18, .7), (4, 2.0), (-13, 1.6)], c, .7)
    at.cok('ust', [(-11.4, 1.0), (-16.6, 1.4), (-16.6, 3.2), (-11.4, 3.4)], (40, 38, 36), c, 1)
    for i in range(6): at.hat('ust', [(-11.8 - i * .8, 1.2), (-11.8 - i * .8, 3.2)], (78, 70, 62), 1)
    for x in (14, 9, 2, -3, -8): at.hat('yan', [(x, 3), (x, 6.6)], c, .8)
    at.hat('yan', [(19, 5.0), (-16, 5.0)], c, .8); at.hat('yan', [(-11.4, 7), (-16.4, 7)], c, .8); at.hat('yan', [(-9.6, 5.8), (-15.6, 11.2)], acik, 1.4)


def yf_govde(hasar):
    p = Parca(); Z = 5.0; k = lambda x, w, u, d: [(x, w, Z), (x, w * .42, Z + u), (x, -w * .42, Z + u), (x, -w, Z), (x, -w * .5, Z - d), (x, w * .5, Z - d)]
    p.sar([k(21.4, .05, .04, .04), k(17, 1.05, .85, .6), (k(11.4, 1.6, 1.3, 1.05)), k(4.4, 2.5, 1.5, 1.3), k(-6, 3.2, 1.3, 1.35), k(-13, 3.4, .8, .9), k(-17.4, 1.6, .15, .15)])
    kabin(p, ((15.2, .1, 5.9), (12.4, .82, 7.0), (9.6, .95, 7.55), (6.0, .8, 7.1), (-4, .4, 6.2)), 5.6)
    for s in (1, -1):
        e = lambda x, w, t, y: [(x, s * y + w * math.cos(math.pi * i / 4), 5.3 + t * math.sin(math.pi * i / 4)) for i in range(5)]; p.sar([e(1.6, .5, .5, 2.4), e(-3, 1.15, 1.55, 2.5), e(-9, 1.2, 1.45, 2.4), e(-13.2, 1.0, .7, 2.2)], kapali=False)       # motor kamburu
        h = lambda x, w, zb, zt, c, y, e=0: [(x + e * (z - zb), s * y + b, z) for x, b, z in sekiz(x, w, zb, zt, c)]; p.sar([h(3.2, 1.05, 3.4, 4.9, .2, 2.7, .8), h(-8, 1.0, 3.7, 4.9, .3, 2.5)], uclar=('kara', False))
        p.yuz(G.dis([(-13.2, s * 1.2, 5.85), (-13.2, s * 3.1, 5.8), (-17.0, s * 2.6, 5.05), (-17.4, s * 1.2, 5.15)], (-15, s * 2, 0)), 'nozul')
        p.iz(G.dis([(-12.8, s * 2.4, 5.2), (-12.8, s * 4.4, 5.0), (-16.6, s * 3.4, 5.0), (-17.4, s * 1.2, 5.12)], (-14, s * 3, 0)), 'ust')
    def yari(g): g.kanat(KNY, KUY, (.62, .12)); g.kanat(*DKY, 'yan', dikey=True)
    p.simetrik(yari)
    if hasar: kop(p, 7.8, 7.6, -9.5); yirtik(p, ((1.4, -2.4, 6.2), (-5, 1.8, 6.6), (-7.6, -5.4, 5.2)))
    return p


def yf(hasar):
    ad = 'NWYf' + ('_D' if hasar else ''); at = jet_doku(ad, hasar, (62, 66, 74), (52, 56, 63), (50, 53, 60), (92, 98, 108), (76, 81, 90), 2323, yf_ciz, (15.2, 5.4, 7.5))
    jet_yaz(ad, at, lambda: yf_govde(hasar), lambda: bant((*DKY, 8.4, 10.6), None, ((2.2, .3, 7.0), (-3.6, .3, 6.36)), hasar), lambda: teker((10.4, 4.0), (-3.4, 2.2, 3.8)), [(1.2, .9, 3.3), (1.2, -.9, 3.3), (-2.2, .9, 3.3), (-2.2, -.9, 3.3)], [(-16.2, 2.0, 5.2), (-16.2, -2.0, 5.2)],
            [('WINGTIP01', (-5.8, 12.9, 5)), ('WINGTIP02', (-5.8, -12.9, 5)), ('SMOKE01', (-9, 0, 6.2)), ('SMOKE02', (-3, 2.4, 6.8)), ('SMOKE03', (-9, -2.4, 6.6)), ('FLARE01', (-16.6, 0, 4.8)), ('FLARE02', (-15.6, 1.6, 4.6)), ('FLARE03', (-15.6, -1.6, 4.6)), ('COCKPIT01', (9.6, 0, 7.1))], None, (-7.5, .8))


# ================================================================ M88 sınıfı kurtarma aracı: yüksek kapalı gövde, öne kalkan A-direk, ön bıçak
HER = dict(ana=(112, 110, 84), ciz=(56, 56, 42), namlu=(96, 94, 72), jant=(94, 93, 70), kamuflaj=(((132, 122, 90), 5), ((74, 78, 56), 5)), L=17.0, Y=8.0, Z=(1.2, 9.0), KX=(-13.5, 10.5), KY=6.6, KZ=(7.0, 13.4),
           W=5.2, D=7.7, PD=7.6, zs=4.6, yatik=.05, U=[(16.0, 4.6), (13.4, 7.4), (-15.2, 7.4)], B=[(14.2, 1.7), (-14.2, 1.7), (-15.6, 4.6)], tek=[10.4, 6.2, 2.0, -2.2, -6.4, -10.6], R=2.0, on_t=(13.4, 3.6, 1.6), ar_t=(-13.6, 3.6, 1.6))
DIREK, BICAK, KARE = (9.6, 0, 8.0), (14.6, 0, 4.2), 60


def her_doku(kip):
    S = HER; at = G.atlas(S, kip, 880); c = S['ciz']; a = tuple(min(255, int(k * 1.22)) for k in S['ana'])
    for x in (-12.4, -14.6): G.izgara(at, 'ust', x - .9, x + .9, .4, 6.0, 6, c)
    at.hat('ust', [(-15, 6.2), (13, 6.2)], c, 1); at.hat('yan', [(-16, 5.2), (15, 5.2)], c, 1.2); at.hat('yan', [(-15, 7.1), (13, 7.1)], a, .7)
    for x in (-11, -6.4, -1.8, 2.8, 7.4, 11.4): at.hat('yan', [(x, 5.2), (x, 7.4)], c, 1)
    for x in (-9.4, -5.4, 1.0, 5.0): at.kutu('ustk', x, 2.6, x + 3.0, 5.0, None, c, 1.2); at.daire('ustk', x + 1.5, 3.8, .3, c)
    at.hat('ustk', [(-13, 1.6), (9, 1.6)], c, 1); at.kutu('onk', .7, 10.0, 2.8, 11.4, (28, 44, 52), c, 1.2); at.kutu('onk', 3.6, 10.0, 5.2, 11.4, (28, 44, 52), c, 1.2)
    for x in (-11, -6, -1, 4): at.kutu('yank', x, 8.0, x + 3.8, 11.0, None, c, 1.2)
    at.kutu('yank', 5.4, 8.0, 8.0, 11.6, (S['ana'][0] - 14, S['ana'][1] - 14, S['ana'][2] - 12), c, 1.4); at.kutu('arka', .2, 3.2, 5.2, 7.0, None, c, 1.4)
    for i in range(8): at.cok('sandik', [(i / 8, 0), (i / 8 + .06, 0), (i / 8 + .125, 1), (i / 8 + .065, 1)], (188, 160, 52))                                          # sarı uyarı şeridi: bıçak ve direk ayağı
    return G.bit(at, 'NWHercules', kip)


def her_direk(kip):
    """Kemiğe göre: yatık hâl arkaya uzanır (x eksi)."""
    p = Parca(); B = 18.6
    for s in (1, -1):
        p.boru((0, s * 5.0, 0), (-B, s * 1.0, 1.4), .46, .38, 5, 'namlu'); p.boru((-.9, s * 5.0, -.5), (.9, s * 5.0, .3), .62, .62, 5, 'metal', 'metal', 'metal')
    p.boru((-6.2, 3.7, .45), (-6.2, -3.7, .45), .3, .3, 4, 'namlu'); p.boru((-12.6, 2.3, .95), (-12.6, -2.3, .95), .26, .26, 4, 'namlu')
    p.kut(-B - 1.0, -B + .4, -1.4, 1.4, .8, 2.0, 'sandik'); p.boru((-B - .2, -.5, 1.4), (-B - .2, .5, 1.4), .9, .9, 7, 'jant', 'jant', 'jant')
    return p


def her_kanca():
    """HALAT kemiği: direk ucunda; açılınca aşağı sarkar (kemik ters döner)."""
    p = Parca(); p.boru((0, 0, 0), (0, 0, -6.4), .12, .12, 3, 'metal'); p.kut(-.5, .5, -.4, .4, -7.6, -6.4, 'sandik'); p.boru((0, 0, -7.6), (.5, 0, -8.4), .22, .1, 4, 'metal'); return p


def her_bicak():
    """Kemiğe göre inik hâl: ağız yerde; toplanınca yukarı katlanır."""
    p = Parca(); U = [(2.6, -4.0), (1.7, -2.6), (1.6, -1.0), (2.1, .2)]
    for (xa, za), (xb, zb) in zip(U, U[1:]):
        q = [(xa, -7.4, za), (xa, 7.4, za), (xb, 7.4, zb), (xb, -7.4, zb)]; p.yuz(q, 'sandik' if za < -3 else 'boya'); p.yuz([(x - .3, y, z) for x, y, z in q][::-1], 'boya' if za > -3 else 'sandik')
    p.yuz([(1.8, -7.4, .2), (2.1, -7.4, .2), (2.1, 7.4, .2), (1.8, 7.4, .2)][::-1], 'metal')
    for s in (1, -1): p.kut(-1.0, 1.6, s * 4.4, s * 5.2, -.9, 0, 'metal')
    return p


def anahtarla(k, donus):
    """donus: {kemik: (eksen, 0. kare derecesi, son kare derecesi)}; yumuşak giriş-çıkış."""
    bpy.context.scene.frame_end = KARE
    for ad, (e, a0, a1) in donus.items():
        b = k.rig.pose.bones[ad]; b.rotation_mode = 'QUATERNION'
        for i in range(KARE + 1):
            t = i / KARE; t = t * t * (3 - 2 * t); a = math.radians(a0 + (a1 - a0) * t) / 2; b.rotation_quaternion = (math.cos(a), *(math.sin(a) * c for c in e)); b.keyframe_insert('rotation_quaternion', frame=i)
    k.rig.animation_data.action.name = k.ad


def hercules(kip):
    S = HER; O.ATLAS = her_doku(kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; g = G.govde(S, kip); ad = 'NWHercules' + kip
    G.prizma(g, [(9.4, 5.2, 7.4), (8.2, 6.2, 7.4), (-10.6, 6.2, 7.4), (-11.8, 5.4, 7.4)], [(7.4, 4.2, 12.0), (6.4, 4.9, 12.2), (-9.6, 4.9, 12.0), (-10.8, 4.4, 11.6)])                  # mürettebat kabini
    g.boru((1.6, 1.4, 12.1), (1.6, 1.4, 13.0), 1.4, 1.3, 7, 'metal', None, 'jant'); g.boru((-4.6, -2.0, 12.0), (-4.6, -2.0, 12.4), 1.2, 1.1, 6, 'metal', None, 'jant')
    for s in (1, -1):
        g.kut(-9.8, -3.0, s * 6.0, s * 7.5, 7.4, 9.0, 'boya', alt=False); g.kut(13.0, 14.0, s * 5.4, s * 6.5, 6.6, 7.7, 'metal', alt=False)
        if kip != '_E': g.boru((-14.6, s * 3.4, 7.4), (-14.6, s * 3.4, 9.6), .5, .5, 5, 'kafes', None, 'kara')
    g.kut(9.4, 12.4, -2.0, 2.0, 7.4, 8.4, 'boya', alt=False)     # vinç kasası
    if not kip: g.boru((1.6, 1.4, 13.6), (4.8, 1.4, 13.7), .15, .11, 4, 'metal', 'metal'); g.kut(1.2, 1.8, 1.1, 1.7, 13.0, 13.8, 'metal'); G.anten(g, -8.6, -3.6, 11.9, 6)
    else: levha(g, [(-4.0, -4.6, 11.8), (-7.0, -4.8, 11.8), (-7.4, -2.8, 13.2), (-4.4, -2.6, 13.0)])
    y = lambda z: G.w_(S, z) + .06; tg = G.iki(-14.0, -10.6, 5.4, 7.0, y(5.4), y(7.0)) + G.iki(8.6, 11.8, 5.4, 7.0, y(5.4), y(7.0)) + [[(-7.4, -4.4, 12.1), (-7.4, 4.4, 12.1), (-9.2, 4.4, 12.08), (-9.2, -4.4, 12.08)]]
    P = G.palet(S, 1), G.palet(S, -1)
    if kip == '_E':
        T = G.T; T.ekle(g, G.takim(tg)); T.ekle(g, her_direk(kip), T.Matrix.Translation(DIREK) @ T.don('Z', 10) @ T.don('Y', 16)); T.ekle(g, her_bicak(), T.Matrix.Translation(BICAK) @ T.don('X', 5) @ T.don('Y', -30)); T.temizle(g)
        k = O.Kurucu(ad, ad, [('SMOKE01', (0, 0, 10)), ('SMOKE02', (-8, 2, 9))]); A.ayikla(g, (P[0],), 20, .06); k.koy('GOVDE', g, engel=(P[0],)); k.koy('TREADSL01', P[0], mat=k.palet); k.yaz(); return
    ucu = (DIREK[0] - 18.8, 0, DIREK[2] + 1.4)
    k = O.Kurucu(ad, ad, [('DIREK', DIREK), ('HALAT', ucu, 'DIREK'), ('BICAK', BICAK), ('KAYNAK01', (17, 3, 5)), ('KAYNAK02', (15, -4, 6)), ('SMOKE01', (-9, 1.5, 9)), ('SMOKE02', (6, 1, 12)), ('SMOKE03', (-3, -1.5, 12)), ('MUZZLE01', (17, 0, 4))])
    k.koy('GOVDE', g, engel=P); k.koy('HOUSECOLOR01', G.takim(tg)); k.koy('TREADSL01', P[0], mat=k.palet, engel=(g,)); k.koy('TREADSR01', P[1], mat=k.palet, engel=(g,))
    k.koy('DIREK', her_direk(kip), 'DIREK', dunya=False, taban=-60); k.koy('BICAK', her_bicak(), 'BICAK', dunya=False, taban=-60)
    q = her_kanca()
    k.koy('HALAT', q, 'HALAT', dunya=False, taban=-60)
    # direk yatık (arkaya) -> 112 derece öne; halat dünya dikini korur; bıçak kalkık -> yerde
    anahtarla(k, {'DIREK': ((0, 1, 0), 17, 122), 'HALAT': ((0, 1, 0), 70, -122), 'BICAK': ((0, 1, 0), -112, 0)}); k.yaz('HAM')


if __name__ == '__main__':
    A.basla()
    for ad, f, kipler in (('NWF14', f14, (False, True)), ('NWF18', f18, (False, True)), ('NWYf', yf, (False, True)), ('NWHercules', hercules, ('', '_D', '_E'))):
        if ISTENEN and ad not in ISTENEN: continue
        for kip in kipler: f(kip)
