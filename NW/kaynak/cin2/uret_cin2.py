# Zero Hour - NewWorld: NWHelix (eş eksenli iki rotorlu taşıma helikopteri), NWH6 (iki motorlu bombardıman uçağı), NWGenisUs (Geniş Havalimanı), NWYesil (Yeşil Enerji),
# NWMgAlev (yalnız namlu alevi kemikleri), NWHopGH (havalimanının hoparlör direği). Gerçek araçların genel biçiminden kodla çizilir; EA modeli, marka, logo, birlik işareti yoktur.
# abd/uret_taarruz.py ile cin/uret_hoparlor.py üstüne kurulur. Lisans: GPL-3.0-or-later.   Kullanım: python -I uret_cin2.py <OpenSAGE.BlenderPlugin> <çıktı> [model ...]
import math, os, sys
_B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_B] + [os.path.join(_B, '..', k) for k in ('abd', 'cin', 'unite', 'yerli')]
SEC = sys.argv[3:]; sys.argv[3:] = []
import uret_taarruz as U
from uret_taarruz import T, O, A, Parca, Atlas, Vector, levha, S, C, jet_doku, kes, ayak, jet_yaz, taban, hat, yaw
from PIL import Image, ImageEnhance
A.BUTCE.update({'NWHelix': (900, 700, 12), 'NWH6': (500, 450, 10), 'NWGenisUs': (1000, 1000, 6), 'NWYesil': (900, 900, 10), 'NWMgAlev': (50, 50, 4), 'NWHopGH': (300, 300, 2)})
IZD = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}


# ================================================================ Helix
KES = [(27.2, 2.6, 4.0, 6.4, .8), (25.8, 4.4, 2.6, 7.4, 1.2), (21.6, 5.6, 1.9, 12.6, 1.6), (16, 6.1, 1.7, 13.4, 1.8), (-12, 6.1, 1.7, 13.4, 1.8), (-18, 4.6, 3.8, 12.8, 1.4), (-26, 2.4, 7.2, 11.8, .8), (-41, 1.5, 8.6, 11.2, .5)]


