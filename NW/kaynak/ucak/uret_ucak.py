# Zero Hour - NewWorld: NWSr71 (SR-71 sınıfı), NWSheridan (M551 sınıfı), NWF16 (yeni yakıt tankları ve beşinci füze). Lisans: GPL-3.0-or-later.
# Gerçek araçların genel biçiminden kodla çizilir; marka, logo, birlik işareti yoktur. unite/, genel/ ve yerli/ortak2.py üstüne kurulur.
# Kullanım: python -I uret_ucak.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü> [model ...]
import math, os, sys
_B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_B] + [os.path.join(_B, '..', k) for k in ('unite', 'genel', 'yerli')]
ISTENEN = sys.argv[3:]; sys.argv[3:] = []
import uret_genel as G, uret_f16 as F
from ortak2 import O, A, Parca, Atlas, Vector, levha
A.BUTCE.update({'NWSr71': (500, 450, 9), 'NWSheridan': (650, 450, 13), 'NWF16': (550, 450, 11)})

# ================================================================ SR-71
KARA, CIZ, ALT = (42, 45, 52), (70, 75, 84), (34, 36, 42)
SZ, NY = 4.6, 5.7                                              # gövde ekseni yüksekliği, motor yanal konumu


def sr_doku(ad, hasar):
    at = Atlas(KARA, 7171); X = (-20.5, 23.5)
    at.ekle('ust', (0, 0, 512, 160), X, (0, 12), KARA); at.ekle('alt', (0, 160, 512, 250), X, (0, 12), ALT); at.ekle('yan', (0, 252, 512, 380), X, (2, 10.4), KARA)
    for i, (k, r) in enumerate((('takim', (226, 226, 226)), ('metal', (92, 94, 98)), ('lastik', (36, 35, 34)), ('jant', (150, 152, 150)), ('nozul', (66, 62, 60)), ('kara', (14, 14, 16)), ('koni', (52, 55, 62)), ('kapakic', (150, 152, 150)))):
        at.ekle(k, (i * 64, 384, i * 64 + 62, 440), renk=r)
    at.ekle('alev', (0, 446, 160, 510), renk=(0, 0, 0))
    for a in ('ust', 'yan'): at.leke(a, (54, 58, 66), 10, 26, 60, .7, 6); at.leke(a, (32, 34, 40), 8, 20, 44, .7, 5)
    for a in ('ust', 'alt'):
        c = CIZ if a == 'ust' else (58, 62, 70)
        for x in (17, 13, 8.5, 4, -1, -6, -11, -15.5): at.hat(a, [(x, 0), (x, 2.1)], c, .8)
        at.hat(a, [(19, .7), (6, 1.55), (-14, 1.3)], c, .7); at.hat(a, [(-13.4, 2), (-13.4, 10.6)], c, 1.3)      # yükseliş kanatçığı
        for y in (2.6, 8.4): at.hat(a, [(2.4 - y * .9, y), (-14.6, y)], c, .8)
        for i in range(6): at.hat(a, [(.6 - i * 2.4, 2.1), (-1.4 - i * 2.4, 4.2)], (56, 60, 68), 1)                                                        # oluklu kanat yüzeyi
    at.cok('ust', [(17.4, 0), (16.2, .75), (13.6, .95), (12.6, .8), (12.6, 0)], (30, 40, 50), (96, 102, 110), 1.4); at.cok('ust', [(16.4, .1), (15.6, .5), (14.4, .55), (14.2, .1)], (92, 118, 132)); at.hat('ust', [(14.9, 0), (14.9, .9)], (96, 102, 110), 1.6)
    at.cok('yan', [(17.2, 5.3), (15.8, 6.0), (13.4, 6.4), (12.6, 5.6)], (30, 40, 50), (96, 102, 110), 1.2); at.cok('yan', [(16.2, 5.6), (15.4, 5.95), (14.0, 6.1), (14.4, 5.65)], (92, 118, 132))
    for x in (9, 3, -3, -9, -14): at.hat('yan', [(x, 3.6), (x, 6)], CIZ, .8)
    at.hat('yan', [(20, SZ), (-19, SZ)], CIZ, .7); at.hat('yan', [(-13.2, 6.2), (-14.4, 9.8)], CIZ, 1.2); at.gecis('yan', .86, 1.1)
    at.kutu('ust', -4, .2, -1.6, .9, None, CIZ, 1)
    at.hat('takim', [(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)], (176, 176, 176), 2)
    for i in range(8): at.hat('nozul', [(i / 8, 0), (i / 8, 1)], (38, 36, 36), 2)
    at.hat('koni', [(0, .5), (1, .5)], (84, 88, 96), 2); at.daire('jant', .5, .5, .45, (92, 94, 94), (60, 60, 60), 1); at.kutu('metal', .1, .1, .9, .9, None, (70, 72, 74), 1)
    O.alev_ciz(at, 'alev'); at.bitir(os.path.join(A.CIKTI, 'Art', 'Textures', ad + '.tga'), hasar=hasar); return at


