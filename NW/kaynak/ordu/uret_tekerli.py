# Zero Hour - NewWorld: Türkiye'nin tekerlekli araçları: NWCobra2, NWAmbulans, NWTayfun (_A tüp dik, _D hasarlı), NWTayfunFz (füze). Kodla sıfırdan; logo, birlik işareti yok.
# Kullanım: python -I uret_tekerli.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü> [Cobra2|Ambulans|Tayfun]      Lisans: GPL-3.0-or-later.
import math, os, sys
_B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_B, os.path.join(_B, '..', 'yerli'), os.path.join(_B, '..', 'unite')]
import bpy
import ortak2 as T
import ortak as O
import uret_topcu as R
from ortak import A, Parca, Atlas
from ortak2 import levha
import butce
from mathutils import Vector

ANA, KOYU, CIZ, KUM = (92, 100, 70), (54, 60, 42), (46, 50, 36), (122, 104, 74); CAM = (26, 38, 46)
yz = R.yz


def doku(ad, beyaz=False, kip=''):
    """Dört tekerlekli zırhlı kasa: yan/ust/on/arka dünya ölçüsünde izdüşüm."""
    z = (196, 198, 190) if beyaz else ANA; at = Atlas(z, 700 + len(ad)); u = (-15, 15); c = (120, 122, 116) if beyaz else CIZ
    at.ekle('yan', (0, 0, 512, 190), u, (2.2, 13.2), z); at.ekle('ust', (0, 192, 400, 290), u, (0, 7.2), z); at.ekle('on', (404, 192, 510, 290), (0, 7.0), (2.2, 13.2), z); at.ekle('arka', (404, 292, 510, 390), (0, 7.0), (2.2, 13.2), z); at.ekle('alt', (0, 292, 200, 330), u, (0, 7), (44, 43, 38))
    T.karolar(at, (('takim', (228, 228, 228)), ('metal', (62, 63, 58)), ('jant', (100, 104, 76)), ('lastik', (38, 37, 35)), ('boya', z), ('cam', CAM), ('kara', (16, 16, 15)), ('sandik', (98, 101, 75)), ('kafes', (34, 34, 28)), ('mavi', (40, 90, 190))), 0, 394, 48, 46)
    at.ekle('alev', (404, 440, 510, 510), renk=(0, 0, 0))
    if not beyaz:
        for k in ('yan', 'ust', 'on', 'arka', 'boya'): s = .2 if k == 'boya' else 1; at.leke(k, KOYU, round(9 * s) + 1, 14, 32, 1, .5); at.leke(k, KUM, round(6 * s) + 1, 10, 24, 1, .5)
    # yan: kapılar, camlar, menteşe, perçin
    for x0, x1 in ((3.6, 6.6), (.0, 3.0)):
        at.kutu('yan', x0 - .3, 4.6, x1 + .3, 11.6, None, c, 1.3); at.cok('yan', [(x0 + .1, 8.8), (x1 - .1, 8.8), (x1 - .35, 11.0), (x0 + .2, 11.0)], CAM, c, 1); at.cok('yan', [(x0 + .5, 9.0), (x0 + 1.0, 9.0), (x0 + 1.7, 10.8), (x0 + 1.2, 10.8)], (86, 116, 126)); at.kutu('yan', x0 + .3, 7.6, x0 + 1.0, 7.9, (40, 40, 36))
    for x0 in ((-3.8, -7.4, -11.0) if not beyaz else (-3.2,)): at.kutu('yan', x0, 9.2, x0 + 1.8, 10.8, CAM, c, 1)
    at.hat('yan', [(-15, 4.6), (12, 4.6)], c, 1.2); at.hat('yan', [(-15, 8.2), (9, 8.2)], c, .8)
    for i in range(14): at.daire('yan', -13.5 + i * 1.8, 5.0, .11, c)
    if beyaz:                                                  # genel yeşil sağlık artısı; korunan amblem (hilal, haç, kristal) ya da kurum logosu değil
        for k, uu, vv, r in (('yan', -8.4, 8.6, 1.7), ('ust', -6.0, 0, 2.6)):
            for a, b in ((r, r * .34), (r * .34, r)): at.kutu(k, uu - a, vv - b, uu + a, vv + b, (24, 132, 84))
        at.hat('yan', [(-15, 6.2), (12, 6.2)], (24, 132, 84), 3)
    # ön: cam, ızgara, far
    at.kutu('on', .2, 8.6, 4.2, 11.4, CAM, c, 1.5); at.cok('on', [(1.0, 8.8), (1.8, 8.8), (3.0, 11.2), (2.2, 11.2)], (86, 116, 126)); at.kutu('on', 0, 5.0, 2.4, 6.8, (34, 34, 28), c, 1.2)
    for i in range(5): at.hat('on', [(0, 5.25 + i * .36), (2.3, 5.25 + i * .36)], (90, 94, 74), 1.2)
    at.daire('on', 4.0, 5.9, .6, (222, 218, 188), c, 1.2); at.kutu('arka', 0, 4.6, 3.2, 10.8, None, c, 1.4); at.kutu('arka', .6, 8.6, 2.2, 10.2, CAM, c, 1); at.kutu('arka', 4.4, 5.0, 5.2, 5.8, (150, 34, 26), c)
    at.kutu('ust', 1.6, .9, 4.0, 3.2, None, c, 1.2); at.kutu('ust', -11, .8, -8.4, 3.2, None, c, 1.2); at.hat('ust', [(6.8, 0), (6.8, 6)], c, 1)
    for i in range(6): at.hat('ust', [(8.4 + i * .55, .6), (8.4 + i * .55, 3.4)], c, 1.2)
    at.leke('yan', (132, 116, 86), 8, 9, 20, .45, 6); at.gecis('yan', .74, 1.06); at.gecis('on', .76, 1.05); at.gecis('arka', .74, 1.04)
    at.kutu('sandik', .04, .04, .96, .96, None, CIZ, 1.2)
    for i in range(12): at.hat('kafes', [(i / 11, 0), (i / 11, 1)], (100, 102, 78), 1.2)
    T.sus(at); T.bitir(at, ad, kip); return at


