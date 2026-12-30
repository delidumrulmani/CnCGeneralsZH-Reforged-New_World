# Zero Hour - NewWorld: iki taarruz helikopteri: NWApache (geniş gövde, dört pal) ve NWCobra (ince gövde, iki pal); _D hasarlı, _P kopan pal.
# Kodla sıfırdan; logo/işaret yok. Lisans: GPL-3.0-or-later.   Kullanım: python -I uret_heli.py <eklenti> <çıktı> <Apache|Cobra>
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O
from ortak import A, Parca, Atlas, sekiz, teker
from mathutils import Vector

AP = sys.argv[3] == 'Apache'
ANA, KOYU, ACIK, CIZ, KUM = ((88, 94, 72), (62, 67, 52), (124, 130, 104), (46, 50, 38), None) if AP else ((106, 108, 82), (64, 68, 48), (140, 142, 112), (52, 54, 40), (142, 124, 88))
CAM, PAR, CER = (22, 32, 38), (84, 116, 128), (60, 64, 50)
if AP:
    ROTOR, KUYRUK, RY, KR, PAL, KIRIS = (2.2, 0, 16.3), (-22.2, 1.25, 13.6), 23.5, 4.3, 4, 1.35
    KES = [(20.6, .8, 5.6, 7.1, .35), (19.2, 1.35, 4.9, 7.6, .5), (16.4, 1.8, 4.0, 8.0, .6), (12.0, 2.0, 3.6, 8.3, .6), (6.0, 2.15, 3.4, 9.6, .7), (4.6, 2.2, 3.4, 11.6, .8), (-1.5, 2.2, 3.6, 11.9, .9), (-5.0, 1.9, 4.2, 10.9, .8), (-8.5, 1.35, 5.4, 9.8, .6), (-20.4, .8, 7.2, 9.2, .35)]
    CK = [(17.0, 1.25, 7.8, 7.95, .1), (14.2, 1.35, 7.9, 10.2, .35), (11.0, 1.4, 8.0, 10.6, .35), (10.4, 1.4, 8.0, 11.5, .35), (7.2, 1.45, 8.6, 12.2, .4), (4.8, 1.45, 9.2, 12.1, .4)]
    KANAT = dict(x=(3.4, .2), y=8.6, z=6.9); FUZE_Y, ROKET_Y = 7.7, 4.9
    TOP, NAMLU = (13.4, 0, 3.3), (19.0, 0, 2.75)
else:
    ROTOR, KUYRUK, RY, KR, PAL, KIRIS = (1.2, 0, 15.4), (-21.6, -.95, 13.3), 22.5, 3.9, 2, 1.75
    KES = [(20.4, .45, 5.6, 6.6, .22), (18.6, .85, 4.7, 7.2, .35), (15.5, 1.1, 4.2, 7.6, .4), (10.0, 1.25, 3.9, 8.0, .45), (5.0, 1.3, 3.7, 8.7, .5), (3.4, 1.35, 3.7, 10.6, .5), (-2.0, 1.4, 3.8, 11.2, .6), (-6.0, 1.15, 4.7, 10.2, .5), (-9.0, .85, 5.7, 9.0, .4), (-20.4, .5, 7.3, 8.6, .22)]
    CK = [(17.6, .8, 7.1, 7.3, .1), (15.6, .95, 7.4, 8.9, .35), (12.2, 1.0, 7.5, 9.9, .4), (9.0, 1.02, 7.8, 10.7, .4), (5.6, 1.0, 8.4, 11.1, .4), (3.0, .95, 9.0, 11.0, .4)]
    KANAT = dict(x=(2.6, .1), y=5.6, z=6.3); FUZE_Y, ROKET_Y = 5.1, 2.9
    TOP, NAMLU = (17.4, 0, 4.4), (22.4, 0, 3.75)
ATLA = (1, 3, 7) if AP else (7,)                                  # gövde kesitlerinden çizilmeyenler (bant ve hasar KES'i ölçü alır)
FX_ = (KANAT['x'][0] + KANAT['x'][1]) / 2


