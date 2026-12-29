# Bir .w3d'yi eklentiden bağımsız geri okur ve denetler; istenirse eklentiyle geri alıp önizleme çizer.
# python -I dogrula.py <w3d> <doku klasörü> [<eklenti klasörü> <onizleme.png> [gizlenecek mesh adları, virgüllü [arka]]]
import math, os, struct, sys
KAP = {0x0, 0x2A, 0x2B, 0x30, 0x31, 0x38, 0x48, 0x100, 0x200, 0x700, 0x702}
yol, doku = sys.argv[1:3]
veri = open(yol, 'rb').read()
hata = []
def denet(k, m):
    if not k: hata.append(m)
def parcala(b):
    i = 0
    while i < len(b):
        t, n = struct.unpack_from('<II', b, i); alt = bool(n >> 31); n &= 0x7fffffff
        denet(i + 8 + n <= len(b), f'parça taşması {t:#x}')
        yield t, alt, b[i + 8:i + 8 + n]; i += 8 + n
s = lambda b: b.split(b'\0')[0].decode('ascii')
turler, meshler, pivotlar, alt_nesne, anim = set(), {}, [], [], {}
def gez(b, ust=''):
    for t, alt, g in parcala(b):
        turler.add(t)
        denet(alt == (t in KAP), f'{t:#x} alt-parça bayrağı {alt}')
        if alt: gez(g)
gez(veri)
for t, _, g in parcala(veri):
    if t == 0x0:
        m = {}
        for t2, _, h in parcala(g):
            if t2 == 0x1F:
                _, ozn = struct.unpack_from('<II', h); m['ozn'] = ozn; m['ad'] = s(h[8:24]); m['kap'] = s(h[24:40])
                m['ucgen'], m['kose'] = struct.unpack_from('<II', h, 40)
            elif t2 == 0x2: m['v'] = list(struct.iter_unpack('<3f', h))
            elif t2 == 0x3: m['n'] = list(struct.iter_unpack('<3f', h))
            elif t2 == 0x20: m['t'] = [struct.unpack_from('<3I', h, i) for i in range(0, len(h), 32)]
            elif t2 == 0x30: m['doku'] = [s(z) for _, _, y in parcala(h) for q, _, z in parcala(y) if q == 0x32]
            elif t2 == 0x29: m['golge'] = list(h)
            elif t2 == 0x38:
                for t3, _, y in parcala(h):
                    if t3 == 0x48: m['uv'] = [c for q, _, z in parcala(y) if q == 0x4A for c in struct.iter_unpack('<2f', z)]
        meshler[f"{m['kap']}.{m['ad']}".upper()] = m
    elif t == 0x100:
        for t2, _, h in parcala(g):
            if t2 == 0x101: agac = s(h[4:20])
            if t2 == 0x102: pivotlar = [(s(h[i:i + 16]), struct.unpack_from('<I3f3f4f', h, i + 16)) for i in range(0, len(h), 60)]
    elif t == 0x700:
        for t2, _, h in parcala(g):
            if t2 == 0x701: hlod = (struct.unpack_from('<I', h, 4)[0], s(h[8:24]), s(h[24:40]))
            if t2 == 0x702: alt_nesne += [(struct.unpack_from('<I', z)[0], s(z[4:36])) for q, _, z in parcala(h) if q == 0x704]
    elif t == 0x200:
        for t2, _, h in parcala(g):
            if t2 == 0x201: anim = {'ad': s(h[4:20]), 'agac': s(h[20:36]), 'kare_fps': struct.unpack_from('<II', h, 36)}
            if t2 == 0x202:
                a, z, n, tip, piv, _ = struct.unpack_from('<6H', h); anim['kanal'] = (a, z, n, tip, pivotlar[piv][0])
                q = list(struct.iter_unpack('<4f', h[12:12 + 16 * (z - a + 1)]))
                denet(len(q) == z - a + 1 and all(abs(math.dist(x, (0,) * 4) - 1) < 1e-3 for x in q), 'birim olmayan dördey')
                denet(all(sum(x * y for x, y in zip(q[i], q[i + 1])) > .7072 for i in range(len(q) - 1)), 'dönüş sıçraması')
print('parça türleri:', ' '.join(f'{t:#x}' for t in sorted(turler)))
print('hiyerarşi', agac, '| HLOD (lod, ad, ağaç)', hlod, '| animasyon', anim)
for i, (ad, p) in enumerate(pivotlar): print(f'  pivot {i} {ad:<14} üst={p[0] if p[0] < 2**31 else -1} yer=({p[1]:.1f}, {p[2]:.1f}, {p[3]:.1f})')
denet(hlod[2].upper() == agac.upper(), 'HLOD ağacı uyuşmuyor')
top = 0
for ad, m in meshler.items():
    denet(len(m['v']) == m['kose'] == len(m['n']) == len(m['uv']) and len(m['t']) == m['ucgen'], f'{ad} sayılar')
    denet(max(max(t) for t in m['t']) < m['kose'], f'{ad} dizin')
    denet('TREADS' in ad or all(-1e-4 <= c <= 1.0001 for q in m['uv'] for c in q), f'{ad} uv aralık dışı')
    denet(all(any(t == a for t in os.listdir(doku)) for a in m['doku']), f'{ad} doku dosyası yok')
    bozuk = ters = 0
    for t in m['t']:
        a, b, c = (m['v'][i] for i in t); u = [b[k] - a[k] for k in range(3)]; w = [c[k] - a[k] for k in range(3)]
        x = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        if math.dist(x, (0, 0, 0)) < 1e-4: bozuk += 1
        elif sum(x[k] * sum(m['n'][i][k] for i in t) for k in range(3)) < 0: ters += 1
    denet(not bozuk and not ters, f'{ad} bozuk={bozuk} ters={ters}')
    kemik = [pivotlar[i][0] for i, n in alt_nesne if n.upper() == ad]; denet(len(kemik) == 1, f'{ad} HLOD bağı')
    top += m['ucgen']
    print(f"  mesh {ad:<20} üçgen={m['ucgen']:<5} köşe={m['kose']:<5} doku={m['doku']} pivot={kemik} özn={m['ozn']:#x} shader={m['golge'][:9]}")