def helix(hasar):
    ad = 'NWHelix' + ('_D' if hasar else '')

    def ciz(at, c):
        at.ekle('pal', (170, 446, 420, 476), renk=(48, 50, 48)); at.ekle('radom', (424, 446, 510, 510), renk=(58, 62, 58)); at.kutu('pal', .93, 0, 1, 1, (186, 156, 52))
        for x in (18.6, 13, 6.6, 0, -6, -12, -18, -26, -34): at.hat('yan', [(x, 1), (x, 14)], c, .9); at.hat('ust', [(x, 0), (x, 6)], c, .8)
        at.hat('yan', [(26, 4.6), (-12, 4.6), (-26, 8.4), (-41, 9.4)], c, .8); at.kutu('yan', 1.5, 3, 9.5, 11.4, None, c, 1.4); at.kutu('yan', 14.4, 4, 18, 11.6, None, c, 1.4); at.kutu('yan', 15, 8, 17.4, 10.8, (24, 34, 40), c, 1.2)
        for x in (10.8, 3.4, -2.4, -8): at.daire('yan', x + .6, 8.8, .95, (24, 34, 40), c, 1.2)
        for i in range(5): at.hat('yan', [(5 - i * .7, 14.2), (4.6 - i * .7, 15.6)], (30, 32, 26), 1.4)
        at.leke('yan', (40, 38, 32), 5, 14, 30, .45, 6)
    O.ATLAS = jet_doku(ad, hasar, (-45, 28), 10, (0, 18), (92, 102, 74), (50, 56, 40), (120, 126, 104), 2727, ciz); O.IZ = IZD
    p = Parca(); p.sar([O.sekiz(*k) for k in KES], duz=True, uclar=('radom', 'metal'))
    # motor kaportası: iki hava alığı, dişli kutusu
    p.sar([O.sekiz(14.6, 3.6, 12.6, 15.0, .7), O.sekiz(11, 4.2, 12.6, 16.2, .9), O.sekiz(-6, 4.0, 12.6, 16.2, .9), O.sekiz(-13, 2.2, 12.4, 13.8, .5)], duz=True)
    for s in (1, -1): p.boru((14.5, s * 1.9, 14.0), (15.6, s * 1.9, 14.0), 1.35, 1.2, 8, 'metal', None, 'kara'); p.boru((-4, s * 3.7, 14.6), (-6.2, s * 5.2, 14.8), 1.1, 1.0, 7, 'nozul', None, 'kara')
    p.boru((-.7, 0, 15.6), (-.7, 0, 19.2), 1.5, .8, 7, 'metal'); p.boru((-.7, 0, 19.2), (-.7, 0, 23.6), .5, .45, 6, 'metal')
    # çene radomu ve iniş takımı
    p.boru((20.6, 0, 1.9), (20.6, 0, .7), 3.6, 2.9, 10, 'radom', None, None); p.boru((20.6, 0, .7), (20.6, 0, .3), 2.9, 1.0, 10, 'radom', None, 'radom')
    for s in (1, -1):
        p.boru((17.6, s * 4.8, 3.2), (17.6, s * 6.2, 1.0), .3, .26, 4, 'metal'); O.teker(p, (17.6, s * 6.5, .9), .9, .7, 8)
        p.boru((-4, s * 5.8, 9.5), (-4, s * 9.2, 1.6), .34, .3, 4, 'metal'); p.boru((-4, s * 5.8, 3.2), (-4, s * 9.2, 1.6), .3, .3, 4, 'metal'); O.teker(p, (-4, s * 9.6, 1.4), 1.4, .9, 8)
        # çift dikey kuyruk
        kop = hasar and s < 0
        if not kop: p.kanat((-35.5, -42.5, s * 8.2, 5.8), (-37, -43.6, s * 8.2, 16.4), (.7, .5), 'yan', dikey=True); p.kanat((-35.6, -36.6, s * 7.4, 5.8), (-37, -38, s * 7.4, 16.0), (.3, .2), 'yan', dikey=True)
    p.kanat((-36.4, -41, 1.2 if hasar else 0, 10.6), (-36.4, -41, 8.2, 10.6), (.6, .5)); p.kanat((-36.4, -41, 0, 10.6), (-36.4, -41, -8.2 if not hasar else -4.4, 10.6), (.6, .5))
    # ön cam: iki büyük düz cam, köşe camları, yan ve ayak pencereleri (gövde yüzeyinin 0,07 dışında)
    a, b = O.sekiz(*KES[1]), O.sekiz(*KES[2]); d = O.sekiz(*KES[0]); L = lambda p0, p1, t: tuple(Vector(p0).lerp(Vector(p1), t))

    def cam(q, pay=.09):
        m = sum((Vector(x) for x in q), Vector()) / len(q); q = [Vector(x).lerp(m, pay) for x in q]; n = (q[1] - q[0]).cross(q[2] - q[0]).normalized()
        if n.dot(m - Vector((15, 0, 6))) < 0: q = q[::-1]; n = -n
        p.yuz([tuple(x + n * .07) for x in q], 'cam', ((0, 0), (1, 0), (1, 1), (0, 1))[:len(q)] if len(q) <= 4 else None)
    ma, mb = L(a[2], a[3], .5), L(b[2], b[3], .5)
    if not hasar: cam([a[2], ma, mb, b[2]], .06)
    cam([ma, a[3], b[3], mb], .06); cam([a[1], a[2], b[2], b[1]]); cam([a[3], a[4], b[4], b[3]])
    for i, j in ((0, 1), (4, 5)): cam([L(a[i], a[j], .35), L(a[i], a[j], .97), L(b[i], b[j], .95), L(b[i], b[j], .5)], .1); cam([L(d[i], d[j], .1), L(d[i], d[j], .8), L(a[i], a[j], .62), L(a[i], a[j], .1)], .12)
    for y in (0,): p.boru(tuple(Vector(ma) + Vector((.05, y, .05))), tuple(Vector(mb) + Vector((.05, y, .05))), .16, .16, 4, 'metal')
    p.boru((26.4, 2.0, 6.9), (30.0, 2.0, 7.0), .12, .08, 3, 'metal'); p.boru((-20, 0, 12.6), (-21.6, 0, 15.6), .16, .06, 3, 'metal')
    if hasar: levha(p, [(7, 6.1, 5), (2, 6.1, 5.4), (1.4, 7.6, 3.4), (6.4, 7.8, 3)]); levha(p, [(9, -3, 16.2), (4, -3.4, 16.2), (3.4, -5.2, 17.6), (8, -5, 17.8)]); levha(p, [(21, 3, 12.4), (18, 4, 13.2), (18.4, 5.4, 14.6), (21, 4.6, 14)], 'cam')
    t = Parca()
    for s in (1, -1):
        q = [(11.6, s * 6.17, 11.5), (-11.4, s * 6.17, 11.5), (-11.4, s * 6.17, 10.2), (11.6, s * 6.17, 10.2)]; t.yuz(q if s < 0 else q[::-1], 'takim')
        if hasar and s < 0: continue
        for w in (1, -1): q = [(-37.6, s * 8.2 + w * .4, 11.4), (-42.4, s * 8.2 + w * .3, 11.4), (-43.0, s * 8.2 + w * .28, 14.8), (-38.4, s * 8.2 + w * .36, 14.8)]; t.yuz(q if w > 0 else q[::-1], 'takim')
    MG = (24.6, 0, 2.6); kem = [('PROPELLER01', (-.7, 0, 20.1)), ('PROPELLER02', (-.7, 0, 23.9)), ('CHASSISBONE', (0, 0, 0)), ('MINIGUN', MG), ('MUZZLE03', (29.2, 0, 2.4), 'MINIGUN'), ('TURRETFX03', (29.2, 0, 2.4), 'MINIGUN'),
        ('BOMBWING', (-7.2, 0, 8.6)), ('WEAPONA01', (-6.5, -13, 7.4)), ('WEAPONA02', (-6.5, 13, 7.4)), ('SMOKE01', (-9.2, 3.4, 14.6)), ('SMOKE02', (-9.2, -3.4, 14.6)), ('SMOKE03', (-31, 0, 11)), ('SMOKE04', (12, -3, 13)), ('ENGINE01', (-6, 5, 14.8)), ('ENGINE02', (-6, -5, 14.8))]
    k = O.Kurucu(ad, ad, kem, taban=-30); k.koy('CHASSIS', p); k.koy('HOUSECOLOR01', t)
    g = Parca(); g.kut(-1.6, 1.0, -.7, .7, -.7, .5, 'metal')
    for i in range(3): r = i * 2.094 + .5; g.boru((1.0, .28 * C(r), -.1 + .28 * S(r)), (4.6, .28 * C(r), -.1 + .28 * S(r)), .16, .16, 4, 'metal')
    k.koy('MINIGUN', g, 'MINIGUN', dunya=False)
    w = Parca()
    for s in (1, -1): w.kanat((-4.6, -9.6, s * 6.0, 9.4), (-5.4, -9.4, s * 13.6, 9.0), (.7, .4)); w.boru((-3.6, s * 13, 7.6), (-9.8, s * 13, 7.6), 1.1, 1.0, 7, 'radom', 'metal', 'metal'); w.kut(-8, -5.6, s * 13 - .2, s * 13 + .2, 8.4, 9.2, 'metal')
    k.koy('BOMBWING', w, 'BOMBWING')
    for i, (yon, kr) in enumerate(((1, hasar), (-1, False)), 1):
        r = Parca(); n = 3
        for j in range(n):
            f = 2 * math.pi * j / n + (.5 if i == 2 else 0); c, s = C(f), S(f); R = 39 * (.5 if kr and j == 0 else 1); e = lambda r_, y, z: (c * r_ - s * y, s * r_ + c * y, z)
            q = [e(1.2, -.5, .25), e(R, -1.05, -.5), e(R, 1.05, -.5), e(1.2, .5, .25)]; uv = ((0, 0), (1, 0), (1, 1), (0, 1)); r.yuz(q, 'pal', uv); r.yuz([(x, y, z - .14) for x, y, z in q][::-1], 'pal', uv[::-1])
        r.boru((0, 0, -.5), (0, 0, .5), 1.5, 1.2, 8, 'metal', None, 'metal'); k.koy(f'PROPELLER0{i}', r, f'PROPELLER0{i}', dunya=False)
    k.koy('TURRETFX03', O.alev_mesh(3.6, .8), 'TURRETFX03', dunya=False, mat=k.ates)
    k.dondur({'PROPELLER01': ((0, 0, 1), 24), 'PROPELLER02': ((0, 0, 1), -24)}, 60); k.yaz('HAM')