def kasa(p, X, w, wt, zb, zt, zk):
    """Kaputlu zırhlı kasa. X: burun, kaput sonu, ön cam üstü, arka; zk kaput üstü."""
    xb, xk, xc, xa = X
    for y0, y1, t0, t1 in ((-w, 0, -wt, 0), (0, w, 0, wt)):
        yz(p, [(xb - .3, y0, zb), (xb - .3, y1, zb), (xb, y1, zk - 1.4), (xb, y0, zk - 1.4)], 'on')
        yz(p, [(xk, y0, zk), (xk, y1, zk), (xc, t1, zt), (xc, t0, zt)], 'on'); yz(p, [(xa, y1, zb), (xa, y0, zb), *((xa, y, z) for y, z in ((y0, zk), (t0, zt), (t1, zt), (y1, zk)))], 'arka')
    p.iz([(xb, -w, zk - 1.4), (xb, w, zk - 1.4), (xk, w, zk), (xk, -w, zk)], 'ust'); p.iz([(xc, -wt, zt), (xc, wt, zt), (xa, wt, zt), (xa, -wt, zt)], 'ust')
    for s in (1, -1):
        q = [(xa, s * w, zb), (xb - .3, s * w, zb), (xb, s * w, zk - 1.4), (xk, s * w, zk), (xa, s * w, zk)]; p.iz(q if s < 0 else q[::-1], 'yan')
        q = [(xa, s * w, zk), (xk, s * w, zk), (xc, s * wt, zt), (xa, s * wt, zt)]; p.iz(q if s < 0 else q[::-1], 'yan')


def tekerlek(r, en, s):
    p = Parca(); p.boru((0, -en / 2, 0), (0, en / 2, 0), r, r, 8, 'lastik', None if s > 0 else 'jant', 'jant' if s > 0 else None); return p


def dortlu(xo, xa, y, r): return [('TIRE01', xo, 1), ('TIRE02', xo, -1), ('TIRE03', xa, 1), ('TIRE04', xa, -1)], y, r