def kaplama(ad, hasar):
    at = Atlas(ANA, 1911 if AP else 1912); H = 16.6
    at.ekle('yan', (0, 0, 512, 184), (-25, 21.5), (2.6, H), ANA); at.ekle('ust', (0, 186, 512, 290), (-25, 21.5), (0, 9), ANA); at.ekle('alt', (0, 292, 380, 332), (-25, 21.5), (0, 9), ANA)
    for i, (k, r) in enumerate((('takim', (228, 228, 228)), ('metal', (58, 60, 56)), ('lastik', (38, 37, 35)), ('jant', (92, 96, 78)), ('boya', ANA), ('kara', (16, 16, 15)), ('egzoz', (66, 58, 50)), ('cam', CAM))):
        at.ekle(k, (i * 64, 336, i * 64 + 62, 390), renk=r)
    at.ekle('pal', (0, 394, 512, 430), renk=(46, 48, 46)); at.ekle('kpal', (0, 432, 200, 456), renk=(46, 48, 46)); at.ekle('fuze', (204, 432, 380, 460), renk=(74, 80, 60)); at.ekle('roket', (384, 292, 446, 332), renk=(96, 100, 80)); at.ekle('kapak', (450, 292, 510, 332), renk=(70, 74, 58))
    at.ekle('alev', (384, 434, 510, 510), renk=(0, 0, 0)); at.ekle('kanatcik', (204, 464, 260, 510), renk=(66, 70, 54)); at.ekle('mercek', (264, 464, 320, 510), renk=(34, 36, 34)); at.ekle('disk', (0, 460, 60, 510), renk=(60, 62, 58))
    for k in ('yan', 'ust', 'boya'):
        s = 1 if k != 'boya' else .15
        at.leke(k, KOYU, round(11 * s) + 1, 14, 34, .95 if KUM else .6, 1 if KUM else 4)
        if KUM: at.leke(k, KUM, round(7 * s), 10, 24, .95, 1)
    # gövde panelleri
    for x in (17.6, 14.6, 11.2, 4.4, .6, -3.2, -7.4, -11.5, -15.5, -19): at.hat('yan', [(x, 3), (x, 11.6)], CIZ, .8); at.hat('ust', [(x, 0), (x, 2.4)], CIZ, .8)
    at.hat('yan', [(20, 6.2), (6, 6.0), (-8, 7.2), (-21, 8.4)], CIZ, .7); at.hat('yan', [(18, 7.7), (4.6, 8.4), (-8, 9.0)], CIZ, .8)
    for x, z, w, h in ((9.4, 4.6, 2.2, 1.0), (2.4, 4.4, 1.8, 1.4), (-2.6, 5.6, 1.8, 1.4), (-12.8, 7.6, 1.4, .8)): at.kutu('yan', x, z, x + w, z + h, None, CIZ, .8); at.hat('yan', [(x, z + h), (x + w, z + h)], ACIK, .6)
    for i in range(5): at.hat('yan', [(-1.8 + i * .4, 9.6), (-2.1 + i * .4, 10.8)], (28, 30, 24), 1.3)
    for i in range(18): at.daire('yan', -20 + i * 2.2, 7.0 + max(0, (-6 - (-20 + i * 2.2)) * .09), .09, CIZ)
    # kabin camları: yan izdüşüm; kesit dizisinden türetilir
    a = CK
    def dilim(i, j, ic=.18, bol=1):
        (x0, w0, b0, t0, _), (x1, w1, b1, t1, _) = a[i], a[j]
        q = [(x0 - ic, b0 + .32), (x1 + ic, b1 + .32), (x1 + ic, t1 - .28), (x0 - ic, max(t0 - .28, b0 + .33))]; at.cok('yan', q, CAM, CER, 1)
        m = lambda u, v: ((q[0][0] * (1 - u) + q[1][0] * u) * (1 - v) + (q[3][0] * (1 - u) + q[2][0] * u) * v, (q[0][1] * (1 - u) + q[1][1] * u) * (1 - v) + (q[3][1] * (1 - u) + q[2][1] * u) * v)
        at.cok('yan', [m(.12, .55), m(.5, .92), m(.72, .92), m(.12, .25)], PAR)
        at.kutu('ust', x0 - ic, .16, x1 + ic, w0 * .72, CAM, CER, .8); at.cok('ust', [(x0 - ic - .2, .3), (x0 * .5 + x1 * .5, .3), (x0 * .6 + x1 * .4, w0 * .55), (x0 - ic - .2, w0 * .55)], PAR)
    for i, j in ((0, 1), (1, 2), (3, 4), (4, 5)) if AP else ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5)): dilim(i, j)
    if AP: at.kutu('ust', 11.0, 0, 10.4, 1.1, CAM, CER, 1)
    at.leke('yan', (40, 38, 32), 5, 8, 18, .4, 6); at.leke('alt', KOYU, 5, 10, 20, .6, 4)
    a_ = at.alan['yan']; at.gecis('yan', .80, 1.06)
    # kuyruk yüzeyi çizgileri, ikaz bandı
    at.hat('yan', [(-20.6, 9), (-23.6, 15)], CIZ, .9); at.cok('yan', [(-18.0, 7.4), (-18.7, 7.45), (-18.7, 9.2), (-18.0, 9.2)], (168, 140, 48))
    x0, x1 = KANAT['x']; at.hat('ust', [(x1 + .7, 2.4), (x1 + .7, 8.4)], CIZ, 1)
    for y in (3.6, 5.6, 7.2): at.hat('ust', [(x0, y), (x1, y)], CIZ, .7)
    # küçük karolar
    at.kutu('pal', 0, .0, 1, .16, (70, 72, 68)); at.kutu('pal', .955, 0, 1, 1, (186, 156, 52)); at.kutu('pal', 0, 0, .07, 1, (74, 76, 70)); at.kutu('kpal', .82, 0, 1, 1, (186, 156, 52)); at.kutu('kpal', .6, 0, .72, 1, (170, 168, 158))
    at.kutu('fuze', .88, 0, 1, 1, (28, 30, 30)); at.kutu('fuze', .70, 0, .74, 1, (170, 140, 48)); at.kutu('fuze', .3, 0, .33, 1, (150, 60, 40))
    at.d.rectangle([c * O.SS for c in at.alan['kapak'][:4]], fill=(84, 88, 70))
    for i in range(7):
        q = (.5, .5) if i == 0 else (.5 + .29 * math.cos(i * math.pi / 3), .5 + .29 * math.sin(i * math.pi / 3)); at.daire('kapak', *q, .115, (18, 18, 16), CIZ)
    at.daire('jant', .5, .5, .42, (108, 112, 92), CIZ, 1); at.daire('jant', .5, .5, .14, (60, 62, 52)); at.hat('roket', [(.2, 0), (.2, 1)], CIZ, 1); at.hat('roket', [(.8, 0), (.8, 1)], CIZ, 1)
    at.daire('mercek', .3, .55, .2, (40, 66, 78), (90, 94, 88), 1); at.daire('mercek', .72, .5, .16, (70, 34, 40), (90, 94, 88), 1); at.cok('cam', [(.05, .3), (.5, .95), (.8, .95), (.05, .05)], PAR)
    at.hat('takim', [(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)], (172, 172, 172), 2); at.hat('metal', [(0, .5), (1, .5)], (82, 84, 80), 1.5); at.daire('disk', .5, .5, .4, (84, 86, 80), (36, 36, 34), 1)
    O.alev_ciz(at, 'alev'); at.bitir(os.path.join(A.CIKTI, 'Art', 'Textures', ad + '.tga'), hasar=hasar)
    return at


