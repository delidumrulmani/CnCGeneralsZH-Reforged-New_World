# Zero Hour - NewWorld: Türkiye'nin dört yeni biriminin ortak araçları (bayrak, enkaz, takım bandı). Lisans: GPL-3.0-or-later.
# unite/ortak.py üstüne kurulur; iki klasör yan yana durur (kaynak/unite, kaynak/yerli).
import math, os, sys
_B = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [_B, os.path.join(_B, '..', 'unite')]
import ortak as O
from ortak import A, Parca, Atlas, elips, sekiz, teker, SS, N
from mathutils import Matrix, Vector
from PIL import Image, ImageEnhance


_iz = Parca.iz


def _bolunmus(self, noktalar, sec=None):
    """üst/alt izdüşümü |y| kullanır: orta çizgiyi aşan yüz y=0'da ikiye bölünür, yoksa kaplama şerit olur."""
    ad = self.secici(noktalar, sec); q = [Vector(c) for c in noktalar]
    if ad.startswith(('ust', 'alt')) and min(c.y for c in q) < -.05 and max(c.y for c in q) > .05:
        for s in (1, -1):
            r = []
            for i, a in enumerate(q):
                b = q[(i + 1) % len(q)]
                if s * a.y >= 0: r.append(a)
                if a.y * b.y < 0: r.append(a.lerp(b, a.y / (a.y - b.y)))
            if len(r) > 2: _iz(self, r, ad)
    else: _iz(self, noktalar, sec)


Parca.iz = _bolunmus


def bayrak_ciz(at, ad):
    """Türk bayrağı: ölçüler kamuya açık yasal geometriden (G = yükseklik)."""
    x0, y0, x1, y1 = [k * SS for k in at.alan[ad][:4]]; G = y1 - y0; d = at.d; ym = (y0 + y1) / 2
    d.rectangle((x0, y0, x1, y1), fill=(200, 16, 30)); c = lambda cx, r, f: d.ellipse((x0 + (cx - r) * G, ym - r * G, x0 + (cx + r) * G, ym + r * G), fill=f)
    c(.5, .25, (244, 244, 244)); c(.5625, .2, (200, 16, 30)); sx, r = x0 + .8208 * G, .125 * G
    d.polygon([(sx - (r if i % 2 == 0 else r * .382) * math.cos(i * math.pi / 5), ym + (r if i % 2 == 0 else r * .382) * math.sin(i * math.pi / 5)) for i in range(10)], fill=(244, 244, 244))


def karolar(at, liste, x, y, en=54, boy=48, sut=8):
    for i, (k, r) in enumerate(liste): at.ekle(k, (x + i % sut * (en + 2), y + i // sut * (boy + 2), x + i % sut * (en + 2) + en, y + i // sut * (boy + 2) + boy), renk=r)


def sus(at, metal=(62, 63, 58)):
    """Küçük karoların ortak çizimi."""
    if 'takim' in at.alan: at.hat('takim', [(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)], (172, 172, 172), 2)
    if 'jant' in at.alan:
        r = at.im.getpixel(tuple(int(c * SS) for c in at.px('jant', .02, .02))); k = tuple(int(c * .55) for c in r)
        at.daire('jant', .5, .5, .47, k); at.daire('jant', .5, .5, .36, r, k, 1); at.daire('jant', .5, .5, .15, k, k, 1)
        for i in range(6): t = i * math.pi / 3; at.daire('jant', .5 + .26 * math.cos(t), .5 + .26 * math.sin(t), .04, k)
    if 'cam' in at.alan: at.cok('cam', [(0, .3), (.4, 1), (.7, 1), (.1, 0)], (84, 118, 128))
    if 'metal' in at.alan: at.kutu('metal', .08, .08, .92, .92, None, tuple(int(c * .7) for c in metal), 1)
    if 'bayrak' in at.alan: bayrak_ciz(at, 'bayrak')
    if 'alev' in at.alan: O.alev_ciz(at, 'alev')


def bitir(at, ad, kip):
    """kip: '' sağlam, '_D' hasarlı, '_E' enkaz (yanık, 256 px: uv oranlı olduğu için yerleşim aynı kalır)."""
    yol = os.path.join(A.CIKTI, 'Art', 'Textures', ad + kip + '.tga'); at.bitir(yol, hasar=bool(kip), hafif=('takim', 'bayrak'))
    if kip == '_E':
        im = Image.open(yol).convert('RGB'); im = ImageEnhance.Color(im).enhance(.45); im = ImageEnhance.Brightness(im).enhance(.42).resize((256, 256), Image.LANCZOS); im.save(yol)


def temizle(p, esik=.02):
    f, u = [], []
    for a, b in zip(p.f, p.uv):
        q = [Vector(p.v[i]) for i in a]; n = Vector()
        for i in range(1, len(q) - 1): n += (q[i] - q[0]).cross(q[i + 1] - q[0])
        if n.length > esik: f.append(a); u.append(b)
    p.f, p.uv = f, u; return p


def kopar(p, y0, y1, xs=-99, kay=0.0):
    """-Y kanadının y0'dan ötesini kırık hatta (y1) toplar."""
    v = []
    for i, (x, y, z) in enumerate(p.v):
        if y < y0 and x > xs: f = abs(x * 3.7) % 1; v.append((x - .3 * f - kay, y1 - .8 * f, z))
        else: v.append((x, y, z))
    p.v = v; return temizle(p, .08)


def donustur(p, m, sart=lambda c: True):
    """Bütün köşeleri sarta uyan yüzleri taşır, sınırda kalan yüzleri siler: kopuk parça etkisi."""
    f, u, b = [], [], len(p.v); yeni = [tuple(m @ Vector(c)) if sart(c) else c for c in p.v]
    for a, q in zip(p.f, p.uv):
        s = [sart(p.v[i]) for i in a]
        if all(s) or not any(s): f.append(a); u.append(q)
    p.v, p.f, p.uv = yeni, f, u; return p


def sark(p, y0, egim, sart=lambda c: True):
    """Kanat sarkması: +Y yarısında y0'dan sonrası doğrusal iner; büyük yüzler bozulmadan izler."""
    p.v = [(x, y, z - egim * (y - y0)) if y > y0 and sart((x, y, z)) else (x, y, z) for x, y, z in p.v]; return p


def don(eksen, derece, merkez=(0, 0, 0), kay=(0, 0, 0)):
    c = Vector(merkez); return Matrix.Translation(c + Vector(kay)) @ Matrix.Rotation(math.radians(derece), 4, eksen) @ Matrix.Translation(-c)


def ekle(p, q, m=None):
    """q'yu (istenirse m ile) p'ye katar."""
    b = len(p.v); p.v += [tuple(m @ Vector(c)) if m else tuple(c) for c in q.v]; p.f += [tuple(b + i for i in f) for f in q.f]; p.uv += q.uv; return p


def yere(p, z=0.0):
    """En alt köşe z'ye iner; altına taşan olmaz."""
    d = z - min(p.v[i][2] for f in p.f for i in f); p.v = [(a, b, c + d) for a, b, c in p.v]; return p


def levha(p, q, on='metal', arka='kara'):
    p.yuz(q, on); p.yuz(q[::-1], arka)
