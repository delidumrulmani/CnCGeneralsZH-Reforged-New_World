# Zero Hour - NewWorld: NWKomur (kömür santrali), NWGaz (doğal gaz santrali), NWBombUs (bombardıman üssü), NWQuad (dört pervaneli silahlı dron), NWB1, NWB52, NWSr72.
# Gerçek yapıların ve uçakların genel biçiminden kodla çizilir; marka, logo, birlik işareti yoktur. unite/ ve yerli/ortak2.py üstüne kurulur. Lisans: GPL-3.0-or-later.
# Kullanım: python -I uret_taarruz.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü> [model ...]
import math, os, sys
_B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_B] + [os.path.join(_B, '..', k) for k in ('unite', 'yerli')]
ISTENEN = sys.argv[3:]; sys.argv[3:] = []
import bpy
import ortak2 as T
from ortak2 import O, A, Parca, Atlas, Vector, levha
A.BUTCE.update({'NWKomur': (900, 900, 6), 'NWGaz': (900, 900, 6), 'NWBombUs': (900, 900, 6), 'NWQuad': (300, 300, 14), 'NWB1': (500, 450, 10), 'NWB52': (500, 450, 10), 'NWSr72': (500, 450, 9)})
S, C = math.sin, math.cos


def yaw(k, ad, der):
    """Kemiği düşey eksende döndürür (birim dönüş = +Y'ye bakan kemik)."""
    bpy.context.view_layer.objects.active = k.rig; bpy.ops.object.mode_set(mode='EDIT'); b = k.rig.data.edit_bones[ad]; t = math.radians(der)
    b.tail = b.head + Vector((-S(t), C(t), 0)); b.roll = 0; bpy.ops.object.mode_set(mode='OBJECT')


# ================================================================ santraller
BET, KOYU, CIZ = (138, 134, 124), (98, 96, 90), (70, 68, 64)


def san_doku(ad, kip, gaz):
    at = Atlas(BET, (881 if gaz else 880) + len(kip)); at.ekle('ust', (0, 0, 220, 220), (-22, 22), (0, 30), (112, 110, 104)); at.ekle('yan', (0, 222, 220, 250), (-22, 22), (0, 4), BET); at.ekle('alt', (0, 252, 20, 262), (-22, 22), (0, 30), KOYU)
    at.ekle('tugla', (224, 0, 384, 128), renk=(132, 78, 58)); at.ekle('panel', (386, 0, 510, 128), renk=(134, 142, 146)); at.ekle('cati', (224, 130, 384, 226), renk=(92, 94, 94)); at.ekle('baca', (386, 130, 446, 330), renk=(170, 164, 152))
    at.ekle('komur', (224, 228, 384, 330), renk=(26, 26, 28)); at.ekle('hol', (0, 264, 220, 330), renk=(150, 150, 140)); at.ekle('kure', (448, 130, 510, 330), renk=(214, 214, 206)); at.ekle('bant', (0, 332, 220, 356), renk=(86, 84, 78))
    T.karolar(at, (('takim', (228, 228, 228)), ('metal', (92, 96, 98)), ('kara', (15, 15, 15)), ('boru', (176, 176, 168)), ('sari', (206, 164, 44)), ('kafes', (58, 60, 60)), ('ates', (230, 110, 30))), 0, 360, 54, 48)
    at.leke('ust', (74, 72, 68), 14, 10, 26, .55, 6)
    if not gaz: at.leke('ust', (34, 33, 33), 7, 14, 30, .75, 6)
    for x in range(-22, 23, 7): at.hat('ust', [(x, 0), (x, 30)], (88, 86, 80), .8)
    for y in range(0, 31, 6): at.hat('ust', [(-22, y), (22, y)], (88, 86, 80), .8)
    for i in range(16):                                        # tuğla: derz ve iki sıra pencere
        at.hat('tugla', [(0, i / 16), (1, i / 16)], (112, 66, 50), .7)
    for z in (.18, .52):
        for x in range(6): at.kutu('tugla', .06 + x * .155, z, .15 + x * .155, z + .2, (44, 54, 60), (92, 56, 44), 1.2); at.hat('tugla', [(.105 + x * .155, z), (.105 + x * .155, z + .2)], (120, 124, 120), .8)
    at.kutu('tugla', 0, .9, 1, 1, (150, 146, 134)); at.gecis('tugla', .62, 1.08)
    for i in range(17): at.hat('panel', [(i / 16, 0), (i / 16, 1)], (108, 116, 120), 1)
    at.hat('panel', [(0, .5), (1, .5)], (96, 102, 106), 1.4); at.leke('panel', (134, 104, 78), 5, 4, 10, .5, 3); at.gecis('panel', .7, 1.06)
    for i in range(1, 6): at.hat('cati', [(i / 6, 0), (i / 6, 1)], (74, 76, 76), 1)
    at.kutu('cati', .1, .2, .3, .5, (66, 68, 70), (50, 52, 52), 1); at.daire('cati', .7, .6, .1, (58, 60, 62), (120, 122, 120), 1.4); at.daire('cati', .45, .6, .1, (58, 60, 62), (120, 122, 120), 1.4)
    if not gaz:                                                # kırmızı beyaz uyarı kuşakları, isli ağız
        for z0, z1 in ((.62, .72), (.8, .9)): at.kutu('baca', 0, z0, 1, z1, (168, 44, 36))
        for z in range(1, 12): at.hat('baca', [(0, z / 12), (1, z / 12)], (138, 132, 122), .8)
        at.kutu('baca', 0, .95, 1, 1, (40, 38, 36))
    else:
        for z in range(1, 9): at.hat('baca', [(0, z / 9), (1, z / 9)], (136, 134, 128), 1)
        at.kutu('baca', 0, .9, 1, 1, (60, 58, 56))
    at.gecis('baca', .8, 1.05); at.leke('komur', (52, 52, 56), 30, 3, 9, .8, 1); at.leke('komur', (10, 10, 11), 24, 3, 9, .9, 1)
    for i in range(7): at.kutu('hol', .03 + i * .14, .12, .13 + i * .14, .46, (52, 62, 68), (104, 104, 98), 1.2)
    at.kutu('hol', .4, 0, .52, .5, (72, 78, 82), CIZ, 1.4); at.hat('hol', [(0, .7), (1, .7)], (120, 120, 112), 2); at.gecis('hol', .7, 1.05)
    for i in range(1, 6): at.hat('kure', [(0, i / 6), (1, i / 6)], (176, 176, 168), 1)
    at.kutu('kure', 0, .46, 1, .54, (206, 164, 44)); at.gecis('kure', .72, 1.06); at.kutu('bant', 0, .3, 1, .7, (30, 30, 32))
    for i in range(20): at.hat('bant', [(i / 20, 0), (i / 20, 1)], (62, 60, 56), 1)
    for i in range(9): at.hat('kafes', [(i / 8, 0), (i / 8, 1)], (122, 124, 120), 1.6)
    for i in range(5): at.hat('kafes', [(0, i / 4), (1, i / 4)], (122, 124, 120), 1.2)
    T.sus(at); T.bitir(at, ad, kip if kip != '_E' else '_D'); return at


def baca(p, x, y, r, z, kirik=None):
    """Konik baca; kirik: kopma yüksekliği."""
    h = kirik or z; rr = lambda k: r * (1 - .38 * k / z); p.boru((x, y, .5), (x, y, 1.8), r * 1.35, r * 1.3, 8, 'metal', None, 'metal')
    if kirik: p.boru((x, y, 1.8), (x + .3, y, h), rr(0), rr(h), 8, 'baca', None, 'kara'); levha(p, [(x - r * .7, y, h - .4), (x + r * .4, y - r * .7, h - .4), (x + r * .3, y - r * .6, h + 2.6), (x - r * .5, y, h + 1.2)], 'baca')
    else: p.boru((x, y, 1.8), (x, y, h), rr(0), rr(h), 8, 'baca', None, 'kara')


def taban(p, X, Y, h=.5):
    p.iz([(-X, -Y, h), (X, -Y, h), (X, Y, h), (-X, Y, h)], 'ust')
    for q in ([(X, -Y, 0), (X, Y, 0), (X, Y, h), (X, -Y, h)], [(-X, Y, 0), (-X, -Y, 0), (-X, -Y, h), (-X, Y, h)], [(-X, -Y, 0), (X, -Y, 0), (X, -Y, h), (-X, -Y, h)], [(X, Y, 0), (-X, Y, 0), (-X, Y, h), (X, Y, h)]): p.yuz(q, 'boru')


