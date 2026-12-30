# Zero Hour - NewWorld: Meshy GLB (yüz binlerce üçgen, PBR) → oyun birimi (.w3d + LOD1, .tga, _D, _E, .blend). Lisans: GPL-3.0-or-later.
# Kullanım: python -I cevir.py <eklenti> <çıktı> <ayar.toml> <GLB klasörü> [--izgara]
# Birim başına yalnız ayar dosyası yazılır; alanların açıklaması lrrc.toml içinde. unite/ortak.py yazıcısı kullanılır.
import math, os, struct, sys, tomllib
_B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_B, os.path.join(_B, '..', 'unite'), os.path.join(_B, '..', 'yerli')]
AYAR, GLB = sys.argv[3:5]; IZGARA = '--izgara' in sys.argv; sys.argv = sys.argv[:3]
import numpy as np, bpy, bmesh
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from scipy import ndimage
import ortak2 as T
from ortak2 import O, A, Parca
C = tomllib.load(open(AYAR, 'rb')); AD = C['ad']; N = C.get('doku', 512); SS = 4; PX = round(42 * C.get("doku", 512) / 512) if "palet" in C else 0
DOLGU = []; DOKU_ = None; GECICI = os.path.join(A.CIKTI, 'gecici')


# ------------------------------------------------------------------ ağ yardımcıları (V: n×3, F: m×3)
def ag(ad, V, F, uv=None, duz=False):
    me = bpy.data.meshes.new(ad); me.from_pydata(np.asarray(V, float).tolist(), [], np.asarray(F).tolist())
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(uv, 'f').ravel())
    if not duz: me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    o = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(o); me.update(); return o


def oku(o):
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
    V = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', V); F = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('vertices', F)
    return V.reshape(-1, 3).astype(float), F.reshape(-1, 3)


def sil(o): m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)


def alan2(q): return ((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0])) / 2       # uv üçgen alanı (işaretli)


def topla(V, F, basamak=4):
    """Aynı yerdeki köşeleri birleştirir, yozlaşmış ve yinelenen üçgenleri atar."""
    _, i, t = np.unique(np.round(V, basamak), axis=0, return_index=True, return_inverse=True); F = t.ravel()[F]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; _, j = np.unique(np.sort(F, 1), axis=0, return_index=True); return V[i], F[np.sort(j)]


def normal(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); return n


def azalt(V, F, hedef):
    o = ag('az', V, F); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, hedef / len(F)); m.use_collapse_triangulate = True; r = oku(o); sil(o); return topla(*r)


def yarim(V, F, kapat=True):
    """Kesik ağızları kapatır, y >= 0 yarısını döner."""
    b = bmesh.new(); me = bpy.data.meshes.new('y'); me.from_pydata(V.tolist(), [], F.tolist()); b.from_mesh(me)
    if kapat: bmesh.ops.holes_fill(b, edges=[e for e in b.edges if e.is_boundary], sides=0); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3])
    if kapat != 'tam': bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], dist=.004, plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_inner=True); bmesh.ops.triangulate(b, faces=b.faces[:])
    b.to_mesh(me); b.free(); v = np.array([x.co for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); bpy.data.meshes.remove(me); return v, f


def dikis(V, F):
    """Yarım ağın açık kenarı aynalama düzlemine oturur; yoksa ortada yarık kalır."""
    e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); k, s = np.unique(e, axis=0, return_counts=True); i = np.unique(k[s == 1]); i = i[np.abs(V[i, 1]) < .3]; V = V.copy(); V[i, 1] = 0; return V, F


def ayikla(V, F, taban, esik, ad):
    p = Parca(); p.v = [tuple(v) for v in V]; p.f = [tuple(f) for f in F]; p.uv = [None] * len(F); A.ayikla(p, (), taban, esik, ad); return np.array(p.v), np.array(p.f)


# ------------------------------------------------------------------ GLB
def yukle():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, C['glb'])); VV, FF, UU, n = [], [], [], 0; mat = None
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH': continue
        me = o.data; mat = mat or me.materials[0]; M = np.array(o.matrix_world); me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        f = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('vertices', f); l = np.empty(len(f), 'i'); me.loop_triangles.foreach_get('loops', l); u = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', u)
        VV.append(v); FF.append(f.reshape(-1, 3) + n); UU.append(u.reshape(-1, 2)[l].reshape(-1, 3, 2)); n += len(v)
        # ponytail: tek malzeme varsayılır; Meshy tek malzeme verir
    b = mat.node_tree.nodes['Principled BSDF']; res = {}
    for ad in ('Base Color', 'Normal'):
        q = [b.inputs[ad]]
        while q:
            s = q.pop()
            for l in s.links:
                if l.from_node.type == 'TEX_IMAGE': res[ad] = l.from_node.image
                else: q += list(l.from_node.inputs)
    dosya = {}
    for k, r in res.items(): dosya[k] = os.path.join(GECICI, k.replace(' ', '') + '.png'); r.filepath_raw = dosya[k]; r.file_format = 'PNG'; r.save()
    y = C['yerlesim']; a = math.radians(y['donus']); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    return (np.concatenate(VV) @ R.T) * y['olcek'] + y['kaydir'], np.concatenate(FF), np.concatenate(UU), dosya


def kutuda(P, kutular): return np.any([np.all([(P[:, i] >= k[2 * i]) & (P[:, i] <= k[2 * i + 1]) for i in range(3)], 0) for k in kutular], 0) if kutular else np.zeros(len(P), bool)


