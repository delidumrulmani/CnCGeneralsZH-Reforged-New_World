# Zero Hour - NewWorld: iki insansız uçak, NWTB2 (pervaneli, ikiz kuyruk kirişli) ve NWKizilelma (jet, kanart-delta). Lisans: GPL-3.0-or-later.
# Genel biçim gerçek araçlarındır; ağ ve kaplama bu betikle sıfırdan çizilir, üretici markası yoktur.
# Kullanım: python -I uret_iha.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü>
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak2 as T
from ortak2 import O, A, Parca, Atlas, elips, teker, Vector, levha

KU = {}                                                        # etkin model


def fuze(p, x, y, z, boy, r, kn=.42):
    p.boru((x, y, z), (x + boy * .86, y, z), r, r, 6, 'fuze', 'kara'); p.boru((x + boy * .86, y, z), (x + boy, y, z), r, 0, 6, 'cam')
    for xa in (x + .05,):                                      # tek kanat takımı: çapraz iki levha
        for dy, dz in ((1, 1), (1, -1)):
            q = [(xa + .8, y - dy * r, z - dz * r), (xa, y - dy * kn, z - dz * kn), (xa, y + dy * kn, z + dz * kn), (xa + .8, y + dy * r, z + dz * r)]
            p.yuz(q, 'metal'); p.yuz(q[::-1], 'metal')


# ================================================================ TB2
T_ANA, T_KOYU, T_CIZ, T_ALT = (164, 170, 173), (134, 141, 146), (98, 105, 110), (182, 187, 189)
T_FZ = [(-.9, 5.0, 4.72), (-.9, -5.0, 4.72), (-.9, 7.4, 4.80), (-.9, -7.4, 4.80)]
T_PRV = (-5.75, 0, 4.75)


def tb2_doku(kip):
    at = Atlas(T_ANA, 1514 + len(kip)); u = (-9.9, 8.1)
    at.ekle('ust', (0, 0, 512, 170), u, (0, 14.9), T_ANA); at.ekle('alt', (0, 172, 512, 282), u, (0, 14.9), T_ALT); at.ekle('yan', (0, 284, 512, 390), u, (3.0, 8.8), T_ANA)
    T.karolar(at, (('takim', (226, 226, 226)), ('metal', (92, 95, 98)), ('lastik', (38, 37, 36)), ('jant', (150, 152, 150)), ('kara', (20, 21, 23)), ('cam', (26, 34, 42)), ('fuze', (108, 112, 96)), ('govdegri', T_KOYU), ('pal', (44, 44, 46)), ('bayrak', (200, 16, 30))), 0, 394)
    for k in ('ust', 'yan'): at.leke(k, T_KOYU, 6, 16, 40, .5, 6)
    for k, c in (('ust', T_CIZ), ('alt', (138, 144, 148))):
        at.hat(k, [(-1.0, 1.4), (-.55, 14.6)], c, 1.2)                                        # flap ve kanatçık hattı
        for y in (2.2, 3.9, 6.2, 8.6, 11.2, 13.6): at.hat(k, [(1.5 - y * .07, y), (-1.5 + y * .04, y)], c, .8)
        at.hat(k, [(1.0, 1.4), (.35, 14.6)], c, .7); at.cok(k, [(1.75, 1.2), (1.35, 1.2), (.45, 14.7), (.75, 14.7)], (120, 126, 130))
        for x in (6.2, 4.2, 1.9, -2.2, -4.2): at.hat(k, [(x, 0), (x, 1.6)], c, .8)
        at.hat(k, [(7.0, .7), (-4.8, .75)], c, .6)
    at.kutu('ust', -4.0, .1, -2.7, .75, (62, 66, 70), T_CIZ); at.kutu('ust', 2.6, 0, 3.9, .55, (120, 126, 130), T_CIZ)     # motor havalandırması, anten kapağı
    for i in range(5): at.hat('ust', [(-3.9 + i * .28, .12), (-3.9 + i * .28, .72)], (150, 154, 156), .8)
    for x in (6.2, 4.2, 1.9, -2.2, -4.2): at.hat('yan', [(x, 3.2), (x, 6.2)], T_CIZ, .8)
    at.hat('yan', [(7.4, 4.55), (-5, 4.6)], T_CIZ, .7); at.kutu('yan', -4.2, 4.8, -2.9, 5.5, (62, 66, 70), T_CIZ); at.kutu('yan', 2.6, 3.9, 3.8, 4.4, None, T_CIZ, .8); at.kutu('yan', -1.4, 3.8, -.2, 4.3, None, T_CIZ, .8)
    at.hat('yan', [(-7.7, 5.3), (-8.5, 8.2)], T_CIZ, .9); at.gecis('yan', .84, 1.06); T.sus(at)
    at.kutu('fuze', .3, 0, .36, 1, (206, 170, 50)); at.kutu('fuze', .55, 0, .62, 1, (70, 74, 64)); at.kutu('pal', 0, .9, 1, 1, (206, 170, 50))
    T.bitir(at, 'NWTB2', kip); return at


