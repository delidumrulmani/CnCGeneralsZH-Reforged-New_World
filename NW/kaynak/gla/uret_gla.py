# Zero Hour - NewWorld: GLA araçları. NWStinger (Technical Stinger): açık kasalı kamyonet, kasada omzunda Stinger taşıyan iki sabit asker.
# Kodla sıfırdan çizilir; marka, yazı, bayrak yok. Oyunun Technical modelindeki tek nişancı yeri iki askeri taşımadığı için model bizimdir.
# Kullanım: python -I uret_gla.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü>      Lisans: GPL-3.0-or-later.
import math, os, sys
_B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_B, os.path.join(_B, '..', 'unite'), os.path.join(_B, '..', 'yerli')]
import ortak2 as T
from ortak2 import O, A, Parca, Atlas, Vector, levha
AD = 'NWStinger'; A.BUTCE[AD] = (650, 450, 13)
ANA, CIZ, PAS = (168, 146, 104), (84, 70, 48), (112, 62, 36); CAM = (30, 42, 48)
W, ZB, ZK, ZT = 4.9, 2.6, 7.3, 11.0                            # yarı genişlik, taban, kaput/kasa üstü, tavan
XB, XK, XC, XA0, XA = 12.6, 6.4, 4.6, -.6, -12.4               # burun, ön cam altı, tavan önü, kabin arkası, kasa arkası
R, YT, XO, XR = 2.35, 4.55, 8.6, -8.0                          # teker yarıçapı, yanal yer, ön/arka dingil
KULE = (-6.4, 0, 4.6); TUP = [(3.4, 2.3), (3.4, -2.3)]; ZTUP = 12.6; UCX = 4.6


def doku(kip):
    at = Atlas(ANA, 811 + len(kip)); u = (-13.2, 13.2); c = CIZ
    at.ekle('yan', (0, 0, 512, 170), u, (2.2, 11.2), ANA); at.ekle('ust', (0, 172, 400, 262), u, (0, 5.4), ANA)
    at.ekle('on', (404, 172, 510, 266), (0, 5.4), (2.2, 11.2), ANA); at.ekle('arka', (404, 268, 510, 362), (0, 5.4), (2.2, 11.2), ANA); at.ekle('alt', (0, 264, 200, 300), u, (0, 5.4), (44, 40, 34))
    T.karolar(at, (('takim', (228, 228, 228)), ('metal', (66, 62, 56)), ('jant', (120, 104, 76)), ('lastik', (38, 36, 34)), ('boya', ANA), ('cam', CAM), ('kara', (16, 15, 14)),
                   ('kasa', (96, 84, 62)), ('ten', (164, 118, 84)), ('gomlek', (112, 104, 74)), ('pantolon', (74, 66, 50)), ('sarik', (176, 160, 128)), ('tup', (72, 84, 54)), ('sandik', (92, 78, 50))), 0, 366, 48, 46)
    for k in ('yan', 'ust', 'on', 'arka'): at.leke(k, (186, 166, 124), 7, 14, 30, .7, 4); at.leke(k, PAS, 9, 3, 9, .75, 1.2)     # solmuş boya, pas
    # yan: iki kapı, cam, kasa kaburgaları, çamurluk ağzı
    at.kutu('yan', -.3, 3.1, 5.6, 7.3, None, c, 1.3); at.cok('yan', [(-.1, 7.6), (5.6, 7.6), (4.4, 10.3), (-.1, 10.3)], CAM, c, 1.2); at.cok('yan', [(1.4, 7.7), (2.2, 7.7), (2.6, 10.1), (1.8, 10.1)], (90, 116, 122)); at.hat('yan', [(2.5, 7.6), (2.5, 10.3)], c, 1.4); at.kutu('yan', .1, 6.4, 1.0, 6.7, (40, 38, 34))
    for x in (-2.6, -4.6, -6.6, -10.4): at.hat('yan', [(x, 4.4), (x, 7.1)], c, 1.2)
    at.hat('yan', [(-12.4, 7.0), (-.8, 7.0)], (196, 178, 138), 1.2); at.hat('yan', [(-12.4, 4.2), (12.4, 4.2)], c, 1)
    # ön: ızgara, far, cam; arka: kasa kapağı, stop
    at.kutu('on', 0, 4.4, 2.9, 6.3, (34, 32, 28), c, 1.2)
    for i in range(5): at.hat('on', [(0, 4.65 + i * .35), (2.8, 4.65 + i * .35)], (104, 94, 70), 1.2)
    at.daire('on', 3.9, 5.4, .62, (226, 220, 188), c, 1.2); at.kutu('on', 0, 7.6, 4.0, 10.4, CAM, c, 1.6); at.cok('on', [(1.0, 7.8), (1.7, 7.8), (2.8, 10.2), (2.1, 10.2)], (90, 116, 122))
    at.kutu('arka', 0, 3.4, 4.3, 7.0, None, c, 1.5); at.hat('arka', [(0, 5.2), (4.3, 5.2)], c, 1); at.kutu('arka', 4.4, 4.8, 4.8, 6.0, (150, 36, 28), c, .8); at.kutu('arka', 0, 7.8, 3.6, 10.2, CAM, c, 1.4)
    at.hat('ust', [(6.4, 0), (6.4, 5)], c, 1.3); at.hat('ust', [(12.0, 3.0), (6.6, 3.4)], c, 1); at.hat('ust', [(4.4, 4.0), (-.4, 4.0)], c, .8)
    for i in range(7): at.hat('kasa', [(0, (i + .5) / 7), (1, (i + .5) / 7)], (66, 58, 42), 1.4)
    for v in (.25, .5, .75): at.hat('sarik', [(0, v), (1, v + .1)], (134, 60, 48), 1.6)
    at.hat('tup', [(0, .5), (1, .5)], (48, 56, 38), 2); at.kutu('sandik', .05, .05, .95, .95, None, (56, 46, 30), 1.4)
    at.leke('yan', (134, 116, 84), 8, 9, 20, .5, 6); at.gecis('yan', .72, 1.06); at.gecis('on', .76, 1.05); at.gecis('arka', .74, 1.04); T.sus(at); T.bitir(at, AD, kip); return at


