# Zero Hour - NewWorld: tek motorlu, tek kuyruklu avcı (NWF16, NWF16_D). Kodla sıfırdan; logo/işaret yok. Lisans: GPL-3.0-or-later.
# Kullanım: python -I uret_f16.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü>
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O
from ortak import A, Parca, Atlas, elips, sekiz, teker
from mathutils import Vector

UST, KOYU, ALT, CIZ, ACIK = (126, 134, 140), (92, 100, 108), (158, 165, 169), (74, 81, 88), (172, 180, 184)
YER = {'fz': 5.5}


def kaplama(ad, hasar):
    at = Atlas(UST, 1903)
    at.ekle('ust', (0, 0, 512, 160), (-18.6, 18.4), (0, 12.2), UST); at.ekle('alt', (0, 160, 512, 256), (-18.6, 18.4), (0, 12.2), ALT)
    at.ekle('yan', (0, 256, 512, 408), (-18.6, 18.4), (1.8, 13.6), UST)
    for i, (k, r) in enumerate((('takim', (226, 226, 226)), ('metal', (96, 98, 100)), ('lastik', (38, 37, 36)), ('jant', (150, 152, 150)), ('nozul', (84, 78, 72)), ('kara', (20, 21, 23)), ('govdegri', ALT), ('kapakic', (198, 200, 196)))):
        at.ekle(k, (i * 64, 410, i * 64 + 62, 460), renk=r)
    at.ekle('fuze', (0, 462, 190, 510), renk=(196, 198, 196)); at.ekle('alev', (194, 462, 340, 510), renk=(0, 0, 0)); at.ekle('kanatcik', (344, 462, 400, 510), renk=(160, 164, 166)); at.ekle('kokpit', (404, 462, 508, 510), renk=(30, 38, 44))
    # üst: gövde + sırt koyu gri, kanat uçları açık
    at.leke('ust', KOYU, 9, 28, 60, .85, 5); at.cok('ust', [(18.4, 0), (18.4, .4), (11, 1.5), (3, 2.2), (-3, 2.6), (-10, 2.2), (-18.6, 1.6), (-18.6, 0)], (104, 112, 119))
    at.leke('yan', KOYU, 5, 24, 44, .7, 5)
    at.cok('yan', [(-18.6, 1.8), (18.4, 1.8), (18.4, 4.9), (8, 4.7), (-4, 4.6), (-18.6, 4.8)], ALT)
    at.cok('yan', [(18.6, 3), (15.4, 3), (15.4, 8), (18.6, 8)], (88, 92, 96)); at.cok('ust', [(18.4, 0), (15.4, 0), (15.4, 3), (18.4, 3)], (88, 92, 96)); at.cok('alt', [(18.4, 0), (15.4, 0), (15.4, 3), (18.4, 3)], (88, 92, 96))
    for ad_ in ('ust', 'alt'):                                 # kanat ve yatay kuyruk panelleri
        c = CIZ if ad_ == 'ust' else (126, 132, 136)
        at.hat(ad_, [(-3.4, 2.4), (-5.6, 11.2)], c, .8); at.hat(ad_, [(-5.6, 2.6), (-6.3, 8.6)], c, 1.6); at.hat(ad_, [(-5.6, 2.6), (-7.4, 2.7)], c, 1.2); at.hat(ad_, [(-6.3, 8.6), (-7.2, 8.7)], c, 1.2)
        at.hat(ad_, [(2.0, 2.3), (-4.9, 10.9)], c, 1.4)        # ön kenar flabı
        for y in (4.2, 6.2, 8.4): at.hat(ad_, [(1.2 - (y - 2.3) * .8, y), (-5.8, y)], c, .6)
        at.hat(ad_, [(-13.6, 2.6), (-15.6, 6.2)], c, .8); at.hat(ad_, [(-13.2, 2.0), (-16.4, 2.0)], c, 1)
        for x in (12.8, 8.5, 3.4, -.5, -4.8, -8.4, -12.2, -15.3): at.hat(ad_, [(x, 0), (x, 2.2)], c, .7)
        at.hat(ad_, [(14, .75), (3, 1.25), (-15, 1.2)], c, .6)
        at.cok(ad_, [(2.9, 2.35), (3.4, 2.35), (-4.4, 11.6), (-4.9, 11.6)], ACIK)
    at.kutu('ust', -11.6, .15, -8.8, .5, (70, 76, 82), CIZ); at.kutu('ust', 1.2, 0, 2.6, .5, (76, 82, 88), CIZ)
    at.hat('alt', [(6.4, .9), (2.4, .9), (2.4, 0)], (110, 116, 120), 1); at.kutu('alt', -4.6, 1.2, -.4, 2.1, None, (110, 116, 120), 1)
    # kabin camı: kaplama izdüşümle oturur
    cam, cer = (24, 34, 42), (78, 86, 92)
    at.cok('yan', [(12.6, 6.35), (11.4, 7.0), (10, 7.8), (8, 8.7), (5.8, 8.7), (3.2, 7.9), (3.2, 6.75), (8, 6.55)], cam)
    at.cok('yan', [(11.0, 7.0), (9.6, 7.65), (7.6, 8.15), (6.4, 7.9), (9.4, 7.0)], (74, 100, 114)); at.cok('yan', [(8.2, 8.1), (7.0, 8.3), (6.2, 8.2), (7.6, 7.7)], (126, 152, 162))
    at.hat('yan', [(5.6, 6.6), (5.2, 8.7)], cer, 2.2); at.hat('yan', [(12.8, 6.32), (8, 6.5), (3, 6.75)], cer, 1.6)
    at.cok('ust', [(12.6, 0), (11.4, .7), (9, 1.05), (6, 1.0), (3.2, .7), (3.2, 0)], cam); at.cok('ust', [(11.2, 0), (10.4, .5), (8.4, .6), (7.2, 0)], (92, 122, 136)); at.hat('ust', [(5.4, 0), (5.4, 1.1)], cer, 2.2)
    # yan paneller, hava alığı çizgisi, dümen, namlu yuvası
    for x in (12.8, 3.4, -.5, -4.8, -8.4, -12.2, -15.3): at.hat('yan', [(x, 2.2), (x, 6.9)], CIZ, .7)
    at.hat('yan', [(14, 5.3), (-15, 5.4)], CIZ, .6); at.hat('yan', [(7.6, 4.2), (-6, 4.1)], (96, 102, 106), 1.4)
    at.hat('yan', [(-15.0, 7.4), (-16.3, 12.6)], CIZ, 1.8); at.hat('yan', [(-7.6, 7.2), (-15.6, 7.3)], CIZ, .8); at.hat('yan', [(-10.6, 8.6), (-15.3, 8.6)], CIZ, .6); at.hat('yan', [(-13, 10.8), (-15.8, 10.8)], CIZ, .6)
    at.cok('yan', [(3.4, 5.7), (5.0, 5.75), (5.0, 6.05), (3.4, 6.0)], (46, 48, 50)); at.kutu('yan', -10, 4.6, -8.2, 5.0, (70, 76, 80), CIZ); at.kutu('yan', 11, 4.5, 12.2, 5.0, None, CIZ)
    at.cok('yan', [(-15.4, 2), (-18.6, 2), (-18.6, 7), (-15.4, 7)], (90, 86, 80))
    for i in range(6): at.hat('yan', [(-15.6, 4.2 + i * .5), (-18.4, 4.3 + i * .46)], (54, 50, 46), 1)
    at.leke('alt', (120, 124, 126), 8, 6, 16, .5, 4); at.gecis('yan', .84, 1.08)
    at.hat('takim', [(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)], (176, 176, 176), 2)
    for i in range(8): at.hat('nozul', [(i / 8, 0), (i / 8, 1)], (44, 40, 38), 2)
    at.hat('nozul', [(0, .5), (1, .5)], (120, 108, 96), 2); at.daire('jant', .5, .5, .45, (92, 94, 94), (60, 60, 60), 1); at.daire('jant', .5, .5, .16, (200, 200, 196))
    at.kutu('fuze', .72, 0, .80, 1, (150, 128, 52)); at.kutu('fuze', .45, 0, .50, 1, (92, 84, 60)); at.kutu('fuze', .93, 0, 1, 1, (54, 58, 62)); at.kutu('metal', .1, .1, .9, .9, None, (70, 72, 74), 1)
    O.alev_ciz(at, 'alev'); at.bitir(os.path.join(A.CIKTI, 'Art', 'Textures', ad + '.tga'), hasar=hasar)
    return at