def geo_ada(V, F):
    """Üçgen → bağlı geometri adası."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _, t = np.unique(np.round(V, 4), axis=0, return_inverse=True); g = t.ravel()[F]; n = g.max() + 1; return connected_components(coo_matrix((np.ones(len(g) * 2), (g[:, :2].ravel(), g[:, 1:].ravel())), (n, n)), False)[1][g[:, 0]]


ADA = C.get('kip') == 'ada'                                     # oyun için sadeleşmiş GLB (meshy-t2.5): parçalar ayrı ada, üçgen azaltılmaz


def ada_kutu(V, F, ada):
    P = V[F].reshape(-1, 3); a = np.repeat(ada, 3); n = ada.max() + 1; lo, hi = np.full((n, 3), 1e9), np.full((n, 3), -1e9); np.minimum.at(lo, a, P); np.maximum.at(hi, a, P); return lo, hi


ESKI_KOK = os.environ.get('NW_ESKI', os.path.join(_B, '..'))      # eski .blend dosyalarının kökü


def eski_parca(p):
    """Eski, kodla çizilmiş modelin alt nesnesi (kaynak/<klasör>/<model>.blend): iniş takımı, egzoz alevi, yükseltme... → V, F, UV, doku yolu."""
    import glob
    ad = p.get('eski_model', AD); once = set(bpy.data.objects)
    with bpy.data.libraries.load(os.path.join(ESKI_KOK, p['eski_klasor'], ad + '.blend')) as (a, b): b.objects = list(a.objects)
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update(); o = next(o for o in b.objects if o.type == 'MESH' and o.name.upper() == p['eski'].upper()); M = np.array(o.matrix_world); me = o.data; me.calc_loop_triangles(); v = np.array([x.co for x in me.vertices]) @ M[:3, :3].T + M[:3, 3] + np.array(p.get('kaydir', (0, 0, 0))); f = np.array([t.vertices[:] for t in me.loop_triangles]); u = np.array([[me.uv_layers[0].data[i].uv[:] for i in t.loops] for t in me.loop_triangles])
    if 'olcek' in p: c = (v.min(0) + v.max(0)) / 2; v = c + (v - c) * p['olcek']
    if 'cevir' in p: c = (v.min(0) + v.max(0)) / 2; q = math.radians(p['cevir']); v = c + (v - c) @ np.array([[math.cos(q), math.sin(q), 0], [-math.sin(q), math.cos(q), 0], [0, 0, 1]])
    r = next(n.image for n in me.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE'); yol = os.path.join(GECICI, ad + 'Eski.tga'); open(yol, 'wb').write(r.packed_file.data)
    for o in list(b.objects): bpy.data.objects.remove(o)
    return v, f, u, yol


def egim(V, F, c):
    """Namlunun yatayla açısı: mile göre uzak yarısının ağırlık merkezi, sonra ana eksen."""
    P = V[np.unique(F)][:, [0, 2]]; P = P[P[:, 0] > np.percentile(P[:, 0], 15)]; w = np.linalg.svd(P - P.mean(0), full_matrices=False)[2][0]; return math.degrees(math.atan2(w[1], w[0]) if w[0] > 0 else math.atan2(-w[1], -w[0]))


def ayir(V, F, U):
    """Parça kutuları → {ad: (V, F, UV)}; yükselen parça 0 dereceye indirilir. Ada kipinde kutu, adanın orta noktasına bakar."""
    m = V[F].mean(1); bos = np.ones(len(F), bool); r = {}
    if ADA: ada = geo_ada(V, F); lo, hi = ada_kutu(V, F, ada); m = ((lo + hi) / 2)[ada]; boy = (hi - lo)[ada]
    sil_ = kutuda(m, C.get('sil', []))
    if 'palet' in C:
        s = C['palet']; p = kutuda(m, s['kutu']) if 'kutu' in s else kutuda(np.abs(m) * (0, 1, 0) + m * (1, 0, 1), [s['sil']]) & ((boy[:, 0] > s['uzun'] if 'uzun' in s else (boy[:, 1] > s['en'][0]) & (boy[:, 1] < s['en'][1])) if ADA else True); sil_ |= p
        if 'yol' not in s:                                       # kuşağın yolu, atılan paletin dış zarfından
            from scipy.spatial import ConvexHull
            q = V[F[p]].reshape(-1, 3); s['y'] = s.get('y') or [float(np.abs(q[:, 1]).min()), float(np.abs(q[:, 1]).max())]; q = q[:, [0, 2]]; h = q[ConvexHull(q).vertices]
            while len(h) > s.get('nokta', 13):                   # en az alan yitiren köşe düşer
                a, b, c = np.roll(h, 1, 0), h, np.roll(h, -1, 0); h = np.delete(h, np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0]).argmin(), 0)
            s['yol'] = h.tolist(); print('palet', p.sum(), 'üçgen atıldı; y', np.round(s['y'], 2), 'yol', np.round(h, 1).tolist())
    bos &= ~sil_
    sira = [k for k, p in C['parca'].items() if k != 'govde' and 'eski' not in p][::-1]
    for ad in sira:                                             # sonda yazılan (namlu) önce seçer
        p = C['parca'][ad]; q = m; W = V
        if 'mil' in p and ADA:                                   # önce seç (dönmemiş), sonra indir
            s = bos & kutuda(m, p['kutu']); bos &= ~s; c = np.array(p['mil']); aci = p.get('aci', 'oto'); aci = egim(V, F[s], c) if aci == 'oto' else aci; print(ad, 'açı', round(aci, 1)); a = -math.radians(aci); R = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]]); W = (V - np.array(p.get('mil_glb', p['mil']))) @ R.T
        elif 'mil' in p:
            a = -math.radians(p.get('aci', 0)); c = np.array(p['mil']); R = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]]); W = (V - c) @ R.T; q = (m - c) @ R.T
        if not (ADA and 'mil' in p): s = bos & kutuda(q, p['kutu']); bos &= ~s
        assert s.any(), f'{ad}: kutu boş'
        if 'mil' in p:
            W = W.copy(); k = p.get('kutup', 0); x1 = W[F[s]].reshape(-1, 3)[:, 0].max(); print(ad, 'ucu', x1, '→', p.get('uc', x1)); i = W[:, 0] > k; W[i, 0] = k + (W[i, 0] - k) * (p.get('uc', x1) - k) / (x1 - k); W = W + c
        r[ad] = (W, F[s], U[s])
    r['govde'] = (V, F[bos], U[bos]); return {k: r[k] for k, p in C['parca'].items() if k in r and 'kopya' not in p}


# ------------------------------------------------------------------ düşük poligon
def dusuk(ad, V, F):
    """Kapalı yüzey sadeleşir, görünmeyen yüzler EN SONDA atılır (önce atılırsa yüzey yırtılır)."""
    p = C['parca'][ad]; hedef = C['butce'][ad]; sim = p.get('simetri', False); hedef = hedef // 2 if sim else hedef; taban = p.get('taban', -60 if 'mil' in p else 5); V, F = topla(V, F); V, F = yarim(V, F, True if sim else 'tam')
    k = hedef; r0 = azalt(V, F, min(len(F), hedef * 12))        # ara basamak yalnız hız için
    for _ in range(6):
        r = azalt(*r0, k)
        if sim: r = dikis(*r); w = np.concatenate([r[0], r[0] * (1, -1, 1)]), np.concatenate([r[1], r[1][:, ::-1] + len(r[0])])
        else: w = r
        w = ayikla(*w, taban, .004, ad)
        if sim: s = w[0][w[1]].mean(1)[:, 1] > 0; g, i = np.unique(w[1][s], return_inverse=True); w = w[0][g], i.reshape(-1, 3)
        if hedef * .93 < len(w[1]) <= hedef * 1.03: break
        k = int(k * hedef / len(w[1]) * .99)
    print(ad, 'üçgen', len(w[1]) * (2 if sim else 1)); return w


def dusuk_ada(ad, V, F, U):
    """Ada kipi: üçgen azaltılmaz; kopya köşe birleşir, oyun kamerasından görünmeyen yüz atılır. Kaynak uv adaları korunur."""
    p = C['parca'][ad]; q = Parca(); q.v = [tuple(v) for v in V]; q.f = [tuple(f) for f in F]; q.uv = list(U); A.ayikla(q, (), p.get('taban', -60 if 'mil' in p else C.get('taban', 5)), p.get('esik', .002), ad); return np.array(q.v), np.array(q.f), np.array(q.uv)


def gorunur(V, F, engel):
    """Yüzün oyun kamerasına açıklığı 0..1 (24 yön): dokuda görünmeyen yere az piksel düşsün."""
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons(engel[0].tolist(), engel[1].tolist()); n = normal(V, F); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); m = V[F].mean(1); r = np.zeros(len(F))
    yon = np.array([(math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)) for h in np.radians((22, 45, 68)) for a in np.arange(8) * math.pi / 4 + h])
    for i in range(len(F)): r[i] = sum(max(0, n[i] @ d) * (t.ray_cast(Vector(m[i] + n[i] * .02), Vector(d))[0] is None) for d in yon) / 8
    return np.clip(r, 0, 1)


def halka_(y, r, n, x, z, s): return [(x + r * math.cos(2 * math.pi * i / n), s * y, z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def pano(t, V, F, dus):
    """Oyuncu rengi panosu: yüksek ağın yüzeyine ışınla oturan dörtgen (+y yarısı)."""
    from mathutils.bvhtree import BVHTree
    n = normal(V, F); e = 1 if t['yon'] == 'y' else 2; s = n[:, e] > 0; ag_ = BVHTree.FromPolygons(V.tolist(), F[s].tolist()); a0, a1, b0, b1 = t['kutu']; H = []; ad = BVHTree.FromPolygons(dus[0].tolist(), dus[1].tolist())
    for a in np.linspace(a0, a1, 9):
        for b in np.linspace(b0, b1, 9):
            o, d = (Vector((a, 50, b)), Vector((0, -1, 0))) if e == 1 else (Vector((a, b, 50)), Vector((0, 0, -1))); h = ag_.ray_cast(o, d)
            if h[0]: H.append((a, b, h[0][e]))
            h = ad.ray_cast(o, d)
            if h[0]: H.append((a, b, h[0][e]))
    H = np.array(H); med = np.median(H[:, 2]); H = H[np.abs(H[:, 2] - med) < .5]; M = np.c_[H[:, :2], np.ones(len(H))]; k = np.linalg.lstsq(M, H[:, 2], rcond=None)[0]; ek = np.percentile(H[:, 2] - M @ k, 98) + .05; print('pano', t['parca'], 'yükselme', round(ek, 2))
    q = [(a, b, k[0] * a + k[1] * b + k[2] + ek) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
    return np.array([(a, c, b) for a, b, c in q])[::-1] if e == 1 else np.array(q)


# ------------------------------------------------------------------ doku yerleşimi
def adalar(F, U):
    """Üçgen → ada no (ortak kenarın iki ucunda uv de aynıysa aynı ada)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    kose = {}; e1, e2 = [], []
    for i in range(len(F)):
        for j in range(3):
            a, b = (F[i][j], *np.round(U[i][j], 5)), (F[i][(j + 1) % 3], *np.round(U[i][(j + 1) % 3], 5)); k = (a, b) if a < b else (b, a)
            if k in kose: e1.append(i); e2.append(kose[k])
            else: kose[k] = i
    return connected_components(coo_matrix((np.ones(len(e1)), (e1, e2)), (len(F),) * 2), False)[1]