def alti(x, w, zb, zt, c):
    """Alt pahı olmayan altı köşeli kesit (oyun kamerası altı görmez); açık kullanımda taban yüzü çizilmez."""
    return [(x, w * .86, zb), (x, w, zt - c), (x, w - c, zt), (x, -w + c, zt), (x, -w, zt - c), (x, -w * .86, zb)]


def govde(hasar):
    p = Parca()
    p.sar([alti(*k) for i, k in enumerate(KES) if i not in ATLA], duz=True, uclar=('boya', False)); p.sar([alti(*k) for i, k in enumerate(CK) if i != 2], duz=True, kapali=False)
    x0, x1 = KANAT['x']; yk, zk = KANAT['y'], KANAT['z']
    # rotor direği ve kaporta
    if AP:
        p.sar([alti(5.4, .7, 11.2, 12.1, .3), alti(2.6, 1.15, 11.2, 13.4, .4), alti(-3.6, .6, 11.0, 12.0, .3)], duz=True, kapali=False)
    else:
        p.sar([alti(4.0, .5, 10.4, 11.1, .2), alti(1.4, 1.0, 10.2, 12.6, .4), alti(-5.6, .5, 9.8, 10.8, .2)], duz=True, kapali=False)
    p.boru((ROTOR[0], 0, 12.4), (ROTOR[0], 0, ROTOR[2]), .39, .34, 4, 'metal')
    # burun algılayıcı kulesi
    if AP:
        p.boru((19.4, 0, 4.4), (19.4, 0, 6.0), .85, .85, 6, 'metal'); p.kut(19.2, 21.0, -1.25, 1.25, 4.5, 5.6, 'mercek', alt=False); p.kut(19.4, 20.9, -.55, .55, 7.0, 7.9, 'mercek', alt=False)
    else:
        p.kut(19.2, 21.0, -.62, .62, 5.8, 7.1, 'mercek')
    def yari(g):
        # motorlar: ağız karanlık, arkada egzoz
        if AP: m = [(5.4, 1.1, 3.3), (-1.5, 1.15, 3.35), (-4.6, .8, 3.1)]; mz = (8.6, 11.4); r = .42
        else: m = [(1.4, .75, 1.82), (-3.0, .8, 1.85), (-5.0, .6, 1.7)]; mz = (8.7, 10.7); r = .35
        kes = []
        for i, (x, w, y) in enumerate(m):
            k = .25 if i in (0, 2) else 0; kes.append([(x, y + b, z) for _, b, z in alti(0, w, mz[0] + k, mz[1] - k, r)])
        g.sar(kes, duz=True, uclar=('kara', False)); cy, cz = m[2][2], (mz[0] + mz[1]) / 2
        g.boru((m[2][0] + .2, cy, cz), (m[2][0] - 2.0, cy + (.7 if AP else .55), cz + .35), .8 if AP else .62, .75 if AP else .6, 4, 'egzoz', None, 'kara')
        # kısa kanat
        yb = 1.9 if AP else 1.1
        g.kanat((x0 + .5, x1 - .2, yb, zk + .15), (x0, x1, yk, zk), (.55, .36))
        # füze rayı (dışta) ve roket pilonu
        def levha(x0_, x1_, y, z0, z1): q = [(x1_, y, z1), (x0_, y, z1), (x0_, y, z0), (x1_, y, z0)]; g.yuz(q, 'metal'); g.yuz(q[::-1], 'metal')   # iki yüzlü ince sac
        levha(FX_ - 1.3, FX_ + 1.2, FUZE_Y, zk - 2.4, zk - .1); levha(FX_ - .9, FX_ + .9, ROKET_Y, zk - .75, zk - .1)
        # yatay kuyruk
        if AP: g.kanat((-21.4, -23.8, .5, 7.9), (-21.9, -23.8, 5.4, 7.9), (.34, .2), kapat=False)
        else: g.kanat((-13.4, -15.6, .6, 7.9), (-13.9, -15.6, 4.4, 7.9), (.3, .16), kapat=False)
        # iniş takımı
        if AP:
            g.boru((9.6, 1.9, 4.6), (8.2, 3.5, 1.5), .32, .26, 4, 'boya'); g.boru((8.2, 3.45, 1.2), (8.2, 4.25, 1.2), 1.2, 1.2, 5, 'lastik', None, 'jant')
            g.kut(17.5, 4.2, 1.95, 2.75, 4.0, 5.6, alt=False)              # yanak kutuları (elektronik)
        else:
            for x in (8.4, .2): g.boru((x, .9, 4.0), (x, 3.3, .35), .17, .15, 4, 'metal')
            g.boru((11.0, 3.35, .28), (-3.4, 3.35, .28), .2, .2, 5, 'metal', None, 'metal'); g.boru((11.0, 3.35, .28), (12.6, 3.35, 1.1), .2, .12, 5, 'metal', None, 'metal')
    p.simetrik(yari)
    # kuyruk dikmesi, dişli kutusu, arka teker / kızak
    if AP:
        p.kanat((-19.0, -23.4, 0, 8.6), (-21.6, -24.2, 0, 15.0), (.8, .45), 'yan', dikey=True); p.kanat((-20.4, -22.6, 0, 8.2), (-21.0, -22.4, 0, 6.2), (.4, .25), 'yan', dikey=True, kapat=False)
        p.boru((-19.6, 0, 7.8), (-22.1, 0, 1.2), .38, .24, 3, 'boya'); teker(p, (-22.2, 0, .85), .85, .5, 5)
    else:
        p.kanat((-18.8, -22.6, 0, 8.0), (-21.0, -23.4, 0, 14.2), (.6, .32), 'yan', dikey=True); p.kanat((-19.6, -22.0, 0, 7.8), (-20.6, -21.8, 0, 5.4), (.3, .2), 'yan', dikey=True, kapat=False)
    s = 1 if AP else -1; p.boru((KUYRUK[0], 0, KUYRUK[2]), (KUYRUK[0], KUYRUK[1], KUYRUK[2]), .42, .34, 5, 'metal')
    for y in (.5,) if not AP else ():                          # anten
        x = -13 + y; p.yuz([(x + .8, 0, 8.9), (x - .4, 0, 8.9), (x - .7, 0, 10.4), (x + .1, 0, 10.4)], 'metal'); p.yuz([(x + .8, 0, 8.9), (x - .4, 0, 8.9), (x - .7, 0, 10.4), (x + .1, 0, 10.4)][::-1], 'metal')
    if hasar:
        w = KES[6][1]
        for q in ([(1.5, -w * .5, 12.2), (-1.8, -w * .4, 12.1), (-2.4, -w * 1.5, 13.3), (1.0, -w * 1.7, 13.2)], [(9.4, w + .05, 5.4), (6.8, w + .1, 5.2), (6.4, w + 1.2, 3.8), (9.0, w + 1.3, 4.1)], [(-10.5, .9, 8.8), (-13.2, .75, 8.9), (-13.0, 1.8, 10.0), (-11.2, 1.7, 9.9)]):
            p.yuz(q, 'metal'); p.yuz(q[::-1], 'kara')
    return p