# ================================================================ bombardıman uçağı: ok kanat, gövde kökünde iki büyük motor, camlı burun
def h6(hasar):
    ad = 'NWH6' + ('_D' if hasar else ''); Z = 5.2

    def ciz(at, c):
        for x in (21, 16, 10, 4, -2, -8, -14, -20): at.hat('ust', [(x, 0), (x, 2)], c, .9); at.hat('yan', [(x, 3), (x, 7.4)], c, .9); at.hat('alt', [(x, 0), (x, 2)], c, .8)
        for y in (6, 10, 14, 18, 22): at.hat('ust', [(7.6 - y * .72, y), (-1.4 - y * .46, y)], c, .8)
        at.hat('ust', [(-2.6, 4), (-10.4, 22)], c, 1.1); at.hat('yan', [(24, 5), (-24, 5.4)], c, .8); at.kutu('alt', -5, 0, 6, 1.2, None, c, 1.6)
        at.cok('ust', [(23.4, 0), (22.8, 1.1), (20.8, 1.5), (20.2, 0)], (28, 40, 48), (150, 152, 148), 1.2); at.cok('yan', [(23.2, 6.0), (22, 6.9), (20.2, 7.1), (20.4, 6.0)], (28, 40, 48), (150, 152, 148), 1.2)
        for x in (24.6, 25.4, 26.2): at.hat('yan', [(x, 3.6), (x, 6.2)], (150, 152, 148), 1.2)
    O.ATLAS = jet_doku(ad, hasar, (-28, 28), 25, (1.6, 15), (150, 154, 152), (100, 104, 104), (186, 188, 184), 6006, ciz); O.IZ = IZD
    p = Parca(); p.sar([kes(27.2, .3, .3, .3, Z - .5), kes(26.2, 1.1, 1.1, 1.0, Z - .3), kes(23.8, 1.6, 1.7, 1.4, Z), kes(20, 1.8, 2.0, 1.6, Z), kes(-8, 1.8, 1.9, 1.6, Z), kes(-19, 1.2, 1.5, .9, Z + .4), kes(-25.6, .7, .9, .5, Z + .8)], uclar=('cam', 'kara'))
    p.sar([kes(27.24, .32, .32, .32, Z - .5), kes(26.2, 1.14, 1.14, 1.04, Z - .3), kes(24.6, 1.5, 1.55, 1.32, Z - .1)], 'cam')                   # camlı burun
    for s in (1, -1):
        kop = hasar and s < 0; u = lambda y: (8.8 - (y - 1.6) * .74, -1.2 - (y - 1.6) * .47); ly = 14 if kop else 24; a, b = u(1.6), u(ly)
        p.kanat((a[0], a[1], s * 1.6, Z + .7), (b[0], b[1] - (1 if kop else 0), s * ly, Z + .1), (1.3, .3)); p.kanat((-19, -23.6, s * .6, Z + 1.6), (-23.4, -26, s * 8.4, Z + 1.7), (.45, .15))
        h = lambda x, w, r: [(x, s * 2.75 + q * w, Z + v * r) for q, v in ((1, 0), (.62, .95), (-.62, .95), (-1, 0), (-.62, -.95), (.62, -.95))]
        p.sar([h(10.2, 1.05, 1.35), h(7, 1.3, 1.5), h(-4, 1.4, 1.5), h(-10, 1.0, 1.1)], 'motor', uclar=('kara', 'nozul'))
        if not kop:                                             # kanat arkasındaki iniş takımı kaportası, kanat altı füze direği yok
            p.boru((-2.4, s * 9.4, Z + .2), (-11.6, s * 9.4, Z + .1), .85, .3, 6, 'motor', 'metal')
            for y in (8, 13): x = u(y)[0]; q = [(x - .6, s * y, Z + .8), (x - 6, s * y, Z + .9), (x - 6.2, s * y, Z + 1.7), (x - 1.4, s * y, Z + 1.5)]; [p.yuz([(a_, b_ + w * .08, c_) for a_, b_, c_ in (q if w < 0 else q[::-1])], 'motor') for w in (1, -1)]
    p.boru((-25.4, 0, Z + .8), (-27.2, 0, Z + .8), .55, .4, 5, 'cam', None, 'kara'); p.boru((-27, .2, Z + .8), (-28.4, .2, Z + .8), .1, .1, 3, 'metal')
    if hasar: p.kanat((-15.6, -23.6, 0, Z + 1.4), (-19.6, -24, 0, Z + 5.4), (.5, .3), 'yan', dikey=True); levha(p, [(3, 1.2, Z + 1.7), (-2, 1.8, Z + 1.2), (-2.4, 1.6, Z + 3), (2, 1, Z + 3.1)]); levha(p, [(-10, -.8, Z + 1.6), (-14, -1.2, Z + 1.4), (-13.4, -1, Z + 3), (-10.6, -.6, Z + 2.9)])
    else: p.kanat((-15.6, -23.6, 0, Z + 1.4), (-22.4, -26.4, 0, Z + 9.2), (.5, .16), 'yan', dikey=True)
    t = Parca()
    if not hasar:
        f = lambda z: (-15.6 - 6.8 * (z - Z - 1.4) / 7.8, -23.6 - 2.8 * (z - Z - 1.4) / 7.8)
        for w in (1, -1): q = [(f(z)[0] + (f(z)[1] - f(z)[0]) * a, w * (.24 - .008 * (z - Z)), z) for z, a in ((Z + 6.0, .07), (Z + 6.0, .95), (Z + 8.0, .95), (Z + 8.0, .07))]; t.yuz(q if w > 0 else q[::-1], 'takim')
        for s in (1, -1): q = [(-4.6, s * 17.6, Z + .52), (-8.6, s * 17.6, Z + .52), (-9.8, s * 20.4, Z + .46), (-6.6, s * 20.4, Z + .46)]; t.yuz(q if s < 0 else q[::-1], 'takim')
    t.yuz([(8, -.9, Z + 1.98), (8, .9, Z + 1.98), (3, .9, Z + 1.98), (3, -.9, Z + 1.98)], 'takim')
    g = Parca(); ayak(g, 17, 0, Z - 1.4, .9, True); [ayak(g, -6, s * 9.4, Z - .4, 1.0) for s in (1, -1)]
    kem = [('WEAPONA01', (0, 0, Z - 1.6))] + [(f'ENGINE0{i+1}', (-10.4, s * 2.75, Z)) for i, s in enumerate((1, -1))] + [('WINGTIP01', (-9.6, 23.8, Z + .1)), ('WINGTIP02', (-9.6, -23.8 * (.58 if hasar else 1), Z + .1)), ('SMOKE01', (-6, 0, Z + 1.8)), ('SMOKE02', (-8, 2.8, Z + 1)), ('SMOKE03', (-8, -2.8, Z + 1)), ('COCKPIT01', (21.6, 0, Z + 1.6))]
    jet_yaz(ad, hasar, p, t, g, kem, ())