def kutu_ac(V, F):
    """Altı yönlü izdüşüm: komşu yüzler çoğunluğun yönüne uyar, bağlı aynı yön = bir ada (Blender'ın akıllı açılımı sadeleşmiş ağı kırpıntıya böler)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n = normal(V, F); alan = np.linalg.norm(n, axis=1); n /= np.maximum(alan, 1e-12)[:, None]; E = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); d = n @ E.T; et = d.argmax(1)
    _, t = np.unique(np.round(V, 4), axis=0, return_inverse=True); _, grup = connected_components(coo_matrix((np.ones(len(F) * 2), (F[:, [0, 1]].ravel(), F[:, [1, 2]].ravel())), (len(V),) * 2), False); kn = {}; kom = [[] for _ in F]
    for i, f in enumerate(F):
        for j in range(3):
            a, b = sorted((f[j], f[(j + 1) % 3])); L = math.dist(V[a], V[b])
            for q in kn.setdefault((a, b), []): kom[i].append((q, L)); kom[q].append((i, L))
            kn[a, b].append(i)
    for _ in range(12):
        degis = 0
        for i in range(len(F)):
            p = d[i] * 1.0
            for q, L in kom[i]: p[et[q]] += .9 * L / max(sum(l for _, l in kom[i]), 1e-9)
            p[d[i] < .3] = -9; k = p.argmax()
            if k != et[i]: et[i] = k; degis += 1
        if not degis: break
    c = [(i, q) for i in range(len(F)) for q, _ in kom[i] if et[q] == et[i]]; ada = connected_components(coo_matrix((np.ones(len(c)), tuple(np.array(c).T)), (len(F),) * 2), False)[1]
    P = V[F]; U = np.zeros((len(F), 3, 2)); ek = {0: (1, 2, 1), 1: (1, 2, -1), 2: (0, 2, -1), 3: (0, 2, 1), 4: (0, 1, 1), 5: (0, 1, -1)}
    for k, (a, b, s) in ek.items(): m = et == k; U[m] = np.stack([P[m][..., a] * s, P[m][..., b]], -1)
    return U, ada


def yerlestir(V, F, grup, agirlik, kaynak=None):
    """grup: ayrı ada olması gereken yüz kümeleri. Döner: m×3×2 uv, palet şeridinin üstünde."""
    # kümeler köşe paylaşmasın
    anahtar = F.astype(np.int64) + (np.asarray(grup)[:, None].astype(np.int64) << 32); _, i, t = np.unique(anahtar, return_index=True, return_inverse=True); v = V[F.ravel()[i]]; f = t.reshape(-1, 3)
    o = ag('uv', v, f, np.zeros((len(f), 3, 2))); bpy.context.view_layer.objects.active = o; o.select_set(True); 
    al = lambda: (lambda u: (o.data.uv_layers[0].data.foreach_get('uv', u), u.reshape(-1, 3, 2))[1])(np.empty(len(f) * 6, 'f'))
    U, ada = kutu_ac(v, f); n = normal(v, f);
    if kaynak is not None:                                      # GLB'nin kendi açılımı
        k = ~np.isnan(kaynak[:, 0, 0]); ada = ada + 100000; ada[k] = adalar(F[k], kaynak[k]); U[k] = kaynak[k]; ada = np.unique(ada, return_inverse=True)[1].ravel()
    alan = np.linalg.norm(n, axis=1) / 2; print('ada', ada.max() + 1)
    for a in range(ada.max() + 1):                              # ada başına: dünya alanı × ağırlık
        s = ada == a; q = U[s]; ua = np.abs(alan2(q)).sum(); k = math.sqrt(max(alan[s].sum(), 1e-6) / max(ua, 1e-12)) * np.average(agirlik[s], weights=alan[s] + 1e-9) / 60; U[s] = (q - q.reshape(-1, 2).min(0)) * k
    U = paketle(U * 60, ada); print(f'doku doluluğu %{np.abs(alan2(U)).sum() * 100 / (1 - PX / N):.0f}'); sil(o); return U


def paketle(U, ada):
    """Biçime göre yerleştirme (Blender'ınki çok adada dokunun %13'ünü dolduruyordu): büyükten küçüğe, ilk sığan yere; en büyük ölçek ikiye bölerek aranır."""
    from scipy import fft
    n = ada.max() + 1; g = max(2, N // 256); W, H = N // g, (N - PX) // g; sira = sorted(range(n), key=lambda a: -np.ptp(U[ada == a].reshape(-1, 2), 0).prod()); P = [U[ada == a] - U[ada == a].reshape(-1, 2).min(0) for a in range(n)]; sek = (W * 2, H * 2)

    def maske(q):                                               # 1 göz = g piksel; çevrede 1 piksel boşluk
        w, h = (np.ceil(q.reshape(-1, 2).max(0)).astype(int) + 2 + g) // g * g + g; im = Image.new('L', (int(w), int(h)), 0); d = ImageDraw.Draw(im)
        for t in q: d.polygon([(x + 1, y + 1) for x, y in t], fill=1, outline=1)
        m = ndimage.binary_dilation(np.asarray(im), np.ones((3, 3))); return m.reshape(h // g, g, w // g, g).any((1, 3))

    def dene(k):
        dolu = np.zeros((H, W), 'f'); yer = {}
        for a in sira:
            en = None; fd = fft.rfft2(dolu, (sek[1], sek[0]), workers=2)
            for don in (0, 1):
                q = P[a] * k; q = np.stack([q[..., 1].max() - q[..., 1], q[..., 0]], -1) if don else q; m = maske(q); h, w = m.shape
                if h > H or w > W: continue
                c = fft.irfft2(fd * np.conj(fft.rfft2(m.astype('f'), (sek[1], sek[0]), workers=2)), (sek[1], sek[0]), workers=2)[:H - h + 1, :W - w + 1]; b = np.argwhere(c < .5)
                if not len(b): continue
                t = (b.max(1) * 1000 + b.sum(1)); y, x = b[t.argmin()]; puan = max(y + h, x + w) * 1000 + y + x
                if en is None or puan < en[0]: en = puan, x, y, q, m
            if en is None: return None
            _, x, y, q, m = en; dolu[y:y + m.shape[0], x:x + m.shape[1]] += m; yer[a] = q + (x * g + 1.5, y * g + 1.5)
        return yer
    alt, ust, son = 1.0, 40.0, None
    for _ in range(9):
        k = math.sqrt(alt * ust); r = dene(k)
        if r: alt, son = k, r
        else: ust = k
        if ust / alt < 1.02: break
    print('piksel/birim', round(alt, 1)); R = np.zeros_like(U)
    for a, q in son.items(): R[ada == a] = q
    R /= N; R[..., 1] += PX / N; return R


# ------------------------------------------------------------------ pişirme
def yuksek_malz(dosya):
    m = bpy.data.materials.new('yuksek'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); e, c = n.new('ShaderNodeEmission'), n.new('ShaderNodeOutputMaterial'); l.new(e.outputs[0], c.inputs[0])
    t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(dosya['Base Color']); s = {'renk': t.outputs[0]}
    l.new(t.outputs[0], e.inputs[0]); nm = n.new('ShaderNodeNormalMap')
    if 'Normal' in dosya: q = n.new('ShaderNodeTexImage'); q.image = bpy.data.images.load(dosya['Normal']); q.image.colorspace_settings.name = 'Non-Color'; l.new(q.outputs[0], nm.inputs[1])
    v = n.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY_ADD'; v.inputs[1].default_value = v.inputs[2].default_value = (.5, .5, .5); l.new(nm.outputs[0], v.inputs[0]); s['normal'] = v.outputs[0]
    return m, lambda ad: l.new(s[ad], e.inputs[0])


def pisir(Y, D, dosya, eski={}):
    """Y: {parça: yüksek (V, F, UV)}, D: {parça: düşük (V, F, uv)} → renk, normal, düşük normal, AO (boy×SS) ve kaplama maskesi."""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
    w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = C.get('ao_uzak', 5.0); mal, sec = yuksek_malz(dosya); yo, do_ = {}, {}; dm = bpy.data.materials.new('dusuk'); dm.use_nodes = True; hn = dm.node_tree.nodes.new('ShaderNodeTexImage'); dm.node_tree.nodes.active = hn
    for k, (V, F, U) in Y.items():
        g, i = np.unique(F, return_inverse=True); v = V[g]; f = i.reshape(-1, 3); _, a, t = np.unique(np.round(v, 5), axis=0, return_index=True, return_inverse=True); f = t.ravel()[f]; iy = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); yo[k] = ag('Y' + k, v[a], f[iy], U[iy]); yo[k].data.materials.append(yuksek_malz({'Base Color': eski[k]})[0] if k in eski else mal)
    for k, (V, F, U) in D.items(): do_[k] = ag('D' + k, *topla_uv(V, F, U)); do_[k].data.materials.append(dm)
    r = {}
    for gec, boy, orn in (('renk', N * SS, 1), ('normal', N * SS, 1), ('dnormal', N * SS, 1), ('ao', N * 2, 48)):
        im = bpy.data.images.new(gec, boy, boy, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.zeros(boy * boy * 4, 'f')); hn.image = im; sc.cycles.samples = orn
        if gec in ('renk', 'normal'): sec(gec)
        for k in D:
            for q, o in yo.items(): o.hide_render = q != k
            for q, o in do_.items(): o.hide_render = q != k
            bpy.ops.object.select_all(action='DESELECT'); do_[k].select_set(True); bpy.context.view_layer.objects.active = do_[k]; sa = gec != 'dnormal'; yo[k].select_set(sa)
            if sa and gec == 'ao': yo[k].hide_render = False
            bpy.ops.object.bake(type={'ao': 'AO', 'dnormal': 'NORMAL'}.get(gec, 'EMIT'), use_selected_to_active=sa, cage_extrusion=C.get('kafes', .45), max_ray_distance=C.get('isin', 1.1), margin=0, use_clear=False, normal_space='OBJECT', target='IMAGE_TEXTURES')
        a = np.empty(boy * boy * 4, 'f'); im.pixels.foreach_get(a); r[gec] = a.reshape(boy, boy, 4)[::-1]; print('pişti', gec, flush=True)
    return r


def topla_uv(V, F, U): v, i = np.unique(np.round(V, 4), axis=0, return_inverse=True); return v, i.ravel()[F], U


def kucult(a, maske, k):
    """k×k kutu ortalaması, yalnız dolu pikseller; sonra boşluğa taşır (mip kenarı kirlenmesin)."""
    h = a.shape[0] // k; m = maske[..., None].astype(float); top = (a * m).reshape(h, k, h, k, -1).sum((1, 3)); s = m.reshape(h, k, h, k, 1).sum((1, 3)); r = top / np.maximum(s, 1e-6); bos = s[..., 0] < .5
    i = ndimage.distance_transform_edt(bos, return_distances=False, return_indices=True); return r[tuple(i)], ~bos


def uv_maske(U, boy, yuzler):
    im = Image.new('L', (boy, boy), 0); d = ImageDraw.Draw(im)
    for i in yuzler: d.polygon([(u * boy, (1 - v) * boy) for u, v in U[i]], fill=255)
    return np.asarray(im) > 0


def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055) * 255


def hedef_renk(): return np.array(C['renk']['rgb'], float)


def doku(r, U, takim, alev, dolgu, eski=()):
    rk, dolu = kucult(srgb(r['renk'][..., :3]), r['renk'][..., 3] > .5, SS); no, _ = kucult(r['normal'][..., :3] * 2 - 1, r['normal'][..., 3] > .5, SS); dn, _ = kucult(r['dnormal'][..., :3] * 2 - 1, r['dnormal'][..., 3] > .5, SS); ao, _ = kucult(r['ao'][..., :1], r['ao'][..., 3] > .5, 2)
    parlak = rk.mean(-1); doy = rk.max(-1) - rk.min(-1); boya = dolu & (parlak > np.percentile(parlak[dolu], 35)) & (((doy > 12) & (rk[..., 0] > rk[..., 2])) if C['renk'].get('boya', 'kum') == 'kum' else True)
    if len(eski): boya &= ~uv_maske(U, N, eski)
    print('kaynak boya', rk[boya].mean(0).round(), 'std', parlak[boya].std().round(1))
    c = C['renk']; isik = np.array(c.get('isik', (.30, -.35, .89))); isik /= np.linalg.norm(isik); ayrinti = (no @ isik) - (dn @ isik); fark = np.clip(ayrinti, -.6, .6)
    tepe = np.clip(no[..., 2:3], -1, 1); golge = 1 - c.get('ao', .55) * (1 - np.clip(ao / max(np.percentile(ao[dolu], 90), 1e-3), 0, 1)) ** .9
    a = rk * golge * (1 + c.get('kabartma', 0 if ADA else .55) * fark[..., None]) * (1 + .07 * tepe)
    par = a.mean(-1); kenar = par - ndimage.gaussian_filter(par, 2.2); a *= (1 + np.clip(kenar / np.maximum(par, 20), -.25, .35) * c.get('keskin', .6))[..., None]              # keskinlik + kenar ışığı
    hed = hedef_renk(); ort = a[boya].mean(0); hed = ort ** (1 - c.get('pay', 1)) * hed ** c.get('pay', 1); a = a * (hed / ort); s = a.mean(-1)[boya].std(); k = float(np.clip(c['karsitlik'] / s, .8, 1.5)); a = hed.mean() + (a - hed.mean()) * k; a *= hed / a[boya].mean(0)
    a = np.clip(a, 6, 250); print('hedef', hed.round(), 'sonuç', a[boya].mean(0).round(), 'std', round(float(a.mean(-1)[boya].std()), 1), 'çarpan', round(k, 2))
    if len(eski): e = ndimage.binary_dilation(uv_maske(U, N, eski), iterations=2); a[e] = rk[e]
    rng = np.random.default_rng(7); a += rng.normal(0, 1.6, (N, N, 1))
    if len(takim):                                              # oyuncu rengi: gri, aydınlık; ayrıntı kalır
        b = np.asarray(Image.fromarray((uv_maske(U, N * 4, takim) * 255).astype(np.uint8)).resize((N, N), Image.BOX)) > 0; b = ndimage.binary_dilation(b, iterations=2); g = a.mean(-1); m = np.median(g[b]); g = np.clip(222 + (g - m) * 1.1, 110, 248); a[b] = g[b][:, None]
    for i, rn in enumerate(DOLGU): a[ndimage.binary_dilation(uv_maske(U, N, dolgu[8 * i:8 * i + 8]), iterations=2)] = rn
    a = np.clip(a, 0, 255)
    if PX: a[N - PX:] = palet_seridi(rng)
    if alev is not None: alev_koy(a, U[alev])
    return a.astype(np.uint8)


def palet_seridi(rng):
    im = Image.new('RGB', (N * 3, PX * 3), (46, 44, 40)); d = ImageDraw.Draw(im); n = 16; w = N * 3 / n; h = PX * 3
    for i in range(n):
        x = i * w; d.rectangle((x + w * .06, h * .04, x + w * .72, h * .96), fill=(74, 71, 64)); d.line((x + w * .08, h * .05, x + w * .08, h * .95), fill=(124, 118, 104), width=4)
        for v in (.10, .56): d.rectangle((x + w * .22, h * v, x + w * .56, h * (v + .34)), fill=(36, 34, 31))
    return np.clip(np.asarray(im.resize((N, PX), Image.LANCZOS), float) + rng.normal(0, 2.5, (PX, N, 1)), 0, 255)


def alev_koy(a, u4):
    """Namlu alevi karosu: siyah zeminli toplamalı ışıma; u4: iki üçgenin uv'si (0,1,2)(0,2,3), u=0 kök."""
    k = [u4[0][0], u4[0][1], u4[0][2], u4[1][2]]; p = np.array([(x * N, (1 - y) * N) for x, y in k]); lo, hi = np.floor(p.min(0)).astype(int) - 2, np.ceil(p.max(0)).astype(int) + 2; y, x = np.mgrid[max(lo[1], 0):min(hi[1], N - PX), max(lo[0], 0):min(hi[0], N)]; e, f = p[1] - p[0], p[3] - p[0]; q = np.stack([x + .5, y + .5], -1) - p[0]
    u = (q @ e) / (e @ e); v = np.abs((q @ f) / (f @ f) - .5) * 2; g = np.clip(1 - v / np.maximum(1 - .75 * u, 1e-3), 0, 1) * np.clip(1.15 - u, 0, 1) * np.clip(u * 12, 0, 1); g[(u > .97) | (u < 0) | (v > .95)] = 0; a[y, x] = np.clip(g[..., None] ** np.array((.75, 1.25, 2.4)) * np.array((300, 235, 200)), 0, 255)