def top():
    """Çene topu, kendi kemiğine göre (TURRET)."""
    p = Parca(); d = Vector(NAMLU) - Vector(TOP)
    p.boru((0, 0, .7), (0, 0, -.35), .8 if AP else .75, .6, 6, 'metal')
    if AP:
        p.kut(-1.4, 1.2, -.35, .35, -.9, -.2, 'metal'); p.boru((1.2, 0, d.z), (d.x, 0, d.z), .2, .18, 4, 'metal')
    else:                                                      # üç namlulu döner top
        p.kut(-.6, 1.3, -.42, .42, -1.0, -.2, 'metal')
        for i in range(3): a = i * 2.094 + .5; p.boru((1.3, .2 * math.cos(a), d.z + .2 * math.sin(a)), (d.x, .2 * math.cos(a), d.z + .2 * math.sin(a)), .13, .13, 3, 'metal')
        
    return p


def pallar(uz, en, n, karo, dik=False, kirik=False, kalin=.16):
    """Ana rotor XY düzleminde (Z ekseni), kuyruk rotoru XZ düzleminde (Y ekseni)."""
    p = Parca()
    for i in range(n):
        c, s = math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n); L = uz * (.52 if kirik and i == 0 else 1); r0 = uz * .06; u1 = L / uz
        # r boyunca: kök ince, sonra tam en; uca doğru hafif aşağı sarkma
        ks = [(r0, en * (.3 if not dik else .5), 0), (L, en * .5, -uz * (.022 if not dik else 0) * u1)]
        def d(r, w, z): return (c * r - s * w, z, s * r + c * w) if dik else (c * r - s * w, s * r + c * w, z)
        for (ra, wa, za), (rb, wb, zb) in zip(ks, ks[1:]):
            ua, ub = ra / uz, rb / uz; h = kalin / 2
            uv = ((ua, 0), (ub, 0), (ub, 1), (ua, 1)); q = [d(ra, -wa, za + h), d(rb, -wb, zb + h), d(rb, wb, zb + h), d(ra, wa, za + h)]; a = [d(ra, -wa, za - h), d(rb, -wb, zb - h), d(rb, wb, zb - h), d(ra, wa, za - h)]
            if dik: q, a = a, q                                # XZ düzleminde el yönü ters
            p.yuz(q, karo, uv); p.yuz(a[::-1], karo, uv[::-1])
    if dik: p.boru((0, -.25, 0), (0, .3, 0), .38, .38, 6, 'metal', None, 'disk')
    else:
        p.boru((0, 0, -.45), (0, 0, .35), .95 if n > 2 else .6, .8 if n > 2 else .5, 6, 'metal', None, 'disk')
        if n == 2: p.kut(-1.5, 1.5, -.5, .5, -.25, .3, 'metal')
        elif AP and not kirik:                                 # rotor üstü radar kubbesi
            h = lambda z, r: [(r * math.cos(2 * math.pi * i / 6), r * math.sin(2 * math.pi * i / 6), z) for i in range(6)]
            p.izgara([h(.35, .9), h(1.5, 1.8), h(2.6, 1.15)], 'boya', True); p.kapak(h(2.6, 1.15), 'boya')
    return p