def sr_govde(hasar):
    p = Parca(); k = lambda x, w, u, d, z=SZ: [(x, w, z), (x, w * .45, z + u), (x, -w * .45, z + u), (x, -w, z), (x, -w * .45, z - d), (x, w * .45, z - d)]
    p.sar([k(22.6, .05, .04, .04, SZ + .1), k(17.6, 1.25, .95, .5), k(13.2, 1.75, 1.75, .75), k(5.5, 2.1, 1.3, .85), k(-5, 1.95, 1.2, .85), k(-14, 1.35, .85, .6), k(-19.6, .15, .2, .15)])
    n = 8; h = lambda x, r, y: [(x, y + r * math.cos(2 * math.pi * (i + .5) / n), SZ + r * math.sin(2 * math.pi * (i + .5) / n)) for i in range(n)]
    for s in (1, -1):
        y = s * NY; kop = hasar and s < 0
        uy = 8.9 if kop else 11.4; e = (uy - 1.6) / 9.8        # kanat: ön kenar 2.2 → -13.2
        p.kanat((2.2, -14.6, s * 1.6, SZ), (2.2 - 15.4 * e + (1.4 if kop else 0), -14.9, s * uy, SZ), (.55, .16 if not kop else .34))
        p.sar([h(5.0, 1.12, y), h(1.4, 1.45, y), h(-9.5, 1.45, y), h(-15.4, .98, y)], uclar=('kara', 'nozul'))
        p.boru((4.6, y, SZ), (8.6, y, SZ), .78, 0, 6, 'koni')
        if not kop: p.kanat((-8.6, -14.8, y, SZ + 1.2), (-12.2, -15.2, y - s * 1.05, SZ + 5.3), (.3, .12), 'yan', dikey=True)
        else: p.kanat((-8.6, -14.8, y, SZ + 1.2), (-10.6, -14.2, y - s * .5, SZ + 3.1), (.3, .2), 'yan', dikey=True)
    if hasar:
        for q in ([(1.0, 1.0, SZ + 1.0), (-2.4, 1.9, SZ + .7), (-2.8, 1.6, SZ + 1.9), (.2, .6, SZ + 1.7)], [(-6.5, -NY - 1.0, SZ + 1.1), (-9.4, -NY - .6, SZ + 1.3), (-9.0, -NY + .6, SZ + 2.3), (-6.8, -NY + .2, SZ + 1.7)]): p.yuz(q, 'metal'); p.yuz(q[::-1], 'kara')
    return p


def sr_takim(hasar):
    p = Parca()
    for s in (1, -1):
        if hasar and s < 0: continue
        f = lambda z: (-8.6 - 3.6 * (z - SZ - 1.2) / 4.1, -14.8 - .4 * (z - SZ - 1.2) / 4.1, s * (NY - 1.05 * (z - SZ - 1.2) / 4.1))      # kuyruk bandı, iki yüz
        for t in (1, -1):
            q = []
            for z, a in ((SZ + 3.2, .1), (SZ + 3.2, .95), (SZ + 4.5, .95), (SZ + 4.5, .1)): le, te, y = f(z); q.append((le + (te - le) * a, y + t * .17, z))
            p.yuz(q if t > 0 else q[::-1], 'takim')
    p.yuz([(1.5, -.55, SZ + 1.33), (1.5, .55, SZ + 1.33), (-3.6, .5, SZ + 1.28), (-3.6, -.5, SZ + 1.28)], 'takim'); return p


def sr_teker():
    p = Parca(); p.boru((10.5, 0, 3.9), (10.8, 0, .8), .2, .16, 4, 'metal'); O.teker(p, (10.8, 0, .72), .72, .6, 6)
    for s in (1, -1): p.boru((-3.4, s * 2.6, 4.2), (-3.4, s * 2.9, 1.0), .24, .2, 4, 'metal'); O.teker(p, (-3.4, s * 2.95, .95), .95, .9, 6)
    return p


SR_K = [('WEAPONA01', (-1, 0, 3.4)), ('ENGINE01', (-15.6, NY, SZ)), ('ENGINE02', (-15.6, -NY, SZ)), ('BURNERFX01', (-15.0, NY, SZ)), ('BURNERFX02', (-15.0, -NY, SZ)), ('WINGTIP01', (-14.4, 11.4, SZ)), ('WINGTIP02', (-14.4, -11.4, SZ)),
        ('SMOKE01', (-9, 0, SZ + 1.1)), ('SMOKE02', (-9, NY, SZ + 1.4)), ('SMOKE03', (-9, -NY, SZ + 1.4)), ('FLARE01', (-17, .6, SZ)), ('FLARE02', (-17, -.6, SZ)), ('COCKPIT01', (14.6, 0, SZ + 1.6))]