def hasarli(a, takim_m, alev_m, tohum=11):
    at = O.Atlas((0, 0, 0), tohum); n0 = O.N; O.N = N; im = Image.fromarray(a); h = at._hasar(im); O.N = n0; h = np.asarray(h, float); a = a.astype(float); h[takim_m] = a[takim_m] * .65 + h[takim_m] * .35; h[alev_m] = a[alev_m]; h[N - PX:] = a[N - PX:] * .7 + h[N - PX:] * .3 if PX else h[N:]
    return h.astype(np.uint8)


# ------------------------------------------------------------------ parça → yazıcı
def parca(V, F, U, ayna=False, aci=40):
    """Köşeler (yer, uv, düz grup) başına; keskin kenarlar ayrılır. ayna: -y yarısı aynı uv ile eklenir."""
    p = Parca()
    for s in ((1, -1) if ayna else (1,)):
        for f, u in zip(F, U):
            q = [tuple(V[i] * (1, s, 1)) for i in f]; u = [tuple(c) for c in u]
            if s < 0: q, u = q[::-1], u[::-1]
            b = len(p.v); p.v += q; p.f.append((b, b + 1, b + 2)); p.uv.append(u)
    return p


def kaynat(p, aci=40):
    """Aynı yer + aynı uv + aralarındaki açı < aci olan köşeleri birleştirir (çizim köşe sayısı); normali ayrıca döner."""
    V = np.array(p.v); F = np.arange(len(V)).reshape(-1, 3); n = normal(V, F); b = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); yer = {}
    for i, f in enumerate(F):
        for j in f: yer.setdefault(tuple(np.round(V[j], 3)), []).append(i)
    c = math.cos(math.radians(aci)); say, v, no, ff = {}, [], [], []
    for i, f in enumerate(F):
        t = []
        for j, u in zip(f, p.uv[i]):
            k = tuple(np.round(V[j], 3)); m = sum((n[q] for q in yer[k] if b[q] @ b[i] > c), np.zeros(3)); m /= max(np.linalg.norm(m), 1e-9); a = (k, round(u[0], 5), round(u[1], 5), *np.round(m, 2))
            if a not in say: say[a] = len(v); v.append(tuple(V[j])); no.append(m)
            t.append(say[a])
        ff.append(tuple(t))
    p.v, p.f = v, ff; p.no = no; return p