def yigin(p, x, y, r, h, n=9):
    a = [(x + r * (1 + .12 * S(i * 2.3)) * C(2 * math.pi * i / n), y + r * (1 + .1 * C(i * 1.7)) * S(2 * math.pi * i / n), .5) for i in range(n)]; b = [(x + (q[0] - x) * .5, y + (q[1] - y) * .5, h * .68 + .3 * S(i)) for i, q in enumerate(a)]
    for i in range(n): j = (i + 1) % n; p.yuz([a[i], a[j], b[j], b[i]], 'komur'); p.yuz([b[i], b[j], (x, y, h)], 'komur', ((0, .4), (1, .4), (.5, 1)))


def konveyor(p, a, b, en=1.7, kirik=False):
    """Kapalı bant köprüsü ve iki ayağı."""
    a, b = Vector(a), Vector(b)
    if kirik: b = a.lerp(b, .45) - Vector((0, 0, 3.5))
    d = (b - a).normalized(); y = Vector((-d.y, d.x, 0)).normalized() * en; z = Vector((0, 0, 2.6))
    for s in (1, -1): q = [a + y * s, b + y * s, b + y * s + z, a + y * s + z]; p.yuz(q if s < 0 else q[::-1], 'panel')
    p.yuz([a - y + z, b - y + z, b + y + z, a + y + z], 'bant', ((0, 0), (1, 0), (1, 1), (0, 1))); p.yuz([a + y, a - y, a - y + z, a + y + z], 'kara')
    for t in (.35, .72) if not kirik else (.35,):
        c = a.lerp(b, t)
        for s in (1, -1): e = c + y * s; p.boru((e.x + s * .3, e.y, .5), (e.x, e.y, e.z + .2), .28, .22, 3, 'metal')


def komur(kip):
    p = Parca(); taban(p, 22, 30); D, E = kip == '_D', kip == '_E'; h1 = 25 if not E else 13
    p.kut(-17, 7, -3, 17, .5, h1, 'tugla', alt=False)                                                                       # kazan binası
    if not E:
        p.kut(-13, 3, 1, 13, h1, h1 + 6.5, 'panel', alt=False); p.kut(-11, -5, 4, 10, h1 + 6.5, h1 + 8.6, 'metal', alt=False)
    for q in ([(-17, -3, h1 + .03), (7, -3, h1 + .03), (7, 17, h1 + .03), (-17, 17, h1 + .03)],): p.yuz(q, 'cati' if not E else 'kara')
    if E:
        levha(p, [(-17, -3, h1), (-9, -3, h1), (-10, 0, h1 + 7), (-17, 0, h1 + 5)], 'tugla'); levha(p, [(7, 8, h1), (7, 17, h1), (4, 17, h1 + 6), (5, 10, h1 + 3)], 'tugla'); levha(p, [(-12, 4, h1 + .2), (0, 2, h1 + .2), (2, 8, h1 + 4.5), (-9, 10, h1 + 5)], 'panel'); yigin(p, 12, 4, 5.5, 4.0, 7)
    # türbin holü: üçgen çatı
    x0, x1, y0, y1, z0, z1 = -17, 7, 17, 28, 11 if not E else 6.5, 14.5 if not E else 7; ym = (y0 + y1) / 2
    p.yuz([(x1, y0, .5), (x1, y1, .5), (x1, y1, z0), (x1, y0, z0)], 'hol'); p.yuz([(x0, y1, .5), (x0, y0, .5), (x0, y0, z0), (x0, y1, z0)], 'hol'); p.yuz([(x1, y1, .5), (x0, y1, .5), (x0, y1, z0), (x1, y1, z0)], 'hol')
    p.yuz([(x1, y0, z0), (x1, y1, z0), (x1, ym, z1)], 'panel'); p.yuz([(x0, y1, z0), (x0, y0, z0), (x0, ym, z1)], 'panel'); p.yuz([(x1, y1, z0), (x0, y1, z0), (x0, ym, z1), (x1, ym, z1)], 'cati'); p.yuz([(x0, y0, z0), (x1, y0, z0), (x1, ym, z1), (x0, ym, z1)], 'cati')
    if not E:
        for x in (-12, -5, 2): p.kut(x - 1.4, x + 1.4, ym - 1.2, ym + 1.2, z1 - .8, z1 + 1.2, 'metal', alt=False)
    # bacalar, baca gazı kanalı ve filtre
    baca(p, -14, -12, 3.1, 45, 17 if E else None); baca(p, -4, -12, 3.1, 45, 24 if D or E else None)
    p.kut(-16.5, -1.5, -8.6, -3, 6 if not E else .5, 12.5 if not E else 5, 'panel'); [p.boru((x, -11, 9), (x, -8.4, 9), 1.5, 1.5, 6, 'metal') for x in (-14, -4) if not E]
    if D: levha(p, [(-2, -20, .7), (8, -15.4, .7), (9, -17.6, 3.6), (0, -22, 3.9)], 'baca'); levha(p, [(7.05, 2, 16), (7.05, 9, 17), (8.6, 8, 21), (8.2, 3, 20)], 'tugla')
    if E: levha(p, [(-20, -20, .6), (-8, -26, .6), (-7, -23, 4), (-18, -17, 4)], 'baca'); levha(p, [(-2, -20, .7), (6, -15, .7), (8, -18, 3.6), (0, -22, 3.9)], 'baca')
    # kömür sahası, bant köprüsü, kırıcı
    yigin(p, 11, -20, 9.4, 8.0); yigin(p, 17, -5, 4.6, 4.2, 7); p.kut(12, 16.4, -13.2, -8.8, .5, 5.2 if not E else 3, 'metal', alt=False)
    konveyor(p, (13.4, -10, 3.4), (5.4, 3.6, 25.2 if not E else 20), kirik=E)
    # trafo sahası, silo
    for y in (14, 19, 24): p.kut(12, 16, y - 1.5, y + 1.5, .5, 4.4 if not E else 2.4, 'metal', alt=False)
    if not E:
        for y in (14, 19, 24): p.boru((14, y, 4.4), (14, y, 6.4), .35, .25, 3, 'boru')
        p.boru((14, 6, .5), (14, 6, 12.5), 3.3, 3.3, 8, 'boru'); p.boru((14, 6, 12.5), (14, 6, 14.6), 3.3, .4, 8, 'metal', None, 'metal')
    p.yuz([(19.4, 11, .5), (19.4, 27, .5), (19.4, 27, 4), (19.4, 11, 4)], 'kafes'); p.yuz([(19.25, 27, .5), (19.25, 11, .5), (19.25, 11, 4), (19.25, 27, 4)], 'kafes')
    return p


def komur_takim(kip):
    p = Parca()
    if kip != '_E':
        z0, z1 = 28.2, 30.2
        p.yuz([(3.06, 1, z0), (3.06, 13, z0), (3.06, 13, z1), (3.06, 1, z1)], 'takim'); p.yuz([(-13.06, 13, z0), (-13.06, 1, z0), (-13.06, 1, z1), (-13.06, 13, z1)], 'takim'); p.yuz([(-13, .94, z0), (3, .94, z0), (3, .94, z1), (-13, .94, z1)], 'takim'); p.yuz([(3, 13.06, z0), (-13, 13.06, z0), (-13, 13.06, z1), (3, 13.06, z1)], 'takim')
    p.yuz([(7.06, 18, 7.6), (7.06, 27, 7.6), (7.06, 27, 9.4), (7.06, 18, 9.4)] if kip != '_E' else [(7.06, 18, 4.2), (7.06, 27, 4.2), (7.06, 27, 6), (7.06, 18, 6)], 'takim'); return p