def tb2_govde():
    p = Parca()
    kes = [(7.9, 4.55, .22, .18, .18), (6.8, 4.58, .9, .74, .72), (4.4, 4.7, 1.34, 1.22, 1.07), (-1.5, 4.8, 1.38, 1.28, 1.08), (-3.8, 4.8, 1.1, 1.0, .9), (-5.2, 4.78, .62, .6, .55)]
    p.sar([elips(*k, n=8, us=2.2) for k in kes], uclar=('govdegri', 'kara'))
    p.kut(3.0, 3.5, -.1, .1, 5.9, 6.6, 'metal'); p.boru((-2.2, 0, 5.8), (-2.2, 0, 6.4), .28, .28, 6, 'metal', None, 'kara')        # anten, hava girişi
    def yari(g):
        g.kanat((1.75, -1.7, 1.0, 5.45), (.75, -.85, 14.7, 5.95), (.46, .16))
        g.boru((1.5, 3.4, 5.3), (-.6, 3.4, 5.3), .12, .34, 7, 'govdegri'); g.boru((-.6, 3.4, 5.3), (-8.4, 3.4, 5.35), .34, .24, 7, 'govdegri'); g.boru((-8.4, 3.4, 5.35), (-9.7, 3.4, 5.35), .24, .05, 7, 'govdegri')   # kuyruk kirişi
        g.kanat((-7.5, -9.5, 3.45, 5.4), (-8.3, -9.7, .02, 8.45), (.34, .22), 'yan', kapat=False)             # ters V kuyruk
        for _, y, z in T_FZ[::2]: g.kut(-.7, .9, y - .1, y + .1, z + .2, 5.65, 'metal', alt=False)            # askı
        g.boru((14.7 - 14.0, 14.7, 5.95), (-.8, 14.7, 5.95), .1, .1, 4, 'metal', 'metal', 'metal')
    p.simetrik(yari)
    return p


def tb2_top():
    """Burun altı kamera küresi."""
    p = Parca(); x = 5.0; p.boru((x, 0, 4.0), (x, 0, 3.55), .5, .72, 8, 'metal'); p.boru((x, 0, 3.55), (x, 0, 3.05), .72, .66, 8, 'govdegri'); p.boru((x, 0, 3.05), (x, 0, 2.7), .66, .28, 8, 'cam', None, 'kara')
    p.yuz([(x + .74, -.3, 3.0), (x + .74, .3, 3.0), (x + .74, .3, 3.5), (x + .74, -.3, 3.5)], 'cam'); return p


def tb2_takim(kip):
    p = Parca(); e = .05
    for s in (1, -1):
        if not (kip and s < 0):
            for t0, t1 in ((.06, .35), (.35, .94)):            # kanat ucu bandı
                r = []
                for y, t in ((11.0, t0), (11.0, t1), (13.2, t1), (13.2, t0)):
                    g = (y - 1) / 13.7; le, te = 1.75 - g, -1.7 + .85 * g; h = (.23 - .15 * g) * (t / .35 if t <= .35 else (1 - t) / .65); r.append((le + (te - le) * t, s * y, 5.45 + .5 * g + h + e))
                p.yuz(r if s < 0 else r[::-1], 'takim')
        q = [(x, s * (3.4 - 3.4 * g + .1), 5.4 + 3.05 * g + .14) for x, g in ((-7.95, .3), (-9.35, .3), (-9.5, .62), (-8.25, .62))]; p.yuz(q if s > 0 else q[::-1], 'takim')
    return p


def tb2_bayrak():
    """Takım rengine boyanmasın diye gövdede: kuyruk yüzeylerinin dibinde."""
    p = Parca()
    for s in (1, -1):
        q = [(x, s * (3.4 - 3.4 * g + .12), 5.4 + 3.05 * g + .16) for x, g in ((-7.75, .02), (-9.2, .02), (-9.25, .27), (-7.9, .27))]; uv = ((1, 0), (0, 0), (0, 1), (1, 1)) if s < 0 else ((0, 0), (1, 0), (1, 1), (0, 1))
        p.yuz(q if s > 0 else q[::-1], 'bayrak', uv if s > 0 else uv[::-1])
    return p


