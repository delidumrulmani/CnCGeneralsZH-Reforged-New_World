# Zero Hour - NewWorld: NWTayfunUs (+_D hasarlı, _E yıkık): Tayfun Füze Üssü. Beton alan, üç kemerli araç sığınağı, komuta sığınağı, dönen radar direği. Kodla sıfırdan; logo yok.
# Kullanım: python -I uret_us.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü>      Lisans: GPL-3.0-or-later.
import math, os, sys
_B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_B, os.path.join(_B, '..', 'yerli'), os.path.join(_B, '..', 'unite')]
import ortak2 as T
import ortak as O
from ortak import A, Parca, Atlas
from ortak2 import levha
import butce

BET, KOYU, CIZ, YES = (142, 138, 126), (104, 102, 94), (74, 72, 66), (92, 100, 70)
SIG = (-28.0, 0.0, 28.0); SX = (-50.0, -8.0); SR = 11.0        # sığınak eksenleri (y), x aralığı, yarıçap


def doku(ad, kip):
    at = Atlas(BET, 3030 + len(kip)); at.ekle('ust', (0, 0, 300, 246), (-56, 56), (0, 46), BET); at.ekle('yan', (0, 248, 300, 330), (-56, 56), (0, 24), BET); at.ekle('alt', (0, 332, 60, 350), (-56, 56), (0, 46), KOYU)
    at.ekle('kemer', (304, 0, 510, 120), renk=(122, 126, 104)); at.ekle('kapi', (304, 122, 510, 230), renk=(78, 86, 62)); at.ekle('duvar', (304, 232, 510, 300), renk=(150, 146, 134)); at.ekle('uyari', (304, 302, 510, 326), renk=(200, 160, 46))
    T.karolar(at, (('takim', (228, 228, 228)), ('metal', (74, 76, 72)), ('kara', (16, 16, 15)), ('cam', (28, 44, 52)), ('sandik', YES), ('kafes', (34, 34, 28)), ('boya', YES), ('bayrak', (200, 16, 30)), ('isik', (240, 232, 190))), 0, 354, 54, 48)
    # zemin: derz, yol, park çizgileri
    at.leke('ust', KOYU, 16, 8, 24, .45, 5)
    for x in range(-54, 56, 12): at.hat('ust', [(x, 0), (x, 46)], CIZ, .8)
    for y in range(2, 46, 11): at.hat('ust', [(-56, y), (56, y)], CIZ, .8)
    at.kutu('ust', -6, 0, 56, 9, (112, 110, 102)); at.hat('ust', [(-6, 9), (56, 9)], (206, 170, 60), 2); at.kutu('ust', -6, 19, 30, 37, (118, 115, 106)); at.hat('ust', [(-6, 19), (30, 19), (30, 37), (-6, 37)], (206, 170, 60), 1.6)
    for x in range(2, 54, 8): at.hat('ust', [(x, .5), (x + 4, .5)], (222, 218, 200), 1.6)
    at.leke('ust', (48, 46, 42), 9, 5, 12, .5, 3)
    for x in range(-54, 56, 9): at.hat('yan', [(x, 0), (x, 24)], CIZ, .8)
    at.hat('yan', [(-56, 8), (56, 8)], CIZ, .8); at.gecis('yan', .72, 1.05)
    at.leke('kemer', KOYU, 7, 14, 34, .8, 2); at.leke('kemer', (134, 116, 84), 5, 10, 24, .8, 2)
    for i in range(9): at.hat('kemer', [(i / 8, 0), (i / 8, 1)], (84, 86, 72), 1.4)
    for i in range(8): at.hat('kapi', [(i / 7, 0), (i / 7, 1)], (52, 58, 42), 2)
    at.kutu('kapi', .02, .0, .98, .1, (200, 160, 46)); at.hat('kapi', [(.5, 0), (.5, 1)], (30, 32, 24), 4); at.gecis('kapi', .7, 1.05)
    at.kutu('duvar', .06, .1, .3, .72, (62, 66, 58), CIZ, 1.4); [at.kutu('duvar', x, .5, x + .12, .74, (28, 44, 52), CIZ, 1.2) for x in (.4, .58, .76)]; at.gecis('duvar', .76, 1.05)
    for i in range(11): at.cok('uyari', [(i / 10, 0), (i / 10 + .05, 0), (i / 10 + .0, 1), (i / 10 - .05, 1)], (28, 28, 26))
    at.kutu('sandik', .04, .06, .96, .94, None, CIZ, 1.2)
    for i in range(12): at.hat('kafes', [(i / 11, 0), (i / 11, 1)], (112, 114, 96), 1.4)
    at.hat('kafes', [(0, .33), (1, .33)], (112, 114, 96), 1.2); at.hat('kafes', [(0, .66), (1, .66)], (112, 114, 96), 1.2); T.sus(at); T.bitir(at, ad, kip if kip != '_E' else '_D'); return at