def kure(p, x, y, r, z, karo='kure', n=8, ezik=0):
    """Küresel tank ve ayakları."""
    hal = [[(x + r * C(e) * C(2 * math.pi * i / n), y + r * C(e) * S(2 * math.pi * i / n), z + r * S(e) * (1 if S(e) < 0 or not ezik else ezik)) for i in range(n)] for e in (1.18, .62, .1, -.5, -1.1)]
    for j in range(4):
        for i in range(n):
            k = (i + 1) % n; q = [hal[j][i], hal[j + 1][i], hal[j + 1][k], hal[j][k]]; p.yuz(q, karo, ((i / n, 1 - j / 4), (i / n, 1 - (j + 1) / 4), ((i + 1) / n, 1 - (j + 1) / 4), ((i + 1) / n, 1 - j / 4)))
    p.kapak(hal[0], 'metal' if not ezik else 'kara')
    for i in range(0, n, 2): a = hal[3][i]; p.boru((x + r * 1.02 * C(2 * math.pi * i / n), y + r * 1.02 * S(2 * math.pi * i / n), .5), (a[0], a[1], z - r * .1), .34, .3, 4, 'boru')


def hat(p, noktalar, r=.55, karo='boru'):
    for a, b in zip(noktalar, noktalar[1:]): p.boru(a, b, r, r, 6, karo)


def gaz(kip):
    p = Parca(); taban(p, 22, 30); D, E = kip == '_D', kip == '_E'
    # iki gaz türbini hattı: emiş kutusu, türbin gövdesi, atık ısı kazanı, ince baca
    for i, y in enumerate((-6, 9)):
        kir = E and i == 0
        p.kut(9, 17, y - 4.2, y + 4.2, 4, 13.5 if not kir else 8, 'panel', alt=False); p.kut(10, 16, y - 3.4, y + 3.4, .5, 4, 'metal', alt=False); p.yuz([(17.05, y - 3.6, 5), (17.05, y + 3.6, 5), (17.05, y + 3.6, 12.6 if not kir else 7), (17.05, y - 3.6, 12.6 if not kir else 7)], 'kafes')
        p.boru((9, y, 4.6), (0, y, 4.6), 2.9, 2.4, 8, 'boru'); p.kut(-1, 8, y - 2, y + 2, .5, 2.6, 'metal', alt=False)
        hk = 15 if not E else (7 if i == 0 else 11); p.yuz([(-1, y - 2.6, .5), (-1, y + 2.6, .5), (-1, y + 2.6, 7), (-1, y - 2.6, 7)], 'panel')
        for s in (1, -1): q = [(-1, y + s * 2.6, .5), (-5, y + s * 4.4, .5), (-5, y + s * 4.4, hk), (-1, y + s * 2.6, 7)]; p.yuz(q if s > 0 else q[::-1], 'panel')
        p.yuz([(-1, y - 2.6, 7), (-1, y + 2.6, 7), (-5, y + 4.4, hk), (-5, y - 4.4, hk)], 'metal'); p.kut(-14, -5, y - 4.4, y + 4.4, .5, hk, 'panel', alt=False)
        if kir: levha(p, [(-14, y - 4, hk), (-6, y - 4, hk), (-7, y, hk + 5), (-13, y - 1, hk + 4)], 'panel')
        else: [p.kut(x - 1, x + 1, y - 3, y + 3, hk, hk + 1.6, 'metal', alt=False) for x in (-11.5, -8)]
        baca(p, -17.5, y, 1.75, 41, (30 if i else None) if D else ((20, 13)[i] if E else None))
    # iki küresel gaz tankı
    for i, (x, y) in enumerate(((-11, -21.5), (4.5, -21.5))):
        if E and i: p.boru((x, y, .5), (x, y, 3.6), 6.4, 5.8, 8, 'kure', None, 'kara'); levha(p, [(x - 5, y - 3, 3.4), (x + 1, y - 5.4, 3.4), (x + 2, y - 5, 8.6), (x - 3, y - 4, 9.6)], 'kure')
        else: kure(p, x, y, 6.6, 8.6, ezik=.55 if E else 0)
    # boru demeti: tanklardan türbinlere; basınç düşürme istasyonu
    if not E: hat(p, [(-11, -14.9, 9.6), (-11, -12.6, 9.6), (13, -12.6, 9.6), (13, -10.2, 9.6)], .6); hat(p, [(4.5, -21.5, 14.8), (4.5, -21.5, 16.4), (-11, -21.5, 16.4), (-11, -21.5, 14.8)], .5, 'sari')
    hat(p, [(11.6, -21.5, 3), (15, -21.5, 3), (19.6, -21.5, 3), (19.6, 14, 3)], .7, 'sari'); hat(p, [(19.6, -6, 3), (17, -6, 3)], .5, 'sari'); hat(p, [(19.6, 9, 3), (17, 9, 3)], .5, 'sari'); [p.boru((19.6, y, .5), (19.6, y, 2.4), .3, .3, 4, 'metal') for y in (-14, 1, 13)]
    p.kut(12.5, 17.5, -27.5, -23.5, .5, 4.6 if not E else 2.4, 'hol', alt=False); [p.kut(-2.4, -.4, y, y + 1, .5, 9, 'metal', alt=False) for y in (-13.1,) if not E]
    # kumanda binası, trafolar
    p.kut(-16, 8, 17.5, 27.5, .5, 8.5 if not E else 4.5, 'hol', alt=False); p.yuz([(-16, 17.5, 8.54 if not E else 4.54), (8, 17.5, 8.54 if not E else 4.54), (8, 27.5, 8.54 if not E else 4.54), (-16, 27.5, 8.54 if not E else 4.54)], 'cati' if not E else 'kara')
    for x in (12, 17): p.kut(x - 1.6, x + 1.6, 19, 25, .5, 4.4 if not E else 2.6, 'metal', alt=False)
    if not E:
        for x in (12, 17): [p.boru((x, y, 4.4), (x, y, 6.4), .32, .22, 3, 'boru') for y in (20.5, 23.5)]
        p.kut(-13, -8, 19.5, 24.5, 8.5, 11, 'metal', alt=False)
    if D: levha(p, [(-14, -8, 15), (-9, -9, 15), (-10, -10.6, 18.6), (-13, -10.2, 18)], 'panel'); levha(p, [(-22, 14, .7), (-10, 15.4, .7), (-10.4, 16.4, 3), (-21, 16, 3)], 'baca')
    if E: levha(p, [(8.2, 15, .6), (17, 14.8, .6), (15, 16.4, 4.4), (9, 16.6, 5)], 'panel'); levha(p, [(-21, -14, .7), (-19, -2, .7), (-20.6, -2.6, 2.8), (-21.8, -13, 3)], 'baca')
    return p


def gaz_takim(kip):
    p = Parca(); z = (6.2, 8) if kip != '_E' else (2.6, 4.2); p.yuz([(8.06, 18, z[0]), (8.06, 27, z[0]), (8.06, 27, z[1]), (8.06, 18, z[1])], 'takim'); p.yuz([(-16.06, 27, z[0]), (-16.06, 18, z[0]), (-16.06, 18, z[1]), (-16.06, 27, z[1])], 'takim'); p.yuz([(8, 27.56, z[0]), (-16, 27.56, z[0]), (-16, 27.56, z[1]), (8, 27.56, z[1])], 'takim')
    for i, y in enumerate((-6, 9)):
        if kip == '_E' and i == 0: continue
        a = 11.2 if kip != '_E' else 8.4; p.yuz([(9.6, y - 4.26, a), (16.4, y - 4.26, a), (16.4, y - 4.26, a + 1.7), (9.6, y - 4.26, a + 1.7)], 'takim')
    return p


def santral(ad, kip):
    g = ad == 'NWGaz'; O.ATLAS = san_doku(ad, kip, g); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}
    kem = [('DUMAN01', (-17.5, -6, 41.6)), ('SMOKE01', (-9, 9, 13)), ('SMOKE02', (4, 22, 8)), ('FIRE01', (12, -6, 9)), ('FIRE02', (4.5, -21.5, 4)), ('SPARK01', (12, 22, 6))] if g else \
        [('DUMAN01', (-14, -12, 45.6)), ('DUMAN02', (-4, -12, 45.6 if not kip else 24.4)), ('SMOKE01', (-6, 8, 26 if kip != '_E' else 13)), ('SMOKE02', (0, 22, 12 if kip != '_E' else 7)), ('FIRE01', (3, 4, 20 if kip != '_E' else 12)), ('FIRE02', (11, -20, 5)), ('SPARK01', (14, 19, 5))]
    k = O.Kurucu(ad + kip, ad + ('_D' if kip else ''), kem, taban=20); k.koy('GOVDE', (gaz if g else komur)(kip)); k.koy('HOUSECOLOR01', (gaz_takim if g else komur_takim)(kip)); k.yaz()