def kurucu(ad, kem):
    try: return O.Kurucu(ad, ad, kem, taban=-30)
    except TypeError: return O.Kurucu(ad, ad, kem)


def sr71(hasar):
    ad = 'NWSr71' + ('_D' if hasar else ''); O.ATLAS = sr_doku(ad, hasar); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; k = kurucu(ad, SR_K)
    k.koy('GOVDE', sr_govde(hasar)); k.koy('HOUSECOLOR01', sr_takim(hasar)); k.koy('LANDINGGEAR', sr_teker())
    for i in (1, 2): k.koy(f'BURNERFX0{i}', O.alev_mesh(-9.5, .95), f'BURNERFX0{i}', dunya=False, mat=k.ates)
    k.yaz()


# ================================================================ F-16: sırt (uyumlu) yakıt tankları ve orta hat füzesi
def tanklar():
    p = Parca()
    for s in (1, -1):                                          # kanat kökü üstünde, sırtın iki yanında
        h = [[(x, s * (1.55 - w * .75), z - .2), (x, s * (1.55 - w * .35), z + t), (x, s * (1.55 + w * .45), z + t * .8), (x, s * (1.55 + w), z - .35)] for x, w, t, z in ((2.6, .5, .35, 6.6), (-1.0, .95, .85, 6.6), (-8.4, .3, .2, 6.45))]
        p.sar(h if s < 0 else [r[::-1] for r in h], 'govdegri', kapali=False)
    return p


def f16(hasar):
    ad = 'NWF16' + ('_D' if hasar else ''); O.ATLAS = F.kaplama(ad, hasar); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}
    kem = F.KEMIK[:4] + [('WEAPONA05', (-4.6, 0, 1.95))] + F.KEMIK[4:]; k = kurucu(ad, kem); g = F.govde(hasar)
    if hasar: F.hasar_isle(g)
    k.koy('GOVDE', g); k.koy('HOUSECOLOR01', F.takim(hasar)); k.koy('LANDINGGEAR', F.inis_takimi()); k.koy('TANKUP01', tanklar())
    for kad, (x, y, z) in kem[:5]: p = Parca(); F.fuze(p, x, y, z, 6.4, .27); k.koy(kad, p, kad)
    k.koy('BURNERFX01', O.alev_mesh(-7.5, 1.0), 'BURNERFX01', dunya=False, mat=k.ates); k.yaz()


# ================================================================ M551 Sheridan
SHE = dict(ana=(98, 102, 74), ciz=(50, 54, 38), namlu=(86, 90, 64), jant=(84, 88, 62), kamuflaj=(((122, 122, 88), 5), ((66, 74, 50), 5)), L=14.6, Y=7.0, Z=(1.2, 7.6), KX=(-6.6, 5.4), KY=4.8, KZ=(6.8, 10.6),
           W=4.5, D=6.6, PD=6.55, zs=4.4, yatik=.12, U=[(13.6, 4.4), (9.2, 7.0), (-12.8, 7.2)], B=[(12.0, 1.6), (-12.2, 1.7), (-13.2, 4.4)], tek=[9.0, 4.7, .4, -3.9, -8.2], R=2.0, on_t=(11.6, 3.5, 1.5), ar_t=(-11.7, 3.4, 1.5))


def she_doku(kip):
    S = SHE; at = G.atlas(S, kip, 551); c = S['ciz']; a = tuple(min(255, int(k * 1.25)) for k in S['ana'])
    at.daire('ust', 10.6, 0, 1.3, None, c, 1.4); at.kutu('ust', 9.4, 0, 9.9, 1.0, (28, 44, 52), c, 1); at.hat('ust', [(9.2, 0), (9.2, 6.6)], c, 1.4)
    for x in (-8.2, -10.8): G.izgara(at, 'ust', x - 1.1, x + 1.1, .4, 4.6, 6, c)
    at.hat('ust', [(-12.8, 5.4), (9, 5.4)], c, 1); at.hat('yan', [(-14, 5.0), (13, 5.0)], c, 1.2); at.hat('yan', [(-13, 6.7), (9, 6.7)], a, .7)
    for x in (-9, -4.6, -.2, 4.2, 8.4): at.hat('yan', [(x, 5.0), (x, 7.0)], c, 1)
    at.daire('on', 5.0, 5.2, .5, (222, 218, 188), c); at.hat('on', [(0, 4.4), (6.6, 4.4)], c, 1.2); at.kutu('on', 0, 5.0, 3.2, 6.6, None, c, 1); at.kutu('arka', 0, 3.0, 3.0, 6.4, None, c, 1.5); at.daire('arka', 5.2, 5.8, .35, (170, 40, 30), c)
    at.daire('ustk', -1.8, 1.9, 1.2, None, c, 1.4); at.daire('ustk', 1.2, 2.2, .7, None, c, 1.1); at.hat('ustk', [(2.8, 0), (2.8, 3)], c, 1); at.kutu('onk', 1.2, 8.6, 2.2, 9.4, (28, 44, 52), c, .8); at.hat('yank', [(-5, 8.9), (4, 8.9)], c, 1)
    return G.bit(at, 'NWSheridan', kip)