def siginak(p, y, kip, acik):
    """Toprak dolgulu kemer: ön yüzde sürgülü kapı; yıkıkta çökmüş."""
    n = 7; x0, x1 = SX; r = SR; cok = kip == '_E' and y != 0; f = .45 if cok else 1
    h = lambda x: [(x, y - r * math.cos(math.pi * i / n), .6 + (r * 1.12 * math.sin(math.pi * i / n)) * (f if 2 <= i <= 5 else (1 + f) / 2)) for i in range(n + 1)]
    a, b = h(x1), h(x0)
    for i in range(n): p.yuz([a[i], a[i + 1], b[i + 1], b[i]], 'kemer', ((1, i / n), (1, (i + 1) / n), (0, (i + 1) / n), (0, i / n)))
    p.yuz(b, 'kemer', [((c[1] - y) / (2 * r) + .5, c[2] / 14) for c in b])
    e = 1.6; dis = [(x1 + .8, y + (c[1] - y) * 1.12, c[2] * 1.1 - .06) for c in a]                    # beton alınlık
    for i in range(n): p.yuz([(x1 + .8, *a[i][1:]), dis[i], dis[i + 1], (x1 + .8, *a[i + 1][1:])], 'duvar', ((0, .75), (.05, 1), (.1, 1), (.1, .75))); p.yuz([dis[i], (x1 - e, *dis[i][1:]), (x1 - e, *dis[i + 1][1:]), dis[i + 1]], 'uyari', ((i / n, 0), (i / n, 1), ((i + 1) / n, 1), ((i + 1) / n, 0)))
    q = [(x1 + .3, c[1], c[2]) for c in a[::-1]]
    if acik: p.yuz(q, 'kara', [(.5, .5)] * len(q))
    else: p.yuz(q, 'kapi', [((c[1] - y) / (2 * r) + .5, max(0, (c[2] - .6) / (r * 1.15 * max(f, .5)))) for c in q])


def direk(p, x, y, boy, en=1.0):
    for a in range(3):
        t = a * 2.094; p.boru((x + en * math.cos(t), y + en * math.sin(t), .6), (x + .3 * math.cos(t), y + .3 * math.sin(t), boy), .22, .16, 3, 'metal')


def govde(kip):
    p = Parca(); p.iz([(-55, -45, .6), (55, -45, .6), (55, 45, .6), (-55, 45, .6)], 'ust')
    for s in (1, -1): q = [(-55, s * 45, 0), (55, s * 45, 0), (55, s * 45, .6), (-55, s * 45, .6)]; p.iz(q if s < 0 else q[::-1], 'yan')
    p.yuz([(55, -45, 0), (55, 45, 0), (55, 45, .6), (55, -45, .6)], 'uyari'); p.yuz([(-55, 45, 0), (-55, -45, 0), (-55, -45, .6), (-55, 45, .6)], 'uyari')
    for i, y in enumerate(SIG): siginak(p, y, kip, i == 1)
    # sığınaklar arası beton duvar ve kum torbası
    for y in (-14, 14): p.kut(-44, -10, y - 1.6, y + 1.6, .6, 6.0, alt=False)
    # komuta sığınağı (sağ ön): pahlı kütle, gözlem penceresi
    K = [(28, -40), (50, -40), (50, -20), (28, -20)]; ust = [(31, -37.5), (47, -37.5), (47, -22.5), (31, -22.5)]; zt = 11.5 if kip != '_E' else 7.0
    for i in range(4):
        j = (i + 1) % 4; p.yuz([(*K[i], .6), (*K[j], .6), (*ust[j], zt), (*ust[i], zt)], 'duvar')
    p.iz([(*c, zt) for c in ust], 'ust')
    if kip != '_E':
        p.kut(34, 44, -34, -26, 11.5, 14.5, 'duvar', alt=False); p.yuz([(44.05, -33, 12.2), (44.05, -27, 12.2), (44.05, -27, 13.9), (44.05, -33, 13.9)], 'cam'); p.boru((33, -24.5, 11.5), (33, -24.5, 23), .3, .12, 4, 'metal')
        q = [(50.4 - 1.2, -32, 3.0), (50.4 - 1.2, -26, 3.0), (49.6 - 1.6, -26, 7.0), (49.6 - 1.6, -32, 7.0)]; p.yuz(q, 'bayrak', ((0, 0), (1, 0), (1, 1), (0, 1)))
    # jeneratör, yakıt tankı, füze sandıkları (sol ön)
    p.kut(32, 42, 22, 28, .6, 5.4, 'sandik', alt=False); p.kut(34, 40, 28.02, 28.4, 1.4, 4.4, 'kafes', alt=False)
    if kip != '_E':
        for z, y in ((2.4, 34.0), (2.4, 38.0), (5.6, 36.0)): p.boru((26, y, z), (46, y, z), 1.75, 1.75, 7, 'boya', 'metal', 'metal')
    else:
        p.boru((26, 34, 2.0), (40, 38, 2.0), 1.75, 1.75, 7, 'boya', 'metal', 'kara'); levha(p, [(8, -30, .8), (18, -24, .8), (16, -18, 5.0), (7, -23, 6.0)], 'kemer'); levha(p, [(-20, 9, 10), (-9, 12, 8), (-8, 18, .8), (-20, 18, .8)], 'kemer'); levha(p, [(-34, -14, 9), (-24, -18, .8), (-14, -14, .8), (-22, -8, 11)], 'duvar')
        for x, y, r in ((6, 26, 4), (22, -8, 3), (-4, -12, 3.4)): p.boru((x, y, .5), (x, y, 2.4), r, r * .35, 6, 'duvar', None, 'kara')
    # koruma duvarları ve ışık direkleri
    for x0, x1, y0, y1 in ((-55, -52.5, -45, 45), (-52.5, 20, 42.8, 45), (-52.5, 20, -45, -42.8)):
        if kip == '_E' and y1 == 45 and x1 == 20: x1 = -20
        p.kut(x0, x1, y0, y1, .6, 5.2, alt=False)
    if kip != '_E':
        for x, y in ((22, 43.6), (22, -43.6)): p.boru((x, y, .6), (x, y, 17), .4, .28, 4, 'metal'); p.kut(x - .8, x + 1.4, y - 2, y + 2, 16.6, 17.8, 'metal', alt=False); p.yuz([(x + 1.42, y - 1.8, 16.7), (x + 1.42, y + 1.8, 16.7), (x + 1.42, y + 1.8, 17.7), (x + 1.42, y - 1.8, 17.7)], 'isik')
        direk(p, 12, 36, 18.5, 2.2)
    if kip == '_D':
        levha(p, [(-20, -32, 12.6), (-28, -30, 12.7), (-30, -24, 14.6), (-21, -25, 15.0)], 'kemer'); levha(p, [(36, -36, 11.7), (44, -36, 11.7), (45, -39, 14), (37, -39.5, 13.6)], 'duvar'); levha(p, [(-22, 4, 12.6), (-30, 5, 12.6), (-31, 9, 14.8), (-23, 9, 14.2)], 'kemer')
    return p