def govde(kip):
    p = Parca(); q2 = lambda q, sec=None: p.iz(q, sec)
    on = lambda q, ad: [yari(p, q, s, ad) for s in (1, -1)]
    on([(XB, 0, ZB + .7), (XB, W, ZB + .7), (XB - .3, W, ZK - .9), (XB - .3, 0, ZK - .9)], 'on')
    q2([(XB - .3, -W, ZK - .9), (XB - .3, W, ZK - .9), (XK, W, ZK), (XK, -W, ZK)], 'ust')              # kaput
    on([(XK, 0, ZK), (XK, W, ZK), (XC, W - .7, ZT), (XC, 0, ZT)], 'on')                                 # ön cam
    q2([(XC, -W + .7, ZT), (XC, W - .7, ZT), (XA0, W - .7, ZT), (XA0, -W + .7, ZT)], 'ust')
    on([(XA0, 0, 4.6), (XA0, 0, ZT), (XA0, W - .7, ZT), (XA0, W, ZK), (XA0, W, 4.6)][::-1] if False else [(XA0, W, 4.6), (XA0, 0, 4.6), (XA0, 0, ZT), (XA0, W - .7, ZT), (XA0, W, ZK)], 'arka')
    for s in (1, -1):
        f = lambda q: q2(q if s < 0 else q[::-1], 'yan')
        f([(XA, s * W, ZB + .7), (XB, s * W, ZB + .7), (XB - .3, s * W, ZK - .9), (XK, s * W, ZK), (XA, s * W, ZK)])
        f([(XA0, s * W, ZK), (XK, s * W, ZK), (XC, s * (W - .7), ZT), (XA0, s * (W - .7), ZT)])
        y = s * (W - .45); ic = [(XA, y, 4.6), (XA0, y, 4.6), (XA0, y, ZK), (XA, y, ZK)]; p.yuz(ic[::-1] if s < 0 else ic, 'kasa')                    # kasa iç yüzü
        us = [(XA, s * W, ZK), (XA0, s * W, ZK), (XA0, y, ZK), (XA, y, ZK)]; p.yuz(us if s < 0 else us[::-1], 'boya')
        for x in (XO, XR): p.kut(x - R - .45, x + R + .45, s * (W - .1), s * (W + .55), ZB + R - .55, ZB + R - .1, 'metal', alt=False)
        p.kut(XK - 1.2, XK - .5, s * (W + .1), s * (W + 1.0), 7.7, 8.7, 'kara', alt=False)                                                              # ayna
    p.yuz([(XA0, -W + .45, 4.6), (XA0, W - .45, 4.6), (XA, W - .45, 4.6), (XA, -W + .45, 4.6)], 'kasa')                                                 # kasa tabanı
    if kip != '_E': on([(XA, W, ZB + .7), (XA, 0, ZB + .7), (XA, 0, ZK - .3), (XA, W, ZK - .3)], 'arka'); p.yuz([(XA + .4, -W + .4, 4.6), (XA + .4, W - .4, 4.6), (XA + .4, W - .4, ZK - .3), (XA + .4, -W + .4, ZK - .3)], 'kasa')
    p.kut(XB - .1, XB + .7, -W + .3, W - .3, ZB + .2, ZB + 1.4, 'metal'); p.kut(XA - .6, XA, -W + .5, W - .5, ZB + .2, ZB + 1.1, 'metal')              # tamponlar
    for s in (1, -1): p.boru((XA0 - .5, s * (W - .8), ZK), (XA0 - .5, s * (W - .8), ZT + .5), .24, .24, 4, 'metal')                                     # devrilme çubuğu
    p.boru((XA0 - .5, -W + .6, ZT + .5), (XA0 - .5, W - .6, ZT + .5), .26, .26, 5, 'metal', 'metal', 'metal')
    p.kut(-2.9, -1.2, -3.6, -1.0, 4.6, 6.4, 'sandik', alt=False); p.boru((-1.6, 1.4, 5.1), (-1.6, 4.2, 5.1), .5, .5, 6, 'tup', 'kara', 'kara')           # yedek füze sandığı ve tüpü
    if kip: levha(p, [(XB - 1.2, -3.6, 6.7), (XB - 3.8, -3.8, 6.9), (XB - 4.2, -1.4, 8.6), (XB - 1.6, -1.2, 8.2)], 'metal')                             # kalkmış kaput parçası
    return p