def tb2_pervane():
    p = Parca(); p.boru((0, 0, 0), (-.55, 0, 0), .34, .05, 6, 'metal')
    for a in (0, math.pi):
        c, s = math.cos(a), math.sin(a); q = [(.08, .22, .2), (-.08, -.22, .2), (-.03, -.13, 2.35), (.03, .13, 2.35)]; q = [(x, y * c - z * s, y * s + z * c) for x, y, z in q]; p.yuz(q, 'pal'); p.yuz(q[::-1], 'pal')
    return p


def takim_inis(on, arka, z0, r1, r2):
    """on, arka = (x, y); z0: gövde altı."""
    p = Parca(); x, _ = on; p.boru((x - .5, 0, z0), (x, 0, r1), .13, .1, 5, 'metal'); teker(p, (x, 0, r1), r1, r1 * .7, 8)
    def yari(g):
        X, y = arka; g.boru((X + .4, y * .35, z0 + .2), (X, y - r2 * .5, r2), .15, .12, 5, 'metal'); teker(g, (X, y, r2), r2, r2 * .65, 8)
    p.simetrik(yari); return p


T_KEMIK = [(f'WEAPONA{i:02d}', y) for i, y in enumerate(T_FZ, 1)] + [('PROPELLER01', T_PRV), ('ENGINE01', (-4.8, 0, 5.2)), ('WINGTIP01', (0, 14.7, 5.95)), ('WINGTIP02', (0, -14.7, 5.95)), ('SMOKE01', (-3.5, 0, 6.0)), ('SMOKE02', (1, .8, 5.9)), ('SMOKE03', (-3.5, -.6, 5.8)),
           ('FLARE01', (-4, 0, 3.6)), ('FLARE02', (-4, .9, 4.2)), ('FLARE03', (-4, -.9, 4.2))]


def tb2(kip):
    ad = 'NWTB2'; O.ATLAS = tb2_doku(kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}
    g = tb2_govde(); T.ekle(g, tb2_bayrak())
    if kip:
        T.kopar(g, -9.4, -8.6, -5); levha(g, [(3.4, .3, 6.0), (1.9, .9, 6.0), (1.5, .8, 7.0), (3.0, .2, 6.9)]); levha(g, [(-2.0, -1.0, 5.4), (-3.4, -.9, 5.3), (-3.6, -2.0, 5.8), (-2.2, -2.1, 6.0)]); levha(g, [(1.0, 6.2, 5.8), (-.4, 6.5, 5.75), (-.6, 7.5, 6.4), (.7, 7.3, 6.5)])
    if kip == '_E':                                            # gövde yere oturur, kuyruk kopar, sol kanat kırılır
        T.ekle(g, tb2_takim(kip)); T.ekle(g, tb2_top())
        T.sark(g, 1.0, .2, lambda c: c[0] > -2.6 and c[2] > 4.2)
        T.donustur(g, T.don('Z', 24, (-5, 0, 5), (-1.2, 1.2, -1.9)) @ T.don('Y', -6, (-5, 0, 5)), lambda c: (c[0] < -.55 and 2.6 < abs(c[1]) < 4.2) or c[0] < -7); T.temizle(g); T.yere(g, -.3)
        k = O.Kurucu(ad + kip, ad + kip, [('SMOKE01', (0, 0, 3)), ('SMOKE02', (-3, 1, 2))]); k.koy('GOVDE', g); k.yaz(); return
    k = O.Kurucu(ad + kip, ad + kip, T_KEMIK, taban=-30); T.ekle(g, tb2_top()); k.koy('GOVDE', g); k.koy('HOUSECOLOR01', tb2_takim(kip)); k.koy('LANDINGGEAR', takim_inis((5.9, 0), (-1.6, 2.0), 3.9, .55, .68))
    for kad, (x, y, z) in T_KEMIK[:4]: p = Parca(); fuze(p, x, y, z, 2.7, .22); k.koy(kad, p, kad)
    k.koy('PROPELLER01', tb2_pervane(), 'PROPELLER01', dunya=False); k.dondur({'PROPELLER01': ((1, 0, 0), 36)}, 60); k.yaz('HAM')


