# Zero Hour - NewWorld: NWAkinci: iki pervaneli, yüksek kanatlı ağır insansız uçak (Akıncı Taarruzu gücünün taşıyıcısı). Kodla sıfırdan; logo yok.
# Kullanım: python -I uret_akinci.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü>      Lisans: GPL-3.0-or-later.
import math, os, sys
_B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_B, os.path.join(_B, '..', 'yerli'), os.path.join(_B, '..', 'unite')]
import ortak2 as T
import ortak as O
from ortak import A, Parca, Atlas, elips
import butce

ANA, KOYU, CIZ, ALT = (150, 156, 160), (112, 118, 124), (86, 92, 98), (176, 180, 184)
KN = 24.0; MY = 6.6                                            # yarı kanat açıklığı, motor ekseni


def doku():
    at = Atlas(ANA, 2020); u = (-15, 14)
    at.ekle('ust', (0, 0, 512, 200), u, (0, KN + .3), ANA); at.ekle('alt', (0, 202, 512, 302), u, (0, KN + .3), ALT); at.ekle('yan', (0, 304, 512, 400), u, (2.4, 13.0), ANA)
    T.karolar(at, (('takim', (226, 226, 226)), ('metal', (92, 95, 98)), ('lastik', (38, 37, 36)), ('jant', (150, 152, 150)), ('kara', (20, 21, 23)), ('cam', (26, 34, 42)), ('fuze', (108, 112, 96)), ('govdegri', KOYU), ('pal', (44, 44, 46)), ('bayrak', (200, 16, 30))), 0, 404)
    for k in ('ust', 'yan'): at.leke(k, KOYU, 7, 16, 40, .5, 6)
    for k, c in (('ust', CIZ), ('alt', (138, 144, 148))):
        at.hat(k, [(-1.2, 2), (-.9, 23.6)], c, 1.1)
        for y in (3, 9, 12.4, 16, 20): at.hat(k, [(3.0 - y * .06, y), (-2.4 + y * .02, y)], c, .8)
        for x in (10, 6.4, 3, -3.4, -7.6): at.hat(k, [(x, 0), (x, 2.0)], c, .8)
    for x in (10, 6.4, 3, -3.4, -7.6): at.hat('yan', [(x, 3), (x, 8.4)], CIZ, .8)
    at.hat('yan', [(12.4, 5.5), (-12, 5.8)], CIZ, .7); at.kutu('yan', -1.5, 3.7, 3.4, 4.6, None, CIZ, .9); at.gecis('yan', .82, 1.06); T.sus(at); at.kutu('pal', 0, .88, 1, 1, (206, 170, 50)); at.kutu('fuze', .3, 0, .38, 1, (206, 170, 50))
    T.bitir(at, 'NWAkinci', ''); return at


def govde():
    p = Parca(); p.sar([elips(*k, n=8, us=2.3) for k in ((13.2, 5.6, .3, .3, .25), (11.6, 5.7, 1.2, 1.2, .95), (8.0, 5.9, 1.75, 1.75, 1.55), (-3.0, 6.0, 1.8, 1.7, 1.6), (-9.0, 6.2, 1.15, 1.1, .9), (-14.0, 6.4, .4, .4, .35))], uclar=('govdegri', 'kara'))
    p.boru((9.0, 0, 4.4), (9.0, 0, 3.2), .95, .75, 7, 'metal', None, 'cam')
    def yari(g):
        g.kanat((3.2, -2.4, 1.2, 7.3), (2.6, -2.2, MY, 7.7), (.75, .6)); g.kanat((2.6, -2.2, MY, 7.7), (.9, -1.0, KN, 9.0), (.6, .18))
        g.sar([[(x, MY + a, z) for _, a, z in O.sekiz(0, w, zb, zt, .25)] for x, w, zb, zt in ((6.0, .45, 6.8, 7.7), (4.6, .85, 6.2, 8.2), (-1.8, .75, 6.4, 8.1), (-3.8, .3, 7.2, 7.8))], duz=True, uclar=('kara', 'kara'))        # motor kaportası
        g.kanat((-10.6, -13.8, .4, 6.8), (-12.4, -14.6, 4.6, 12.2), (.4, .2), 'yan')                                                                                                     # V kuyruk
        for y in (3.2, 10.6, 13.6): g.boru((-1.4, y, 6.3 + y * .05), (2.6, y, 6.3 + y * .05), .42, .42, 6, 'fuze', 'kara', 'kara'); g.kut(-.2, 1.2, y - .1, y + .1, 6.6 + y * .05, 7.5 + y * .07, 'metal', alt=False)
    p.simetrik(yari)
    for s in (1, -1):
        q = [(x, s * (.55 + 4.05 * g + .1), 6.8 + 5.4 * g + .16) for x, g in ((-11.0, .06), (-13.6, .06), (-13.9, .3), (-11.6, .3))]; uv = ((1, 0), (0, 0), (0, 1), (1, 1)) if s < 0 else ((0, 0), (1, 0), (1, 1), (0, 1)); p.yuz(q if s > 0 else q[::-1], 'bayrak', uv if s > 0 else uv[::-1])
    return p


def takim():
    p = Parca()
    for s in (1, -1):
        r = []
        for y, t in ((17.4, .08), (17.4, .9), (20.8, .9), (20.8, .08)):
            g = (y - MY) / (KN - MY); le, te = 2.6 - 1.7 * g, -2.2 + 1.2 * g; r.append((le + (te - le) * t, s * y, 7.7 + 1.3 * g + .34 - .16 * g))
        p.yuz(r if s < 0 else r[::-1], 'takim')
        q = [(x, s * (.4 + 4.2 * g + .14), 6.8 + 5.4 * g + .12) for x, g in ((-11.8, .4), (-14.0, .4), (-14.3, .72), (-12.4, .72))]; p.yuz(q if s > 0 else q[::-1], 'takim')
    return p


def pervane():
    p = Parca(); p.boru((-.1, 0, 0), (.8, 0, 0), .42, .06, 6, 'metal')
    for i in range(3):
        a = i * 2 * math.pi / 3; c, s = math.cos(a), math.sin(a); q = [(-.05, .26, .3), (.1, -.26, .3), (.06, -.16, 3.1), (-.02, .16, 3.1)]; q = [(x, y * c - z * s, y * s + z * c) for x, y, z in q]; p.yuz(q, 'pal'); p.yuz(q[::-1], 'pal')
    return p


if __name__ == '__main__':
    A.basla(); ad = 'NWAkinci'; O.ATLAS = doku(); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}
    k = O.Kurucu(ad, ad, [('PROPELLER01', (6.05, MY, 7.25)), ('PROPELLER02', (6.05, -MY, 7.25)), ('WEAPONA01', (0, 0, 4.2)), ('ENGINE01', (-3.8, MY, 7.5)), ('ENGINE02', (-3.8, -MY, 7.5)), ('SMOKE01', (-3, 0, 7.7)), ('SMOKE02', (2, 1, 7.6))], taban=-60)
    k.koy('GOVDE', govde()); k.koy('HOUSECOLOR01', takim())
    for i in (1, 2): k.koy(f'PROPELLER0{i}', pervane(), f'PROPELLER0{i}', dunya=False)
    k.dondur({'PROPELLER01': ((1, 0, 0), 36), 'PROPELLER02': ((1, 0, 0), -36)}, 60); k.yaz('HAM')