def alt_takim(p, X, w, zb, xs, r):
    """Çamurluk, tampon, dingil, basamak."""
    p.kut(X[0] - .3, X[0] + .7, -w + .6, w - .6, zb - .6, zb + .7, 'metal')
    for x in xs: p.kut(x - .35, x + .35, -w + 1.2, w - 1.2, r - .4, r + .4, 'metal')
    for s in (1, -1):
        for x in xs: p.kut(x - r - .5, x + r + .5, min(s * (w - .1), s * (w + .75)), max(s * (w - .1), s * (w + .75)), zb + r - .8, zb + r - .3, 'metal')
        p.kut(xs[1] + r + .9, xs[0] - r - .9, min(s * w, s * (w + .6)), max(s * w, s * (w + .6)), zb + .1, zb + .5, 'metal')


def bitir(ad, g, tk, y, r, ek=(), kem=()):
    k = O.Kurucu(ad, ad, [*kem, *((a, (x, s * y, r + .02)) for a, x, s in tk), ('SMOKE01', (8, 0, 8.6)), ('SMOKE02', (-6, 0, 11)), ('SMOKE03', (2, 2, 11))])
    k.koy('GOVDE', g)
    for a, x, s in tk: k.koy(a, tekerlek(r, 1.8, s), a, dunya=False)
    for e in ek: k.koy(*e[:2], **e[2]) if len(e) == 3 else k.koy(*e)
    return k


def bant(L):
    p = Parca()
    for q in L:
        for s in (1, -1): h = [(x, s * y, z) for x, y, z in q]; p.yuz(h if s < 0 else h[::-1], 'takim')
    return p


def cobra2():
    """Kompakt keşif aracı: çatıda makineli kule ve elektro-optik direk."""
    ad = 'NWCobra2'; O.ATLAS = doku(ad); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; p = Parca(); X = (12.8, 7.4, 5.8, -11.6); w = 5.2
    kasa(p, X, w, 4.3, 3.2, 11.6, 8.4); tk, y, r = dortlu(8.6, -7.4, 5.5, 2.75); alt_takim(p, X, w, 3.2, (8.6, -7.4), r)
    p.boru((-7.2, -2.2, 11.6), (-7.2, -2.2, 16.2), .3, .26, 5, 'metal'); p.kut(-8.2, -6.2, -3.2, -1.2, 16.2, 18.0, 'boya'); p.yuz([(-6.18, -3.0, 16.4), (-6.18, -1.4, 16.4), (-6.18, -1.4, 17.8), (-6.18, -3.0, 17.8)], 'cam')     # gözetleme direği
    p.kut(-11.4, -9.6, 1.0, 3.6, 11.6, 12.6, 'sandik', alt=False); t = Parca(); K = (.4, 0, 11.6)
    h = [(K[0] + 2.1 * math.cos(2 * math.pi * i / 8), 2.1 * math.sin(2 * math.pi * i / 8)) for i in range(8)]; t.izgara([[(a, b, 11.55) for a, b in h], [(a, b, 12.2) for a, b in h]], 'metal', True); t.kapak([(a, b, 12.2) for a, b in h], 'boya')
    t.kut(-.7, 1.7, -1.3, .9, 12.2, 13.8, 'boya'); t.yuz([(1.72, .1, 12.7), (1.72, .8, 12.7), (1.72, .8, 13.5), (1.72, .1, 13.5)], 'cam'); t.kut(-.2, 1.6, .9, 1.9, 12.4, 13.5, 'sandik'); t.boru((1.7, -.6, 13.1), (6.6, -.6, 13.1), .22, .16, 5, 'metal', 'metal', 'kara')
    M = (6.7, -.6, 13.1); k = bitir(ad, p, tk, y, r, kem=[('TURRET', K), ('MUZZLE01', M, 'TURRET'), ('MUZZLEFX01', M, 'TURRET')])
    k.koy('HOUSECOLOR01', bant([[(-10.8, w + .05, 5.4), (-4.4, w + .05, 5.4), (-4.4, w + .05, 7.2), (-10.8, w + .05, 7.2)]]).kat(ust_bant(-9.4, -4.4, 3.4, 11.66))); k.koy('TURRET', t, 'TURRET'); k.koy('MUZZLEFX01', O.alev_mesh(3.2, .7, 2), 'MUZZLEFX01', dunya=False, mat=k.ates); k.yaz()


def ust_bant(x0, x1, w, z): p = Parca(); p.yuz([(x1, -w, z), (x1, w, z), (x0, w, z), (x0, -w, z)], 'takim'); return p