# ================================================================ Geniş Havalimanı: bombardıman üssünün pist ve kemik düzeni; kiremit çatılı kule, kırmızı fenerler, yeşil hangar
def cati(p, x, y, r, z, h, karo='kiremit'):
    a = [(x + sx * r, y + sy * r, z + .9) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))]; b = [(x + sx * r * .55, y + sy * r * .55, z + h * .42) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))]; t = (x, y, z + h)
    for i in range(4): j = (i + 1) % 4; p.yuz([a[i], a[j], b[j], b[i]], karo); p.yuz([b[i], b[j], t], karo, ((0, 0), (1, 0), (.5, 1)))
    p.yuz(a[::-1], 'kara')


def genis(kip):
    ad = 'NWGenisUs'; at = U.us_doku(ad, kip); yol = os.path.join(A.CIKTI, 'Art', 'Textures', ad + ('_D' if kip else '') + '.tga'); im = Image.open(yol).convert('RGB'); W = im.size[0] / 512
    def boya(ad_, carp):
        k = tuple(int(c * W) for c in at.alan[ad_][:4]); r, g, b = im.crop(k).split(); im.paste(Image.merge('RGB', [q.point(lambda v, m=m: min(255, int(v * m))) for q, m in zip((r, g, b), carp)]), k[:2])
    boya('kemer', (.72, .86, .62)); boya('duvar', (1.12, 1.04, .86)); boya('alin', (1.0, .62, .5)); im.save(yol)
    at.alan['kiremit'] = (*at.alan['alin'][:4], 0, 1, 0, 1); O.ATLAS = at; O.IZ = IZD; z = .5; E = kip == '_E'
    kem = [('RUNWAY1PARK1HAN', (U.HX[0], 46, z)), ('RUNWAY1PARK2HAN', (U.HX[1], 46, z)), ('RUNWAY1PARKING1', (U.HX[0], 27, z)), ('RUNWAY1PARKING2', (U.HX[1], 27, z)), ('RUNWAY1PREP1', (92, -12, z)), ('RUNWAY1PREP2', (92, -12, z)), ('RUNWAYSTART1', (92, U.PY, z)), ('RUNWAYEND1', (-100, U.PY, z)),
           ('SMOKE01', (U.HX[0], 45, 19)), ('SMOKE02', (U.HX[1], 45, 19 if not E else 8)), ('FIRE01', (82, 58, 10)), ('FIRE02', (U.HX[1] + 10, 30, 6)), ('SPARK01', (80, 32, 7))]
    p = U.bombus(kip)
    if not E:
        cati(p, 82, 58, 11, 24.2, 9)
        for x in (-18,): p.boru((x - 7, 16, .5), (x - 7, 16, 13), .8, .7, 6, 'takim'); p.boru((x + 7, 16, .5), (x + 7, 16, 13), .8, .7, 6, 'takim'); p.kut(x - 9.5, x + 9.5, 15.2, 16.8, 12.6, 14, 'kiremit'); p.kut(x - 7, x + 7, 15.4, 16.6, 10, 11, 'kiremit')
    k = O.Kurucu(ad + kip, ad + ('_D' if kip else ''), kem, taban=20); [yaw(k, f'RUNWAY1{b}', -90) for b in ('PARK1HAN', 'PARK2HAN', 'PARKING1', 'PARKING2')]; k.koy('GOVDE', p); k.koy('HOUSECOLOR01', U.bombus_takim(kip)); k.yaz()


