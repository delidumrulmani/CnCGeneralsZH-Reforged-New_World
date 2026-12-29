# Zero Hour - NewWorld: Türkiye birimlerinin ortak çizim ve geometri araçları. Lisans: GPL-3.0-or-later.
# Kaplama: dünya ölçüsünde izdüşüm alanları (yan / üst / alt) + küçük karolar; hepsi kodla çizilir.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFilter
from mathutils import Matrix, Vector
import uret_arge as A

N, SS = 512, 3                                                 # doku boyu, üst örnekleme


class Atlas:
    """alan: ad → (piksel x0, y0, x1, y1, u0, u1, v0, v1); v yukarı artar."""
    def __init__(self, zemin, tohum=1):
        self.im = Image.new('RGB', (N * SS, N * SS), zemin); self.d = ImageDraw.Draw(self.im); self.alan = {}
        self.rng = np.random.default_rng(tohum); self.temiz = []

    def ekle(self, ad, kutu, u=(0, 1), v=(0, 1), renk=None):
        self.alan[ad] = (*kutu, *u, *v)
        if renk:
            self.d.rectangle([k * SS for k in kutu], fill=renk)

    def px(self, ad, u, v):
        x0, y0, x1, y1, u0, u1, v0, v1 = self.alan[ad]
        return x0 + (u - u0) / (u1 - u0) * (x1 - x0), y1 - (v - v0) / (v1 - v0) * (y1 - y0)

    def _p(self, ad, nokta):
        return [tuple(c * SS for c in self.px(ad, *q)) for q in nokta]

    def cok(self, ad, nokta, dolgu=None, cizgi=None, en=1):
        p = self._p(ad, nokta)
        if dolgu: self.d.polygon(p, fill=dolgu)
        if cizgi: self.d.line(p + p[:1], fill=cizgi, width=round(en * SS), joint='curve')

    def hat(self, ad, nokta, renk, en=1):
        self.d.line(self._p(ad, nokta), fill=renk, width=max(1, round(en * SS)), joint='curve')

    def kutu(self, ad, u0, v0, u1, v1, dolgu=None, cizgi=None, en=.7):
        self.cok(ad, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], dolgu, cizgi, en)

    def daire(self, ad, u, v, r, dolgu=None, cizgi=None, en=.7):
        x, y = (c * SS for c in self.px(ad, u, v)); a = self.alan[ad]; q = r * SS * (a[2] - a[0]) / abs(a[5] - a[4]); w = r * SS * (a[3] - a[1]) / abs(a[7] - a[6])
        self.d.ellipse((x - q, y - w, x + q, y + w), fill=dolgu, outline=cizgi, width=round(en * SS))

    def leke(self, ad, renk, n, r0, r1, guc, bulanik=3, sinir=None):
        """Yumuşak kamuflaj/kir/is lekeleri; yalnız alan içinde."""
        x0, y0, x1, y1 = self.alan[ad][:4]; w, h = (x1 - x0) * SS, (y1 - y0) * SS
        m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
        for _ in range(n):
            x, y, r = self.rng.uniform(0, w), self.rng.uniform(0, h), self.rng.uniform(r0, r1) * SS
            aci = np.sort(self.rng.uniform(0, 2 * math.pi, 11)); q = r * self.rng.uniform(.55, 1.15, 11)
            d.polygon([(x + a * math.cos(t) * 1.5, y + a * math.sin(t)) for a, t in zip(q, aci)], fill=int(255 * guc))
        m = m.filter(ImageFilter.GaussianBlur(bulanik * SS))
        p = self.im.crop((x0 * SS, y0 * SS, x1 * SS, y1 * SS)); self.im.paste(Image.composite(Image.new('RGB', p.size, renk), p, m), (x0 * SS, y0 * SS))

    def gecis(self, ad, alt, ust):
        """Dikey ışık geçişi (sahte ortam gölgesi)."""
        x0, y0, x1, y1 = [k * SS for k in self.alan[ad][:4]]
        a = np.asarray(self.im.crop((x0, y0, x1, y1)), float) * np.linspace(ust, alt, y1 - y0)[:, None, None]
        self.im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (x0, y0))

    def bitir(self, yol, gurultu=3.0, hasar=False, muaf=('alev',), hafif=('takim',)):
        im = self.im.resize((N, N), Image.LANCZOS); a = np.asarray(im, float)
        a = a + self.rng.normal(0, gurultu, (N, N, 1))
        kaba = np.asarray(Image.fromarray(self.rng.integers(0, 255, (40, 40), dtype=np.uint8)).resize((N, N), Image.BICUBIC), float)
        a *= (1 + (kaba[..., None] / 255 - .5) * .10)
        sonuc = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        if hasar:
            sonuc = self._hasar(sonuc)
        for ad in muaf + (hafif if hasar else ()):             # alev siyah zeminli kalmalı; takım rengi okunur kalmalı
            if ad in self.alan:
                k = self.alan[ad][:4]; p = im.crop(k)
                sonuc.paste(p if ad in muaf else Image.blend(p, sonuc.crop(k), .35), k[:2])
        sonuc.save(yol)

    def _hasar(self, im):
        r = self.rng; is_ = Image.new('L', (N, N), 0); d = ImageDraw.Draw(is_)
        for _ in range(34):
            x, y, q = r.uniform(0, N), r.uniform(0, N), r.uniform(7, 24); d.ellipse((x - q * 1.4, y - q, x + q * 1.4, y + q), fill=int(r.uniform(110, 225)))
        im = Image.composite(Image.new('RGB', (N, N), (27, 24, 21)), im, is_.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(im)
        for _ in range(60):                                    # sıyrık: çıplak metal
            x, y, t = r.uniform(0, N), r.uniform(0, N), r.normal(0, .5); b = r.uniform(4, 15)
            d.line((x, y, x + b * math.cos(t), y + b * math.sin(t)), fill=(148, 146, 138) if r.random() < .5 else (44, 40, 36))
        for _ in range(34):                                    # delikler
            x, y, q = r.uniform(4, N - 4), r.uniform(4, N - 4), r.uniform(1.2, 4.2)
            p = [(x + q * r.uniform(.6, 1.3) * math.cos(t), y + q * r.uniform(.6, 1.3) * math.sin(t)) for t in np.arange(8) * .785]
            d.polygon([(a + (a - x) * .45, b + (b - y) * .45) for a, b in p], fill=(120, 114, 104)); d.polygon(p, fill=(14, 13, 12))
        return im


def alev_ciz(at, ad):
    """Toplamalı karışım için siyah zeminli ışıma; u=0 kök, u=1 uç."""
    x0, y0, x1, y1 = [k * SS for k in at.alan[ad][:4]]
    y, x = np.mgrid[0:y1 - y0, 0:x1 - x0]; u = x / (x1 - x0); v = np.abs(y / (y1 - y0) - .5) * 2
    g = np.clip(1 - v / (1 - .75 * u + 1e-6), 0, 1) * np.clip(1.15 - u, 0, 1) * np.clip(u * 12, 0, 1)
    g[u > .98] = 0; g[v > .97] = 0
    r = np.clip(g[..., None] ** np.array((.75, 1.25, 2.4)) * np.array((300, 235, 200)), 0, 255).astype(np.uint8)
    at.im.paste(Image.fromarray(r), (x0, y0))


ATLAS = None                                                   # etkin atlas (yerleşim için)
IZ = {}                                                        # izdüşüm: 'yan' 'ust' 'alt' → alan adı


KENAR = ((.21, 3), (.40, 4), (.60, 5), (.85, 6), (1.6, 7), (99, 8))   # yarıçap < r ise en çok k kenar


class Parca(A.Parca):
    @staticmethod
    def _uv(karo, s, t):
        x0, y0, x1, y1 = ATLAS.alan[karo][:4]; p = 1.0
        return ((x0 + p + s * (x1 - x0 - 2 * p)) / N, 1 - (y1 - p - t * (y1 - y0 - 2 * p)) / N)

    @staticmethod
    def _iz(ad, c):
        """Dünya noktası → izdüşüm uv'si. ust/alt: (x, |y|), yan: (x, z)."""
        a = ATLAS.alan[ad]; u, v = c[0], (abs(c[1]) if ad.startswith(('ust', 'alt')) else c[2])
        x, y = ATLAS.px(ad, u, v); x = min(max(x, a[0] + .6), a[2] - .6); y = min(max(y, a[1] + .6), a[3] - .6)
        return x / N, 1 - y / N

    def secici(self, q, sec=None):
        q = [Vector(c) for c in q]; n = Vector((0, 0, 0))
        for i in range(1, len(q) - 1):
            n += (q[i] - q[0]).cross(q[i + 1] - q[0])
        if sec: return sec
        n.normalize()
        if abs(n.y) >= .72 or abs(n.y) > abs(n.z) * 1.05: return IZ['yan']
        return IZ['ust'] if n.z > -.1 else IZ['alt']

    def iz(self, noktalar, sec=None):
        """Tek yüz; uv izdüşümden. Köşeler paylaşılmaz (düz gölge)."""
        ad = self.secici(noktalar, sec); b = len(self.v)
        self.v += [tuple(c) for c in noktalar]; self.f.append(tuple(range(b, b + len(noktalar)))); self.uv.append([self._iz(ad, c) for c in noktalar])

    def cift(self, noktalar, sec=None):
        self.iz(noktalar, sec); self.iz(noktalar[::-1], sec)

    def sar(self, halkalar, karo=None, duz=False, kapali=True, uclar=(False, False), sec=None):
        """Kesit halkaları → yüzey. karo None ise izdüşüm. Halkalar +X'ten bakınca saat yönü tersi, x azalan sırada verilir."""
        n = len(halkalar[0]); b = len(self.v)
        if not duz:
            for r in halkalar: self.v += [tuple(p) for p in r]
        for j in range(len(halkalar) - 1):
            for i in range(n if kapali else n - 1):
                k = (i + 1) % n; id_ = [(j, i), (j + 1, i), (j + 1, k), (j, k)]; q = [Vector(halkalar[a][c]) for a, c in id_]
                tek, tid = [], []
                for p, t in zip(q, id_):                       # yozlaşmış kenarları at
                    if not any((p - o).length < 1e-4 for o in tek): tek.append(p); tid.append(t)
                if len(tek) < 3: continue
                if (tek[1] - tek[0]).cross(tek[2] - tek[0]).length < 1e-5 and len(tek) == 3: continue
                if karo:
                    uv = {(0, 0): (i / n, 1 - j / (len(halkalar) - 1)), (0, 1): ((i + 1) / n, 1 - j / (len(halkalar) - 1)),
                          (1, 1): ((i + 1) / n, 1 - (j + 1) / (len(halkalar) - 1)), (1, 0): (i / n, 1 - (j + 1) / (len(halkalar) - 1))}
                    u = [self._uv(karo, *uv[(a - j, (c - i) % n)]) for a, c in tid]
                else:
                    ad = self.secici(tek, sec); u = [self._iz(ad, c) for c in tek]
                if duz:
                    s = len(self.v); self.v += [tuple(c) for c in tek]; self.f.append(tuple(range(s, s + len(tek))))
                else:
                    self.f.append(tuple(b + a * n + c for a, c in tid))
                self.uv.append(u)
        for r, var, ters in ((halkalar[0], uclar[0], False), (halkalar[-1], uclar[1], True)):
            if var:
                q = r[::-1] if ters else list(r)
                self.kapak(q, var) if isinstance(var, str) else self.iz(q)

    def kapak(self, q, karo):
        n = len(q); self.yuz(q, karo, [(.5 + .5 * math.cos(2 * math.pi * i / n), .5 + .5 * math.sin(2 * math.pi * i / n)) for i in range(n)])

    def boru(self, a, b, ra, rb, n, karo, uca=None, ucb=None, faz=0.0):
        """a→b konik silindir; kenar sayısı yarıçapa göre sınırlanır (oyun kamerasından fark edilmez)."""
        n = min(n, next(k for r, k in KENAR if max(ra, rb) < r))
        a, b = Vector(a), Vector(b); d = (b - a).normalized()
        u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0))).normalized(); w = d.cross(u)
        h = lambda c, r: [c + (u * math.cos(faz + 2 * math.pi * i / n) + w * math.sin(faz + 2 * math.pi * i / n)) * r for i in range(n)]
        A_, B_ = h(a, ra), h(b, max(rb, 0)); s = len(self.v)
        if rb <= 1e-3:
            self.v += [tuple(c) for c in A_] + [tuple(b)]
            for i in range(n):
                self.f.append((s + i, s + (i + 1) % n, s + n)); self.uv.append([self._uv(karo, *c) for c in ((i % 2, 0), ((i + 1) % 2, 0), (.5, 1))])
        else:
            self.v += [tuple(c) for c in A_ + B_]
            for i in range(n):
                k = (i + 1) % n; self.f.append((s + i, s + k, s + n + k, s + n + i)); self.uv.append([self._uv(karo, *c) for c in ((i % 2, 0), ((i + 1) % 2, 0), ((i + 1) % 2, 1), (i % 2, 1))])
        if uca: self.kapak(A_[::-1], uca)
        if ucb: self.kapak(B_, ucb)

    def kut(self, x0, x1, y0, y1, z0, z1, karo=None, alt=True):
        """Eksenlere koşut kutu; karo None → izdüşüm (ön/arka 'metal')."""
        y0, y1 = sorted((y0, y1)); x0, x1 = sorted((x0, x1))
        Y = [((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)), ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)),
             ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)), ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
        if alt: Y.append(((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)))
        for q in Y:
            self.yuz(q, karo) if karo else self.iz(q)

    def kanat(self, kok, uc, kalin, sec=None, dikey=False, tepe=.35, kapat=True):
        """Kanat/kuyruk: kok, uc = (LE x, TE x, yan konum, yükseklik). kalin=(kök, uç). dikey: fin (yan=y, yükseklik=z)."""
        def kesit(k, t):
            le, te, y, z = k; m = le + (te - le) * tepe; h = t / 2
            return [Vector((le, y, z)), Vector((m, y + h, z)), Vector((te, y, z)), Vector((m, y - h, z))] if dikey else [Vector((le, y, z)), Vector((m, y, z + h)), Vector((te, y, z)), Vector((m, y, z - h))]
        a, b = kesit(kok, kalin[0]), kesit(uc, kalin[1]); yon = b[1] + b[3] - a[1] - a[3]
        for i in range(4):
            j = (i + 1) % 4; q = [a[i], a[j], b[j], b[i]]; n = (q[1] - q[0]).cross(q[3] - q[0])
            dis = (q[0] + q[1]) / 2 - (a[0] + a[2]) / 2
            if n.dot(dis) < 0: q = q[::-1]
            self.iz(q, sec)
        if kapat:
            n = (b[1] - b[0]).cross(b[2] - b[0]); self.iz(b if n.dot(yon) > 0 else b[::-1], sec)

    def simetrik(self, islev, *arg):
        """islev(parca) +Y yarısını çizer; -Y yarısı aynalanır (yüz yönü düzeltilir)."""
        g = Parca(); islev(g, *arg)
        for s in (1, -1):
            b = len(self.v); self.v += [(x, s * y, z) for x, y, z in g.v]
            for f, uv in zip(g.f, g.uv):
                self.f.append(tuple(b + i for i in (f if s > 0 else f[::-1]))); self.uv.append(uv if s > 0 else uv[::-1])

    def kat(self, q):
        """Başka parçayı bu mesh'e katar."""
        b = len(self.v); self.v += q.v; self.f += [tuple(b + i for i in f) for f in q.f]; self.uv += q.uv; return self

    def kaydir(self, yer):
        self.v = [(x + yer[0], y + yer[1], z + yer[2]) for x, y, z in self.v]; return self


