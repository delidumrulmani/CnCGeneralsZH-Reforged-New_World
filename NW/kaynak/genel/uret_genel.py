# Zero Hour - NewWorld: general birimleri. NWBmp (BMP-1 sınıfı), NWType86 (Çin türevi), NWPaladin (M109 sınıfı obüs),
# NWRailgun (kurgusal elektromanyetik top), NWAvenger (Humvee tabanlı füze kulesi). Lisans: GPL-3.0-or-later.
# Gerçek araçların genel biçiminden kodla çizilir; marka, logo, birlik işareti yoktur. unite/ortak.py + yerli/ortak2.py üstüne kurulur.
# Kullanım: python -I uret_genel.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü> [model ...]
import math, os, sys
_B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_B, os.path.join(_B, '..', 'unite'), os.path.join(_B, '..', 'yerli')]
ISTENEN = sys.argv[3:]
import ortak2 as T
from ortak2 import O, A, Parca, Atlas, Vector, levha
A.BUTCE.update({k: (650, 450, 13) for k in ('NWBmp', 'NWType86', 'NWPaladin', 'NWRailgun', 'NWAvenger')})
PALET_U = 15.0


# ---- yönü kendisi bulan yüzler: ic = parçanın içindeki nokta
def dis(q, ic):
    q = [Vector(c) for c in q]; n = sum(((q[i] - q[0]).cross(q[i + 1] - q[0]) for i in range(1, len(q) - 1)), Vector())
    return q if n.dot(sum(q, Vector()) / len(q) - Vector(ic)) > 0 else q[::-1]


def yz(p, q, ad):                                              # (|y|, z) izdüşümü
    b = len(p.v); p.v += [tuple(c) for c in q]; p.f.append(tuple(range(b, b + len(q)))); p.uv.append([(lambda x, y: (x / O.N, 1 - y / O.N))(*O.ATLAS.px(ad, abs(c[1]), c[2])) for c in q])


def yuz(p, q, ad, ic):
    q = dis(q, ic)
    if ad.startswith(('on', 'arka')):
        if min(c.y for c in q) < -.01 and max(c.y for c in q) > .01 and len(q) == 4:      # orta çizgide böl
            for s in (1, -1):
                r = []
                for i, a in enumerate(q):
                    b = q[(i + 1) % 4]
                    if s * a.y >= 0: r.append(a)
                    if a.y * b.y < 0: r.append(a.lerp(b, a.y / (a.y - b.y)))
                if len(r) > 2: yz(p, r, ad)
        else: yz(p, q, ad)
    else: p.iz(q, ad)


def prizma(p, B, U, ek='k', altta=False, arka=True):
    """Yarım taban/tavan hatları (önden arkaya, y>=0) → simetrik kule. ek: izdüşüm adı eki."""
    ic = (sum(c[0] for c in B) / len(B), 0, (B[0][2] + U[0][2]) / 2)
    for s in (1, -1):
        m = lambda c: (c[0], s * c[1], c[2])
        for i in range(len(B) - 1):
            q = [m(B[i]), m(B[i + 1]), m(U[i + 1]), m(U[i])]; dx, dy = abs(B[i + 1][1] - B[i][1]), abs(B[i + 1][0] - B[i][0])
            yuz(p, q, 'yan' + ek if dy > dx * .9 else 'on' + ek, ic)
            t = [(U[i][0], 0, U[i][2]), m(U[i]), m(U[i + 1]), (U[i + 1][0], 0, U[i + 1][2])]; t = [c for j, c in enumerate(t) if math.dist(c, t[j - 1]) > .01]
            if len(t) > 2: yuz(p, t, 'ust' + ek, ic)
            if altta:
                t = [(B[i][0], 0, B[i][2]), m(B[i]), m(B[i + 1]), (B[i + 1][0], 0, B[i + 1][2])]; t = [c for j, c in enumerate(t) if math.dist(c, t[j - 1]) > .01]
                if len(t) > 2: yuz(p, t, 'alt', ic)
        for a, b, ad in ((B[0], U[0], 'on' + ek), (B[-1], U[-1], 'arka' + ek)):
            if a[1] > .05: yuz(p, [(a[0], 0, a[2]), m(a), m(b), (b[0], 0, b[2])], ad, ic)


# ---- ortak kaplama
def atlas(S, kip, tohum):
    ana, L, Y, (z0, z1), (kx0, kx1), KY, (kz0, kz1) = S['ana'], S['L'], S['Y'], S['Z'], S['KX'], S['KY'], S['KZ']
    at = Atlas(ana, tohum + len(kip)); u = (-L, L)
    at.ekle('ust', (0, 0, 360, 104), u, (0, Y), ana); at.ekle('yan', (0, 106, 360, 176), u, (z0, z1), ana)
    at.ekle('ustk', (0, 178, 260, 270), (kx0, kx1), (0, KY), ana); at.ekle('yank', (0, 272, 260, 350), (kx0, kx1), (kz0, kz1), ana); at.ekle('alt', (264, 178, 360, 222), u, (0, Y), tuple(int(c * .45) for c in ana))
    at.ekle('on', (364, 0, 510, 70), (0, Y), (z0, z1), ana); at.ekle('arka', (364, 72, 510, 142), (0, Y), (z0, z1), ana)
    at.ekle('onk', (364, 144, 510, 222), (0, KY), (kz0, kz1), ana); at.ekle('arkak', (264, 224, 400, 310), (0, KY), (kz0, kz1), ana)
    at.ekle('namlu', (0, 352, 260, 384), renk=S['namlu']); at.ekle('palet', (0, 388, 512, 446), renk=(46, 44, 40))
    c = S['ciz']; T.karolar(at, (('takim', (228, 228, 228)), ('metal', (62, 63, 58))), 404, 226, 50); T.karolar(at, (('jant', S['jant']), ('lastik', (40, 39, 36))), 404, 276, 50)
    T.karolar(at, (('boya', ana), ('cam', (28, 44, 52)), ('kara', (16, 16, 15)), ('sandik', tuple(int(k * .88) for k in ana)), ('isik', (60, 130, 235)), ('kafes', (34, 34, 28)), ('alev', (0, 0, 0))), 0, 450)
    for k in ('ust', 'yan', 'ustk', 'yank', 'on', 'onk', 'arka', 'arkak', 'boya'):
        b = at.alan[k]; o = (b[2] - b[0]) / 400
        for renk, n in S['kamuflaj']: at.leke(k, renk, round(2 + n * o), 11, 28, 1, .5)
    for a in range(16):
        a /= 16; at.kutu('palet', a + .002, .03, a + .043, .97, (72, 69, 62)); at.kutu('palet', a + .010, .12, a + .030, .44, (34, 32, 30)); at.kutu('palet', a + .010, .56, a + .030, .88, (34, 32, 30)); at.hat('palet', [(a + .004, .06), (a + .004, .94)], (120, 114, 100), .9)
    at.kutu('sandik', .04, .04, .96, .96, None, c, 1.2); at.hat('sandik', [(.04, .7), (.96, .7)], c, 1)
    for i in range(12): at.hat('kafes', [(i / 11, 0), (i / 11, 1)], (100, 102, 84), 1.2)
    at.hat('kafes', [(0, .5), (1, .5)], (100, 102, 84), 1.2)
    at.kutu('isik', 0, 0, 1, 1, (40, 92, 200)); at.kutu('isik', .1, .25, .9, .75, (170, 220, 255))
    for v in (.14, .32, .5, .68, .86): at.kutu('namlu', v, 0, v + .018, 1, c)
    return at