# ================================================================ Yeşil Enerji: iki rüzgar gülü, güneş paneli sıraları, jeotermal kuyu ve buhar bacaları, batarya kapları
def yesil_doku(ad, kip):
    at = Atlas((120, 128, 104), 3030 + len(kip)); at.ekle('ust', (0, 0, 220, 272), (-26, 26), (0, 33), (116, 130, 92)); at.ekle('yan', (0, 274, 220, 292), (-26, 26), (0, 4), U.BET); at.ekle('alt', (0, 294, 20, 304), (-26, 26), (0, 33), U.KOYU)
    at.ekle('panel', (224, 0, 510, 150), renk=(24, 44, 92)); at.ekle('kule', (224, 152, 290, 330), renk=(226, 228, 224)); at.ekle('hol', (292, 152, 510, 230), renk=(176, 178, 168)); at.ekle('batarya', (292, 232, 400, 330), renk=(214, 218, 214)); at.ekle('cati', (402, 232, 510, 330), renk=(84, 122, 84))
    T.karolar(at, (('takim', (228, 228, 228)), ('metal', (104, 108, 110)), ('kara', (15, 15, 15)), ('boru', (176, 180, 178)), ('sari', (206, 164, 44)), ('kanat', (236, 238, 234)), ('beton', (150, 148, 138))), 0, 360, 54, 48)
    at.leke('ust', (86, 104, 66), 16, 14, 34, .6, 6); at.kutu('ust', -26, 0, 26, 3, (138, 134, 122)); at.kutu('ust', 12, 0, 16, 33, (138, 134, 122))
    for i in range(13): at.hat('panel', [(i / 12, 0), (i / 12, 1)], (120, 140, 176), 1.6 if i % 4 == 0 else .7)
    for i in range(7): at.hat('panel', [(0, i / 6), (1, i / 6)], (120, 140, 176), 1.6 if i % 3 == 0 else .7)
    at.cok('panel', [(.1, 0), (.34, 1), (.46, 1), (.22, 0)], (44, 74, 130)); at.gecis('panel', .85, 1.2); at.gecis('kule', .82, 1.04); at.kutu('kule', 0, .06, 1, .1, (150, 40, 34)); at.kutu('kanat', .86, 0, 1, 1, (186, 50, 40))
    for i in range(7): at.kutu('hol', .03 + i * .14, .5, .13 + i * .14, .8, (44, 62, 72), (120, 122, 114), 1.2)
    at.kutu('hol', .42, 0, .54, .42, (72, 78, 82), U.CIZ, 1.4); at.gecis('hol', .75, 1.05)
    for i in range(1, 8): at.hat('batarya', [(i / 8, .1), (i / 8, .9)], (150, 156, 152), 1.4)
    at.kutu('batarya', .06, .72, .3, .92, (72, 176, 84), (40, 90, 46), 1.2); at.cok('batarya', [(.2, .74), (.14, .83), (.18, .83), (.15, .91), (.24, .81), (.19, .81)], (250, 250, 230))
    for i in range(1, 6): at.hat('cati', [(i / 6, 0), (i / 6, 1)], (62, 94, 62), 1.2)
    T.sus(at); T.bitir(at, ad, kip if kip != '_E' else '_D'); return at