def elips(x, zc, w, ust, alt, n=12, us=2.0):
    """+X'ten bakınca saat yönü tersine süper elips kesiti."""
    r = []
    for i in range(n):
        a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a)
        r.append((x, w * math.copysign(abs(c) ** (2 / us), c), zc + (ust if s > 0 else alt) * math.copysign(abs(s) ** (2 / us), s)))
    return r


def sekiz(x, w, zb, zt, c, wt=None, cb=None):
    """Pahlı dikdörtgen kesit; wt: üst yarı genişlik."""
    wt = w if wt is None else wt; cb = c if cb is None else cb
    return [(x, w, zb + cb), (x, wt, zt - c), (x, wt - c, zt), (x, -wt + c, zt), (x, -wt, zt - c), (x, -w, zb + cb), (x, -w + cb, zb), (x, w - cb, zb)]


def teker(p, yer, r, en, n=10, lastik='lastik', jant='jant'):
    """Dingil Y; iki yanı kapalı."""
    x, y, z = yer; p.boru((x, y - en / 2, z), (x, y + en / 2, z), r, r, n, lastik, jant, jant)


def alev_mesh(uz, r, kac=3):
    p = Parca()
    for i in range(kac):
        a = math.pi * i / kac; u = Vector((0, math.cos(a), math.sin(a))) * r; d = Vector((uz, 0, 0))
        q = [-u, d - u, d + u, u]; uv = ((0, 0), (1, 0), (1, 1), (0, 1)); p.yuz(q, 'alev', uv); p.yuz(q[::-1], 'alev', uv[::-1])
    return p