PALET_UZAK = 8


def palet(s, uzak=False):
    """Kayan dokulu kuşak: uv boyuna, şerit dokunun altında ve tam genişlikte."""
    P = C['palet']; Y = P['yol']
    if uzak:                                                     # uzakta: 8 köşe, iç yüz yok
        h = np.array(Y)
        while len(h) > PALET_UZAK: a, b, c = np.roll(h, 1, 0), h, np.roll(h, -1, 0); h = np.delete(h, np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0]).argmin(), 0)
        Y = h.tolist()
    n = len(Y); y0, y1 = P['y']; k = P['kalin']; mx = np.mean(Y, 0); u = [0]
    for i in range(n): u.append(u[-1] + math.dist(Y[i], Y[(i + 1) % n]))
    tam = max(1, round(u[-1] / P['boy'] * 16) / 16); u = [q / u[-1] * tam for q in u]; v0, v1 = 1.5 / N, (PX - 1.5) / N; vk = v0 + (v1 - v0) * .12; p = Parca(); Z = []
    for i in range(n):
        a, b, c = (np.array(Y[(i + d) % n], float) for d in (-1, 0, 1)); e1, e2 = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b); m = np.array([-e1[1] - e2[1], e1[0] + e2[0]]); m /= np.linalg.norm(m); m *= np.sign(m @ (mx - b)); Z.append(b + m * k)
    for i in range(n):
        j = (i + 1) % n; (xa, za), (xb, zb), (ia, ja), (ib, jb) = Y[i], Y[j], Z[i], Z[j]
        for q, w, ic in (([(xa, y0, za), (xa, y1, za), (xb, y1, zb), (xb, y0, zb)], [(u[i], v0), (u[i], v1), (u[i + 1], v1), (u[i + 1], v0)], None), ([(xa, y1, za), (ia, y1, ja), (ib, y1, jb), (xb, y1, zb)], [(u[i], v0), (u[i], vk), (u[i + 1], vk), (u[i + 1], v0)], None)):
            q = [np.array((x, y * s, z)) for x, y, z in q]; d = np.cross(q[1] - q[0], q[2] - q[0]); dis = np.array((np.mean([c[0] for c in q]) - mx[0], 0, np.mean([c[2] for c in q]) - mx[1])) if abs(d[1]) < 1e-6 else np.array((0, s, 0))
            if d @ dis < 0: q, w = q[::-1], w[::-1]
            for t in ((0, 1, 2), (0, 2, 3)): b = len(p.v); p.v += [tuple(q[c]) for c in t]; p.f.append((b, b + 1, b + 2)); p.uv.append([w[c] for c in t])
    return p


def uv_tasi(V0, F0, U0, V1, F1):
    """Sadeleşmiş ağa yakın ağın uv'si: her üçgen tek ada içinde kalır."""
    from mathutils.bvhtree import BVHTree
    from mathutils.interpolate import poly_3d_calc
    ada = adalar(F0, U0); n0 = normal(V0, F0); n0 /= np.maximum(np.linalg.norm(n0, axis=1, keepdims=True), 1e-9); n1 = normal(V1, F1); n1 /= np.maximum(np.linalg.norm(n1, axis=1, keepdims=True), 1e-9); hep = V0[F0].mean(1); ag_ = {}; ic = {}; U = np.zeros((len(F1), 3, 2))
    for i, f in enumerate(F1):
        oy = {}
        for w in ((1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4)):
            m = (V1[f] * np.array(w)[:, None]).sum(0) / sum(w); d = np.linalg.norm(hep - m, axis=1) + 4 * (1 - n0 @ n1[i]); j = ada[d.argmin()]; oy[j] = oy.get(j, 0) + 1
        a = max(oy, key=oy.get)
        if a not in ag_: s = np.flatnonzero(ada == a); ag_[a] = s, BVHTree.FromPolygons(V0.tolist(), F0[s].tolist())
        s, t = ag_[a]
        for j, k in enumerate(f): y, _, q, _ = t.find_nearest(Vector(V1[k])); g = F0[s[q]]; U[i, j] = np.array(poly_3d_calc([Vector(V0[c]) for c in g], y)) @ U0[s[q]]
        # ada dışına taşan üçgen dokuda başka parçayı gösterir (siyah akma): içeride kalan noktaya büzülür
        if a not in ic: ic[a] = uv_maske(U0, N, s)
        w = np.array([(x, y, 6 - x - y) for x in range(7) for y in range(7 - x)]) / 6; p = np.clip((w @ U[i] * (N, -N) + (0, N)).astype(int), 0, N - 1); d = ic[a][p[:, 1], p[:, 0]]
        if DOKU_ is not None and d.mean() >= .8:                 # ada içinde ama başka renge denk gelmişse (ışıklı parça, şerit) yine büzülür
            q = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4)]) / np.array([[3], [6], [6], [6]]); r0 = np.array([DOKU_[int(np.clip((1 - y) * N, 0, N - 1)), int(np.clip(x * N, 0, N - 1))] for x, y in q @ U[i]], float); r1 = []
            for k in q @ V1[f]: y, _, z, _ = t.find_nearest(Vector(k)); g = F0[s[z]]; x, y = np.array(poly_3d_calc([Vector(V0[c]) for c in g], y)) @ U0[s[z]]; r1.append(DOKU_[int(np.clip((1 - y) * N, 0, N - 1)), int(np.clip(x * N, 0, N - 1))])
            if np.abs(r0.mean(0) - np.mean(np.array(r1, float), 0)).max() > 28: d = d * 0
        if d.mean() < .8: m = V1[f].mean(0); y, _, q, _ = t.find_nearest(Vector(m)); g = F0[s[q]]; c = np.array(poly_3d_calc([Vector(V0[c]) for c in g], y)) @ U0[s[q]]; U[i] = c + (U0[s[q]] - c) * .3
    return U