# ================================================================ Kızılelma
K_ANA, K_KOYU, K_CIZ, K_ALT, K_ACIK = (96, 102, 110), (72, 78, 86), (52, 57, 64), (118, 124, 131), (134, 141, 148)
K_FZ = [(1.0, 1.1, 3.55), (1.0, -1.1, 3.55), (-4.6, 1.1, 3.55), (-4.6, -1.1, 3.55)]


def kiz_doku(kip):
    at = Atlas(K_ANA, 2022 + len(kip)); u = (-17.4, 18.4)
    at.ekle('ust', (0, 0, 512, 176), u, (0, 12.3), K_ANA); at.ekle('alt', (0, 178, 512, 278), u, (0, 12.3), K_ALT); at.ekle('yan', (0, 280, 512, 400), u, (3.2, 11.6), K_ANA)
    T.karolar(at, (('takim', (226, 226, 226)), ('metal', (96, 98, 100)), ('lastik', (38, 37, 36)), ('jant', (150, 152, 150)), ('nozul', (84, 78, 72)), ('kara', (18, 19, 21)), ('cam', (26, 34, 42)), ('kapakic', (196, 198, 194)), ('alev', (0, 0, 0)), ('bayrak', (200, 16, 30)), ('govdegri', K_KOYU)), 0, 404)
    at.leke('ust', K_KOYU, 9, 26, 56, .7, 6); at.leke('yan', K_KOYU, 5, 20, 40, .6, 6); at.leke('alt', (104, 110, 117), 7, 14, 34, .5, 6)
    at.cok('ust', [(18.4, 0), (18.2, .6), (13, 1.0), (6, 1.5), (-4, 1.6), (-12, 1.2), (-15, .8), (-15, 0)], K_KOYU)
    for k in ('ust', 'alt', 'yan'):                            # burun koni (radar)
        a = at.alan[k]; at.cok(k, [(18.4, a[6]), (14.8, a[6]), (14.8, a[7]), (18.4, a[7])], (62, 67, 73))
    for k, c in (('ust', K_CIZ), ('alt', (86, 92, 98))):
        at.hat(k, [(-10.4, 2.9), (-10.7, 11.6)], c, 1.5); at.hat(k, [(-10.55, 7.2), (-12, 7.2)], c, 1.2)       # kumanda yüzeyleri
        at.hat(k, [(2.4, 2.9), (-8.6, 11.6)], c, 1.2)
        for y in (4.4, 6.0, 7.8, 9.8): at.hat(k, [(1.4 - (y - 2.9) * 1.18, y), (-10.5, y)], c, .6)
        at.hat(k, [(-1.5, 2.9), (-6.8, 7.8)], c, .7); at.hat(k, [(10.0, 2.2), (7.0, 5.4)], c, .7); at.hat(k, [(8.2, 2.2), (6.5, 5.4)], c, .9)
        for x in (12.8, 10.9, 6.4, 3.2, -1.6, -5.4, -9.2, -13): at.hat(k, [(x, 0), (x - .5, .5), (x, 1.0), (x - .5, 1.5), (x, 2.4)], c, .8)   # testere dişli panel
        at.cok(k, [(3.4, 2.6), (3.9, 2.6), (-8.2, 12.0), (-8.7, 12.0)], K_ACIK)
    at.kutu('ust', 4.6, 0, 6.0, .55, (44, 48, 54), K_CIZ); at.kutu('ust', -8.2, .15, -5.8, .8, (54, 58, 64), K_CIZ)
    for a, b in ((-6.6, .2), (.6, 6.2)): at.kutu('alt', a, .15, b, 1.75, (108, 114, 121), (66, 72, 78), 1.2)                         # iç silah yuvası kapakları
    for x in (12.8, 6.4, -1.6, -5.4, -9.2, -13): at.hat('yan', [(x, 3.6), (x, 6.6)], K_CIZ, .8)
    at.hat('yan', [(17, 5.2), (-15, 5.2)], K_CIZ, .8); at.hat('yan', [(-13.2, 6.6), (-15.1, 11.2)], K_CIZ, 1.3); at.hat('yan', [(-10.8, 7.8), (-14, 7.8)], K_CIZ, .7); at.kutu('yan', 9.6, 4.3, 11, 5.0, None, K_CIZ, .8)
    at.cok('yan', [(-14.6, 3.2), (-17.4, 3.2), (-17.4, 6.8), (-14.6, 6.8)], (84, 80, 76)); at.gecis('yan', .8, 1.08); T.sus(at)
    for i in range(8): at.hat('nozul', [(i / 8, 0), (i / 8, 1)], (44, 40, 38), 2)
    T.bitir(at, 'NWKizilelma', kip); return at


