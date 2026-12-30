# Zero Hour - NewWorld: kurgusal ana muharebe tankı (NWTank, NWTank_D). Gerçek bir aracın kopyası değildir; kodla sıfırdan. Lisans: GPL-3.0-or-later.
# Kullanım: python -I uret_tank.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü>
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O
from ortak import A, Parca, Atlas
from mathutils import Vector

ANA, KOYU, ACIK, CIZ, KUM = (104, 108, 80), (66, 70, 50), (138, 142, 110), (56, 58, 42), (140, 124, 88)
KULE = (-1.0, 0, 6.9); NAMLU = (6.2, 0, 8.75)                  # taret halkası ve namlu kökü
TEK_X = [10.0, 6.7, 3.4, .1, -3.2, -6.5, -9.8]; TEK_R = 1.62
PALET_U = 15.0                                                 # bir doku tekrarı = 15 birim: TreadAnimationRate 2,0 / Speed 30


def kaplama(ad, hasar):
    at = Atlas(ANA, 1920)
    at.ekle('ust', (0, 0, 400, 112), (-16, 16), (0, 8.96), ANA)            # gövde üstü
    at.ekle('yan', (0, 114, 400, 184), (-16, 16), (1.4, 7.0), ANA)         # gövde yanı + etek
    at.ekle('ustk', (0, 186, 300, 286), (-11, 9), (0, 6.66), ANA)          # taret üstü (dünya ölçüsü)
    at.ekle('yank', (0, 288, 300, 350), (-11, 9), (6.8, 11.0), ANA)        # taret yanı
    at.ekle('alt', (304, 186, 400, 230), (-16, 16), (0, 9), (50, 48, 40))
    at.ekle('onk', (304, 232, 400, 286), (0, 6.5), (6.8, 11), ANA)         # taret ön yüzü (|y|, z)
    at.ekle('on', (404, 0, 510, 72), (0, 8.6), (1.4, 7), ANA); at.ekle('arka', (404, 74, 510, 146), (0, 8.6), (1.4, 7), ANA)
    at.ekle('namlu', (0, 352, 300, 384), renk=(98, 102, 76))
    for i, (k, r) in enumerate((('takim', (228, 228, 228)), ('metal', (62, 63, 58)), ('jant', (92, 96, 70)), ('lastik', (40, 39, 36)))):
        at.ekle(k, (404 + (i % 2) * 54, 150 + (i // 2) * 56, 404 + (i % 2) * 54 + 52, 204 + (i // 2) * 56), renk=r)
    at.ekle('kara', (404, 264, 430, 290), renk=(16, 16, 15)); at.ekle('cam', (434, 264, 510, 290), renk=(28, 44, 52)); at.ekle('sandik', (404, 294, 510, 350), renk=(92, 95, 70))
    at.ekle('alev', (304, 288, 400, 350), renk=(0, 0, 0)); at.ekle('kafes', (304, 352, 510, 384), renk=(34, 34, 28)); at.ekle('boya', (0, 456, 200, 510), renk=ANA)
    at.ekle('palet', (0, 390, 512, 452), renk=(46, 44, 40))
    # kamuflaj: üç renk, bütün izdüşümlerde
    for k in ('ust', 'yan', 'ustk', 'yank', 'on', 'onk', 'arka', 'boya'):
        b = at.alan[k]; s = (b[2] - b[0]) / 400
        at.leke(k, KOYU, round(3 + 5 * s), 13, 30, 1, .5); at.leke(k, KUM, round(2 + 3 * s), 9, 22, 1, .5)
    # gövde üstü: ön eğim, sürücü kapağı, motor ızgaraları
    at.hat('ust', [(8.4, 0), (8.4, 8.4)], CIZ, 1.6); at.hat('ust', [(12.6, 0), (12.6, 5.4)], CIZ, .8); at.hat('ust', [(15.6, 5.5), (-15, 5.5)], CIZ, 1)
    at.cok('ust', [(9.6, 0), (9.6, 1.4), (7.0, 1.4), (7.0, 0)], (88, 92, 68), CIZ, 1.2); at.kutu('ust', 9.0, .2, 9.6, 1.1, (28, 44, 52))
    for x0, x1, y0, y1 in ((-14.6, -11.4, .3, 4.8), (-10.6, -8.2, .3, 4.8)):
        at.kutu('ust', x0, y0, x1, y1, (34, 34, 28), CIZ, 1)
        for i in range(9): at.hat('ust', [(x0 + .1, y0 + .3 + i * .5), (x1 - .1, y0 + .3 + i * .5)], (84, 87, 66), 1.1)
    for x in range(-14, 15, 4): at.hat('ust', [(x, 5.6), (x, 8.8)], CIZ, .9)
    at.hat('ust', [(14.6, .5), (10.2, 4.9)], CIZ, .7); at.daire('ust', 14.3, 6.6, .42, (220, 216, 186), CIZ); at.daire('ust', 14.3, 5.8, .25, (180, 60, 40), CIZ)
    # yan: etek panelleri, alt gölge
    for x in (-13, -8.7, -4.4, -.1, 4.2, 8.5, 12.8): at.hat('yan', [(x, 1.6), (x, 6.4)], CIZ, 1.4); at.hat('yan', [(x + .15, 1.6), (x + .15, 6.4)], ACIK, .5)
    at.hat('yan', [(-16, 6.35), (16, 6.35)], CIZ, 1.2); at.hat('yan', [(-16, 6.2), (16, 6.2)], ACIK, .6); at.hat('yan', [(-16, 3.9), (16, 3.9)], CIZ, .8)
    for x in range(-12, 13, 2): at.daire('yan', x + .1, 5.6, .13, CIZ); at.daire('yan', x + .1, 4.4, .13, CIZ)
    at.leke('yan', (132, 116, 86), 9, 12, 26, .55, 6); at.gecis('yan', .72, 1.06)
    # ön / arka
    at.hat('on', [(0, 3.9), (8.6, 3.9)], CIZ, 1.2); at.kutu('on', 1.6, 2.2, 2.6, 3.2, (40, 40, 34), CIZ); at.kutu('on', 6.0, 4.4, 7.6, 5.4, (40, 40, 34), CIZ); at.daire('on', 6.8, 4.9, .4, (222, 218, 188)); at.gecis('on', .7, 1.08)
    at.kutu('arka', .6, 3.6, 5.0, 6.4, (30, 30, 25), CIZ, 1)
    for i in range(6): at.hat('arka', [(.7, 3.9 + i * .45), (4.9, 3.9 + i * .45)], (86, 88, 66), 1.2)
    at.kutu('arka', 7.0, 5.0, 8.0, 5.5, (150, 34, 26), CIZ); at.kutu('arka', 7.0, 4.4, 8.0, 4.9, (200, 126, 40), CIZ); at.gecis('arka', .7, 1.05)
    # taret üstü: zırh modül çizgileri, kapaklar, kaynak
    at.hat('ustk', [(2.4, 0), (2.4, 3.0), (6.6, 5.0)], CIZ, 1.4); at.hat('ustk', [(4.6, 1.4), (4.6, 4.2)], CIZ, .8); at.hat('ustk', [(2.4, 3.0), (-6.4, 4.4)], CIZ, 1); at.hat('ustk', [(-6.4, 0), (-6.4, 4.6)], CIZ, 1.3); at.hat('ustk', [(-2.2, 3.8), (-2.2, 5.6)], CIZ, .8)
    for x in (-10.4, -8.6): at.kutu('ustk', x, .3, x + 1.5, 3.6, (88, 92, 68), CIZ, 1)
    at.daire('ustk', -2.6, 2.1, 1.25, (90, 94, 70), CIZ, 1.2); at.daire('ustk', -2.6, 2.1, .95, None, ACIK, .6)
    for x, y in ((1.8, .5), (1.8, 2.4), (-5.6, 3.7), (-5.6, .6), (-.4, 4)): at.daire('ustk', x, y, .14, CIZ)
    # taret yanı: modüller, basamak
    for x in (4.6, 1.2, -2.6, -6.4): at.hat('yank', [(x, 7), (x, 11)], CIZ, 1.3); at.hat('yank', [(x + .12, 7), (x + .12, 11)], ACIK, .5)
    at.kutu('yank', -10.4, 7.6, -7.2, 9.8, (88, 90, 66), CIZ, 1); at.hat('yank', [(-8.8, 7.6), (-8.8, 9.8)], CIZ, .8); at.hat('yank', [(-10.4, 8.7), (-7.2, 8.7)], CIZ, .8); at.gecis('yank', .74, 1.08); at.gecis('onk', .74, 1.1)
    at.hat('onk', [(1.3, 6.8), (1.3, 11)], CIZ, 1.6); at.hat('onk', [(3.8, 6.8), (3.8, 11)], CIZ, 1)
    # namlu: ısıl kılıf bantları, duman emici
    for u in (.12, .3, .47, .62, .78, .94): at.kutu('namlu', u, 0, u + .018, 1, CIZ)
    at.kutu('namlu', .965, 0, 1, 1, (40, 40, 36))
    # palet: yatayda tekrar eder; 16 bakla
    for i in range(16):
        a = i / 16; at.kutu('palet', a + .002, .03, a + .043, .97, (72, 69, 62)); at.kutu('palet', a + .010, .12, a + .030, .44, (34, 32, 30)); at.kutu('palet', a + .010, .56, a + .030, .88, (34, 32, 30)); at.hat('palet', [(a + .004, .06), (a + .004, .94)], (120, 114, 100), .9); at.kutu('palet', a + .046, .2, a + .060, .32, (96, 92, 82)); at.kutu('palet', a + .046, .68, a + .060, .8, (96, 92, 82))
    at.daire('jant', .5, .5, .48, (52, 52, 44)); at.daire('jant', .5, .5, .38, (98, 102, 76), CIZ, 1); at.daire('jant', .5, .5, .16, (70, 73, 54), CIZ, 1)
    for i in range(6): t = i * math.pi / 3; at.daire('jant', .5 + .27 * math.cos(t), .5 + .27 * math.sin(t), .04, CIZ)
    for u in (.24, .5, .76): at.hat('sandik', [(u, 0), (u, 1)], CIZ, 1)
    at.kutu('sandik', .02, .04, .98, .96, None, CIZ, 1.2); at.hat('sandik', [(.02, .7), (.98, .7)], CIZ, 1)
    at.cok('cam', [(0, .3), (.4, 1), (.7, 1), (.1, 0)], (84, 118, 128)); at.hat('takim', [(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)], (172, 172, 172), 2)
    for i in range(26): at.hat('kafes', [(i / 25, 0), (i / 25, 1)], (96, 98, 74), 1.2)
    at.hat('kafes', [(0, .5), (1, .5)], (96, 98, 74), 1.2)
    O.alev_ciz(at, 'alev'); at.bitir(os.path.join(A.CIKTI, 'Art', 'Textures', ad + '.tga'), hasar=hasar)
    return at


def yuzde(p, q, ad):
    """|y|, z izdüşümü (ön/arka yüzler)."""
    b = len(p.v); p.v += [tuple(c) for c in q]; p.f.append(tuple(range(b, b + len(q))))
    p.uv.append([(lambda x, y: (x / O.N, 1 - y / O.N))(*O.ATLAS.px(ad, abs(c[1]), c[2])) for c in q])


def govde(hasar):
    p = Parca()
    # kesit profili (x, z): burun kaması; yarı genişlik 5,3 alt, 8,3 üst (palet üstü)
    p.iz([(15.6, -5.3, 4.2), (15.6, 5.3, 4.2), (8.4, 5.3, 6.9), (8.4, -5.3, 6.9)], 'ust')          # üst glasis
    p.iz([(8.4, -5.3, 6.9), (8.4, 5.3, 6.9), (-15, 5.3, 6.9), (-15, -5.3, 6.9)], 'ust')
    for a, b in (((15.6, 4.2), (13.6, 1.6)),):                                                     # alt glasis
        for y0, y1 in ((-5.3, 0), (0, 5.3)): yuzde(p, [(b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]), (a[0], y0, a[1])], 'on')
    for y0, y1 in ((-8.3, -5.3), (-5.3, 0), (0, 5.3), (5.3, 8.3)):
        z0 = 1.8 if abs(y0 + y1) < 6 else 5.6; xa = -15 if z0 > 5 else -14.2
        yuzde(p, [(xa, y1, z0), (xa, y0, z0), (-15, y0, 6.9), (-15, y1, 6.9)], 'arka')
    p.iz([(13.6, 5.3, 1.6), (13.6, -5.3, 1.6), (-14.2, -5.3, 1.8), (-14.2, 5.3, 1.8)], 'alt')
    def yari(g):
        g.yuz([(-14.2, 5.3, 6.0), (13.6, 5.3, 6.0), (13.6, 5.3, 1.6), (11, 5.3, .1), (-11, 5.3, .1), (-14.2, 5.3, 1.8)], 'kara', ((0, 1), (1, 1), (1, .3), (.9, 0), (.1, 0), (0, .3)))     # palet arkası; tekerlek arasından yer görünmesin
        # çamurluk: öne doğru aşağı kırılır
        g.iz([(8.4, 5.3, 6.9), (8.4, 8.3, 6.55), (-15, 8.3, 6.55), (-15, 5.3, 6.9)], 'ust'); g.iz([(14.2, 5.3, 5.9), (14.2, 8.3, 5.7), (8.4, 8.3, 6.55), (8.4, 5.3, 6.9)], 'ust')
        g.iz([(15.9, 5.3, 4.5), (15.9, 8.3, 4.4), (14.2, 8.3, 5.7), (14.2, 5.3, 5.9)], 'ust'); g.iz([(8.4, 5.3, 6.9), (15.6, 5.3, 4.2), (14.2, 5.3, 5.9)][::-1], 'ust')
        g.iz([(-15, 5.3, 5.6), (-15, 8.3, 5.6), (14, 8.3, 5.6), (14, 5.3, 5.6)][::-1], 'alt')
        # farlar, çekme kancası, egzoz, alet sandığı
        g.kut(13.2, 14.4, 5.9, 7.3, 5.8, 6.7, 'metal', alt=False); g.yuz([(14.42, 5.95, 5.85), (14.42, 7.25, 5.85), (14.42, 7.25, 6.65), (14.42, 5.95, 6.65)], 'jant')
        g.kut(14.2, 15.2, 2.0, 2.7, 2.6, 3.5, 'metal')
        g.kut(-13.6, -8.4, 6.2, 8.0, 6.6, 7.7, 'sandik', alt=False)
        # ön tekerlek (gergi) ve arka cer dişlisi
        g.boru((12.5, 5.7, 3.5), (12.5, 7.9, 3.5), 1.55, 1.55, 8, 'lastik', None, 'jant'); g.boru((-12.6, 5.7, 3.6), (-12.6, 7.9, 3.6), 1.55, 1.55, 8, 'lastik', None, 'jant')
    p.simetrik(yari)
    # etekler: hafif dışa eğik; sağlamda iki uzun levha (panel çizgisi dokuda), hasarlıda altı panel, bir kısmı yok
    for s in (1, -1):
        for i in range(6) if hasar else (0, 2):
            x1 = 12.8 - i * 4.3; x0 = x1 - (4.2 if hasar else 8.6 if i == 0 else 17.1); z0 = 2.9 if i in (0, 1) else 3.3; kay = 0
            if hasar and (i, s) in ((2, 1), (3, 1), (4, -1), (0, -1)): continue
            if hasar and (i, s) in ((1, 1), (3, -1)): kay = .9
            q = [(x0, s * (8.62 + kay), z0 + kay * .3), (x1, s * 8.62, z0), (x1, s * 8.36, 6.5), (x0, s * 8.36, 6.5)]
            q = q if s < 0 else q[::-1]; p.iz(q, 'yan')
            if hasar: p.yuz([(x, y - s * .14, z) for x, y, z in q[::-1]], 'kara')
            if i == 0: p.iz([(x1, s * 8.36, 6.5), (x1, s * 8.62, z0), (x1 + 1.6, s * 8.5, 4.4), (x1 + 1.4, s * 8.32, 5.7)][::-s], 'yan')
    # taret halkası
    n = 12; h = lambda z, r: [(KULE[0] + r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    p.izgara([h(6.85, 4.6), h(7.25, 4.6)], 'metal', True)
    p.boru((-15, 0, 3.2), (-15.7, 0, 3.2), .5, .5, 6, 'metal', None, 'kara')
    if hasar:                                                   # delinmiş motor kapağı
        q = [(-9.0, -4.2, 7.0), (-9.4, -1.0, 7.1), (-12.0, -1.4, 8.3), (-11.6, -4.0, 8.1)]; p.yuz(q, 'metal'); p.yuz(q[::-1], 'kara')
    return p


def paletyolu():
    """Kapalı çevrim (x, z): üstte +X yönünde ilerler."""
    y = []
    def yay(cx, cz, r, a0, a1, n):
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n); y.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    yay(-12.6, 3.6, 1.85, 235, 95, 3); yay(12.5, 3.5, 1.85, 85, -50, 3); y += [(10.8, .02), (-10.4, .02)]
    return y


def palet(s):
    """Dış yüzey + dış kenar + iç yüzey; u yol boyunca artar (üstte ileri) ki kayma yönü doğru olsun."""
    p = Parca(); yol = paletyolu(); n = len(yol); a = O.ATLAS.alan['palet']; v0, v1 = 1 - (a[3] - 1) / O.N, 1 - (a[1] + 1) / O.N
    u = [0]
    for i in range(n): u.append(u[-1] + math.dist(yol[i], yol[(i + 1) % n]))
    tam = round(u[-1] / PALET_U * 16) / 16; u = [k / u[-1] * tam for k in u]      # bakla sayısı tam: ek yeri görünmez
    ic = []
    cx = lambda x: max(-12.6, min(12.5, x)); 
    for x, z in yol:
        d = Vector((x - cx(x) * .98, z - 3.4)); d.normalize(); ic.append((x - d.x * .42, z - d.y * .42))
    yi, yd = s * 5.3, s * 8.15; b = 0
    def ekle(q, uv):
        nonlocal b
        if s < 0: q, uv = q[::-1], uv[::-1]
        p.v += q; p.f.append(tuple(range(b, b + 4))); p.uv.append(uv); b += 4
    vk = v0 + (v1 - v0) * .1
    for i in range(n):
        k = (i + 1) % n; (xa, za), (xb, zb), (ia, ja), (ib, jb) = yol[i], yol[k], ic[i], ic[k]
        ekle([(xa, yi, za), (xb, yi, zb), (xb, yd, zb), (xa, yd, za)], [(u[i], v0), (u[i + 1], v0), (u[i + 1], v1), (u[i], v1)])
        ekle([(xa, yd, za), (xb, yd, zb), (ib, yd, jb), (ia, yd, ja)], [(u[i], v0), (u[i + 1], v0), (u[i + 1], vk), (u[i], vk)])
    return p


def tekerlek(s):
    """Dış yüz diski: sırtı etek ve palet kapatır. Dönmediği için gövdeye katılır (14 çizim çağrısı eksik)."""
    p = Parca(); r = [(TEK_R * math.cos(math.pi * i / 4 + .39), .85 * s, TEK_R * math.sin(math.pi * i / 4 + .39)) for i in range(8)]; p.kapak(r[::-1] if s > 0 else r, 'jant'); return p


def kule(hasar):
    """Kaynaklı köşeli taret: kama yanaklar, arka çıkıntı; izdüşüm 'ustk/yank/onk'."""
    p = Parca(); zt, zb = 10.7, 7.15
    taban = [(7.4, 1.5), (4.8, 5.3), (-2.6, 5.9), (-6.4, 5.2), (-10.4, 4.7)]; tavan = [(2.4, 1.5), (2.4, 3.0), (-2.6, 4.6), (-6.4, 4.4), (-10.2, 4.0)]
    tz = [10.45, 10.6, 10.7, 10.6, 10.3]; bz = [7.9, 7.4, 7.15, 7.15, 8.0]
    T = [(x, y, z) for (x, y), z in zip(tavan, tz)]; B = [(x, y, z) for (x, y), z in zip(taban, bz)]
    def yari(g):
        yuzde(g, [B[0], B[1], T[1], T[0]], 'onk')
        for i in (1, 2, 3): g.iz([B[i + 1], B[i], T[i], T[i + 1]][::1] if False else [B[i], B[i + 1], T[i + 1], T[i]], 'yank')
        yuzde(g, [(-10.4, 0, 8.0), B[4], T[4], (-10.2, 0, 10.3)][::-1], 'onk')
        for i in range(4): g.iz([(T[i][0], 0, T[i][2]), T[i], T[i + 1], (T[i + 1][0], 0, T[i + 1][2])], 'ustk') if i else None
        g.iz([B[0], (7.4, 0, 7.9), (4.8, 0, 7.4), B[1]][::-1], 'alt')
        for i in range(1, 4): g.iz([(B[i][0], 0, B[i][2]), B[i], B[i + 1], (B[i + 1][0], 0, B[i + 1][2])][::-1], 'alt')
        # sis havanları
        for i in range(3): g.boru((-.6 - i * .9, 5.4, 9.3), (.2 - i * .9, 6.5, 10.1), .29, .29, 3, 'metal', None, 'kara')
        # arka çıkıntı kafes sepeti
        g.yuz([(-10.6, 4.9, 8.2), (-12.6, 4.6, 8.2), (-12.6, 4.6, 9.8), (-10.6, 4.9, 9.8)][::-1], 'kafes'); g.yuz([(-10.6, 4.8, 8.2), (-12.6, 4.5, 8.2), (-12.6, 4.5, 9.8), (-10.6, 4.8, 9.8)], 'kafes')
    p.simetrik(yari)
    p.yuz([(-12.6, 4.6, 8.2), (-12.6, -4.6, 8.2), (-12.6, -4.6, 9.8), (-12.6, 4.6, 9.8)], 'kafes'); p.yuz([(-12.5, 4.6, 8.2), (-12.5, -4.6, 8.2), (-12.5, -4.6, 9.8), (-12.5, 4.6, 9.8)][::-1], 'kafes')
    p.yuz([(-10.4, -4.7, 8.2), (-10.4, 4.7, 8.2), (-12.6, 4.6, 8.2), (-12.6, -4.6, 8.2)], 'kafes'); p.kut(-12.3, -10.6, -3.6, 1.2, 8.2, 9.3, 'sandik', alt=False)
    # namlu yuvası (kama yanaklar arasında)
    p.yuz([(7.4, -1.5, 7.9), (7.4, 1.5, 7.9), (2.4, 1.5, 10.45), (2.4, -1.5, 10.45)], 'metal')
    # nişancı dürbünü, komutan panoramik dürbünü, kapaklar
    p.kut(.4, 2.6, -3.0, -1.7, 10.4, 11.4, 'boya', alt=False); p.yuz([(2.62, -2.9, 10.5), (2.62, -1.8, 10.5), (2.62, -1.8, 11.3), (2.62, -2.9, 11.3)], 'cam')
    p.boru((-.4, 2.6, 10.6), (-.4, 2.6, 11.5), .55, .5, 7, 'metal'); p.kut(-.9, .2, 2.1, 3.1, 11.5, 12.4, 'boya'); p.yuz([(.22, 2.2, 11.6), (.22, 3.0, 11.6), (.22, 3.0, 12.3), (.22, 2.2, 12.3)], 'cam')
    p.boru((-3.4, 2.0, 10.6), (-3.4, 2.0, 11.0), 1.25, 1.15, 8, 'metal', None, 'jant')
    if not hasar:                                              # uzaktan kumandalı makineli
        p.kut(-4.2, -2.9, -2.6, -1.6, 10.6, 11.7, 'metal', alt=False); p.kut(-4.6, -1.8, -2.35, -1.85, 11.7, 12.3, 'metal'); p.boru((-1.8, -2.1, 12.0), (1.0, -2.1, 12.0), .13, .1, 4, 'metal'); p.kut(-4.0, -2.8, -1.8, -1.0, 11.6, 12.3, 'sandik')
    else:
        q = [(-1.2, -1.0, 10.8), (-2.2, -3.4, 10.75), (-4.6, -3.0, 11.6), (-3.8, -.8, 11.9)]; p.yuz(q, 'metal'); p.yuz(q[::-1], 'kara'); p.kut(-4.4, -3.4, -2.6, -1.8, 10.6, 11.2, 'metal', alt=False)
    for y, x in ((3.4, -9.4), (-3.4, -9.0)):                   # antenler
        for a in (0, 2.094, 4.189): c = [(x + .1 * math.cos(a + k), y + .1 * math.sin(a + k), 10.3) for k in (0, 2.094)]; p.yuz([*c, (x - 1.0, y, 16.0)], 'metal', ((0, 0), (1, 0), (.5, 1)))
    return p


def namlu(hasar):
    """Köke göre; geri tepme X ekseninde. Kalkan + kılıflı namlu + duman emici."""
    p = Parca(); z = 0
    p.sar([[(x + 0, y, zz) for y, zz in ((w, -h), (w, h * .5), (w * .6, h), (-w * .6, h), (-w, h * .5), (-w, -h))] for x, w, h in ((2.2, .72, .72), (.4, 1.35, 1.05), (-2.6, 1.35, 1.05))], 'boya', duz=True, uclar=('metal', False))
    e = -.6 if hasar else 0
    p.boru((2.0, 0, z), (9.4, 0, z), .52, .5, 6, 'namlu'); p.boru((9.4, 0, z), (11.8, 0, z), .74, .72, 6, 'boya', 'metal', 'metal')     # duman emici
    p.boru((11.8, 0, z), (19.0, 0, z + e * .4), .46, .4, 6, 'namlu'); p.boru((19.0, 0, z + e * .4), (19.8, 0, z + e * .45), .54, .54, 6, 'metal', 'metal', 'kara')
    return p


def takim(yer):
    p = Parca()
    if yer == 'govde':                                          # eteğin iki paneli
        for s in (1, -1):
            for i in (0, 5):
                x1 = 12.8 - i * 4.3; q = [(x1 - 4.2, s * 8.60, 4.4), (x1, s * 8.60, 4.4), (x1, s * 8.51, 5.9), (x1 - 4.2, s * 8.51, 5.9)]; p.yuz(q if s < 0 else q[::-1], 'takim')
    else:                                                       # taret arka tavanı ve yanları
        p.yuz([(-6.9, -4.1, 10.63), (-6.9, 4.1, 10.63), (-9.6, 3.9, 10.43), (-9.6, -3.9, 10.43)], 'takim')
        for s in (1, -1):
            f = lambda x, t: (x + 0, s * ((5.9 + (x + 2.6) * -.6 / 7.4) * (1 - t) + (4.6 - (x + 2.6) * 1.6 / 5) * t + .07), 7.2 + 3.45 * t)
            q = [f(-2.2, .25), f(1.6, .25), f(1.2, .62), f(-2.2, .62)]; p.yuz(q if s < 0 else q[::-1], 'takim')
    return p


UC = (NAMLU[0] + 19.9, 0, NAMLU[2])
KEMIK = [('TURRET', KULE), ('BARREL01', NAMLU, 'TURRET'), ('TURRETMS01', UC, 'TURRET'), ('TURRETFX01', UC, 'BARREL01')]
KEMIK += [(f'WHEEL_{h}{i:02d}', (x, s * 6.85, TEK_R + .02)) for h, s in (('L', 1), ('R', -1)) for i, x in enumerate(TEK_X, 1)]
KEMIK += [('SMOKE01', (-11, 0, 7.2)), ('SMOKE02', (-3, 2, 10.8)), ('SMOKE03', (9, -3, 6.8))]


def uret(ad, hasar):
    O.ATLAS = kaplama(ad, hasar); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}
    k = O.Kurucu(ad, ad, KEMIK)
    g = govde(hasar); P = palet(1), palet(-1)
    for s in (1, -1):
        for x in TEK_X: g.kat(tekerlek(s).kaydir((x, s * 6.85, TEK_R + .02)))
    k.koy('GOVDE', g, engel=P); k.koy('HOUSECOLOR01', takim('govde')) if not hasar else None
    k.koy('TREADSL01', P[0], mat=k.palet, engel=(g,)); k.koy('TREADSR01', P[1], mat=k.palet, engel=(g,))
    k.koy('TURRET', kule(hasar), 'TURRET'); k.koy('HOUSECOLOR02', takim('kule'), 'TURRET')
    k.koy('BARREL01', namlu(hasar), 'BARREL01', dunya=False)
    k.koy('TURRETFX01', O.alev_mesh(6.5, 1.7), 'TURRETFX01', dunya=False, mat=k.ates)
    k.yaz()


if __name__ == '__main__':
    A.basla(); uret('NWTank', False); uret('NWTank_D', True)