def yukseklik(V, kim, tohum=5):
    """_D: çökük ve ezikler; namlu ucu hafif sarkar."""
    h = C.get('hasar', {}); V = V.copy(); r = np.random.default_rng(tohum)
    if kim == 'namlu': c = np.array(C['parca'][kim]['mil']); d = np.clip(V[:, 0] - c[0] - 6, 0, None); V[:, 2] -= h.get('sark', .0035) * d ** 2; return V
    lo, hi = V.min(0), V.max(0)
    for _ in range(h.get('ezik', 7)):
        m = V[r.integers(len(V))]; q = r.uniform(1.4, 2.8) * h.get('boy', 1); d = np.linalg.norm(V - m, axis=1); g = np.clip(1 - d / q, 0, 1)[:, None]; V += g * ((lo + hi) / 2 - m) / np.linalg.norm((lo + hi) / 2 - m) * r.uniform(.4, .8) * h.get('boy', 1)
    return V


def yikik(V):
    """Bina enkazı: tabandan yukarısı çöker."""
    h = C['hasar']; t = h['taban']; V = V.copy(); i = V[:, 2] > t; V[i, 2] = t + (V[i, 2] - t) * (h.get('cokme', .45) + .12 * np.sin(V[i, 0] * .35) * np.cos(V[i, 1] * .3)); return V


def normal_yaz(yol, normaller, sinirlar):
    """Dışa aktarıcı köşe normalini yüzlerden yeniden hesaplar ve uv dikişinde kırar; bizim normaller yazılır. LOD eşiği de burada."""
    b = bytearray(open(yol, 'rb').read()); say = [0, 0]
    def gez(i, son, ad=None):
        while i < son:
            t, u = struct.unpack_from('<II', b, i); n = u & 0x7fffffff; g = i + 8
            if t == 0: gez(g, g + n)
            elif t == 0x1f: ad = bytes(b[g + 8:g + 24]).split(b'\0')[0].decode(); gez.v = None
            elif t == 2: gez.v = np.frombuffer(bytes(b[g:g + n]), '<f4').reshape(-1, 3)
            elif t == 3 and ad in normaller:
                P, M = normaller[ad]; e = np.frombuffer(bytes(b[g:g + n]), '<f4').reshape(-1, 3).copy()
                for k in range(len(e)):
                    d = np.linalg.norm(P - gez.v[k], axis=1); s = np.flatnonzero(d < .002)
                    if len(s): e[k] = M[s[(M[s] @ e[k]).argmax()]]; say[0] += 1
                b[g:g + n] = e.astype('<f4').tobytes()
            elif t in (0x700, 0x702): gez(g, g + n)
            elif t == 0x703:
                if say[1] < len(sinirlar): struct.pack_into('<f', b, g + 4, sinirlar[say[1]])
                say[1] += 1
            i = g + n
    gez(0, len(b)); open(yol, 'wb').write(b); print('normal', say[0], 'lod', say[1])


# ------------------------------------------------------------------ ana akış
def izgara(V, F, U, dosya):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; m, sec = yuksek_malz(dosya); sec('renk'); g, i = np.unique(F, return_inverse=True); o = ag('m', V[g], i.reshape(-1, 3), U); o.data.materials.append(m); k = bpy.data.objects.new('k', bpy.data.cameras.new('k')); sc.collection.objects.link(k); sc.camera = k; k.data.type = 'ORTHO'
    lo, hi = V.min(0), V.max(0); R = math.ceil(max(np.abs(lo).max(), np.abs(hi).max())); k.data.ortho_scale = 2 * R; q = 1000; sc.render.resolution_x = sc.render.resolution_y = q; sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.view_settings.view_transform = 'Standard'; k.data.clip_end = 900; b = q / 2 / R
    for ad, yer, don in (('yan', (0, -300, 0), (90, 0, 0)), ('ust', (0, 0, 300), (0, 0, 0)), ('on', (300, 0, 0), (90, 0, 90))):
        k.location = yer; k.rotation_euler = [math.radians(x) for x in don]; yol = os.path.join(A.CIKTI, f'izgara-{AD}-{ad}.png'); sc.render.filepath = yol; bpy.ops.render.render(write_still=True); im = Image.open(yol).convert('RGB'); d = ImageDraw.Draw(im)
        for i in range(-R, R + 1):
            c = (255, 40, 40) if i % 5 == 0 else (110, 70, 70); d.line((q / 2 + i * b, 0, q / 2 + i * b, q), fill=c); d.line((0, q / 2 - i * b, q, q / 2 - i * b), fill=c)
            if i % 5 == 0: d.text((q / 2 + i * b + 2, 2), str(i), fill=(255, 255, 0)); d.text((2, q / 2 - i * b + 2), str(i), fill=(255, 255, 0))
        im.save(yol); print(yol)
    a = geo_ada(V, F); lo, hi = ada_kutu(V, F, a); c = np.bincount(a)
    for i in np.lexsort(((lo + hi)[:, 0],)):
        if c[i] >= 12: print('ada', i, 'üçgen', c[i], 'orta', ((lo[i] + hi[i]) / 2).round(1).tolist(), 'boy', (hi[i] - lo[i]).round(1).tolist())