GUL = ((-15, -20, 41), (4, 23, 35))


def pervane(R, kirik=False):
    p = Parca()
    for i in range(3):
        f = 2 * math.pi * i / 3; c, s = C(f), S(f); L = R * (.45 if kirik and i == 0 else 1); e = lambda r, w, x: (x, c * w - s * r, s * w + c * r)
        q = [e(.8, -.5, .1), e(L, -.18, -.1), e(L, .2, -.1), e(R * .25, 1.15, .15), e(.8, .5, .1)]; uv = ((0, 0), (1, 0), (1, .5), (.25, 1), (0, 1)); p.yuz(q, 'kanat', uv); p.yuz([(x - .22, y, z) for x, y, z in q][::-1], 'kanat', uv[::-1])
    p.boru((-.6, 0, 0), (1.3, 0, 0), .95, .45, 7, 'metal', None, 'kanat'); return p


def yesil(kip):
    ad = 'NWYesil'; O.ATLAS = yesil_doku(ad, kip); O.IZ = IZD; D, E = kip == '_D', kip == '_E'; p = Parca(); taban(p, 26, 33)
    # güneş paneli sıraları: +X'e (öne) eğik
    for i, x in enumerate((21.5, 13.5, 5.5)):
        for j, (y0, y1) in enumerate(((-30, -19), (-17.5, -6.5))):
            if E and (i + j) % 2: levha(p, [(x - 3, y0, .7), (x + 3, y0 + 1, .8), (x + 2.4, y1 - 2, 1.4), (x - 2.8, y1, 2.2)], 'panel'); continue
            h0, h1 = 1.6, 5.4; q = [(x + 2.8, y0, h0), (x + 2.8, y1, h0), (x - 2.4, y1, h1), (x - 2.4, y0, h1)]; p.yuz(q, 'panel', ((0, 0), (1, 0), (1, 1), (0, 1))); p.yuz([(a - .1, b, c - .25) for a, b, c in q][::-1], 'metal')
            for y in (y0 + 1.6, y1 - 1.6): p.boru((x - 1.4, y, .5), (x - 1.4, y, 4.6), .22, .22, 4, 'metal')
    # jeotermal: kuyu başı, ısı eşanjörü binası, iki kısa buhar bacası
    hb = 8.5 if not E else 4.5; p.kut(-22, -8, -8, 8, .5, hb, 'hol', alt=False); p.yuz([(-22, -8, hb + .04), (-8, -8, hb + .04), (-8, 8, hb + .04), (-22, 8, hb + .04)], 'cati' if not E else 'kara')
    for y in (-3.6, 3.6):
        if E and y > 0: p.boru((-15, y, hb), (-15, y, hb + 2), 2.6, 2.4, 9, 'beton', None, 'kara')
        else: p.boru((-15, y, hb), (-15, y, hb + 6.5), 2.9, 2.1, 9, 'beton', None, 'kara')
    p.boru((0, 1.5, .5), (0, 1.5, 4.6), 1.5, 1.2, 8, 'metal', None, 'metal'); hat(p, [(0, 1.5, 3.2), (-4, 1.5, 3.2), (-8, 1.5, 3.2)], .7, 'boru'); hat(p, [(0, 1.5, 5.0), (0, 6, 5.0), (-8, 6, 5.0)] if not E else [(0, 1.5, 4), (-3, 5, .9)], .6, 'sari'); p.boru((0, 1.5, 4.6), (0, 1.5, 6.4), .5, .5, 6, 'sari', None, 'metal')
    # batarya kapları (ön sağ) ve trafo
    for i, y in enumerate((6, 13.5, 21)):
        h = 5.4 if not (E and i == 1) else 2.6; p.kut(17.5, 24, y - 2.8, y + 2.8, .5, h, 'batarya', alt=False)
    p.kut(18, 23, 27, 31, .5, 4.4 if not E else 2.2, 'metal', alt=False)
    if not E: [p.boru((x, 29, 4.4), (x, 29, 6.6), .32, .22, 4, 'sari') for x in (19.2, 21.8)]
    kem = [('BUHAR01', (-15, -3.6, hb + 6.6)), ('BUHAR02', (-15, 3.6, hb + 6.6)), ('SMOKE01', (-15, 0, 9)), ('SMOKE02', (20.5, 13.5, 6)), ('FIRE01', (-10, 4, 6)), ('FIRE02', (14, -13, 3)), ('SPARK01', (20.5, 13.5, 5.6))]
    for i, (x, y, z) in enumerate(GUL):
        kir = (D and i == 1) or E; h = z * (.42 if E and i else .75 if kir else 1); r = lambda q: 1.5 - .75 * q / z; p.boru((x, y, .5), (x, y, 1.4), 2.4, 2.2, 8, 'beton', None, 'beton'); p.boru((x, y, 1.4), (x, y, h), r(0), r(h), 8, 'kule', None, 'kara' if kir else 'metal')
        if not kir: p.kut(x - 3.4, x + 1.6, y - .9, y + .9, z - .8, z + 1.0, 'kule'); kem.append((f'PERVANE0{i+1}', (x + 2.3, y, z + .1)))
        else: levha(p, [(x + 1, y + 2, .7), (x + 11, y + 4, .7), (x + 11, y + 5, 2.4), (x + 1, y + 3.4, 2.4)], 'kule')
    if D: levha(p, [(6, -12, 2.4), (10, -10, 1.2), (9, -7, 3), (5, -8, 4.4)], 'panel')
    t = Parca(); z0, z1 = (6.4, 8) if not E else (2.8, 4)
    t.yuz([(-7.94, -7.4, z0), (-7.94, 7.4, z0), (-7.94, 7.4, z1), (-7.94, -7.4, z1)], 'takim'); t.yuz([(-21.6, -8.06, z0), (-8.4, -8.06, z0), (-8.4, -8.06, z1), (-21.6, -8.06, z1)], 'takim'); t.yuz([(-8.4, 8.06, z0), (-21.6, 8.06, z0), (-21.6, 8.06, z1), (-8.4, 8.06, z1)], 'takim')
    for y in (6, 21): t.yuz([(24.06, y - 2.4, 4), (24.06, y + 2.4, 4), (24.06, y + 2.4, 5.1), (24.06, y - 2.4, 5.1)], 'takim')
    k = O.Kurucu(ad + kip, ad + ('_D' if kip else ''), kem, taban=5); k.koy('GOVDE', p); k.koy('HOUSECOLOR01', t); dn = {}
    for i, (x, y, z) in enumerate(GUL):
        if (D and i == 1) or E: continue
        k.koy(f'PERVANE0{i+1}', pervane(13 if i == 0 else 11), f'PERVANE0{i+1}', dunya=False); dn[f'PERVANE0{i+1}'] = ((1, 0, 0), 3)
    if dn: k.dondur(dn, 120)
    k.yaz('HAM' if dn else 'HM')