# ================================================================ bombardıman üssü: tek geniş pist (x boyunca), arkada iki büyük hangar (-Y'ye açık)
UX, UY = 112, 78; PY = -50.0; HX = (-58.0, 22.0); HY0, HY1 = 18.0, 72.0; HR = 36.0


def us_doku(ad, kip):
    at = Atlas((96, 98, 96), 5200 + len(kip)); at.ekle('zemin', (0, 0, 512, 356), (-UX, UX), (-UY, UY), (112, 112, 106)); at.ekle('ust', (0, 0, 512, 356), (-UX, UX), (0, UY)); at.ekle('yan', (0, 358, 250, 366), (-UX, UX), (0, 2), KOYU); at.ekle('alt', (0, 358, 20, 366), (-UX, UX), (0, UY))
    at.ekle('kemer', (0, 368, 170, 510), renk=(118, 126, 128)); at.ekle('alin', (172, 368, 300, 440), renk=(150, 148, 138)); at.ekle('duvar', (172, 442, 300, 510), renk=(152, 148, 136)); at.ekle('icduvar', (302, 368, 380, 440), renk=(58, 60, 60))
    T.karolar(at, (('takim', (228, 228, 228)), ('metal', (92, 96, 98)), ('kara', (15, 15, 15)), ('cam', (30, 48, 56)), ('boru', (190, 188, 178)), ('sari', (206, 164, 44)), ('isik', (240, 232, 190)), ('kafes', (58, 60, 60))), 382, 368, 40, 34, 3)
    at.leke('zemin', (92, 92, 88), 18, 20, 50, .5, 7)
    at.kutu('zemin', -UX, PY - 23, UX, PY + 23, (62, 64, 66)); at.leke('zemin', (46, 47, 48), 5, 16, 40, .35, 6)             # pist
    at.kutu('zemin', -UX, PY - 23, UX, PY - 21.4, (226, 224, 214)); at.kutu('zemin', -UX, PY + 21.4, UX, PY + 23, (226, 224, 214))
    for x in range(-84, 85, 16): at.kutu('zemin', x - 5, PY - .8, x + 5, PY + .8, (230, 228, 218))
    for s in (1, -1):
        for i in range(8): y = PY - 17.5 + i * 5; at.kutu('zemin', s * 108, y - 1.5, s * 94, y + 1.5, (230, 228, 218))      # eşik çizgileri
    at.kutu('zemin', -UX, PY + 23, UX, 14, (104, 104, 98))
    for x in range(-UX, UX + 1, 16): at.hat('zemin', [(x, PY + 23), (x, UY)], (84, 84, 80), .8)
    for y in range(-24, UY, 14): at.hat('zemin', [(-UX, y), (UX, y)], (84, 84, 80), .8)
    K = (214, 172, 46); at.hat('zemin', [(HX[0], 60), (HX[0], -12), (92, -12), (92, PY)], K, 1.8); at.hat('zemin', [(HX[1], 60), (HX[1], -12)], K, 1.8)
    for x in HX: at.hat('zemin', [(x - 30, 14), (x - 30, -6), (x + 30, -6), (x + 30, 14)], (200, 198, 186), 1.4)
    for i in range(13): at.hat('kemer', [(i / 12, 0), (i / 12, 1)], (92, 100, 102), 1.4)
    at.leke('kemer', (134, 108, 82), 8, 5, 14, .55, 3); at.leke('kemer', (88, 94, 96), 7, 8, 20, .6, 4); at.kutu('alin', 0, .0, 1, .16, K); [at.cok('alin', [(i / 8, 0), (i / 8 + .06, 0), (i / 8 + .02, .16), (i / 8 - .04, .16)], (30, 30, 30)) for i in range(9)]; at.gecis('alin', .8, 1.04)
    for i in range(5): at.kutu('duvar', .05 + i * .19, .5, .18 + i * .19, .78, (34, 50, 58), (100, 98, 90), 1.2)
    at.kutu('duvar', .42, 0, .56, .4, (74, 78, 80), CIZ, 1.2); at.gecis('duvar', .72, 1.05); [at.hat('icduvar', [(i / 5, 0), (i / 5, 1)], (40, 42, 42), 1.4) for i in range(1, 5)]
    for i in range(6): at.hat('kafes', [(i / 5, 0), (i / 5, 1)], (122, 124, 120), 1.2)
    T.sus(at); T.bitir(at, ad, kip if kip != '_E' else '_D'); return at


def hangar(p, cx, kip, cok=False):
    """Yayvan kemer: açıklık 72, yükseklik 21; önü açık, arkası kapalı."""
    n = 8; a = [math.pi * i / n for i in range(n + 1)]; kes = lambda y, r=HR, h=21.0: [(cx + r * C(t), y, .5 + h * S(t) ** .72) for t in a]
    if cok: f = lambda q: [(x, y, .5 + (z - .5) * (.28 if abs(x - cx) < 24 else .5)) for x, y, z in q]
    else: f = lambda q: q
    on, ar, ic, ia = f(kes(HY0)), f(kes(HY1)), f(kes(HY0, HR - 1.6, 19.6)), f(kes(HY1 - .6, HR - 1.6, 19.6))
    for i in range(n):
        p.yuz([on[i], ar[i], ar[i + 1], on[i + 1]], 'kemer', ((i / n, 0), (i / n, 1), ((i + 1) / n, 1), ((i + 1) / n, 0)))
        p.yuz([on[i], on[i + 1], ic[i + 1], ic[i]], 'alin', ((0, .9), (1, .9), (1, .2), (0, .2)))
        if not cok: p.yuz([ic[i + 1], ia[i + 1], ia[i], ic[i]], 'icduvar')
    for q, karo in ((ar[::-1], 'kemer'), (ic if cok else ia, 'kara' if cok else 'icduvar')): p.yuz(q, karo, [((x - cx) / (2 * HR) + .5, z / 22) for x, y, z in q])