def sheridan(kip):
    S = SHE; O.ATLAS = she_doku(kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; g = G.govde(S, kip); KULE, YUK = (-1.0, 0, 7.1), (3.2, 0, 8.7); k = Parca(); L = 8.6
    for s in (1, -1): g.kut(11.6, 12.5, s * 4.6, s * 5.6, 5.2, 6.1, 'metal', alt=False); g.kut(12.4, 13.3, s * 2.2, s * 2.8, 2.6, 3.3, 'metal')
    if kip: levha(g, [(-4.6, -4.8, 7.1), (-7.4, -4.9, 7.1), (-8.0, -3.0, 8.4), (-4.8, -2.8, 8.2)])
    G.prizma(k, [(4.6, .9, 7.3), (2.6, 3.7, 7.2), (-2.4, 4.4, 7.2), (-5.4, 3.3, 7.3), (-6.6, 1.4, 7.5)], [(3.0, .8, 9.4), (1.6, 2.4, 9.7), (-2.2, 2.9, 9.8), (-4.8, 2.3, 9.6), (-5.8, 1.1, 9.4)])        # yayvan, yuvarlak ön yüzlü kule
    k.boru((-2.6, 1.5, 9.7), (-2.6, 1.5, 10.4), 1.15, 1.05, 6, 'metal', None, 'jant'); k.kut(-1.4, -.2, -2.2, -1.2, 9.7, 10.5, 'boya', alt=False); k.yuz([(-.18, -2.1, 9.8), (-.18, -1.3, 9.8), (-.18, -1.3, 10.4), (-.18, -2.1, 10.4)], 'cam')
    for s in (1, -1):
        if kip != '_E': k.kut(-5.0, -2.4, s * 3.5, s * 4.7, 7.7, 9.0, 'sandik')
        for i in (0, 1): k.boru((2.2 - i * .8, s * 2.9, 8.6), (2.9 - i * .8, s * 3.7, 9.3), .32, .32, 4, 'metal', None, 'kara')
    if not kip: k.boru((-2.0, 1.5, 11.0), (1.6, 1.5, 11.1), .16, .12, 4, 'metal', 'metal'); k.kut(-2.4, -1.8, 1.2, 1.8, 10.4, 11.2, 'metal'); G.anten(k, -5.2, -1.4, 9.4, 6)
    b = Parca(); e = -.35 if kip else 0
    b.sar([[(x, y, z) for y, z in ((w, -h), (w, h * .5), (w * .5, h), (-w * .5, h), (-w, h * .5), (-w, -h))] for x, w, h in ((1.8, .95, .8), (.2, 1.7, 1.05), (-1.6, 1.7, 1.0))], 'boya', duz=True, uclar=('metal', False))
    b.boru((1.6, 0, 0), (4.4, 0, 0), 1.0, .92, 7, 'namlu', None, 'metal'); b.boru((4.4, 0, 0), (L, 0, e), .78, .74, 7, 'namlu', None, 'kara')                                                                     # kısa, kalın 152 mm
    y = lambda z: G.w_(S, z) + .05; tg = G.iki(-12.4, -9.2, 5.2, 6.6, y(5.2), y(6.6)) + G.iki(4.8, 8.0, 5.2, 6.6, y(5.2), y(6.6)); tk = [[(-3.8, -1.9, 9.84), (-3.8, .1, 9.84), (-5.2, .1, 9.66), (-5.2, -1.9, 9.66)]] + [[(-1.8, s * 4.38, 7.5), (1.2, s * 4.0, 7.5), (.6, s * 3.0, 9.3), (-1.8, s * 3.3, 9.3)] for s in (1, -1)]
    G.yaz('NWSheridan', kip, S, g, k, b, tg, tk, KULE, YUK, (YUK[0] + L + .1, 0, YUK[2]), alev=(7.0, 1.9))


if __name__ == '__main__':
    A.basla()
    for ad, f, kipler in (('NWSr71', sr71, (False, True)), ('NWF16', f16, (False, True)), ('NWSheridan', sheridan, ('', '_D', '_E'))):
        if ISTENEN and ad not in ISTENEN: continue
        for kip in kipler: f(kip)