denet(len(alt_nesne) == len(meshler), 'HLOD alt nesne sayısı')
print('toplam üçgen', top, '| bayt', len(veri)); print('HATA: ' + '; '.join(hata) if hata else 'DENETİM TEMİZ')

if len(sys.argv) > 4:
    import importlib, types, bpy
    from mathutils import Vector
    for ad in ('bl_ext', 'bl_ext.nw'):
        sys.modules[ad] = types.ModuleType(ad); sys.modules[ad].__path__ = []
    sys.modules['bl_ext.nw'].__path__ = [os.path.abspath(sys.argv[3])]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    importlib.import_module('bl_ext.nw.io_mesh_w3d').register()
    bpy.ops.import_mesh.westwood_w3d(filepath=os.path.abspath(yol))
    resim = bpy.data.images.load(os.path.abspath(os.path.join(doku, next(iter(meshler.values()))['doku'][0])))
    def mat(takim):                                            # arka yüz = mor: ters yüz hemen görünür
        m = bpy.data.materials.new('o'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']
        b.inputs['Roughness'].default_value = .85
        t = n.new('ShaderNodeTexImage'); t.image = resim
        c = n.new('ShaderNodeMix'); c.data_type = 'RGBA'; c.blend_type = 'MULTIPLY'; c.inputs[0].default_value = 1
        c.inputs[7].default_value = (.75, .02, .02, 1) if takim else (1, 1, 1, 1)
        g = n.new('ShaderNodeNewGeometry'); a = n.new('ShaderNodeMix'); a.data_type = 'RGBA'; a.inputs[7].default_value = (1, 0, 1, 1)
        l.new(t.outputs[0], c.inputs[6]); l.new(c.outputs[2], a.inputs[6]); l.new(g.outputs['Backfacing'], a.inputs[0]); l.new(c.outputs[2], b.inputs['Base Color'])   # arka yüz motordaki gibi görünmez
        sd = n.new('ShaderNodeBsdfTransparent'); mx = n.new('ShaderNodeMixShader'); l.new(g.outputs['Backfacing'], mx.inputs[0]); l.new(b.outputs[0], mx.inputs[1]); l.new(sd.outputs[0], mx.inputs[2])
        l.new(mx.outputs[0], n['Material Output'].inputs['Surface'])
        return m
    sc = bpy.context.scene
    for o in list(sc.objects):
        if o.type == 'MESH':
            o.data.materials.clear(); o.data.materials.append(mat(o.name.upper().startswith('HOUSECOLOR')))
            print('  geri alınan', o.name, len(o.data.polygons))
            o.hide_render = len(sys.argv) > 5 and o.name.upper() in sys.argv[5].upper().split(',')
    sc.frame_set(20)
    me = bpy.data.meshes.new('yer'); me.from_pydata([(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [], [(0, 1, 2, 3)])
    y = bpy.data.objects.new('yer', me); ym = bpy.data.materials.new('y'); ym.use_nodes = True
    ym.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.23, .2, .13, 1); me.materials.append(ym); sc.collection.objects.link(y)
    k = bpy.data.objects.new('k', bpy.data.cameras.new('k')); k.data.clip_end = 3000; sc.collection.objects.link(k); sc.camera = k
    g = bpy.data.objects.new('g', bpy.data.lights.new('g', 'SUN')); g.data.energy = 3.2; g.rotation_euler = (math.radians(42), 0, math.radians(20)); sc.collection.objects.link(g)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .7, .85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 10; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Standard'
    from PIL import Image
    n = [(o.matrix_world @ Vector(c)).length for o in sc.objects if o.type == 'MESH' and o.name != 'yer' and not o.hide_render for c in o.bound_box]
    olc = max(n) / 42; Z = float(sys.argv[6]) if len(sys.argv) > 6 else 6
    BAK = [((70, -52, 44), 50), ((-66, 60, 34), 50), ((4, -92, 8), 50), ((92, 4, 9), 70), ((0.1, 0, 100), 50), ((-150, -190, 260), 50)]
    pano = Image.new('RGB', (1440, 760))
    for i, (g_, mm) in enumerate(BAK):
        k.data.lens = mm; h = Vector((0, 0, Z)); k.location = Vector(g_) * olc + h * (g_[2] < 20); k.rotation_euler = (h - k.location).to_track_quat('-Z', 'Y').to_euler()
        if i == 4: k.rotation_euler = (0, 0, 0)
        sc.render.resolution_x, sc.render.resolution_y = 480, 380; sc.render.filepath = os.path.abspath(sys.argv[4]) + f'.{i}.png'; bpy.ops.render.render(write_still=True)
        pano.paste(Image.open(sc.render.filepath).convert('RGB'), (i % 3 * 480, i // 3 * 380)); os.remove(sc.render.filepath)
    pano.save(sys.argv[4])
sys.exit(bool(hata))