def fuze(p, x, y, z, boy, r, kuyruk=.85):
    p.boru((x, y, z), (x + boy * .88, y, z), r, r, 5, 'fuze'); p.boru((x + boy * .88, y, z), (x + boy, y, z), r, 0, 5, 'metal')
    for xa, h in ((x + .05, kuyruk),):                        # tek kanat takımı: çapraz iki levha
        for dy, dz in ((1, 1), (1, -1)):
            q = [(xa + 1.3, y - dy * r, z - dz * r), (xa, y - dy * h, z - dz * h), (xa, y + dy * h, z + dz * h), (xa + 1.3, y + dy * r, z + dz * r)]
            p.yuz(q, 'kanatcik'); p.yuz(q[::-1], 'kanatcik')


def govde(hasar):
    p = Parca()
    kes = [(18.3, 5.15, 0, 0, 0), (15.6, 5.26, .8, .76, .8), (11.2, 5.5, 1.42, 1.17, 1.37), (-1.5, 5.58, 2.1, 1.45, 1.62),
           (-15.6, 5.4, 1.42, 1.42, 1.42)]
    p.sar([elips(*k, n=8, us=2.2) for k in kes])
    # lüle: dış koni + içe çekik karanlık disk
    n = 6; h = lambda x, r: [(x, r * math.cos(2 * math.pi * i / n), 5.4 + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    p.sar([h(-15.6, 1.42), h(-18.0, .98)], 'nozul'); p.kapak(h(-17.8, .97)[::-1], 'kara')
    # kabin + sırt
    ks = lambda x, w, zt, zb=5.9: [(x, w * math.cos(math.pi * i / 4), zb + (zt - zb) * math.sin(math.pi * i / 4)) for i in range(5)]
    p.sar([ks(12.9, .1, 6.35), ks(9.8, 1.03, 8.1), ks(7.0, 1.1, 8.62), ks(2.6, .87, 7.67), ks(-13.5, .5, 6.97)], kapali=False)
    # altta hava alığı: gülümseyen kesit, açık ağız
    ag = lambda x, w, zt, zb, g=0: [(x + g * (1 if i in (0, 5) else 0), y, z) for i, (y, z) in enumerate(((w, zt), (w * .95, zt - (zt - zb) * .55), (w * .45, zb), (-w * .45, zb), (-w * .95, zt - (zt - zb) * .55), (-w, zt)))]
    dis = [ag(7.8, 1.75, 4.55, 2.25, .7), ag(-2, 1.82, 4.9, 2.45), ag(-14.5, .9, 4.4, 4.0)]
    dis = [r[::-1] for r in dis]                               # alt yarı: yön +X'ten saat tersi
    p.sar(dis, kapali=False)
    ic = [(x - .02, y * .86, 4.42 if i in (0, 5) else z + .26) for i, (x, y, z) in enumerate(dis[0])]; der = [(6.6, y * .8, z) for _, y, z in ic]
    for i in range(6):
        k = (i + 1) % 6; p.yuz([dis[0][i], dis[0][k], der[k], der[i]], 'kapakic')
    p.kapak(der, 'kara')

    def yari(g):
        # kök uzantısı (LERX) + kanat gövde geçişi
        g.iz([(10.2, 1.35, 5.75), (3.9, 2.9, 5.7), (2.0, 2.9, 5.7), (5.0, 1.35, 5.75)], 'ust'); g.iz([(10.2, 1.35, 5.75), (3.9, 2.9, 5.6), (2.0, 2.9, 5.6), (5.0, 1.35, 5.7)][::-1], 'alt')
        g.iz([(4.4, 2.0, 5.85), (-7.6, 1.9, 5.95), (-7.4, 3.0, 5.66), (2.4, 3.2, 5.7)][::-1], 'ust')
        # kanat
        g.kanat((3.6, -7.4, 2.0, 5.55), (-4.5, -7.1, 11.2, 5.5), (.62, .2))
        # yatay kuyruk
        g.kanat((-11.6, -16.6, 1.5, 5.1), (-15.0, -17.1, 7.0, 4.5), (.42, .14), kapat=False)
        def levha(q, karo): g.yuz(q, karo); g.yuz(q[::-1], karo)      # iki yüzlü ince sac: pilon ve yüzgeç
        q = [(-8.6, 1.2, 4.1), (-12.4, 1.2, 4.1), (-12.2, 1.75, 2.75), (-9.9, 1.75, 2.75)]; g.cift(q, 'yan')   # karın altı yüzgeci
        for y in (5.0, 7.9):                                   # pilonlar
            a = (y - 5) * .7; levha([(.6 - a, y, 5.5), (-5.8, y, 5.5), (-5.0, y, 4.5), (-.3 - a, y, 4.5)], 'govdegri')
        # harici yakıt tankı kanat kökünde: silüete dolgunluk
        levha([(1.2, 3.4, 5.5), (-4.2, 3.4, 5.5), (-3.6, 3.4, 4.3), (.8, 3.4, 4.3)], 'govdegri')
        g.boru((-3.6, 3.4, 3.85), (-6.6, 3.4, 3.85), .64, 0, 4, 'govdegri', faz=math.pi / 4); g.boru((-3.6, 3.4, 3.85), (1.4, 3.4, 3.85), .64, .64, 4, 'govdegri', faz=math.pi / 4); g.boru((1.4, 3.4, 3.85), (4.2, 3.4, 3.85), .64, 0, 4, 'govdegri', faz=math.pi / 4)
    p.simetrik(yari)
    fuze(p, -9.0, 11.85, 5.5, 7.6, .26); fuze(p, -9.0, -11.85, 5.5, 7.6, .26)
    # dikey kuyruk ve dibi
    p.kanat((-6.2, -16.4, 0, 6.8), (-13.6, -17.0, 0, 13.3), (.55, .2), 'yan', dikey=True); p.kut(-17.4, -14.2, -.4, .4, 6.5, 7.35, alt=False)
    p.boru((18.1, 0, 5.15), (19.4, 0, 5.12), .05, 0, 3, 'metal')
    if hasar:                                                  # sarkan paneller, kopuk uç, yırtık
        for q in ([(-6.4, 6.2, 5.7), (-8.4, 6.6, 6.7), (-8.0, 8.5, 6.4), (-6.3, 8.3, 5.6)], [(1.5, -1.6, 7.0), (-1.2, -2.6, 8.0), (-1.8, -1.6, 7.8), (-.4, -.9, 7.1)], [(-12.5, 1.3, 6.4), (-14.4, 2.3, 7.4), (-15.2, 1.6, 7.0), (-13.8, .9, 6.7)]):
            p.yuz(q, 'metal'); p.yuz(q[::-1], 'kara')
    return p


def hasar_isle(p):
    """Sağ (-Y) kanat ucu kopar: 8,6'nın ötesindeki köşeler kırık hatta çekilir."""
    v = []; sil = {i for i, c in enumerate(p.v) if c[1] < -10.9 and c[0] > -11}
    for i, (x, y, z) in enumerate(p.v):
        if y < -9.6 and x > -11:
            f = (i * 37 % 11) / 11; y2 = -8.7 - .9 * f; x = -3.0 + (x + 3.0) * .55 - 1.4; v.append((x - .6 * f, y2, 5.45 + (z - 5.5) * .4))
        else: v.append((x, y, z))
    eski = [c[1] for c in p.v]; p.v = v; f, u = [], []
    for a, b in zip(p.f, p.uv):                                # kopan füze/ray ve yozlaşan yüzler
        if set(a) <= sil and not all(abs(eski[i] + 11.2) < .12 for i in a): continue
        q = [Vector(p.v[i]) for i in a]; n = sum(((q[i] - q[0]).cross(q[i + 1] - q[0]) for i in range(1, len(q) - 1)), Vector())
        if n.length > .02: f.append(a); u.append(b)
    p.f, p.uv = f, u


def inis_takimi():
    p = Parca()
    p.boru((5.6, 0, 2.6), (6.0, 0, .75), .16, .13, 5, 'metal'); teker(p, (6.0, 0, .72), .72, .5, 5)
    
    def yari(g):
        g.boru((-2.2, 1.2, 3.2), (-2.8, 2.6, 1.0), .2, .17, 5, 'metal')
        teker(g, (-2.8, 2.85, .95), .95, .6, 5)
        q = [(-4.4, 1.5, 3.1), (-.6, 1.5, 3.1), (-.9, 2.5, 2.0), (-4.2, 2.5, 2.0)]; g.yuz(q, 'kapakic'); g.yuz(q[::-1], 'kapakic')
    p.simetrik(yari)
    return p


def takim(hasar):
    p = Parca(); e = .05
    for s in (1, -1):                                          # kuyruk bandı
        def fin(x, z): t = (z - 6.8) / 6.5; le, te = -6.2 - 7.4 * t, -16.4 - .6 * t; m = le + (te - le) * .35; h = .275 - .175 * t; return s * (h * ((x - te) / (m - te) if x < m else (le - x) / (le - m)) + e)
        A_ = lambda z: (-6.2 - 7.4 * (z - 6.8) / 6.5, -16.4 - .6 * (z - 6.8) / 6.5)
        for a, b in ((.03, .35), (.35, .98)):
            q = []
            for z, t in ((10.5, b), (10.5, a), (12.4, a), (12.4, b)):
                le, te = A_(z); x = le + (te - le) * t; q.append((x, fin(x, z), z))
            p.yuz(q if s < 0 else q[::-1], 'takim')
        if hasar and s < 0: continue
        for ya, yb in ((9.0, 10.4),):                          # kanat bandı
            q = []
            f = lambda y: (y - 2) / 9.2
            for y, t in ((ya, .06), (yb, .06), (yb, .35), (ya, .35)): q.append((y, t))
            for t0, t1 in ((.06, .35), (.35, .95)):
                r = []
                for y, t in ((ya, t0), (ya, t1), (yb, t1), (yb, t0)):
                    g = f(y); le, te = 3.6 - 8.1 * g, -7.4 + .3 * g; h = (.31 - .21 * g) * (t / .35 if t <= .35 else (1 - t) / .65); r.append((le + (te - le) * t, s * y, 5.55 - .05 * g + h + e))
                p.yuz(r if s < 0 else r[::-1], 'takim')
    q = lambda x, w, z: ((x, -w, z), (x, w, z))                # sırt şeridi
    (a, b), (c, d) = q(1.8, .34, 7.62), q(-5.4, .3, 7.30)
    p.yuz([a, b, d, c], 'takim')
    return p


FUZE = [(-5.4, 5.0, 4.3), (-5.4, -5.0, 4.3), (-7.0, 7.9, 4.3), (-7.0, -7.9, 4.3)]
KEMIK = [(f'WEAPONA{i:02d}', y) for i, y in enumerate(FUZE, 1)] + [('ENGINE01', (-17.6, 0, 5.4)), ('BURNERFX01', (-17.2, 0, 5.4)), ('WINGTIP01', (-7.2, 11.3, 5.5)), ('WINGTIP02', (-7.2, -11.3, 5.5)),
         ('SMOKE01', (-9, 0, 7.0)), ('SMOKE02', (-2, 1.6, 6.8)), ('SMOKE03', (-13, -1.0, 6.4)), ('FLARE01', (-15, 0, 4.0)), ('FLARE02', (-15, 1.6, 5.2)), ('FLARE03', (-15, -1.6, 5.2)), ('COCKPIT01', (8, 0, 7.4))]


def uret(ad, hasar):
    O.ATLAS = kaplama(ad, hasar); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}
    k = O.Kurucu(ad, ad, KEMIK, taban=-30); g = govde(hasar)
    if hasar: hasar_isle(g)
    k.koy('GOVDE', g); k.koy('HOUSECOLOR01', takim(hasar)); k.koy('LANDINGGEAR', inis_takimi())
    for kad, (x, y, z) in KEMIK[:4]:
        p = Parca(); fuze(p, x, y, z, 6.4, .27); k.koy(kad, p, kad)
    k.koy('BURNERFX01', O.alev_mesh(-7.5, 1.0), 'BURNERFX01', dunya=False, mat=k.ates)
    k.yaz()


if __name__ == '__main__':
    A.basla(); uret('NWF16', False); uret('NWF16_D', True)