def hellfire(ust):
    """Rayda yan yana iki füze (tek parça = bir atış)."""
    p = Parca(); z = -.32 if ust else -1.35
    for y in (-.42, .42):
        p.boru((-1.7, y, z), (1.4, y, z), .28, .28, 4, 'fuze'); p.boru((1.4, y, z), (1.95, y, z), .28, 0, 4, 'mercek')
        for dy, dz in ((1, .6 if y > 0 else -.6),) if not (AP and ust) else (): q = [(-.6, y - dy * .15, z - dz * .15), (-1.6, y - dy * .42, z - dz * .42), (-1.6, y + dy * .42, z + dz * .42), (-.6, y + dy * .15, z + dz * .15)]; p.yuz(q, 'kanatcik'); p.yuz(q[::-1], 'kanatcik')
    return p


def roketler():
    """MISSILEUPGRADE: iki roket kovanı (dünya ölçüsü)."""
    p = Parca(); z = KANAT['z'] - 1.5
    for s in (1, -1): p.boru((FX_ - 2.5, s * ROKET_Y, z), (FX_ + 2.5, s * ROKET_Y, z), .8, .8, 6, 'roket', None, 'kapak')
    return p


def takim():
    p = Parca(); e = .05; za, zb = (9.0, 9.0) if AP else (8.3, 8.3)
    def yan(xa, xb, ta, tb):                                   # kuyruk kirişi yan yüzünde bant; ta,tb: yüksekte pay
        a, b = KES[-2], KES[-1]
        def nk(x, t): f = (a[0] - x) / (a[0] - b[0]); g = [a[i] + (b[i] - a[i]) * f for i in range(5)]; return (x, g[1] + e, g[2] + g[4] + (g[3] - g[2] - 2 * g[4]) * t)
        for s in (1, -1): q = [nk(xa, ta), nk(xb, ta), nk(xb, tb), nk(xa, tb)]; q = [(x, s * y, z) for x, y, z in q]; p.yuz(q if s > 0 else q[::-1], 'takim')
        q = [nk(xa, 1), nk(xb, 1)]; zt = [(a[3] + (b[3] - a[3]) * (a[0] - x) / (a[0] - b[0])) + e for x in (xa, xb)]; w = [c[1] - .3 * (KES[-2][4] / .4) for c in q]
        p.yuz([(xa, w[0], zt[0]), (xb, w[1], zt[1]), (xb, -w[1], zt[1]), (xa, -w[0], zt[0])], 'takim')
    yan(-14.4 if AP else -16.0, -17.4 if AP else -18.4, 0, 1)
    x0, x1 = KANAT['x']; yk, z = KANAT['y'], KANAT['z'] + .3
    for s in (1, -1):                                          # kısa kanat ucu
        q = [(x0 - .5, s * (yk - 1.5), z), (x1 + .4, s * (yk - 1.5), z), (x1 + .4, s * (yk - .1), z - .04), (x0 - .5, s * (yk - .1), z - .04)]; p.yuz(q if s < 0 else q[::-1], 'takim')
    lt = [(-19.6, 9.9), (-23.6, 9.9), (-23.8, 11.6), (-20.3, 11.6)] if AP else [(-19.45, 9.7), (-22.75, 9.7), (-22.95, 11.1), (-19.95, 11.1)]
    h = .46 if AP else .34
    for s in (1, -1): q = [(x, s * h, zz) for x, zz in lt]; p.yuz(q[::-1] if s > 0 else q, 'takim')     # dikme bandı
    return p