def bombus(kip):
    p = Parca(); D, E = kip == '_D', kip == '_E'; uv = lambda q: [((c[0] + UX) / (2 * UX), (c[1] + UY) / (2 * UY)) for c in q]
    for x0, x1, y0, y1 in ((-UX, UX, -UY, UY),): q = [(x0, y0, .5), (x1, y0, .5), (x1, y1, .5), (x0, y1, .5)]; p.yuz(q, 'zemin', uv(q))
    for q in ([(UX, -UY, 0), (UX, UY, 0), (UX, UY, .5), (UX, -UY, .5)], [(-UX, UY, 0), (-UX, -UY, 0), (-UX, -UY, .5), (-UX, UY, .5)], [(-UX, -UY, 0), (UX, -UY, 0), (UX, -UY, .5), (-UX, -UY, .5)], [(UX, UY, 0), (-UX, UY, 0), (-UX, UY, .5), (UX, UY, .5)]): p.yuz(q, 'metal')
    hangar(p, HX[0], kip); hangar(p, HX[1], kip, E)
    # kule: gövde, gözetleme odası, anten
    x, y = 82, 58; p.kut(x - 14, x + 16, y - 10, y + 14, .5, 8 if not E else 5, 'duvar', alt=False); zt = 25
    if not E:
        p.kut(x - 4, x + 4, y - 4, y + 4, 8, 19, 'duvar', alt=False); o = lambda r, z: [(x + r * C(math.pi / 8 + i * math.pi / 4), y + r * S(math.pi / 8 + i * math.pi / 4), z) for i in range(8)]
        for a, b, karo in ((o(4.6, 19), o(6.6, 20.6), 'metal'), (o(6.6, 20.6), o(7.2, 24.4), 'cam')):
            for i in range(8): j = (i + 1) % 8; p.yuz([a[i], a[j], b[j], b[i]], karo)
        p.kapak(o(7.2, 24.4), 'metal'); p.boru((x, y, 24.4), (x, y, 31), .35, .12, 4, 'boru')
    else: p.kut(x - 4, x + 4, y - 4, y + 4, 5, 11, 'duvar', alt=False); levha(p, [(x - 12, y - 9, 5), (x + 2, y - 9, 5), (x, y - 5, 10), (x - 10, y - 6, 9)], 'duvar'); levha(p, [(x + 5, y - 16, .7), (x + 16, y - 14, .7), (x + 14, y - 12, 5), (x + 6, y - 13, 6)], 'cam')
    # bomba sandıkları, yakıt tankları, iki hangar arası atölye
    for i, yy in enumerate((28, 36)):
        if E and i: p.boru((72, yy, 1.6), (88, yy + 3, 1.6), 3.2, 3.2, 8, 'boru', 'kara', 'kara')
        else: p.boru((72, yy, 3.9), (92, yy, 3.9), 3.2, 3.2, 8, 'boru', 'metal', 'metal'); [p.kut(xx - .8, xx + .8, yy - 2.6, yy + 2.6, .5, 1.8, 'metal', alt=False) for xx in (76, 88)]
    [p.kut(98, 104, yy, yy + 5, .5, 3.6, 'sari' if yy == 22 else 'metal', alt=False) for yy in (22, 29, 36)]; p.kut(-104, -97, 26, 40, .5, 6 if not E else 3, 'duvar', alt=False); p.kut(-105, -98, 48, 62, .5, 4.4 if not E else 2, 'metal', alt=False)
    if not E:
        for lx in (-104, 104): p.boru((lx, 6, .5), (lx, 6, 21), .5, .3, 4, 'boru'); p.kut(lx - 2, lx + 2, 4.8, 6.4, 20.4, 22.4, 'metal'); p.yuz([(lx - 1.8, 4.75, 20.6), (lx + 1.8, 4.75, 20.6), (lx + 1.8, 4.75, 22.2), (lx - 1.8, 4.75, 22.2)], 'isik')
    if D: levha(p, [(-70, 34, 21), (-52, 32, 21.4), (-54, 40, 25), (-68, 41, 24.4)], 'kemer'); levha(p, [(30, 50, 21), (40, 48, 18.6), (42, 55, 22), (31, 57, 24.6)], 'kemer'); levha(p, [(x + 2, y - 10, 8), (x + 12, y - 10, 8), (x + 11, y - 8, 11), (x + 3, y - 8, 11.4)], 'duvar')
    if E: levha(p, [(4, 20, 6), (20, 19, 7), (22, 30, 14), (6, 32, 11)], 'kemer'); levha(p, [(24, 26, 7), (44, 22, 5), (46, 36, 12), (28, 38, 14)], 'kemer'); levha(p, [(-76, 30, 20), (-56, 28, 21), (-58, 38, 26), (-74, 40, 25)], 'kemer'); levha(p, [(-20, 4, .7), (-4, 0, .7), (-6, 6, 4), (-18, 9, 5)], 'alin'); [levha(p, [(a, b, .7), (a + 9, b + 2, .7), (a + 7, b + 5, 3), (a + 1, b + 4, 3.6)], 'kemer') for a, b in ((-40, -34), (36, -30), (60, -58))]
    return p


def bombus_takim(kip):
    p = Parca()
    for h, cx in enumerate(HX):
        if kip == '_E' and h: continue
        n = 8; r, hh = HR + .15, 21.2; q = lambda i: (cx + r * C(math.pi * i / n), .5 + hh * S(math.pi * i / n) ** .72)
        for i in range(1, n - 1): (xa, za), (xb, zb) = q(i), q(i + 1); p.yuz([(xa, 22, za), (xa, 28, za), (xb, 28, zb), (xb, 22, zb)], 'takim')
    if kip != '_E': p.yuz([(98.06, 49, 5.4), (98.06, 71, 5.4), (98.06, 71, 7.4), (98.06, 49, 7.4)], 'takim'); p.yuz([(68, 47.94, 5.4), (98, 47.94, 5.4), (98, 47.94, 7.4), (68, 47.94, 7.4)], 'takim')
    return p