def izgara(at, ad, x0, x1, y0, y1, n, c):
    at.kutu(ad, x0, y0, x1, y1, (34, 34, 28), c, 1)
    for i in range(n): t = y0 + (y1 - y0) * (i + .5) / n; at.hat(ad, [(x0 + .1, t), (x1 - .1, t)], (92, 92, 74), 1.1)


def bit(at, ad, kip):
    c = (40, 40, 34)
    for k, a, u in (('yan', .72, 1.06), ('yank', .78, 1.08), ('on', .74, 1.06), ('onk', .78, 1.08), ('arka', .72, 1.04), ('arkak', .76, 1.05)): at.gecis(k, a, u)
    at.leke('yan', (140, 124, 92), 7, 10, 22, .45, 6); T.sus(at); T.bitir(at, ad, kip); return at


# ---- ortak paletli gövde
def w_(S, z): return S['D'] - max(0, z - S['zs']) * S.get('yatik', 0)


def govde(S, kip):
    """U: burun ucundan arkaya üst hat (ilk nokta z = zs); B: burun ucundan arkaya alt hat."""
    p = Parca(); U, B, W, zs = S['U'], S['B'], S['W'], S['zs']; ic = (sum(x for x, _ in U) / len(U), 0, zs)
    for i in range(len(U) - 1):
        (xa, za), (xb, zb) = U[i], U[i + 1]; a, b = w_(S, za), w_(S, zb); dik = abs(zb - za) > abs(xb - xa) * 1.6
        q = [(xa, -a, za), (xa, a, za), (xb, b, zb), (xb, -b, zb)]; yuz(p, q, ('on' if xa > 0 else 'arka') if dik else 'ust', ic)
    xr, zr = U[-1]; b = w_(S, zr)
    yuz(p, [(xr, -b, zr), (xr, b, zr), (B[-1][0], S['D'], zs), (B[-1][0], -S['D'], zs)], 'arka', ic)
    P = [(U[0][0], zs)] + B
    for i in range(len(P) - 1):
        (xa, za), (xb, zb) = P[i], P[i + 1]
        if za == zb == zs: continue
        yuz(p, [(xa, -W, za), (xa, W, za), (xb, W, zb), (xb, -W, zb)], 'on' if i == 0 else 'alt', ic)
    x1, z1 = B[-1]; yuz(p, [(x1, -W, z1), (x1, W, z1), (x1, W, zs), (x1, -W, zs)], 'arka', ic)
    for s in (1, -1):
        yan = [(x, s * w_(S, z), z) for x, z in U] + [(B[-1][0], s * S['D'], zs)]; p.iz(dis(yan, ic), 'yan')
        k = [(x, s * W, z) for x, z in P]; q = dis(k, ic); p.yuz(q, 'kara', [(min(max((c.x + S['L']) / 2 / S['L'], 0), 1), min(max(c.z / 9, 0), 1)) for c in q])
        yuz(p, [(U[0][0], s * W, zs), (U[0][0], s * S['D'], zs), (B[-1][0], s * S['D'], zs), (B[-1][0], s * W, zs)], 'alt', (0, 0, zs + 3))
    for x, z, r in (S['on_t'], S['ar_t']):
        for s in (1, -1): p.boru((x, s * (W + .4), z), (x, s * (S['PD'] - .15), z), r - .3, r - .3, 6, 'lastik', None if s > 0 else 'jant', 'jant' if s > 0 else None) if s > 0 else p.boru((x, -(S['PD'] - .15), z), (x, -(W + .4), z), r - .3, r - .3, 6, 'lastik', 'jant', None)
    for s in (1, -1):
        for x in S['tek']: p.kat(teker_yuz(S, s, x))
    return p


def teker_yuz(S, s, x):
    p = Parca(); R = S['R']; n = 7; r = [(x + R * math.cos(2 * math.pi * i / n + .39), s * (S['PD'] - .35), R + .02 + R * math.sin(2 * math.pi * i / n + .39)) for i in range(n)]; p.kapak(r[::-1] if s > 0 else r, 'jant'); return p


def palet(S, s):
    p = Parca(); Y = []; (fx, fz, fr), (ax, az, ar) = S['on_t'], S['ar_t']
    def yay(cx, cz, r, a0, a1, n):
        for i in range(n + 1): a = math.radians(a0 + (a1 - a0) * i / n); Y.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    yay(ax, az, ar, 235, 95, 3); yay(fx, fz, fr, 85, -50, 3); Y += [(S['tek'][0] + .8, .02), (S['tek'][-1] - .8, .02)]
    n = len(Y); a = O.ATLAS.alan['palet']; v0, v1 = 1 - (a[3] - 1) / O.N, 1 - (a[1] + 1) / O.N; u = [0]
    for i in range(n): u.append(u[-1] + math.dist(Y[i], Y[(i + 1) % n]))
    tam = round(u[-1] / PALET_U * 16) / 16; u = [k / u[-1] * tam for k in u]; ic = []
    for x, z in Y: d = Vector((x - max(ax, min(fx, x)) * .98, z - 3.2)); d.normalize(); ic.append((x - d.x * .42, z - d.y * .42))
    yi, yd = s * S['W'], s * S['PD']; vk = v0 + (v1 - v0) * .1
    for i in range(n):
        k = (i + 1) % n; (xa, za), (xb, zb), (ia, ja), (ib, jb) = Y[i], Y[k], ic[i], ic[k]
        for q, uv in (([(xa, yi, za), (xb, yi, zb), (xb, yd, zb), (xa, yd, za)], [(u[i], v0), (u[i + 1], v0), (u[i + 1], v1), (u[i], v1)]), ([(xa, yd, za), (xb, yd, zb), (ib, yd, jb), (ia, yd, ja)], [(u[i], v0), (u[i + 1], v0), (u[i + 1], vk), (u[i], vk)])):
            if s < 0: q, uv = q[::-1], uv[::-1]
            b = len(p.v); p.v += q; p.f.append(tuple(range(b, b + 4))); p.uv.append(uv)
    return p


def takim(yuzler, ic=(0, 0, 5)):
    p = Parca()
    for q in yuzler: p.yuz(dis(q, ic), 'takim')
    return p


def iki(x0, x1, z0, z1, y0, y1):                              # iki yanda takım panosu: alt y0, üst y1
    return [[(x0, s * y0, z0), (x1, s * y0, z0), (x1, s * y1, z1), (x0, s * y1, z1)] for s in (1, -1)]