class Kurucu:
    def __init__(self, ad, doku, kemikler, taban=5):
        """taban: ayıklamada en alçak bakış açısı; kara aracı 5, uçan birim -30 (yatınca altı görünür)."""
        A.temiz_sahne(); self.ad = ad; self.taban = taban
        r = bpy.data.images.load(os.path.join(A.CIKTI, 'Art', 'Textures', doku + '.tga'))
        self.mat = A.malzeme(ad, r); self.ates = A.malzeme(ad + 'Alev', r); s = self.ates.shader; s.src_blend = '1'; s.dest_blend = '1'; s.depth_mask = '0'
        self.ates.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, 1, 1, 1)
        self.palet = A.malzeme(ad + 'Palet', r); self.palet.stage0_mapping = '0x00040000'; self.palet.vm_args_0 = 'UPerSec=0.0,VPerSec=0.0'
        self.rig = A.kemikler(ad, kemikler); self.yer = {k[0]: Vector(k[1]) for k in kemikler}; self.ucgen = 0

    def koy(self, ad, p, kemik=None, dunya=True, mat=None, engel=(), taban=None):
        """dunya=True: köşeler dünya ölçüsünde verildi, kemiğe göre kaydırılır. Görünmeyen yüzler ayıklanır (engel, taban: A.ayikla)."""
        if mat is not self.ates: A.ayikla(p, engel, self.taban if taban is None else taban, bas=ad)
        if kemik and dunya: p.kaydir(-self.yer[kemik])
        o = A.nesne(ad, p, mat or self.mat)
        if mat is self.ates: o.data.casts_shadow = False
        if kemik: A.bagla(o, self.rig, kemik)
        self.ucgen += sum(len(f) - 2 for f in p.f); return o

    def dondur(self, donusler, kare):
        """donusler: {kemik: (eksen, kare başına derece)}; tek döngü 0..kare."""
        sc = bpy.context.scene; sc.frame_end = kare
        for ad, (e, der) in donusler.items():
            assert der * kare % 360 == 0; k = self.rig.pose.bones[ad]; k.rotation_mode = 'QUATERNION'
            for i in range(kare + 1):
                a = math.radians(der * i / 2); k.rotation_quaternion = (math.cos(a), *(math.sin(a) * c for c in e)); k.keyframe_insert('rotation_quaternion', frame=i)
        self.rig.animation_data.action.name = self.ad

    def yaz(self, kip='HM'):
        print(self.ad, 'üçgen', self.ucgen); A.disa_aktar(self.ad, kip)
        yol = os.path.join(A.CIKTI, 'Art', 'W3D', self.ad + '.w3d'); b = bytearray(open(yol, 'rb').read()); import struct
        def gez(i, son):                                       # eklenti 0x2E/0x2F (eşleyici metni) için yanlışlıkla 'alt parça var' yazar
            while i < son:
                t, u = struct.unpack_from('<II', b, i); n = u & 0x7fffffff
                if t in (0x2E, 0x2F): b[i + 7] &= 0x7f
                elif u >> 31: gez(i + 8, i + 8 + n)
                i += 8 + n
        gez(0, len(b)); open(yol, 'wb').write(b)