def radar():
    p = Parca(); p.boru((0, 0, -.6), (0, 0, .8), .8, .7, 6, 'metal'); p.kut(-.6, .6, -5.2, 5.2, .8, 4.8, 'boya'); p.yuz([(.62, -5, 1.0), (.62, 5, 1.0), (.62, 5, 4.6), (.62, -5, 4.6)], 'kafes'); return p


def takim(kip):
    p = Parca()
    for i, y in enumerate(SIG):                                # sığınak alınlığı üstünde ve sırtında bant
        if kip == '_E' and y != 0: continue
        n = 7; r = SR + .12; c = [(y - r * math.cos(math.pi * k / n), .6 + r * 1.12 * math.sin(math.pi * k / n)) for k in range(n + 1)]
        for k in range(1, n - 1): p.yuz([(-20, *c[k]), (-20, *c[k + 1]), (-26, *c[k + 1]), (-26, *c[k])], 'takim')
    if kip != '_E': p.yuz([(33, -36.5, 11.56), (45, -36.5, 11.56), (45, -34.6, 11.56), (33, -34.6, 11.56)], 'takim')
    for y in (43.9, -43.9): p.yuz([(18 if kip != '_E' or y < 0 else -22, y - .9, 5.26), (18 if kip != '_E' or y < 0 else -22, y + .9, 5.26), (-50, y + .9, 5.26), (-50, y - .9, 5.26)], 'takim')
    return p


def us(kip):
    ad = 'NWTayfunUs'; O.ATLAS = doku(ad, kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}
    kem = [('SMOKE01', (-28, -28, 12)), ('SMOKE02', (38, -30, 12)), ('FIRE01', (-20, 26, 10)), ('FIRE02', (30, 25, 6)), ('EXITSTART', (0, 0, .6)), ('EXITEND', (75, 0, 0))] + ([('RADAR', (12, 36, 19.2))] if kip != '_E' else [])
    k = O.Kurucu(ad + kip, ad + ('_D' if kip else ''), kem, taban=20); k.koy('GOVDE', govde(kip)); k.koy('HOUSECOLOR01', takim(kip))
    if kip == '_E': k.yaz(); return
    k.koy('RADAR', radar(), 'RADAR', dunya=False); k.dondur({'RADAR': ((0, 0, 1), 3)}, 120); k.yaz('HAM')


if __name__ == '__main__':
    A.basla(); [us(k) for k in ('', '_E', '_D')]