def yari(p, q, s, ad):
    """|y| izdüşümlü ön/arka yüz: +Y yarısı verilir, öteki yarı aynalanır."""
    q = [(x, s * y, z) for x, y, z in q]; q = q if s > 0 else q[::-1]; b = len(p.v); p.v += q; p.f.append(tuple(range(b, b + len(q))))
    p.uv.append([(lambda x, y: (x / O.N, 1 - y / O.N))(*O.ATLAS.px(ad, abs(c[1]), c[2])) for c in q])


def asker(p, y, s):
    """Ayakta, omzunda Stinger; tüp +X'e bakar ve hafif yukarıdadır. Hareketsizdir, kaide döner."""
    x = KULE[0]; z = 4.75
    for d, dx in ((-.62, -.55), (.62, .55)): p.boru((x + dx, y + d, z), (x, y + d * .75, z + 3.3), .5, .62, 5, 'pantolon')
    g = [(x - .8, x + .75, 1.15, z + 3.1), (x - .85, x + .8, 1.45, z + 5.9)]; h = lambda a, b, w, zz: [(b, y - w, zz), (b, y + w, zz), (a, y + w, zz), (a, y - w, zz)]
    p.izgara([h(*g[0]), h(*g[1])], 'gomlek', True); p.kapak(h(*g[1]), 'gomlek')
    p.boru((x + .1, y - s * .15, z + 5.9), (x + .15, y - s * .15, z + 7.0), .5, .72, 6, 'ten', None, None); p.boru((x + .1, y - s * .15, z + 6.9), (x, y - s * .15, z + 7.9), .88, .55, 6, 'sarik', 'sarik', 'sarik')
    ty = y + s * .95; e = math.tan(math.radians(9)); u = lambda k: (x + k, ty, ZTUP - .35 + k * e)
    p.boru(u(-3.0), u(UCX), .46, .46, 7, 'tup', 'kara', 'kara'); p.boru(u(-3.3), u(-2.8), .62, .56, 6, 'metal', 'kara', None); p.boru(u(UCX - .7), u(UCX - .2), .6, .6, 6, 'metal', 'metal', 'metal')
    a, b = u(.9), u(2.1); p.kut(a[0], b[0], ty - .22, ty + .22, a[2] - 1.35, a[2] - .3, 'metal')                                                        # kabza ve nişangâh
    for o, el in (((x + .2, y + s * 1.3, z + 5.3), u(1.2)), ((x + .3, y - s * 1.2, z + 5.4), u(2.0))): p.boru(o, (el[0], el[1], el[2] - .7), .38, .3, 4, 'gomlek', None, 'ten')