def us(kip):
    ad = 'NWBombUs'; O.ATLAS = us_doku(ad, kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; z = .5
    # yalnız Z ekseninde dönen kemikler: uçak -Y'ye (piste) bakar. Kalkış x=92'den -X'e; bekleyen uçak pist ekseninde, başın gerisinde durur
    kem = [('RUNWAY1PARK1HAN', (HX[0], 46, z)), ('RUNWAY1PARK2HAN', (HX[1], 46, z)), ('RUNWAY1PARKING1', (HX[0], 27, z)), ('RUNWAY1PARKING2', (HX[1], 27, z)), ('RUNWAY1PREP1', (92, -12, z)), ('RUNWAY1PREP2', (92, -12, z)), ('RUNWAYSTART1', (92, PY, z)), ('RUNWAYEND1', (-100, PY, z)),
           ('SMOKE01', (HX[0], 45, 19)), ('SMOKE02', (HX[1], 45, 19 if kip != '_E' else 8)), ('FIRE01', (82, 58, 10)), ('FIRE02', (HX[1] + 10, 30, 6)), ('SPARK01', (80, 32, 7))]
    k = O.Kurucu(ad + kip, ad + ('_D' if kip else ''), kem, taban=20); [yaw(k, f'RUNWAY1{b}', -90) for b in ('PARK1HAN', 'PARK2HAN', 'PARKING1', 'PARKING2')]; k.koy('GOVDE', bombus(kip)); k.koy('HOUSECOLOR01', bombus_takim(kip)); k.yaz()


# ================================================================ dört pervaneli dron (yarıçap ~5)
def quad_doku(ad, hasar):
    at = Atlas((62, 66, 70), 404); at.ekle('ust', (0, 0, 256, 128), (-3.4, 3.4), (0, 3), (74, 80, 84)); at.ekle('yan', (0, 130, 256, 220), (-3.4, 3.4), (-1.2, 2.2), (64, 69, 73)); at.ekle('alt', (260, 0, 510, 100), (-3.4, 3.4), (0, 3), (48, 51, 54)); at.ekle('kanat', (260, 104, 510, 140), renk=(30, 31, 33))
    T.karolar(at, (('takim', (228, 228, 228)), ('metal', (84, 88, 92)), ('kara', (14, 14, 16)), ('cam', (30, 48, 56)), ('zirh', (112, 114, 96)), ('kol', (50, 53, 56)), ('namlu', (36, 38, 40))), 0, 260, 54, 48); at.ekle('alev', (260, 146, 420, 210), renk=(0, 0, 0))
    c = (40, 43, 46); at.hat('ust', [(-3, 1.2), (3, 1.2)], c, 1.6); at.hat('ust', [(0, 0), (0, 3)], c, 1.6); at.kutu('ust', -2.4, 0, -1.2, .8, (44, 47, 50), c, 1); at.hat('yan', [(-3.4, .4), (3.4, .4)], c, 1.4); at.kutu('kanat', .44, 0, .56, 1, (92, 96, 98)); at.kutu('kanat', 0, 0, .06, 1, (206, 164, 44)); at.kutu('kanat', .94, 0, 1, 1, (206, 164, 44)); at.kutu('zirh', .1, .1, .9, .9, None, (80, 82, 68), 2)
    T.sus(at); O.alev_ciz(at, 'alev'); at.bitir(os.path.join(A.CIKTI, 'Art', 'Textures', ad + '.tga'), hasar=hasar); return at


QR = [(3.3, 3.3), (-3.3, 3.3), (-3.3, -3.3), (3.3, -3.3)]


def quad(hasar):
    ad = 'NWQuad' + ('_D' if hasar else ''); O.ATLAS = quad_doku(ad, hasar); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; TY, TE = (.9, 0, -.5), (.9, 0, -1.1); UC = (3.4, 0, -1.1)
    kem = [(f'ROTOR0{i+1}', (x, y, 1.75)) for i, (x, y) in enumerate(QR)] + [('TURRET01', TY), ('TURRETEL01', TE, 'TURRET01'), ('MUZZLE01', UC, 'TURRETEL01'), ('TURRETFX01', UC, 'TURRETEL01'), ('SMOKE01', (0, 0, 1.6)), ('SMOKE02', (-1.4, 0, 1.4))]
    k = O.Kurucu(ad, ad, kem, taban=-30); p = Parca()
    p.sar([[(x, y, z) for y, z in ((w, 0), (w * .8, h), (-w * .8, h), (-w, 0), (-w * .6, -.5), (w * .6, -.5))] for x, w, h in ((2.7, .75, .6), (1.2, 1.35, 1.35), (-1.6, 1.35, 1.35), (-2.7, .8, .9))], duz=True, uclar=('cam', 'metal'))
    for i, (x, y) in enumerate(QR):
        kop = hasar and i == 1; a = Vector((x * .28, y * .28, .7)); b = Vector((x, y, .9)) if not kop else Vector((x * .8, y * .8, .1)); p.boru(a, b, .3, .24, 4, 'kol'); p.boru((b.x, b.y, .5 if not kop else -.1), (b.x, b.y, 1.6 if not kop else .8), .46, .4, 5, 'metal', None, 'metal')
    for s in (1, -1): p.boru((1.3, s * 1.2, -.2), (1.5, s * 1.7, -2.3), .12, .12, 3, 'kol'); p.boru((-1.3, s * 1.2, -.2), (-1.5, s * 1.7, -2.3), .12, .12, 3, 'kol'); p.kut(-2.1, 2.1, s * 1.6, s * 1.8, -2.4, -2.2, 'kol', alt=False)
    k.koy('GOVDE', p); t = Parca(); [t.yuz(q, 'takim') for q in ([(-1.5, -.8, 1.38), (1.1, -.8, 1.38), (1.1, .8, 1.38), (-1.5, .8, 1.38)],)]; k.koy('HOUSECOLOR01', t)
    z = Parca()                                                # Dron Zırhı alınınca görünen yan levhalar
    for s in (1, -1): q = [(-1.7, s * 1.5, .1), (1.4, s * 1.5, .1), (1.2, s * 1.35, 1.2), (-1.5, s * 1.35, 1.2)]; z.yuz(q if s < 0 else q[::-1], 'zirh')
    z.yuz([(2.85, -.7, .0), (2.85, .7, .0), (2.3, .9, 1.0), (2.3, -.9, 1.0)], 'zirh'); k.koy('DRNARMR01', z)
    for i in range(4):
        if hasar and i == 1: continue
        r = Parca(); L, w = 2.45, .3; q = [(-L, -w, .05), (L, -w, .05), (L, w, .05), (-L, w, .05)]; r.yuz(q, 'kanat'); r.yuz([(x, y, 0) for x, y, _ in q[::-1]], 'kanat', ((0, 1), (1, 1), (1, 0), (0, 0))); k.koy(f'ROTOR0{i+1}', r, f'ROTOR0{i+1}', dunya=False)
    u = Parca(); u.boru((0, 0, .1), (0, 0, -.35), .5, .42, 5, 'metal'); k.koy('TURRET01', u, 'TURRET01', dunya=False)
    n = Parca(); n.kut(-.6, .7, -.32, .32, -.3, .3, 'metal'); [n.boru((.7, y, 0), (2.4, y, 0), .11, .1, 3, 'namlu', None, 'kara') for y in (-.14, .14)]; k.koy('TURRETEL01', n, 'TURRETEL01', dunya=False)
    k.koy('TURRETFX01', O.alev_mesh(1.7, .4, 2), 'TURRETFX01', dunya=False, mat=k.ates)
    k.dondur({f'ROTOR0{i+1}': ((0, 0, 1), 40 if i % 2 else -40) for i in range(4)}, 9); k.yaz('HAM')


# ================================================================ uçaklar
def jet_doku(ad, hasar, X, Y, Z, ana, ciz, alt, tohum, cizer):
    at = Atlas(ana, tohum); at.ekle('ust', (0, 0, 512, 170), X, (0, Y), ana); at.ekle('alt', (0, 172, 512, 262), X, (0, Y), alt); at.ekle('yan', (0, 264, 512, 380), X, Z, ana)
    for i, (k, r) in enumerate((('takim', (226, 226, 226)), ('metal', (96, 98, 102)), ('lastik', (36, 35, 34)), ('jant', (150, 152, 150)), ('nozul', (64, 60, 58)), ('kara', (14, 14, 16)), ('motor', tuple(int(c * .92) for c in ana)), ('cam', (30, 46, 54)))): at.ekle(k, (i * 64, 384, i * 64 + 62, 440), renk=r)
    at.ekle('alev', (0, 446, 160, 510), renk=(0, 0, 0)); a2 = tuple(int(c * 1.14) for c in ana); a3 = tuple(int(c * .86) for c in ana)
    for a in ('ust', 'yan'): at.leke(a, a2, 9, 24, 56, .6, 6); at.leke(a, a3, 9, 20, 44, .6, 5)
    cizer(at, ciz); at.gecis('yan', .84, 1.1); at.hat('takim', [(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)], (176, 176, 176), 2)
    for i in range(8): at.hat('nozul', [(i / 8, 0), (i / 8, 1)], (38, 36, 36), 2)
    at.hat('motor', [(0, .5), (1, .5)], ciz, 1.6); at.hat('motor', [(0, .8), (1, .8)], ciz, 1.2); at.cok('cam', [(0, .3), (.4, 1), (.7, 1), (.1, 0)], (84, 118, 128)); at.daire('jant', .5, .5, .45, (92, 94, 94), (60, 60, 60), 1); at.kutu('metal', .1, .1, .9, .9, None, (70, 72, 74), 1)
    O.alev_ciz(at, 'alev'); at.bitir(os.path.join(A.CIKTI, 'Art', 'Textures', ad + '.tga'), hasar=hasar); return at


def kes(x, w, u, d, z): return [(x, w, z), (x, w * .72, z + u * .72), (x, 0, z + u), (x, -w * .72, z + u * .72), (x, -w, z), (x, -w * .6, z - d), (x, w * .6, z - d)]


def ayak(p, x, y, z, r, on=False):
    p.boru((x, y, z), (x, y, r + .1), .26, .2, 4, 'metal'); [O.teker(p, (x + dx, y, r), r, .9, 6) for dx in ((0,) if on else (r * 1.1, -r * 1.1))]


def jet_yaz(ad, hasar, g, t, gear, kem, alev):
    k = O.Kurucu(ad, ad, kem, taban=-30); k.koy('GOVDE', g); k.koy('HOUSECOLOR01', t); k.koy('LANDINGGEAR', gear)
    for i, (L, r) in enumerate(alev): k.koy(f'BURNERFX0{i+1}', O.alev_mesh(-L, r, 2), f'BURNERFX0{i+1}', dunya=False, mat=k.ates)
    k.yaz()


def b52(hasar):
    ad = 'NWB52' + ('_D' if hasar else ''); Z = 5.8

    def ciz_(at, c):
        for x in (22, 17, 11, 5, -2, -9, -16, -22): at.hat('ust', [(x, 0), (x, 2.2)], c, .9); at.hat('yan', [(x, 4), (x, 8)], c, .9); at.hat('alt', [(x, 0), (x, 2.2)], c, .8)
        for y in (6, 12, 18, 24): at.hat('ust', [(7.4 - y * .62, y), (-1.6 - y * .5, y)], c, .8)
        at.hat('ust', [(-.6, 3), (-14, 28)], c, 1.1); at.cok('ust', [(25.6, 0), (25.2, 1.2), (23.4, 1.6), (23, 0)], (30, 42, 50), (120, 124, 120), 1.2); at.cok('yan', [(25.4, 6.4), (24.4, 7.5), (22.6, 7.7), (22.8, 6.6)], (30, 42, 50), (120, 124, 120), 1.2); at.kutu('alt', -5, 0, 8, 1.3, None, c, 1.6); at.hat('yan', [(26, 5.6), (-26, 5.9)], c, .8)
    O.ATLAS = jet_doku(ad, hasar, (-28.5, 28.5), 31, (2, 17), (88, 94, 88), (62, 67, 63), (112, 116, 112), 5252, ciz_); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}
    p = Parca(); p.sar([kes(28, .2, .2, .3, Z - .5), kes(26, 1.3, 1.3, 1.1, Z - .2), kes(22.6, 1.9, 2.1, 1.7, Z), kes(-8, 2.0, 2.0, 1.8, Z), kes(-20, 1.4, 1.7, .9, Z + .4), kes(-27.4, .5, .9, .2, Z + .9)], uclar=(False, 'kara'))
    for s in (1, -1):
        kop = hasar and s < 0; e = .62 if kop else 1; u = lambda y: (8.6 - (y - 1.6) * .66, -1.0 - (y - 1.6) * .47); ly = 1.6 + 28.2 * e; a, b = u(1.6), u(ly)
        p.kanat((a[0], a[1], s * 1.6, Z + 1.3), (b[0], b[1] - (1 if kop else 0), s * ly, Z + .5), (1.3, .35))
        p.kanat((-20.4, -26.2, s * .7, Z + 1.0), (-25.6, -28.2, s * 9.4, Z + 1.0), (.5, .16))
        for y in (9.6, 17.6):                                  # çift motor kapları: her birinde yan yana iki motor
            if kop and y > 15: continue
            x = 8.6 - (y - 1.6) * .66 + 2.6; zz = Z - 1.6; h = lambda x, r: [(x, s * y + q * r * 1.9, zz + w * r) for q, w in ((1, 0), (.62, .95), (-.62, .95), (-1, 0), (-.62, -.95), (.62, -.95))]
            p.sar([h(x + 1.2, .85), h(x, 1.1), h(x - 3.4, 1.0), h(x - 5.4, .62)], 'motor', uclar=('kara', 'nozul')); q = [(x - 1, s * y, zz + .9), (x - 4.6, s * y, zz + .6), (x - 4.4, s * y, Z + .9), (x - 1.8, s * y, Z + .8)]; [p.iz([(a_, b_ + w * .09, c_) for a_, b_, c_ in (q if w < 0 else q[::-1])], 'yan') for w in (1, -1)]
        if not kop: p.boru((-8.2, s * 23.4, Z - .2), (-14.6, s * 23.4, Z - .2), .62, .3, 5, 'motor', 'metal')
    if hasar: p.kanat((-17.6, -26.2, 0, Z + 1.4), (-22.8, -26.4, 0, Z + 6.0), (.5, .3), 'yan', dikey=True); levha(p, [(2, 1, Z + 1.9), (-3, 1.9, Z + 1.2), (-3.4, 1.7, Z + 3), (.8, .8, Z + 3.2)]); levha(p, [(-12, -.6, Z + 1.8), (-16, -1.4, Z + 1.4), (-15.4, -1.2, Z + 3.2), (-12.6, -.4, Z + 3)])
    else: p.kanat((-17.6, -26.2, 0, Z + 1.4), (-24.6, -28.0, 0, Z + 10.2), (.5, .16), 'yan', dikey=True)
    t = Parca()
    if not hasar:
        f = lambda z: (-17.6 - 7.0 * (z - Z - 1.4) / 8.8, -26.2 - 1.8 * (z - Z - 1.4) / 8.8)
        for w in (1, -1): q = [(f(z)[0] + (f(z)[1] - f(z)[0]) * a, w * (.24 - .008 * (z - Z)), z) for z, a in ((Z + 6.6, .06), (Z + 6.6, .95), (Z + 8.8, .95), (Z + 8.8, .06))]; t.yuz(q if w > 0 else q[::-1], 'takim')
        for s in (1, -1): q = [(-6.6, s * 22, Z + .92), (-11.2, s * 22, Z + .92), (-12.6, s * 25, Z + .84), (-8.6, s * 25, Z + .84)]; t.yuz(q if s < 0 else q[::-1], 'takim')
    t.yuz([(8, -.9, Z + 2.06), (8, .9, Z + 2.06), (3, .9, Z + 2.06), (3, -.9, Z + 2.06)], 'takim')
    g = Parca(); [ayak(g, x, s * 1.5, Z - 1.4, 1.1, True) for x in (13.5, -9) for s in (1, -1)]
    en = [(x, s * y, Z - 1.6) for y, x in ((9.6, .5), (17.6, -4.8)) for s in (1, -1)]
    kem = [('WEAPONA01', (0, 0, Z - 1.8))] + [(f'ENGINE0{i+1}', e) for i, e in enumerate(en)] + [('WINGTIP01', (-13, 29.4, Z + .5)), ('WINGTIP02', (-13, -29.4 * (.6 if hasar else 1), Z + .5)), ('SMOKE01', (-6, 0, Z + 2)), ('SMOKE02', (-2, 9.6, Z)), ('SMOKE03', (-2, -9.6, Z)), ('FLARE01', (-20, 1.2, Z)), ('FLARE02', (-20, -1.2, Z)), ('COCKPIT01', (24, 0, Z + 1.8))]
    jet_yaz(ad, hasar, p, t, g, kem, ())