# ================================================================ makineli tüfek alevi: gövde çizimi yok, yalnız kemik ve namlu alevi
def mgalev():
    at = Atlas((20, 20, 20), 9); at.ekle('alev', (0, 446, 160, 510), renk=(0, 0, 0)); O.alev_ciz(at, 'alev'); at.bitir(os.path.join(A.CIKTI, 'Art', 'Textures', 'NWMgAlev.tga')); O.ATLAS = at
    y = os.path.join(A.CIKTI, 'Art', 'Textures', 'NWMgAlev.tga'); im = Image.open(y).convert('RGB').resize((128, 128), Image.LANCZOS); im.save(y)
    k = O.Kurucu('NWMgAlev', 'NWMgAlev', [('MUZZLE01', (2.5, 0, 14.6)), ('TURRETFX01', (2.5, 0, 14.6))], taban=-30); k.koy('TURRETFX01', O.alev_mesh(3.2, .8), 'TURRETFX01', dunya=False, mat=k.ates); k.yaz()


def hop():
    import uret_hoparlor as H
    A.BUTCE.update({'NWHopGH': (300, 300, 2)}); O.ATLAS = H.doku(); H.kule('NWHopGH', (-106, 66))


if __name__ == '__main__':
    A.basla()
    for ad, f in (('NWHelix', lambda: [helix(k) for k in (False, True)]), ('NWH6', lambda: [h6(k) for k in (False, True)]), ('NWGenisUs', lambda: [genis(k) for k in ('', '_E', '_D')]), ('NWYesil', lambda: [yesil(k) for k in ('', '_E', '_D')]), ('NWMgAlev', mgalev), ('NWHopGH', hop)):
        if not SEC or ad in SEC: f()