FZ = [(FX_, s * FUZE_Y, KANAT['z'] - 1.15) for s in (1, -1, 1, -1)]
KEMIK = [('PROPELLER01', ROTOR), ('PROPELLER02', KUYRUK), ('TURRET', TOP), ('MUZZLE01', NAMLU, 'TURRET'), ('TURRETFX01', NAMLU, 'TURRET')] + [(f'WEAPONA{i:02d}', y) for i, y in enumerate(FZ, 1)]
KEMIK += [('WEAPONB01', (FX_ + 2.6, ROKET_Y, KANAT['z'] - 1.5)), ('WEAPONB02', (FX_ + 2.6, -ROKET_Y, KANAT['z'] - 1.5)), ('SMOKE01', (-3, 0, 11.6)), ('SMOKE02', (-6, 2, 10.2)), ('SMOKE03', (-12, 0, 9.2)), ('FLARE01', (-10, 1.2, 6.4)), ('FLARE02', (-10, -1.2, 6.4)), ('ENGINE01', (-7, 3.4 if AP else 2.2, 10.2)), ('ENGINE02', (-7, -3.4 if AP else -2.2, 10.2))]


def uret(ad, hasar):
    O.ATLAS = kaplama(ad, hasar); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}
    k = O.Kurucu(ad, ad, KEMIK, taban=-30)
    g = govde(hasar)
    if AP:                                                     # Apache'de mermi kemik geri bildirimi yok: füzeler gövdeye katılır (kemikler kalır), 4 çizim çağrısı eksilir
        for i in range(4): g.kat(hellfire(i < 2).kaydir(FZ[i]))
    k.koy('GOVDE', g); k.koy('HOUSECOLOR01', takim()); k.koy('TURRET', top(), 'TURRET', dunya=False)
    k.koy('PROPELLER01', pallar(RY, KIRIS, PAL, 'pal', kirik=hasar), 'PROPELLER01', dunya=False)
    k.koy('PROPELLER02', pallar(KR, .62 if AP else .7, 4 if AP else 2, 'kpal', dik=True, kalin=.12), 'PROPELLER02', dunya=False)
    for i in range(0 if AP else 4): k.koy(f'WEAPONA{i + 1:02d}', hellfire(i < 2), f'WEAPONA{i + 1:02d}', dunya=False)
    k.koy('MISSILEUPGRADE', roketler()); k.koy('TURRETFX01', O.alev_mesh(3.4, .75), 'TURRETFX01', dunya=False, mat=k.ates)
    k.dondur({'PROPELLER01': ((0, 0, 1), 24 if AP else 30), 'PROPELLER02': ((0, 1, 0), 36)}, 60); k.yaz('HAM')
    if hasar: return
    k = O.Kurucu(ad + '_P', ad, [('PROPELLER01', (0, 0, 0))])  # koparak uçan pal takımı
    k.koy('PROPELLER01', pallar(RY, KIRIS, PAL, 'pal'), 'PROPELLER01', dunya=False); k.dondur({'PROPELLER01': ((0, 0, 1), 24 if AP else 30)}, 60); k.yaz('HAM')


if __name__ == '__main__':
    A.basla(); ad = 'NW' + sys.argv[3]; uret(ad, False); uret(ad + '_D', True)