def kule():
    p = Parca(); x, _, z = KULE; h = lambda r, zz: [(x + r * math.cos(2 * math.pi * i / 10), r * math.sin(2 * math.pi * i / 10), zz) for i in range(10)]
    p.izgara([h(3.9, z - .1), h(3.9, z + .2)], 'metal', True); p.kapak(h(3.9, z + .2), 'metal')
    p.boru((x + 2.6, 0, z), (x + 2.6, 0, z + 5.2), .3, .26, 5, 'metal', None, None); p.boru((x + 2.6, -3.0, z + 5.2), (x + 2.6, 3.0, z + 5.2), .24, .24, 4, 'metal', 'metal', 'metal')     # tutunma korkuluğu
    for y in (2.0, -2.0): asker(p, y, 1 if y > 0 else -1)
    return p


def bant():
    p = Parca()
    for s in (1, -1): q = [(-11.6, s * (W + .04), 5.0), (-1.4, s * (W + .04), 5.0), (-1.4, s * (W + .04), 6.7), (-11.6, s * (W + .04), 6.7)]; p.yuz(q if s < 0 else q[::-1], 'takim')
    p.yuz([(3.9, -2.4, ZT + .05), (3.9, 2.4, ZT + .05), (.3, 2.4, ZT + .05), (.3, -2.4, ZT + .05)], 'takim'); return p


def uret(kip):
    O.ATLAS = doku(kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; g = govde(kip); tk = [('TIRE01', XO, 1), ('TIRE02', XO, -1), ('TIRE03', XR, 1), ('TIRE04', XR, -1)]
    if kip == '_E':
        for _, x, s in tk[1:]: g.boru((x, s * YT - .8, R - .3), (x, s * YT + .8, R - .3), R - .3, R - .3, 7, 'lastik', 'jant', 'jant')
        T.ekle(g, bant()); m = T.don('X', 7, (0, 0, 2)); g.v = [tuple(m @ Vector(c)) for c in g.v]; T.temizle(g); T.yere(g, -.2)
        k = O.Kurucu(AD + kip, AD + kip, [('SMOKE01', (6, 0, 6)), ('SMOKE02', (-5, 1, 6))]); k.koy('GOVDE', g); k.yaz(); return
    e = math.tan(math.radians(9)); kem = [('TURRET', KULE)]
    for i, y in enumerate((2.95, -2.95), 1): kem += [(f'WEAPONA{i:02d}', (KULE[0] + UCX + .3, y, ZTUP - .35 + UCX * e), 'TURRET'), (f'EXHAUST{i:02d}', (KULE[0] - 3.4, y, ZTUP - .35 - 3.4 * e), 'TURRET')]
    kem += [(a, (x, s * YT, R + .02)) for a, x, s in tk] + [('SMOKE01', (9, 0, 7)), ('SMOKE02', (2, 0, 11)), ('SMOKE03', (-10, 2, 6))]
    k = O.Kurucu(AD + kip, AD + kip, kem); k.koy('GOVDE', g); k.koy('HOUSECOLOR01', bant()); k.koy('TURRET', kule(), 'TURRET')
    for a, x, s in tk: t = Parca(); t.boru((0, -.85, 0), (0, .85, 0), R, R, 9, 'lastik', None if s > 0 else 'jant', 'jant' if s > 0 else None); k.koy(a, t, a, dunya=False, taban=-60)
    k.yaz()


if __name__ == '__main__':
    A.basla()
    for kip in ('', '_D', '_E'): uret(kip)