def b1(hasar):
    ad = 'NWB1' + ('_D' if hasar else ''); Z = 4.8

    def ciz_(at, c):
        for x in (20, 15, 9, 3, -3, -9, -15, -21): at.hat('ust', [(x, 0), (x, 4.4)], c, .8); at.hat('yan', [(x, 3), (x, 6.6)], c, .9); at.hat('alt', [(x, 0), (x, 3)], c, .8)
        for y in (8, 12, 16, 20): at.hat('ust', [(4.6 - y * .42, y), (-2.0 - y * .3, y)], c, .8)
        at.hat('ust', [(-1.6, 5), (-6.6, 21)], c, 1.1); at.hat('ust', [(19, 1), (6, 3), (-14, 3.6)], c, .9); at.cok('ust', [(22.4, 0), (21.6, 1), (19.6, 1.2), (19.2, 0)], (26, 36, 44), (100, 104, 110), 1.2); at.cok('yan', [(22.2, 5.4), (21, 6.3), (19, 6.6), (19.4, 5.4)], (26, 36, 44), (100, 104, 110), 1.2); [at.kutu('alt', x0, 0, x1, 1.2, None, c, 1.5) for x0, x1 in ((6, 12), (-1, 5), (-9, -3))]
    O.ATLAS = jet_doku(ad, hasar, (-27.5, 27.5), 23, (1.6, 15), (62, 66, 74), (44, 47, 54), (76, 80, 88), 101, ciz_); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}
    k6 = lambda x, w, u, d, z=Z: [(x, w, z), (x, w * .42, z + u), (x, -w * .42, z + u), (x, -w, z), (x, -w * .5, z - d), (x, w * .5, z - d)]
    p = Parca(); p.sar([k6(27, .1, .1, .1, Z - .1), k6(23, 1.2, 1.1, .8), k6(18, 1.8, 1.9, 1.1), k6(9, 3.6, 1.8, 1.2), k6(-8, 4.4, 1.5, 1.1), k6(-17, 2.4, 1.2, .7), k6(-26, .3, .4, .2, Z + .4)])
    for s in (1, -1):
        kop = hasar and s < 0; ly = 14.5 if kop else 21.6; x = lambda y: (4.8 - (y - 3.4) * .46, -3.2 - (y - 3.4) * .24); a, b = x(3.4), x(ly)
        p.kanat((a[0], a[1], s * 3.4, Z + .4), (b[0], b[1] - (.8 if kop else 0), s * ly, Z + .3), (1.0, .26)); p.kanat((17.4, 15.4, s * 1.7, Z - .1), (15.4, 14.6, s * 4.2, Z - .7), (.22, .1))
        p.kanat((-18.6, -23.8, s * .4, Z + 4.0), (-23.4, -26.2, s * 7.2 if not kop else s * 4.2, Z + 4.0), (.4, .14))
        h = lambda x, w, u: [(x, s * 3.9 + q * w, Z - 1.5 + v * u) for q, v in ((1, -.7), (1, .7), (-1, .7), (-1, -.7))]; p.sar([h(-1.0, 1.75, 1.0), h(-9.6, 1.85, 1.15), h(-13.6, 1.4, .9)], 'motor', duz=True, uclar=('kara', False))
        for y in (3.1, 4.7): p.boru((-13.0, s * y, Z - 1.5), (-15.4, s * y, Z - 1.4), .8, .62, 6, 'nozul', None, 'kara')
    if hasar: p.kanat((-15.4, -23.6, 0, Z + .9), (-19.4, -23.8, 0, Z + 4.4), (.45, .3), 'yan', dikey=True); levha(p, [(4, 1.4, Z + 1.6), (-1, 2.6, Z + 1.2), (-1.4, 2.2, Z + 3), (3, 1.2, Z + 3)]); levha(p, [(-8, -4.4, Z + .2), (-12, -4.2, Z), (-11.6, -3.4, Z + 1.8), (-8.4, -3.6, Z + 1.9)])
    else: p.kanat((-15.4, -23.6, 0, Z + .9), (-23.4, -26.4, 0, Z + 9.0), (.45, .14), 'yan', dikey=True)
    t = Parca()
    if not hasar:
        f = lambda z: (-15.4 - 8.0 * (z - Z - .9) / 8.1, -23.6 - 2.8 * (z - Z - .9) / 8.1)
        for w in (1, -1): q = [(f(z)[0] + (f(z)[1] - f(z)[0]) * a, w * (.22 - .008 * (z - Z)), z) for z, a in ((Z + 6.0, .08), (Z + 6.0, .94), (Z + 7.8, .94), (Z + 7.8, .08))]; t.yuz(q if w > 0 else q[::-1], 'takim')
        for s in (1, -1): q = [(-1.8, s * 16, Z + .62), (-5.6, s * 16, Z + .62), (-6.4, s * 18.6, Z + .56), (-3.2, s * 18.6, Z + .56)]; t.yuz(q if s < 0 else q[::-1], 'takim')
    t.yuz([(4, -1.3, Z + 1.74), (4, 1.3, Z + 1.74), (-2, 1.4, Z + 1.7), (-2, -1.4, Z + 1.7)], 'takim')
    g = Parca(); ayak(g, 16, 0, Z - .9, .85, True); [ayak(g, -4.4, s * 2.0, Z - 1, 1.0) for s in (1, -1)]
    en = [(-15.6, s * y, Z - 1.4) for s in (1, -1) for y in (3.1, 4.7)]
    kem = [('WEAPONA01', (2, 0, Z - 1.3))] + [(f'ENGINE0{i+1}', e) for i, e in enumerate(en)] + [(f'BURNERFX0{i+1}', (-15.2, e[1], e[2])) for i, e in enumerate(en)] + [('WINGTIP01', (-6, 21.4, Z + .3)), ('WINGTIP02', (-6, -21.4 * (.66 if hasar else 1), Z + .3)), ('SMOKE01', (-6, 0, Z + 1.6)), ('SMOKE02', (-10, 3.9, Z)), ('SMOKE03', (-10, -3.9, Z)), ('FLARE01', (-20, 1, Z)), ('FLARE02', (-20, -1, Z)), ('COCKPIT01', (21, 0, Z + 1.6))]
    jet_yaz(ad, hasar, p, t, g, kem, ((7.5, .75),) * 4)