def anten(p, x, y, z, h):
    for a in (0, 2.094, 4.189): c = [(x + .1 * math.cos(a + k), y + .1 * math.sin(a + k), z) for k in (0, 2.094)]; p.yuz([*c, (x - .8, y, z + h)], 'metal', ((0, 0), (1, 0), (.5, 1)))


def halka(p, x, z0, z1, r, n=8):
    h = lambda z: [(x + r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]; p.izgara([h(z0), h(z1)], 'metal', True)


def yaz(ad, kip, S, g, kule, namlu, tg, tk, KULE, YUK, UC, ek_kemik=(), besik=None, alev=(6.5, 1.7), egik=8, donus=-24, fuze=None):
    """Paletlinin üç hâli. namlu, besik: YUK'a göre; kule, tk: dünya ölçüsünde."""
    P = palet(S, 1), palet(S, -1)
    if kip == '_E':
        T.ekle(g, takim(tg)); n = Parca(); m = T.Matrix.Translation(YUK) @ T.don('Y', egik)
        for q in (besik, namlu, fuze):
            if q: T.ekle(n, q, m)
        T.ekle(n, kule); T.ekle(n, takim(tk, (KULE[0], 0, KULE[2]))); T.ekle(g, n, T.don('Z', donus, KULE, (-.8, 1.0, -.15)) @ T.don('X', 6, KULE)); T.temizle(g)
        k = O.Kurucu(ad + kip, ad + kip, [('SMOKE01', (0, 0, S['Z'][1])), ('SMOKE02', (-7, 2, S['Z'][1]))]); A.ayikla(g, (P[0],), 20, .06); k.koy('GOVDE', g, engel=(P[0],)); k.koy('TREADSL01', P[0], mat=k.palet); k.yaz(); return
    kem = [('TURRET', KULE), ('TURRETEL', YUK, 'TURRET'), ('BARREL01', YUK, 'TURRETEL'), ('TURRETMS01', UC, 'TURRETEL'), ('TURRETFX01', UC, 'BARREL01')]
    kem += [('SMOKE01', (S['L'] * .4, 1.5, S['Z'][1])), ('SMOKE02', (-S['L'] * .4, 1, S['Z'][1])), ('SMOKE03', (KULE[0], -1.5, S['KZ'][1]))] + list(ek_kemik)
    k = O.Kurucu(ad + kip, ad + kip, kem)
    k.koy('GOVDE', g, engel=P); k.koy('HOUSECOLOR01', takim(tg)); k.koy('TREADSL01', P[0], mat=k.palet, engel=(g,)); k.koy('TREADSR01', P[1], mat=k.palet, engel=(g,))
    k.koy('TURRET', kule, 'TURRET'); k.koy('HOUSECOLOR02', takim(tk, (KULE[0], 0, KULE[2])), 'TURRET')
    if besik: k.koy('BESIK', besik, 'TURRETEL', dunya=False, taban=-60)
    if fuze: k.koy('FUZE01', fuze, 'TURRETEL', dunya=False, taban=-60)                                                         # INI gizler/gösterir (HideSubObject)
    k.koy('BARREL01', namlu, 'BARREL01', dunya=False, taban=-60 if besik else 5); k.koy('TURRETFX01', O.alev_mesh(*alev), 'TURRETFX01', dunya=False, mat=k.ates); k.yaz()


# ================================================================ BMP-1 ve Type 86
BMP = dict(ana=(126, 112, 82), ciz=(66, 60, 44), namlu=(112, 100, 74), jant=(108, 97, 70), kamuflaj=(((150, 134, 98), 5), ((92, 86, 62), 4)), L=15, Y=6.8, Z=(1.2, 7.4), KX=(-6, 5), KY=3.8, KZ=(6.6, 9.6),
           W=4.3, D=6.4, PD=6.35, zs=4.5, yatik=.28, U=[(14.4, 4.5), (6.2, 6.5), (-13.2, 6.9)], B=[(12.0, 1.5), (-12.4, 1.6), (-13.6, 4.5)], tek=[8.8, 5.2, 1.6, -2.0, -5.6, -9.2], R=1.6, on_t=(11.4, 3.2, 1.6), ar_t=(-11.9, 3.0, 1.45))
T86 = dict(BMP, ana=(92, 104, 74), ciz=(46, 54, 38), namlu=(82, 92, 66), jant=(80, 90, 64), kamuflaj=(((120, 124, 84), 5), ((54, 66, 46), 5)), KX=(-7, 5), KY=4.6, KZ=(6.6, 10.4))


def bmp_doku(S, ad, kip):
    at = atlas(S, kip, 73 if ad == 'NWBmp' else 86); c = S['ciz']; a = tuple(min(255, int(k * 1.25)) for k in S['ana'])
    for x in (12.6, 11.2, 9.8, 8.4): at.hat('ust', [(x, .3), (x - .2, 5.4)], c, .8)                                           # burun üstü kaburga
    at.daire('ust', 5.0, 3.2, .9, None, c, 1.2); at.daire('ust', 2.2, 3.2, .9, None, c, 1.2); izgara(at, 'ust', 1.0, 5.2, .2, 1.6, 4, c)
    for x in (-5.8, -9.4): at.kutu('ust', x - 1.5, .4, x + 1.5, 2.5, None, c, 1.3); at.hat('ust', [(x - 1.4, 1.4), (x + 1.4, 1.4)], a, .6)          # asker kapakları
    at.hat('ust', [(6.2, 0), (6.2, 6)], c, 1.4); at.hat('ust', [(-13, 5.5), (6, 5.5)], c, 1)
    for x in (-10.6, -7.6, -4.6, -1.6): at.daire('yan', x, 5.8, .32, (30, 32, 28), c, .8)                                      # mazgallar
    at.hat('yan', [(-15, 5.0), (13, 5.0)], c, 1.1); at.hat('yan', [(-14, 6.5), (7, 6.5)], a, .7)
    at.kutu('arka', .25, 2.2, 3.4, 6.2, None, c, 1.6); at.kutu('arka', 1.0, 4.8, 1.8, 5.5, (28, 44, 52), c, .8); at.daire('arka', 5.0, 5.6, .32, (170, 40, 30), c)
    at.daire('on', 4.4, 4.0, .45, (222, 218, 188), c); at.hat('on', [(0, 3.4), (6.4, 3.4)], c, 1)
    at.daire('ustk', -1.2, 1.5, .95, None, c, 1.3); at.hat('ustk', [(1.6, 0), (1.6, 2.6)], c, 1); at.kutu('onk', .9, 7.6, 1.7, 8.2, (28, 44, 52), c, .8)
    if ad == 'NWType86':
        for x in (-4.6, -1.6, 1.4): at.hat('yank', [(x, 6.7), (x, 9.8)], c, 1.1)
    return bit(at, ad, kip)


def bmp_govde(S, ad, kip):
    p = govde(S, kip)
    p.iz(dis([(14.3, -5.2, 4.7), (14.3, 5.2, 4.7), (15.0, 5.0, 5.7), (15.0, -5.0, 5.7)], (0, 0, 9)), 'ust') if False else None
    for s in (1, -1):                                          # arka kapılar (yakıt depolu, bombeli), far, çekme halkası
        q = [(-13.9, s * .3, 2.4), (-13.9, s * 3.3, 2.4), (-13.7, s * 3.1, 6.2), (-13.7, s * .3, 6.2)]; r = [(x - .75, y + (s * .3 if abs(y) < 1 else -s * .4), z + (.4 if z < 4 else -.4)) for x, y, z in q]
        p.yuz(dis(r, (0, 0, 4)), 'sandik')
        for i in range(4): j = (i + 1) % 4; p.yuz(dis([q[i], q[j], r[j], r[i]], (-13.9, s * 1.8, 4.3)), 'boya')
        p.kut(12.2, 13.0, s * 3.9, s * 4.8, 4.9, 5.7, 'metal', alt=False); p.kut(13.2, 14.2, s * 2.2, s * 2.8, 2.6, 3.3, 'metal')
    p.boru((6.6, 2.9, 6.5), (6.6, 2.9, 7.0), .8, .7, 6, 'metal', None, 'jant')                                                 # sürücü kapağı
    if ad == 'NWType86':
        for s in (1, -1): p.kut(-12.2, -7.4, s * 3.5, s * 5.4, 6.7, 7.7, 'sandik', alt=False)
    if kip: levha(p, [(-3.6, -4.8, 6.9), (-6.6, -4.9, 6.9), (-7.2, -3.0, 8.2), (-4.0, -2.8, 8.0)])
    return p


def bmp(ad, kip):
    S = BMP if ad == 'NWBmp' else T86; O.ATLAS = bmp_doku(S, ad, kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; g = bmp_govde(S, ad, kip); k = Parca()
    if ad == 'NWBmp':                                          # basık konik kule
        KULE, YUK = (-.4, 0, 6.7), (2.0, 0, 7.7); n = 6; h = lambda r, z, dx: [(KULE[0] + dx + r * math.cos(math.pi * i / n), r * math.sin(math.pi * i / n), z) for i in range(n + 1)]
        prizma(k, h(3.5, 6.75, 0), h(2.1, 8.7, -.2)); k.boru((-1.6, 1.3, 8.6), (-1.6, 1.3, 9.0), .9, .8, 6, 'metal', None, 'jant'); k.kut(.2, 1.2, -1.7, -.9, 8.4, 9.2, 'boya', alt=False)
        tk = [[(-2.9, -1.0, 8.74), (-2.9, 1.0, 8.74), (-1.5, .35, 8.74), (-1.5, -.8, 8.74)]] + [[(-2.0, s * 3.2, 6.95), (-.1, s * 3.52, 6.95), (-.3, s * 2.72, 8.1), (-1.7, s * 2.5, 8.1)] for s in (1, -1)]; L = 9.2
    else:                                                      # köşeli, geniş kule; uzun namlu, sis havanları
        KULE, YUK = (-.6, 0, 6.7), (3.0, 0, 8.3)
        prizma(k, [(3.6, 1.4, 6.8), (2.0, 3.7, 6.75), (-3.6, 4.1, 6.75), (-5.8, 2.8, 7.3)], [(2.2, 1.2, 9.2), (1.0, 2.6, 9.5), (-3.4, 3.0, 9.5), (-5.4, 2.3, 9.4)])
        k.boru((-1.4, 1.4, 9.4), (-1.4, 1.4, 9.9), .95, .85, 6, 'metal', None, 'jant'); k.kut(-.6, .6, -2.2, -1.2, 9.4, 10.3, 'boya', alt=False); k.yuz([(.62, -2.1, 9.5), (.62, -1.3, 9.5), (.62, -1.3, 10.2), (.62, -2.1, 10.2)], 'cam')
        for s in (1, -1):
            for i in (0, 1): k.boru((.8 - i * .8, s * 3.1, 8.5), (1.5 - i * .8, s * 3.9, 9.2), .3, .3, 4, 'metal', None, 'kara')
        tk = [[(-3.2, -2.4, 9.54), (-3.2, 2.4, 9.54), (-5.0, 2.0, 9.46), (-5.0, -2.0, 9.46)]] + [[(-3.2, s * 4.0, 7.2), (-.6, s * 3.85, 7.2), (-.8, s * 3.1, 8.9), (-3.2, s * 3.35, 8.9)] for s in (1, -1)]; L = 12.5
    if not kip: anten(k, KULE[0] - 2.4, -1.6, S['KZ'][1] - 1.2, 6)
    b = Parca(); e = -.4 if kip else 0; fz = None
    b.sar([[(x, y, z) for y, z in ((w, -h), (w, h * .5), (w * .5, h), (-w * .5, h), (-w, h * .5), (-w, -h))] for x, w, h in ((1.6, .55, .5), (.2, 1.1, .85), (-1.8, 1.1, .8))], 'boya', duz=True, uclar=('metal', False))
    b.boru((1.4, 0, 0), (L, 0, e), .5, .42, 6, 'namlu', None, 'kara'); b.boru((1.2, .8, .1), (3.6, .8, .1), .16, .14, 4, 'metal', None, 'kara')
    if ad == 'NWBmp':
        if not kip: b.kut(.6, 4.6, -.16, .16, .7, .95, 'metal')                                                                # tanksavar füzesi rayı
        if kip != '_E': fz = Parca(); fz.boru((1.0, 0, 1.4), (4.4, 0, 1.4), .42, .42, 6, 'sandik', 'kara', None); fz.boru((4.4, 0, 1.4), (5.6, 0, 1.4), .42, 0, 6, 'sandik')   # füze ayrı parça: yalnız Scorpion Roketi geliştirmesiyle görünür
    else: b.boru((L - 1.3, 0, e), (L - .2, 0, e), .68, .68, 6, 'metal', 'metal', 'metal'); b.boru((5.6, 0, 0), (7.6, 0, 0), .66, .66, 6, 'boya', 'metal', 'metal')
    y = lambda z: w_(S, z) + .05; tg = iki(-13.0, -9.8, 4.9, 6.4, y(4.9), y(6.4)) + iki(5.6, 9.0, 4.7, 5.6, y(4.7), y(5.6))
    yaz(ad, kip, S, g, k, b, tg, tk, KULE, YUK, (YUK[0] + L + .1, 0, YUK[2]), [('EXITSTART', (-13.5, 0, 1.0)), ('EXITEND', (-24, 0, 0))] + ([('WEAPONA01', (YUK[0] + 5.6, 0, YUK[2] + 1.4), 'TURRETEL')] if fz else []), fuze=fz)


# ================================================================ Paladin (M109 sınıfı)
PAL = dict(ana=(158, 140, 104), ciz=(92, 80, 58), namlu=(146, 130, 96), jant=(136, 121, 90), kamuflaj=(((172, 156, 120), 4), ((140, 122, 88), 4)), L=15, Y=8.0, Z=(1.4, 7.8), KX=(-15, 5), KY=6.6, KZ=(7.2, 13.6),
           W=4.9, D=7.5, PD=7.35, zs=4.9, yatik=.1, U=[(13.6, 4.9), (9.4, 7.0), (-13.4, 7.2)], B=[(12.4, 1.7), (-12.8, 1.8), (-13.6, 4.9)], tek=[9.2, 5.7, 2.2, -1.3, -4.8, -8.3], R=1.65, on_t=(11.7, 3.4, 1.7), ar_t=(-11.8, 3.3, 1.6))


def pal_doku(kip):
    S = PAL; at = atlas(S, kip, 109); c = S['ciz']; a = (186, 170, 132)
    izgara(at, 'ust', 4.4, 8.6, .6, 4.4, 8, c); at.daire('ust', 7.2, 5.9, .95, None, c, 1.4); at.hat('ust', [(9.4, 0), (9.4, 7.4)], c, 1.6); at.hat('ust', [(-13, 5.2), (13, 5.2)], c, 1)
    at.hat('yan', [(-15, 5.4), (14, 5.4)], c, 1.2); at.hat('yan', [(-15, 6.9), (10, 6.9)], a, .7)
    for x in (-11, -6.6, -2.2, 2.2, 6.6): at.hat('yan', [(x, 5.0), (x, 7.2)], c, 1.1)
    at.hat('on', [(0, 4.2), (7.5, 4.2)], c, 1.2); at.kutu('on', 5.2, 5.2, 6.4, 6.0, (222, 218, 188), c); at.kutu('arka', 0, 2.6, 2.4, 6.6, None, c, 1.6); at.daire('arka', 5.8, 6.0, .35, (170, 40, 30), c)
    at.daire('ustk', -1.6, 3.2, 1.3, None, c, 1.4); at.kutu('ustk', -7.6, 1.6, -4.8, 4.2, None, c, 1.3); at.hat('ustk', [(1.0, 0), (1.0, 5)], c, 1.2); at.hat('ustk', [(-9.2, 0), (-9.2, 5.6)], c, 1.2); at.kutu('ustk', -12.6, .5, -10, 4.4, None, c, 1)
    at.kutu('yank', -4.4, 7.8, -1.6, 12.0, None, c, 1.6); at.kutu('yank', -3.9, 10.0, -3.4, 10.8, (60, 54, 40)); at.hat('yank', [(-9.2, 7.3), (-9.2, 13)], c, 1.2); at.hat('yank', [(-15, 12.6), (3, 12.6)], a, .7)
    at.kutu('arkak', 0, 7.8, 2.8, 12.0, None, c, 1.6); at.hat('arkak', [(0, 9.9), (2.8, 9.9)], c, 1); at.kutu('onk', 2.8, 10.6, 4.0, 11.6, (28, 44, 52), c, 1); return bit(at, 'NWPaladin', kip)


def paladin(kip):
    S = PAL; O.ATLAS = pal_doku(kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; KULE, YUK = (-4.4, 0, 7.2), (1.6, 0, 10.1); g = govde(S, kip); L = 20.5
    for s in (1, -1): g.kut(12.0, 13.1, s * 5.6, s * 6.9, 5.4, 6.4, 'metal', alt=False); g.kut(12.9, 13.8, s * 2.0, s * 2.7, 2.6, 3.4, 'metal')
    for s in (1, -1): levha(g, [(-13.5, s * 1.2, 2.0), (-13.5, s * 3.8, 2.0), (-15.2, s * 3.9, 3.8), (-15.2, s * 1.1, 3.8)], 'metal', 'metal')                                 # geri tepme mahmuzları
    if not kip: [levha(g, [(11.3, a, 5.8), (11.3, b, 5.8), (11.0, b, 9.4), (11.0, a, 9.4)], arka='metal') for a, b in ((-1.5, -1.0), (1.0, 1.5))]; g.kut(10.7, 11.4, -1.5, 1.5, 9.1, 9.5, 'metal', alt=False)
    else: levha(g, [(8.6, -4.4, 7.2), (6.0, -4.2, 7.2), (5.4, -1.6, 8.6), (8.2, -1.8, 8.4)])
    halka(g, KULE[0], 7.05, 7.6, 4.7); k = Parca()
    prizma(k, [(3.4, 2.1, 8.0), (2.0, 5.2, 7.6), (-.4, 6.2, 7.5), (-12.6, 6.2, 7.5)], [(1.4, 2.0, 12.4), (.6, 3.9, 12.7), (-1.4, 5.0, 12.9), (-12.6, 5.2, 12.7)], altta=True)
    for s in (1, -1):
        if kip != '_E': k.kut(-11.8, -6.0, s * 5.7, s * 7.0, 8.2, 10.4, 'sandik')
        for i in (0, 1): k.boru((1.2 - i * .7, s * 4.8, 11.4), (2.0 - i * .7, s * 5.4, 12.2), .3, .3, 4, 'metal', None, 'kara')
    k.kut(-14.4, -12.6, -4.8, 4.8, 8.2, 11.0, 'kafes'); k.kut(-14.0, -12.7, -4.0, 1.0, 11.0, 11.6, 'sandik', alt=False)                                                      # arka sepet
    k.boru((-1.6, 3.2, 12.7), (-1.6, 3.2, 13.3), 1.3, 1.2, 8, 'metal', None, 'jant'); k.kut(-.6, .7, -4.0, -2.8, 12.6, 13.7, 'boya', alt=False); k.yuz([(.72, -3.9, 12.7), (.72, -2.9, 12.7), (.72, -2.9, 13.6), (.72, -3.9, 13.6)], 'cam')
    if not kip: k.kut(-2.1, -1.4, 2.9, 3.5, 13.3, 14.0, 'metal'); k.boru((-2.2, 3.2, 14.2), (1.6, 3.2, 14.3), .17, .12, 4, 'metal', 'metal'); anten(k, -11.6, 4.4, 12.6, 6); anten(k, -11.2, -4.4, 12.6, 6)
    else: levha(k, [(-4.4, -.6, 12.9), (-7.2, -1.0, 12.9), (-7.6, 1.6, 14.3), (-5.0, 2.0, 14.4)])
    q = Parca(); q.sar([[(x, y, z) for y, z in ((w, -h), (w, h * .5), (w * .6, h), (-w * .6, h), (-w, h * .5), (-w, -h))] for x, w, h in ((3.0, .95, .9), (1.0, 1.9, 1.7), (-1.6, 1.9, 1.7))], 'boya', duz=True, uclar=('metal', False))
    n = Parca(); e = -.5 if kip else 0; n.boru((2.6, 0, 0), (9.0, 0, 0), .8, .7, 6, 'namlu'); n.boru((9.0, 0, 0), (12.2, 0, 0), 1.08, 1.02, 6, 'boya', 'metal', 'metal'); n.boru((12.2, 0, 0), (L - 2.2, 0, e), .66, .58, 6, 'namlu')
    n.boru((L - 2.3, 0, e), (L, 0, e), .98, .86, 5, 'metal', 'metal', 'kara')
    y = lambda z: w_(S, z) + .06; tg = iki(-12.8, -8.8, 5.5, 6.8, y(5.5), y(6.8)) + iki(3.2, 7.0, 5.5, 6.8, y(5.5), y(6.8)); f = lambda z: 6.2 - (z - 7.5) * 1.0 / 5.3 + .07
    tk = [[(-8.6, -4.6, 12.88), (-8.6, 4.6, 12.88), (-12.0, 4.6, 12.78), (-12.0, -4.6, 12.78)]] + iki(-12.4, -7.4, 10.9, 12.3, f(10.9), f(12.3))
    yaz('NWPaladin', kip, S, g, k, n, tg, tk, KULE, YUK, (YUK[0] + L + .1, 0, YUK[2]), besik=q, alev=(8.0, 2.1), egik=13, donus=-28)


# ================================================================ Railgun Carrier (kurgusal)
RAY = dict(ana=(142, 140, 126), ciz=(74, 76, 72), namlu=(96, 100, 104), jant=(104, 104, 96), kamuflaj=(((164, 158, 136), 4), ((112, 114, 108), 4)), L=16.5, Y=7.8, Z=(1.4, 8.4), KX=(-13, 5), KY=5.0, KZ=(7.0, 12.0),
           W=4.9, D=7.4, PD=7.25, zs=4.9, yatik=.16, U=[(15.6, 4.9), (13.0, 7.9), (8.0, 8.1), (6.6, 6.6), (-15.0, 6.8)], B=[(14.0, 1.7), (-14.4, 1.8), (-15.4, 4.9)], tek=[11.0, 7.4, 3.8, .2, -3.4, -7.0, -10.6], R=1.65, on_t=(13.2, 3.4, 1.7), ar_t=(-13.5, 3.3, 1.6))


def ray_doku(kip):
    S = RAY; at = atlas(S, kip, 340); c = S['ciz']; a = (182, 180, 164); cam = (28, 44, 52)
    at.kutu('on', 1.0, 5.6, 5.6, 7.4, cam, c, 1.4); at.cok('ust', [(14.8, .8), (14.8, 5.6), (13.4, 5.6), (13.4, .8)], cam, c, 1.4); at.daire('ust', 10.4, 3.4, 1.1, None, c, 1.4); at.hat('ust', [(8.0, 0), (8.0, 7)], c, 1.4)
    for x in (5.0, 2.4): izgara(at, 'ust', x - 1.0, x + 1.0, 4.4, 6.6, 5, c)
    for x in (-14, -10, -6, -2, 2, 6): at.hat('yan', [(x, 5), (x, 6.7)], c, 1.1)
    at.kutu('yan', 9.4, 6.0, 12.2, 7.5, cam, c, 1.2); at.hat('yan', [(-15.4, 5.4), (15, 5.4)], c, 1.2); izgara(at, 'arka', .4, 5.0, 3.2, 6.0, 5, c)
    at.hat('ustk', [(-3, 0), (-3, 4.6)], c, 1.3); at.hat('ustk', [(-8, 0), (-8, 4.6)], c, 1.3); at.kutu('ustk', -2.2, 1.4, .6, 3.8, None, c, 1.2)
    for x in (-10.6, -6.4): at.kutu('yank', x - 1.5, 7.8, x + 1.5, 10.6, (88, 92, 92), c, 1.4); at.kutu('yank', x - 1.1, 9.0, x + 1.1, 9.5, (110, 190, 255), (30, 60, 140), 1)               # kondansatör göstergeleri
    at.kutu('yank', -3.0, 7.8, .4, 10.4, None, c, 1.2); at.hat('namlu', [(0, .5), (1, .5)], (60, 62, 66), 1.4); return bit(at, 'NWRailgun', kip)


def railgun(kip):
    S = RAY; O.ATLAS = ray_doku(kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; KULE, YUK = (-3.6, 0, 6.8), (-1.6, 0, 9.4); g = govde(S, kip); L = 23.0
    for s in (1, -1):
        g.kut(14.3, 15.2, s * 5.4, s * 6.6, 4.9, 5.8, 'metal', alt=False); g.kut(14.6, 15.6, s * 1.8, s * 2.5, 2.6, 3.4, 'metal'); g.kut(-14.6, -10.6, s * 4.4, s * 6.4, 6.6, 7.8, 'sandik', alt=False)
        levha(g, [(-15.4, s * 2.0, 2.4), (-15.4, s * 4.4, 2.4), (-16.6, s * 4.4, 4.4), (-16.6, s * 2.0, 4.4)], 'metal', 'metal')
    if kip: levha(g, [(4.6, -5.6, 6.7), (1.8, -5.8, 6.7), (1.4, -3.2, 8.2), (4.2, -3.0, 8.0)])
    halka(g, KULE[0], 6.6, 7.2, 4.4); k = Parca()
    prizma(k, [(1.2, 1.9, 7.4), (.2, 3.6, 7.2), (-4.2, 4.6, 7.15), (-12.2, 4.6, 7.4)], [(-.6, 1.9, 10.4), (-1.0, 3.0, 10.8), (-4.4, 3.9, 11.2), (-12.0, 3.9, 11.0)], altta=True)
    for s in (1, -1):
        for x in (-10.6, -7.6) if kip != '_E' else (): k.boru((x, s * 2.6, 10.9), (x, s * 2.6, 12.2), .95, .95, 6, 'namlu', None, 'isik')                                          # kondansatör başlıkları
    k.kut(-2.4, -1.2, 2.2, 3.4, 10.7, 11.8, 'boya', alt=False); k.yuz([(-1.18, 2.3, 10.8), (-1.18, 3.3, 10.8), (-1.18, 3.3, 11.7), (-1.18, 2.3, 11.7)], 'cam')
    if not kip: anten(k, -11.6, -3.4, 10.9, 6)
    else: levha(k, [(-3.4, -.6, 11.0), (-6.0, -1.0, 11.1), (-6.4, 1.4, 12.4), (-3.8, 1.8, 12.4)])
    q = Parca(); q.kut(-2.4, 3.2, -1.7, 1.7, -1.35, 1.35, 'boya')
    n = Parca(); e = -.6 if kip else 0                           # iki koşut ray, aralarında ışıklı yarık, bağ çemberleri
    for s in (1, -1):
        x1 = L - (4.5 if kip and s < 0 else 0); H = [(1.35, .85), (1.35, -.85), (.35, -.85), (.35, .85)]
        a, b = [(3.0, s * y, z) for y, z in H], [(x1, s * y * .86, z * .8 + e) for y, z in H]; m = (10, s * .85, 0)
        for i in range(4): j = (i + 1) % 4; w = dis([a[i], a[j], b[j], b[i]], m); n.yuz(w, 'isik' if i == 2 else 'namlu', None)
        n.yuz(dis(b, m), 'metal')
    for x in (6.6, 11.6, 16.6) if not kip else (6.6, 11.6): r = 1 - (x - 3) / (L - 3) * .14; d = e * (x - 3) / (L - 3); n.kut(x, x + .9, -1.62 * r, 1.62 * r, -1.12 * r + d, 1.12 * r + d, 'metal')
    y = lambda z: w_(S, z) + .06; tg = iki(-14.6, -10.4, 5.3, 6.5, y(5.3), y(6.5)) + iki(7.0, 9.0, 5.4, 6.6, y(5.4), y(6.6))
    tk = [[(-4.8, -3.5, 11.24), (-4.8, 3.5, 11.24), (-6.4, 3.5, 11.2), (-6.4, -3.5, 11.2)]] + iki(-4.6, -2.0, 7.9, 9.7, 4.52, 4.0)[:0]
    yaz('NWRailgun', kip, S, g, k, n, tg, tk, KULE, YUK, (YUK[0] + L + .1, 0, YUK[2]), besik=q, alev=(7.0, 1.6), egik=9, donus=22)


# ================================================================ Avenger (Humvee + iki dörtlü füze kutusu)
AVE = dict(ana=(150, 134, 100), ciz=(84, 74, 54), namlu=(120, 112, 88), jant=(96, 88, 68), kamuflaj=(((166, 150, 116), 4), ((130, 114, 82), 4)), L=12, Y=5.6, Z=(2.0, 9.0), KX=(-6, 6), KY=5.2, KZ=(7.0, 14.0))
A_KULE, A_YUK, A_R = (-5.2, 0, 6.4), (-5.4, 0, 10.6), 2.05
A_TEK = [('TIRE01', 7.4, 1), ('TIRE02', 7.4, -1), ('TIRE03', -7.0, 1), ('TIRE04', -7.0, -1)]
A_TUP = [(s * y, z) for z in (.75, -.75) for y in (2.95, 4.35) for s in (1, -1)]


def ave_doku(kip):
    S = AVE; at = atlas(S, kip, 45); c = S['ciz']; a = (182, 166, 130); cam = (28, 44, 52)
    at.cok('yan', [(2.6, 6.2), (1.9, 8.2), (-.6, 8.2), (-.6, 6.2)], cam, c, 1.4); at.hat('yan', [(3.0, 3.2), (3.0, 6.2)], c, 1.3); at.hat('yan', [(-1.0, 3.2), (-1.0, 8.4)], c, 1.3); at.kutu('yan', -.6, 5.4, .1, 5.7, (40, 38, 30)); at.hat('yan', [(-12, 5.9), (11, 5.9)], a, .7)
    at.hat('yan', [(-10.8, 4.6), (-3.4, 4.6)], c, 1); at.kutu('on', 0, 6.2, 4.0, 8.2, cam, c, 1.6); at.hat('on', [(0, 6.2), (0, 8.3)], c, 2)
    at.kutu('on', 0, 3.6, 2.6, 5.4, (40, 38, 30), c, 1.2)
    for i in range(5): at.hat('on', [(.3 + i * .5, 3.8), (.3 + i * .5, 5.2)], (112, 102, 78), 1.4)
    at.daire('on', 3.6, 4.6, .55, (222, 218, 188), c, 1.2); at.hat('ust', [(3.0, 0), (3.0, 5)], c, 1.4); at.kutu('ust', 5.0, .6, 9.0, 3.4, None, c, 1.1); izgara(at, 'ust', 8.2, 9.8, .8, 2.8, 4, c); at.kutu('ust', -10.2, .4, -3.4, 4.4, tuple(int(k * .8) for k in S['ana']), c, 1.2)
    at.kutu('arka', .3, 3.2, 4.2, 5.6, None, c, 1.4); at.kutu('arka', 4.4, 4.6, 5.0, 5.4, (170, 40, 30), c); at.kutu('onk', 0, 8.6, 1.4, 11.4, cam, c, 1.4); at.kutu('yank', -2.6, 8.8, 1.4, 11.0, cam, c, 1.3)
    x0, y0, x1, y1 = at.alan['sandik'][:4]; at.kutu('sandik', 0, 0, 1, 1, (92, 86, 68), c, 1.4)                                                     # füze kutusu yüzü: 2x2 ağız
    for u in (.27, .73):
        for v in (.27, .73): at.daire('sandik', u, v, .19, (24, 24, 22), (150, 138, 108), 1.2)
    return bit(at, 'NWAvenger', kip)


def ave_govde(kip):
    p = Parca(); W = 5.0; ic = (0, 0, 5)
    pr = [(10.6, 2.6), (10.8, 5.5), (3.4, 6.1), (2.0, 8.6), (-1.2, 8.7), (-1.6, 6.0), (-10.8, 5.9), (-10.6, 2.8)]; dar = {2: 5.0, 3: 4.3, 4: 4.3, 5: 5.0}
    for i in range(7):
        (xa, za), (xb, zb) = pr[i], pr[i + 1]; a, b = dar.get(i, W), dar.get(i + 1, W); ad = 'on' if i in (0, 2) else 'arka' if i in (4, 6) else 'ust'
        n = [(xa, -a, za), (xa, a, za), (xb, b, zb), (xb, -b, zb)]; r = dis(n, (xa + xb and (xa + xb) / 2 - (1 if i in (0, 2) else -1 if i in (4, 6) else 0), 0, (za + zb) / 2 - (1 if i in (1, 3, 5) else 0))); yuz_(p, r, ad)
    for s in (1, -1):
        q = lambda c: p.iz(dis([(x, s * y, z) for x, y, z in c], ic), 'yan')
        q([(10.6, W, 2.6), (10.8, W, 5.5), (3.4, W, 6.1), (-1.6, W, 6.0), (-10.8, W, 5.9), (-10.6, W, 2.8)]); q([(3.4, W, 6.1), (2.0, 4.3, 8.6), (-1.2, 4.3, 8.7), (-1.6, W, 6.0)])
        for x in (7.4, -7.0): h = [(x + (A_R + .5) * math.cos(t), s * (W + .04), A_R + (A_R + .45) * math.sin(t)) for t in (.05, .6, 1.2, 1.94, 2.54, 3.09)]; p.yuz(dis(h, ic), 'kara', [(.5, .5)] * 6)     # çamurluk boşluğu
    p.kut(10.7, 11.5, -4.9, 4.9, 2.6, 3.6, 'metal'); p.kut(-11.4, -10.7, -4.9, 4.9, 2.7, 3.5, 'metal'); halka(p, A_KULE[0], 5.8, 6.5, 3.0); p.kut(-9.6, 8.4, -2.0, 2.0, 1.6, 2.7, 'metal')
    if kip: levha(p, [(8.8, -3.4, 5.7), (5.6, -3.6, 5.9), (5.2, -.8, 7.3), (8.4, -.6, 7.2)])
    return p


def yuz_(p, q, ad):                                            # yönü hazır yüz; ön/arka |y| izdüşümü
    if ad in ('on', 'arka'):
        ym = [c.y for c in q]
        for s in (1, -1): r = [Vector((c.x, c.y if s * c.y > 0 else 0, c.z)) for c in q]; yz(p, r, ad)
    else: p.iz(q, ad)


def ave_kule(kip):
    p = Parca(); X = A_KULE[0]                                  # nişancı kabini + yan kollar
    m = lambda L: [(x + X, y, z) for x, y, z in L]; O.ATLAS.alan['ustk'] = (*O.ATLAS.alan['ustk'][:4], X - 6, X + 6, 0, 5.2); O.ATLAS.alan['yank'] = (*O.ATLAS.alan['yank'][:4], X - 6, X + 6, 7, 14)
    prizma(p, m([(2.6, 1.5, 6.6), (1.8, 2.1, 6.55), (-2.6, 2.1, 6.55), (-3.2, 1.6, 6.6)]), m([(1.2, 1.2, 11.6), (.6, 1.6, 11.8), (-2.2, 1.6, 11.8), (-2.8, 1.3, 11.6)]))
    p.boru((X - .2, -2.6, 10.6), (X - .2, 2.6, 10.6), .6, .6, 6, 'metal')
    if kip != '_E': p.kut(X + 1.2, X + 2.6, -.7, .7, 6.6, 7.6, 'metal', alt=False); p.kut(X - 4.6, X - 3.0, -1.6, 1.6, 6.6, 9.0, 'boya', alt=False)
    if not kip: anten(p, X - 2.4, 1.2, 11.6, 5)
    return p


def ave_kutu(kip):
    """İki dörtlü füze kutusu, yunuslama eksenine göre; ağızlar ileri bakar."""
    p = Parca()
    for s in (1, -1):
        if kip == '_E' and s < 0: continue
        y0, y1 = s * 2.2, s * 5.1; x0, x1 = -4.0, 4.6; p.kut(x0, x1, y0, y1, -1.5, 1.5, 'boya'); u = ((0, 0), (1, 0), (1, 1), (0, 1))
        p.yuz(dis([(x1 + .03, y0, -1.5), (x1 + .03, y1, -1.5), (x1 + .03, y1, 1.5), (x1 + .03, y0, 1.5)], (0, s * 3.6, 0)), 'sandik', u); p.yuz(dis([(x0 - .03, y0, -1.5), (x0 - .03, y1, -1.5), (x0 - .03, y1, 1.5), (x0 - .03, y0, 1.5)], (0, s * 3.6, 0)), 'sandik', u)
        for x in (-2.6, 2.6): p.kut(x, x + .5, y0 - s * .12, y1 + s * .12, -1.62, 1.62, 'metal')
    p.boru((1.0, 1.75, -1.6), (5.4, 1.75, -1.6), .18, .15, 4, 'metal', None, 'kara'); p.kut(-.6, 1.6, 1.4, 2.1, -1.9, -1.2, 'metal'); return p      # makineli: yalnız görünüş


def avenger(kip):
    ad = 'NWAvenger'; O.ATLAS = ave_doku(kip); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; g = ave_govde(kip); K = ave_kule(kip); Q = ave_kutu(kip)
    tg = iki(-10.4, -9.9, 3.0, 5.6, 5.06, 5.06)[:0] + iki(-4.2, -1.8, 3.4, 5.4, 5.06, 5.06) + [[(1.6, -3.4, 8.72), (1.6, 3.4, 8.72), (-.8, 3.4, 8.76), (-.8, -3.4, 8.76)], [(8.2, -4.4, 5.8), (8.2, 4.4, 5.8), (6.6, 4.4, 5.92), (6.6, -4.4, 5.92)]]
    tk = [[(x, s * 5.14, z) for x, z in ((-1.4, -1.0), (2.0, -1.0), (2.0, 1.0), (-1.4, 1.0))] for s in (1, -1)] + [[(-1.4, s * 2.6, 1.54), (2.0, s * 2.6, 1.54), (2.0, s * 4.7, 1.54), (-1.4, s * 4.7, 1.54)] for s in (1, -1)]
    tk_ = Parca()
    for i, q in enumerate(tk): tk_.yuz(dis(q, (0, (1 if i % 2 == 0 else -1) * 3.6, 0)), 'takim')
    if kip == '_E':
        T.ekle(g, takim(tg)); g.v = [tuple(T.don('X', -4) @ Vector(c)) for c in g.v]; g.v = [(x, y, z - .9) for x, y, z in g.v]
        for (a, x, s), d in zip(A_TEK, (0, 66, 0, 0)):
            if a == 'TIRE04': continue
            t = Parca(); t.boru((0, -.85, 0), (0, .85, 0), A_R, A_R, 7, 'lastik', 'jant', 'jant'); T.ekle(g, t, T.Matrix.Translation((x + (1.5 if d else 0), s * (4.6 + d * .05), 1.0 if d else A_R - .5)) @ T.don('X', d * s))
        n = Parca(); T.ekle(n, K); T.ekle(n, Q, T.Matrix.Translation(A_YUK) @ T.don('Y', 14)); T.ekle(g, n, T.don('Z', 32, A_KULE, (-.6, .8, -1.2)) @ T.don('X', 9, A_KULE)); T.temizle(g); T.yere(g, -.2)
        k = O.Kurucu(ad + kip, ad + kip, [('SMOKE01', (6, 0, 6)), ('SMOKE02', (-5, 1, 8))]); A.ayikla(g, (), 20, .06); k.koy('GOVDE', g); k.yaz(); return
    kem = [('TURRET', A_KULE), ('TURRETEL', A_YUK, 'TURRET')] + [(f'WEAPONA{i:02d}', (A_YUK[0] + 4.7, y, A_YUK[2] + z), 'TURRETEL') for i, (y, z) in enumerate(A_TUP, 1)]
    kem += [(a, (x, s * 4.6, A_R + .02)) for a, x, s in A_TEK] + [('SMOKE01', (7, 0, 6)), ('SMOKE02', (-8, 1, 6)), ('SMOKE03', (0, -2, 8.7))]
    k = O.Kurucu(ad + kip, ad + kip, kem); k.koy('GOVDE', g); k.koy('HOUSECOLOR01', takim(tg)); k.koy('TURRET', K, 'TURRET'); k.koy('KUTU', Q, 'TURRETEL', dunya=False, taban=-60); k.koy('HOUSECOLOR02', tk_, 'TURRETEL', dunya=False)
    for a, x, s in A_TEK: t = Parca(); t.boru((0, -.85, 0), (0, .85, 0), A_R, A_R, 8, 'lastik', None if s > 0 else 'jant', 'jant' if s > 0 else None); k.koy(a, t, a, dunya=False, taban=-60)
    k.yaz()


if __name__ == '__main__':
    A.basla()
    for ad, f in (('NWBmp', lambda k: bmp('NWBmp', k)), ('NWType86', lambda k: bmp('NWType86', k)), ('NWPaladin', paladin), ('NWRailgun', railgun), ('NWAvenger', avenger)):
        if ISTENEN and ad not in ISTENEN: continue
        for kip in ('', '_D', '_E'): f(kip)