def ambulans():
    """Uzun ve yüksek sağlık kasası, çatıda temizleme püskürteci."""
    ad = 'NWAmbulans'; O.ATLAS = doku(ad, True); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; p = Parca(); X = (13.8, 8.6, 7.2, -13.2); w = 5.4
    kasa(p, X, w, 4.9, 3.3, 11.4, 8.4); tk, y, r = dortlu(9.6, -8.6, 5.7, 2.75); alt_takim(p, X, w, 3.3, (9.6, -8.6), r)
    kes = [(x, [(y_, z) for y_, z in ((4.9, 11.0), (4.9, 12.6), (4.3, 13.1), (-4.3, 13.1), (-4.9, 12.6), (-4.9, 11.0))]) for x in (2.4, -12.8)]; p.sar([[(x + (.0 if z < 12 else -.8 if x > 0 else 0), a, z) for a, z in c] for x, c in kes], duz=True, kapali=False, uclar=(True, True))    # yükseltilmiş sağlık kabini
    p.kut(4.6, 6.0, -3.6, 3.6, 11.4, 12.1, 'mavi', alt=False)    # tepe lambası
    t = Parca(); K = (-2.0, 0, 13.1); t.boru((-2, 0, 13.1), (-2, 0, 13.9), 1.0, .9, 7, 'metal', None, 'boya'); t.boru((-2, 0, 14.3), (1.8, 0, 14.6), .3, .24, 5, 'metal', 'metal', 'kara'); t.kut(-2.7, -1.3, -.6, .6, 13.9, 14.8, 'metal')
    M = (1.9, 0, 14.6); k = bitir(ad, p, tk, y, r, kem=[('TURRET', K), ('MUZZLE01', M, 'TURRET')])
    k.koy('HOUSECOLOR01', bant([[(-12.6, w + .05, 4.8), (-3.6, w + .05, 4.8), (-3.6, w + .05, 5.8), (-12.6, w + .05, 5.8)]]).kat(ust_bant(-12.4, -10.6, 4.1, 13.16))); k.koy('TURRET', t, 'TURRET'); k.yaz()


# ================================================================ Tayfun: Kasırga'nın şasisi, tek büyük füze tüpü
E0, BOY, YR = (-15.2, 0, 8.0), 27.0, 2.35                      # devirme ekseni, tüp boyu, yarıçap
CIKIS = (E0[0], 0, E0[2] + BOY - 2.0)                          # füze çıkışı: dik tüpün ağzı; X ekseni yukarı bakar (kemik yönü)


def tup(dik):
    p = Parca(); p.boru((-1.4, 0, .9), (BOY, 0, .9), YR, YR, 9, 'tup', None, None)
    for x, s in ((BOY + .02, 1), (-1.42, -1)):
        h = [(x, s * YR * math.cos(2 * math.pi * i / 9), .9 + YR * math.sin(2 * math.pi * i / 9)) for i in range(9)]; p.kapak(h if s > 0 else h, 'kafa' if s > 0 and dik else 'metal')
    for x in (1.0, 9.0, 17.0, BOY - 1.6): p.kut(x, x + 1.0, -YR - .25, YR + .25, .9 - YR - .3, .9 + YR + .2, 'boya')
    p.kut(-.4, BOY - 5, -1.0, 1.0, .9 - YR - .9, .9 - YR + .3, 'metal'); return p


def t_takim():
    p = Parca(); r = YR + .3
    for a, b in ((10.4, 13.6), (3.4, 5.6)):
        for s in (1, -1): q = [(a, s * r, -.6), (b, s * r, -.6), (b, s * r, 2.4), (a, s * r, 2.4)]; p.yuz(q if s < 0 else q[::-1], 'takim')
        p.yuz([(b, -1.4, 1.0 + r), (b, 1.4, 1.0 + r), (a, 1.4, 1.0 + r), (a, -1.4, 1.0 + r)], 'takim')
    return p


def yukari(rig, ad):
    """Kemiğin X eksenini yukarı çevirir: mermi kemiğin X yönünde çıkar (Weapon::positionProjectileForLaunch)."""
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); rig.data.edit_bones[ad].roll = -math.pi / 2; bpy.ops.object.mode_set(mode='OBJECT')