def ana():
    A.basla(); os.makedirs(GECICI, exist_ok=True); os.makedirs(os.path.join(A.CIKTI, '..', 'onizle'), exist_ok=True); V, F, U, dosya = yukle(); print('GLB üçgen', len(F), 'sınır', V.min(0).round(2), V.max(0).round(2))
    if IZGARA: return izgara(V, F, U, dosya)
    Y = ayir(V, F, U); D = {}; ay = {k: C['parca'][k].get('simetri', False) for k in Y}
    KU = {}
    for k in Y:
        if ADA: v, f, KU[k] = dusuk_ada(k, *Y[k]); D[k] = v, f
        else: D[k] = dusuk(k, Y[k][0], Y[k][1])
    ES = {}
    for k, p in C['parca'].items():
        if 'eski' in p: v, f, u, yol = eski_parca(p); Y[k] = v, f, u; D[k] = v, f; KU[k] = u; ES[k] = yol; ay[k] = False
    # tek ağ: (parça, tür) → yüzler; tür 0 gövde yüzü, 1 takım panosu, 2 tekerlek, 3 alev
    VV, FF, G, AG, kim, KS = [], [], [], [], [], []; n = 0
    def kat(v, f, parca_, tur, ag_=1.0, ku=None):
        nonlocal n
        KS.append(np.full((len(f), 3, 2), np.nan) if ku is None else ku)
        VV.append(np.asarray(v, float)); FF.append(np.asarray(f) + n); n += len(v); G.extend([len(VV)] * len(f)); AG.extend([ag_] * len(f) if np.isscalar(ag_) else ag_); kim.extend([(parca_, tur)] * len(f))
    hep = np.concatenate([D[k][0] for k in D]), np.concatenate([D[k][1] + sum(len(D[j][0]) for j in list(D)[:i]) for i, k in enumerate(D)])
    for k, (v, f) in D.items(): nz = normal(v, f); nz = nz[:, 2] / np.maximum(np.linalg.norm(nz, axis=1), 1e-9); kat(v, f, k, 0, np.where(nz < -.45, .45, np.clip(.35 + gorunur(v, f, hep) * 1.3, .35, 1)) * C['parca'][k].get('yogunluk', 1.0), KU.get(k))
    TK = []
    for t in C.get('takim', []): q = pano(t, *topla(Y[t['parca']][0], Y[t['parca']][1]), D[t['parca']]); TK.append((t['parca'], not t.get('tek', False))); kat(q, [(0, 1, 2), (0, 2, 3)], t['parca'], 1)
    if 'tekerlek' in C: w = C['tekerlek']; x, z, r = w['liste'][w['pisir']]; kn = w['kenar']; tv = np.array(halka_(w['y'], r, kn, x, z, 1)[::-1]); tf = [(0, i, i + 1) for i in range(1, kn - 1)]; kat(tv, tf, 'tekerlek', 2, 1.15)
    for t in C.get('dolgu', []):                                # görünmeyen boşluğu örten düz renkli kutu (mil eksenine göre)
        x0, x1, y0, y1, z0, z1 = t['kutu']; c = np.array(C['parca'][t['parca']].get('mil', (0, 0, 0))); q = np.array([(x0, 0, z0), (x1, 0, z0), (x1, y1, z0), (x0, y1, z0), (x0, 0, z1), (x1, 0, z1), (x1, y1, z1), (x0, y1, z1)]) + c
        f = [(4, 5, 6), (4, 6, 7), (3, 7, 6), (3, 6, 2), (0, 4, 7), (0, 7, 3), (1, 2, 6), (1, 6, 5)]; kat(q, f, t['parca'], 4, .3); DOLGU.append(tuple(t['renk']))
    ab = C.get('alev', [7.0, 1.6])
    if 'TURRETFX01' in C['kemik']: kat([(900, 0, 0), (906, 0, 0), (906, 0, 5), (900, 0, 5)], [(0, 1, 2), (0, 2, 3)], 'alev', 3, .75)
    V1, F1 = np.concatenate(VV), np.concatenate(FF); AG = np.array(AG); UV = yerlestir(V1, F1, G, AG, np.concatenate(KS) if ADA else None); kp = np.array([k[0] for k in kim]); kt = np.array([k[1] for k in kim]); takim = np.flatnonzero(kt == 1); alev = np.flatnonzero(kt == 3)
    # pişirme: takım panosu parçasıyla, tekerlek yüksek gövdenin silinen yüzlerinden
    DP = {k: (V1, F1[(kp == k) & (kt < 4)], UV[(kp == k) & (kt < 4)]) for k in D}; YP = dict(Y)
    if 'tekerlek' in C: DP['tekerlek'] = (V1, F1[kp == 'tekerlek'], UV[kp == 'tekerlek']); YP['tekerlek'] = (V, F, U)
    a_ = doku(pisir(YP, DP, dosya, ES), UV, takim, alev if len(alev) else None, np.flatnonzero(kt == 4), np.flatnonzero(np.isin(kp, list(ES)))); globals()['DOKU_'] = a_; tm = uv_maske(UV, N, takim); am = ndimage.binary_dilation(uv_maske(UV, N, alev), iterations=3); ad_ = hasarli(a_, tm, am)
    os.makedirs(A.CIKTI + '/Art/Textures', exist_ok=True); yaz = lambda x, k: x.save(os.path.join(A.CIKTI, 'Art', 'Textures', AD + k + '.tga')); yaz(Image.fromarray(a_), ''); yaz(Image.fromarray(ad_), '_D')
    e = ImageEnhance.Brightness(ImageEnhance.Color(Image.fromarray(ad_)).enhance(.45)).enhance(.42).resize((N // 2,) * 2, Image.LANCZOS)
    if C.get('enkaz_var', True): yaz(e, '_E')
    # LOD1: aynı doku yerleşimi
    L1 = {}; L0 = {}; kac = lambda k: 1 + sum(p.get('kopya') == k for p in C['parca'].values())   # uzak model: toplam en çok UZAK_EN üçgen (kullanıcı isteği: 500 altı)
    UZAK_EN = C['butce'].get('uzak_en', 480); payda = UZAK_EN - sum(4 if iki else 2 for _, iki in TK) - (2 * 4 * PALET_UZAK if 'palet' in C else 0)
    for k in D:
        if C['parca'][k].get('uzakta_yok') or (k in ES and not C['parca'][k].get('uzakta')): continue
        s = (kp == k) & (kt == 0); f0, u0 = F1[s], UV[s]; v0, i = np.unique(f0, return_inverse=True); v0, f0 = V1[v0], i.reshape(-1, 3)
        if k in ES: L1[k] = v0, f0, u0; payda -= len(f0) * kac(k); continue
        if kac(k) > 1:                                           # tekerlek: sadeleştirince dağılıyor, sekizgen silindir çizilir (22 üçgen)
            lo, hi = v0.min(0), v0.max(0); c = (lo + hi) / 2; r_ = (hi - lo)[[0, 2]] / 2; dis, ic_ = (hi[1], lo[1]) if c[1] > 0 else (lo[1], hi[1]); a = np.arange(8) * math.pi / 4 + math.pi / 8
            w = np.array([(c[0] + r_[0] * math.cos(q), y, c[2] + r_[1] * math.sin(q)) for y in (dis, ic_) for q in a]); g = [(0, i, i + 1) for i in range(1, 7)] + [t for i in range(8) for t in ((i, i + 8, (i + 1) % 8), ((i + 1) % 8, i + 8, (i + 1) % 8 + 8))]; g = np.array(g); n_ = normal(w, g); m_ = w[g].mean(1) - c; ters = (n_ * m_).sum(1) < 0; g[ters] = g[ters][:, ::-1]
            L1[k] = w, g, uv_tasi(v0, f0, u0, w, g); payda -= len(g) * kac(k); continue
        L0[k] = v0, f0, u0
    agr = {k: np.linalg.norm(normal(v, f), axis=1).sum() ** .5 * (.45 if kac(k) > 1 else 1) for k, (v, f, u) in L0.items()}; top_ = sum(agr[k] * kac(k) for k in L0)
    for k, (v0, f0, u0) in L0.items():
        h = max(10, payda * agr[k] / top_); v, f = topla(v0, f0, 3); boy_ = np.ptp(v, axis=0).max()
        for ufak in (.05, .1, .15, .2, .3, .4, .6, .8, 9):       # seçilmeyen ufak adalar düşer, kalan sadeleşir
            g = f
            if ADA:
                a = geo_ada(v, g); lo, hi = ada_kutu(v, g, a); b_ = (hi - lo).max(1); b = (b_ >= min(ufak * boy_, b_.max()))[a]; g = g[b]
            w, g = azalt(v, g, h)
            if len(g) <= h * 1.04 + 2: break
        w, g = dikis(w, g) if ay[k] else (w, g); L1[k] = w, g, uv_tasi(v0, f0, u0, w, g)
    yuz = lambda k, t: (kp == k) & (kt == t)
    kuk = {}
    def kur(kip):
        boz = (lambda v, k: yikik(yukseklik(v, k)) if kip == '_E' else yukseklik(v, k)) if kip else (lambda v, k: v); r = {}
        for lod in (0, 1):
            for k in D:
                if lod and k not in L1: continue
                v, f, u = L1[k] if lod else (V1, F1[yuz(k, 0)], UV[yuz(k, 0)]); g, i = np.unique(f, return_inverse=True); v = boz(v[g], k); q = r[C['parca'][k].get('mesh', 'GOVDE'), lod, k] = parca(v, i.reshape(-1, 3), u, ay[k])
                if yuz(k, 4).any(): T.ekle(q, parca(V1, F1[yuz(k, 4)], UV[yuz(k, 4)], True))
            for k, p in C['parca'].items():                      # aynı tekerlek: geometri ve doku paylaşılır, başka kemiğe konur (karşı yanda Z çevresinde döner)
                if 'kopya' in p:
                    a, b = p['kopya'], C['parca'][p['kopya']]; q = r[b['mesh'], lod, a]; c0, c1 = yer[b['kemik']], yer[p['kemik']]; s = -1 if c0[1] * c1[1] < 0 else 1; y = Parca(); y.v = [((v[0] - c0[0]) * s + c1[0], (v[1] - c0[1]) * s + c1[1], v[2] - c0[2] + c1[2]) for v in q.v]; y.f = list(q.f); y.uv = list(q.uv); r[p['mesh'], lod, k] = y
            if 'tekerlek' in C and not (lod and C['tekerlek'].get('uzakta_yok', False)):
                w = C['tekerlek']; m = V1[F1[yuz('tekerlek', 2)]]; um = UV[yuz('tekerlek', 2)]; x0, z0, r0 = w['liste'][w['pisir']]; q = r['GOVDE', lod, 'govde']
                for x, z, rr in w['liste']:
                    for s in (1, -1):
                        for c, uu in zip(m, um): t = [((a - x0) * rr / r0 + x, s * y, (b - z0) * rr / r0 + z) for a, y, b in c]; uu = [tuple(z_) for z_ in uu]; b = len(q.v); q.v += t[::s]; q.f.append((b, b + 1, b + 2)); q.uv.append(uu[::s])
            hc = {}
            for i, (k, iki_yan) in enumerate(TK):
                if lod and k not in L1: continue
                s = np.flatnonzero(kt == 1)[2 * i:2 * i + 2]; T.ekle(hc.setdefault(k, Parca()), parca(V1, F1[s], UV[s], iki_yan))
            for i, (k, p) in enumerate(hc.items()): r[f'HOUSECOLOR{lod}{i + 1}', lod, k] = p
            if 'palet' in C:
                for s, h in ((1, 'L'), (-1, 'R')): r[f'TREADS{h}{lod}1', lod, 'palet'] = palet(s, lod == 1)
        return r
    kem = [(k, tuple(v[:3]), *v[3:]) for k, v in C['kemik'].items()]; yer = {k[0]: np.array(k[1]) for k in kem}
    for kip in ('', '_D', '_E') if C.get('enkaz_var') == 'bina' else ('', '_D'):
        r = kur(kip); r = r if C['butce'].get('lod', True) else {q: p for q, p in r.items() if not q[1]}; ku = O.Kurucu(AD + kip, AD + kip, kem); kol = bpy.data.collections.new('LOD1') if any(q[1] for q in r) else None; kol and bpy.context.scene.collection.children.link(kol); nor = {}; top = [0, 0]
        for (m, lod, k), p in r.items():
            kb = C['parca'].get(k, {}).get('kemik'); kaynat(p); ad = m if not lod or m[:4] in ('HOUS', 'TREA') else m[:12] + 'X1'
            if kb: p.kaydir(-yer[kb])
            fx = 'FX' in m; o = A.nesne(ad, p, ku.palet if k == 'palet' else ku.ates if fx else ku.mat); o.data.casts_shadow = not fx; nor[ad] = np.array(p.v), np.array(p.no); top[lod] += len(p.f)
            if kb: A.bagla(o, ku.rig, kb)
            if lod: o['lod'] = 1; bpy.context.scene.collection.objects.unlink(o); kol.objects.link(o)
        if len(alev):
            am_ = alev_mesh(*ab, [UV[alev[0]][0], UV[alev[0]][1], UV[alev[0]][2], UV[alev[1]][2]]); o = A.nesne('TURRETFX01', am_, ku.ates); o.data.casts_shadow = False; A.bagla(o, ku.rig, 'TURRETFX01'); top[0] += sum(len(f) - 2 for f in am_.f)
        kuk[kip] = top; A.BUTCE[AD] = A.BUTCE[AD.partition('_')[0]] = (sum(top), sum(top), C.get('mesh_siniri', 30)); ku.ucgen = sum(top); canlandir(ku); ku.yaz('HAM' if 'canlandirma' in C else 'HM'); normal_yaz(os.path.join(A.CIKTI, 'Art', 'W3D', AD + kip + '.w3d'), nor, [C['butce'].get('uzak_ekran', .005)]); print(AD + kip, 'LOD0', top[0], 'LOD1', top[1])
    if C.get('enkaz_var', True) is True: enkaz(kur('_D'), kem, yer)


def alev_mesh(uz, r, k, kac=3):
    """Çapraz namlu alevi (ortak.alev_mesh düzeni); k: karonun dört köşesi (kök alt, uç alt, uç üst, kök üst)."""
    p = Parca()
    for i in range(kac):
        a = math.pi * i / kac; u = np.array((0, math.cos(a), math.sin(a))) * r; d = np.array((uz, 0, 0)); q = [tuple(c) for c in (-u, d - u, d + u, u)]; w = [tuple(c) for c in k]
        for q, w in ((q, w), (q[::-1], w[::-1])): b = len(p.v); p.v += q; p.f.append((b, b + 1, b + 2, b + 3)); p.uv.append(w)
    return p


def canlandir(k):
    """[canlandirma] kare = son kare; kemik = [eksen, 0. kare derecesi, son kare derecesi]; yumuşak giriş-çıkış."""
    c = C.get('canlandirma')
    if not c: return
    n = bpy.context.scene.frame_end = c['kare']
    for ad, (e, a0, a1) in c['kemik'].items():
        b = k.rig.pose.bones[ad]; b.rotation_mode = 'QUATERNION'; e = {'X': (1, 0, 0), 'Y': (0, 1, 0), 'Z': (0, 0, 1)}[e]
        for i in range(n + 1): t = i / n; t = t if c.get('duz') else t * t * (3 - 2 * t); a = math.radians(a0 + (a1 - a0) * t) / 2; b.rotation_quaternion = (math.cos(a), *(math.sin(a) * q for q in e)); b.keyframe_insert('rotation_quaternion', frame=i)
    k.rig.animation_data.action.name = k.ad


def enkaz(r, kem, yer):
    """Yanmış enkaz: LOD1 parçaları, taret kaymış, namlu düşmüş; bir palet kopuk (eski NWRailgun_E düzeni: GOVDE + TREADSL01)."""
    e = C.get('enkaz', {}); g = Parca(); ku_ = {}
    for (m, lod, k), p in r.items():
        if lod != 1 or k == 'palet' or 'FX' in m: continue
        ku_.setdefault(k, []).append(p)
    for k, L in ku_.items():
        kb = C['parca'].get(k, {}).get('kemik'); M = T.Matrix.Identity(4)
        if kb and (kb.startswith('TURRET') or kb.startswith('BARREL')):
            M = T.don('Z', e.get('donus', 22), yer['TURRET'], (-.8, 1.0, -.15)) @ T.don('X', e.get('yatis', 6), yer['TURRET']) if 'TURRET' in yer else M
            if 'mil' in C['parca'][k]: M = M @ T.don('Y', e.get('egik', 7), C['parca'][k]['mil'])
        for p in L: T.ekle(g, p, M)
    kaynat(g); k = O.Kurucu(AD + '_E', AD + '_E', [('SMOKE01', (0, 0, yer['SMOKE01'][2])), ('SMOKE02', (-7, 2, yer['SMOKE01'][2]))]); nor = {'GOVDE': (np.array(g.v), np.array(g.no))}; A.nesne('GOVDE', g, k.mat); n = len(g.f)
    if 'palet' in C: q = kaynat(palet(1, True)); A.nesne('TREADSL01', q, k.palet); nor['TREADSL01'] = np.array(q.v), np.array(q.no); n += len(q.f)
    A.BUTCE[AD] = (n, n, 4); k.ucgen = n; k.yaz(); normal_yaz(os.path.join(A.CIKTI, 'Art', 'W3D', AD + '_E.w3d'), nor, [])


if __name__ == '__main__':
    ana()