def kiz_kesit(x, zc, w, ust, alt):
    """Yanı keskin (pahlı) kesit: düşük iz görünümü."""
    c = [(1, 0), (.78, .5), (.42, .9), (0, 1), (-.42, .9), (-.78, .5), (-1, 0), (-.8, -.62), (-.45, -1), (.45, -1), (.8, -.62)]
    return [(x, w * a, zc + (ust if b > 0 else alt) * b) for a, b in c]


def kiz_govde():
    p = Parca()
    p.sar([kiz_kesit(*k) for k in ((18.2, 5.1, .05, .04, .04), (16.4, 5.15, .72, .42, .4), (13.4, 5.2, 1.42, .92, .78), (10, 5.2, 1.95, 1.4, 1.15), (6, 5.2, 2.35, 1.72, 1.45), (-5, 5.2, 2.64, 1.62, 1.58), (-11.5, 5.2, 2.1, 1.35, 1.4), (-15, 5.2, 1.3, 1.22, 1.25))])
    n = 8; h = lambda x, r: [(x, r * math.cos(2 * math.pi * i / n), 5.2 + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    p.sar([h(-14.9, 1.26), h(-16.2, 1.12), h(-17.2, .88)], 'nozul'); p.sar([h(-17.2, .88), h(-16.2, .72)], 'kara', uclar=(False, 'kara'))
    def yari(g):
        # yan hava alığı: eğik ağız, arkaya doğru gövdeye erir
        R = [[(8.6, 3.5, 4.3), (7.4, 3.6, 6.3), (7.6, 1.9, 6.6), (9.0, 1.9, 4.0)], [(2, 3.75, 4.0), (2, 3.75, 6.3), (2, 2.0, 6.75), (2, 2.0, 3.75)], [(-5, 3.0, 4.2), (-5, 3.0, 6.0), (-5, 2.0, 6.4), (-5, 2.0, 3.8)], [(-10, 2.1, 4.7), (-10, 2.1, 5.5), (-10, 1.9, 5.7), (-10, 1.9, 4.4)]]
        for a, b in zip(R, R[1:]):
            for i in (0, 1, 3): k = (i + 1) % 4; g.iz([a[k], a[i], b[i], b[k]])
        ic = [(x - .1, 2.05 + (y - 1.9) * .8, 5.2 + (z - 5.2) * .8) for x, y, z in R[0]]; der = [(x - 2.0, y, z) for x, y, z in ic]
        for i in range(4): k = (i + 1) % 4; g.yuz([R[0][i], R[0][k], ic[k], ic[i]], 'kapakic'); g.yuz([ic[i], ic[k], der[k], der[i]], 'kara')
        g.yuz(der, 'kara')
        g.kanat((11.0, 7.4, 1.6, 6.05), (7.3, 6.0, 5.7, 6.3), (.3, .1))                       # kanart
        g.kanat((4.2, -12.0, 2.2, 5.05), (-8.6, -11.9, 12.0, 4.95), (.62, .16))               # delta kanat
        g.kanat((-8.0, -14.0, 2.0, 6.1), (-12.9, -15.8, 4.3, 11.3), (.42, .14), 'yan', dikey=True)   # dışa eğik kuyruk
        g.kut(-14.4, -11.6, 1.5, 2.5, 5.0, 5.7, 'govdegri')
    p.simetrik(yari)
    p.boru((18.1, 0, 5.1), (19.3, 0, 5.08), .05, 0, 3, 'metal'); return p


def kiz_fin(s, g, t, dis, e=.05):
    """Kuyruk yüzeyi noktası: g kök→uç, t ön→arka kenar, dis: dış/iç yüz."""
    le, te = -8.0 - 4.9 * g, -14.0 - 1.8 * g; h = (.21 - .14 * g) * (t / .35 if t <= .35 else (1 - t) / .65); return (le + (te - le) * t, s * (2.0 + 2.3 * g + dis * (h + e)), 6.1 + 5.2 * g)


def kiz_bayrak():
    p = Parca()
    for s in (1, -1):
        q = [kiz_fin(s, g, t, 1, .09) for g, t in ((.2, .86), (.2, .38), (.52, .34), (.52, .86))]; uv = ((1, 0), (0, 0), (0, 1), (1, 1)) if s > 0 else ((0, 0), (1, 0), (1, 1), (0, 1))
        p.yuz(q if s < 0 else q[::-1], 'bayrak', uv if s < 0 else uv[::-1])
    return p


def kiz_takim(kip):
    p = Parca(); e = .05
    for s in (1, -1):
        fin = lambda g, t, dis: kiz_fin(s, g, t, dis)
        for a, b in ((.03, .35), (.35, .97)):
            for dis in (1, -1):
                q = [fin(.62, b, dis), fin(.62, a, dis), fin(.9, a, dis), fin(.9, b, dis)]; p.yuz(q if s * dis < 0 else q[::-1], 'takim')
        if kip and s < 0: continue
        for t0, t1 in ((.08, .35), (.35, .84)):                # kanat bandı
            r = []
            for y, t in ((9.4, t0), (9.4, t1), (11.0, t1), (11.0, t0)):
                g = (y - 2.2) / 9.8; le, te = 4.2 - 12.8 * g, -12.0 + .1 * g; h = (.31 - .23 * g) * (t / .35 if t <= .35 else (1 - t) / .65); r.append((le + (te - le) * t, s * y, 5.05 - .1 * g + h + e))
            p.yuz(r if s < 0 else r[::-1], 'takim')
    q = [(2.2, -.45, 6.98), (2.2, .45, 6.98), (-3.6, .45, 6.9), (-3.6, -.45, 6.9)]; p.yuz(q, 'takim'); return p


K_KEMIK = [(f'WEAPONA{i:02d}', y) for i, y in enumerate(K_FZ, 1)] + [('ENGINE01', (-16.8, 0, 5.2)), ('BURNERFX01', (-16.6, 0, 5.2)), ('WINGTIP01', (-10, 12, 4.95)), ('WINGTIP02', (-10, -12, 4.95)), ('SMOKE01', (-8, 0, 6.8)), ('SMOKE02', (0, 1.4, 6.8)), ('SMOKE03', (-12, -.8, 6.4)),
           ('FLARE01', (-13, 0, 3.9)), ('FLARE02', (-13, 1.5, 4.6)), ('FLARE03', (-13, -1.5, 4.6))]


def kiz(kip):
    ad = 'NWKizilelma'; O.ATLAS = kiz_doku(kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; g = T.ekle(kiz_govde(), kiz_bayrak())
    if kip:
        T.kopar(g, -8.9, -8.2, -14); levha(g, [(3.0, .4, 6.9), (.6, 1.4, 6.8), (.2, 1.2, 8.0), (2.6, .2, 7.9)]); levha(g, [(-7.4, -1.0, 6.7), (-9.6, -1.6, 6.5), (-10.2, -1.8, 7.7), (-8.0, -.9, 7.8)]); levha(g, [(-3.5, 6.2, 5.3), (-6, 6.8, 5.3), (-6.4, 8.4, 6.2), (-4.2, 8.0, 6.3)])
    if kip == '_E':
        T.ekle(g, kiz_takim(kip)); T.sark(g, 2.2, .14, lambda c: c[2] < 5.6 and c[0] < 4.3); T.donustur(g, T.don('Z', -17, (10, 0, 5), (1.8, .5, -1.2)) @ T.don('Y', 6, (10, 0, 5)), lambda c: c[0] > 10.5 and abs(c[1]) < 1.5)
        T.donustur(g, T.don('X', 52, (-11, -2.0, 6.1)), lambda c: c[0] < -7.9 and c[1] < -1.6 and c[2] > 6.05); T.temizle(g); g.v = [tuple(T.don('X', 5) @ Vector(c)) for c in g.v]; T.yere(g, -.6)
        k = O.Kurucu(ad + kip, ad + kip, [('SMOKE01', (-4, 0, 3)), ('SMOKE02', (6, 1, 2))]); k.koy('GOVDE', g); k.yaz(); return
    k = O.Kurucu(ad + kip, ad + kip, K_KEMIK, taban=-30); k.koy('GOVDE', g); k.koy('HOUSECOLOR01', kiz_takim(kip)); p = takim_inis((8.6, 0), (-3.4, 2.7), 4.0, .68, .9); k.koy('LANDINGGEAR', p)
    k.koy('BURNERFX01', O.alev_mesh(-7.0, .95), 'BURNERFX01', dunya=False, mat=k.ates); k.yaz()


if __name__ == '__main__':
    A.basla()
    for kip in ('', '_D', '_E'): tb2(kip); kiz(kip)