def tayfun(kip):
    ad = 'NWTayfun'; hasar = kip == '_D'; dik = kip == '_A'; R.ANA, R.KOYU, R.KUM = ANA, KOYU, KUM
    O.ATLAS = tayfun_doku('_D' if hasar else ''); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}
    asil = T.levha; T.levha = lambda g, q, **_: g.kut(16.5, 16.9, 4.55, 5.5, 8.4, 10.2, 'metal')      # dış ayna: kabine bitişik kutu
    try: g = R.r_govde('_D' if hasar else '')
    finally: T.levha = asil
    g.kut(-16.8, -13.6, -3.2, -2.4, 5.3, 9.0, 'metal'); g.kut(-16.8, -13.6, 2.4, 3.2, 5.3, 9.0, 'metal')
    if not dik: g.kut(3.4, 4.6, -2.0, 2.0, 5.3, 7.0, 'metal')
    m = T.Matrix.Translation(E0) @ T.don('Y', -90 if dik else 0)
    if dik:
        for s in (1, -1): g.boru((-4.0, s * 2.6, 5.4), (E0[0] - .4, s * 2.6, 20.0), .5, .36, 6, 'metal')      # kaldırma pistonları
    k = O.Kurucu(ad + kip, ad + ('_D' if hasar else ''), [('WEAPONA01', CIKIS)] + [(a, (x, s * 3.85, R.R_R + .02)) for a, x, s in R.R_TEK] + [('SMOKE01', (8, 0, 10)), ('SMOKE02', (-8, 1, 8)), ('SMOKE03', (13, -2, 12.4))]); yukari(k.rig, 'WEAPONA01')
    tp, tk = T.ekle(Parca(), tup(dik), m), T.ekle(Parca(), t_takim(), m)
    if hasar: tp = T.ekle(Parca(), tp, T.don('X', 3)); levha(tp, [(6, -1.0, 11.4), (3, -.6, 11.4), (2.6, -2.2, 12.8), (5.6, -2.6, 12.6)])
    k.koy('GOVDE', g); k.koy('HOUSECOLOR01', R.r_takim('govde')); k.koy('TUP', tp); k.koy('HOUSECOLOR02', tk)
    for a, x, s in R.R_TEK: k.koy(a, R.r_tekerlek(s), a, dunya=False)
    k.yaz()


def tayfun_doku(kip):
    """Kasırga'nın yerleşimi, kendi rengi ve adıyla."""
    asil = T.bitir; T.bitir = lambda at, ad, kp: asil(at, 'NWTayfun', kp)
    try: return R.kasirga_doku(kip)
    finally: T.bitir = asil


def fuze():
    """Uçan mermi: NWTayfun dokusu; ön yüz +X."""
    O.ATLAS = tayfun_doku(''); p = Parca(); r = 1.35
    p.boru((-11, 0, 0), (7, 0, 0), r, r, 9, 'fuze', 'kara', None); p.boru((7, 0, 0), (12.5, 0, 0), r, .08, 9, 'serit'); p.boru((-2.0, 0, 0), (-1.2, 0, 0), r + .06, r + .06, 9, 'metal'); p.boru((5.6, 0, 0), (6.2, 0, 0), r + .06, r + .06, 9, 'metal')
    for a in range(4):
        t = a * math.pi / 2 + .785; c, s = math.cos(t), math.sin(t); q = [(-7.2, r * .9 * c, r * .9 * s), (-11, r * .9 * c, r * .9 * s), (-11.4, 3.7 * c, 3.7 * s), (-9.6, 3.7 * c, 3.7 * s)]; p.yuz(q, 'metal'); p.yuz(q[::-1], 'metal')
    k = O.Kurucu('NWTayfunFz', 'NWTayfun', [('EGZOZ', (-11, 0, 0))], taban=-90); k.koy('GOVDE', p); k.yaz()


if __name__ == '__main__':
    A.basla(); s = sys.argv[3] if len(sys.argv) > 3 else ''
    if s in ('', 'Cobra2'): cobra2()
    if s in ('', 'Ambulans'): ambulans()
    if s in ('', 'Tayfun'): [tayfun(k) for k in ('', '_A', '_D')]; fuze()