def sr72(hasar):
    ad = 'NWSr72' + ('_D' if hasar else ''); Z = 4.2

    def ciz_(at, c):
        for x in (16, 11, 6, 1, -4, -9, -14, -19): at.hat('ust', [(x, 0), (x, 3 + (16 - x) * .1)], c, .8); at.hat('yan', [(x, 2.4), (x, 5.2)], c, .8)
        at.hat('ust', [(23, .2), (8, 1.9), (-20, 2.4)], c, 1); at.hat('ust', [(-16.6, 3), (-16.6, 11.6)], c, 1.3)
        for y in (4.5, 7.5, 10): at.hat('ust', [(5.6 - y * 1.55, y), (-19, y)], c, .8)
        for x in (20, 17.6): at.hat('ust', [(x, 0), (x, .8)], (150, 150, 146), 1.6)                                           # gövdeye gömülü dar camlar
        at.cok('yan', [(17.6, 4.5), (16.4, 5.0), (14.2, 5.2), (14.8, 4.6)], (24, 32, 40), (92, 96, 104), 1); at.leke('alt', (60, 54, 50), 5, 14, 30, .5, 5); [at.hat('alt', [(x, .6), (x, 5)], c, .8) for x in (2, -4, -12)]
    O.ATLAS = jet_doku(ad, hasar, (-23, 25), 12.6, (1.4, 11), (50, 53, 60), (76, 81, 90), (40, 42, 48), 7272, ciz_); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}
    k6 = lambda x, w, u, d, z=Z: [(x, w, z), (x, w * .4, z + u), (x, -w * .4, z + u), (x, -w, z), (x, -w * .7, z - d), (x, w * .7, z - d)]
    p = Parca(); p.sar([k6(24.4, .06, .04, .04, Z), k6(17, 1.5, .85, .45), k6(9, 2.5, 1.35, .7), k6(-2, 3.4, 1.35, .8), k6(-14, 3.4, 1.1, .7), k6(-20.4, 2.6, .5, .4)], uclar=(False, 'metal'))
    for s in (1, -1):
        kop = hasar and s < 0; ly = 8.0 if kop else 11.8; f = (ly - 2.2) / 9.6      # çift kırıklı üçgen kanat
        p.kanat((9.4, -10, s * 2.3, Z), (-1.6, -19, s * 5.6, Z), (.5, .5), kapat=False); p.kanat((-1.6, -19, s * 5.6, Z), (-1.6 - 13.6 * (ly - 5.6) / 6.2, -19.6, s * ly, Z), (.5, .14 if not kop else .4))
        h = lambda x, w, u, z=Z - 1.35: [(x, s * 3.0 + q * w, z + v * u) for q, v in ((1, -.6), (.9, 1), (-.9, 1), (-1, -.6), (-.5, -1), (.5, -1))]        # gövde altı birleşik motor
        p.sar([h(2.6, 1.45, .55, Z - .9), h(-.4, 1.6, 1.15), h(-13, 1.6, 1.15), h(-19.6, 1.35, .95, Z - 1.0)], 'motor', uclar=('kara', False)); p.boru((-19.4, s * 3.0, Z - 1.0), (-21.4, s * 3.0, Z - .9), 1.15, .95, 7, 'nozul', None, 'kara')
    if hasar: p.kanat((-11.5, -19.6, 0, Z + 1.0), (-15, -19.4, 0, Z + 3.2), (.4, .3), 'yan', dikey=True); levha(p, [(1, 1.6, Z + 1.2), (-3, 2.8, Z + .8), (-3.4, 2.4, Z + 2.2), (.2, 1.2, Z + 2.2)]); levha(p, [(-8, -3, Z + .8), (-12, -3.2, Z + .8), (-11.6, -2, Z + 2.4), (-8.6, -2.2, Z + 2.2)])
    else: p.kanat((-11.5, -19.6, 0, Z + 1.0), (-18.6, -21.8, 0, Z + 6.4), (.4, .12), 'yan', dikey=True)
    t = Parca()
    if not hasar:
        f = lambda z: (-11.5 - 7.1 * (z - Z - 1) / 5.4, -19.6 - 2.2 * (z - Z - 1) / 5.4)
        for w in (1, -1): q = [(f(z)[0] + (f(z)[1] - f(z)[0]) * a, w * (.2 - .01 * (z - Z)), z) for z, a in ((Z + 3.8, .1), (Z + 3.8, .94), (Z + 5.4, .94), (Z + 5.4, .1))]; t.yuz(q if w > 0 else q[::-1], 'takim')
    for s in (1, -1):
        if hasar and s < 0: continue
        q = [(-9.4, s * 8.0, Z + .3), (-14.6, s * 8.0, Z + .3), (-15.2, s * 9.6, Z + .24), (-12.6, s * 9.6, Z + .24)]; t.yuz(q if s < 0 else q[::-1], 'takim')
    t.yuz([(2, -1.2, Z + 1.4), (2, 1.2, Z + 1.4), (-3.4, 1.2, Z + 1.36), (-3.4, -1.2, Z + 1.36)], 'takim')
    g = Parca(); ayak(g, 11, 0, Z - .5, .75, True); [ayak(g, -8, s * 4.8, Z - .4, .85) for s in (1, -1)]
    kem = [('WEAPONA01', (-1, 0, Z - 1.2))] + [(f'{b}0{i+1}', (-21.2, s * 3.0, Z - .9)) for b in ('ENGINE', 'BURNERFX') for i, s in enumerate((1, -1))] + [('WINGTIP01', (-19, 11.7, Z)), ('WINGTIP02', (-19, -11.7 * (.68 if hasar else 1), Z)), ('SMOKE01', (-8, 0, Z + 1.2)), ('SMOKE02', (-12, 3, Z)), ('SMOKE03', (-12, -3, Z)), ('FLARE01', (-19, .8, Z)), ('FLARE02', (-19, -.8, Z)), ('COCKPIT01', (15.6, 0, Z + 1.0))]
    jet_yaz(ad, hasar, p, t, g, kem, ((11, 1.0),) * 2)


if __name__ == '__main__':
    A.basla(); san = lambda ad: (lambda kip: santral(ad, kip))
    for ad, f, kipler in (('NWKomur', san('NWKomur'), ('', '_E', '_D')), ('NWGaz', san('NWGaz'), ('', '_E', '_D')), ('NWBombUs', us, ('', '_E', '_D')), ('NWQuad', quad, (False, True)), ('NWB1', b1, (False, True)), ('NWB52', b52, (False, True)), ('NWSr72', sr72, (False, True))):
        if ISTENEN and ad not in ISTENEN: continue
        for kip in kipler: f(kip)
