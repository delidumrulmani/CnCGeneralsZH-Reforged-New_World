# Dışa aktarılmış .w3d'leri geri okuyup yan yana çizer (oyun kamerası + yakın plan). Lisans: GPL-3.0-or-later.
# python -I bak.py <eklenti> <çıktı.png> <etiket=w3d:doku klasörü[:lod][:yunuslama derecesi]> ...      Arka yüzler motordaki gibi görünmez.
import importlib, math, os, sys, types, bpy
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw
EK, CIK = map(os.path.abspath, sys.argv[1:3]); KIP = os.environ.get('NW_BAK', '')
for ad in ('bl_ext', 'bl_ext.nw'): sys.modules[ad] = types.ModuleType(ad); sys.modules[ad].__path__ = []
sys.modules['bl_ext.nw'].__path__ = [EK]


def mat(yol, takim):
    m = bpy.data.materials.new('o'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); d = n.new('ShaderNodeBsdfDiffuse'); t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(yol, check_existing=True); c = n.new('ShaderNodeMix'); c.data_type = 'RGBA'; c.blend_type = 'MULTIPLY'; c.inputs[0].default_value = 1; c.inputs[7].default_value = (.05, .16, .75, 1) if takim else (1, 1, 1, 1)
    g, s, x, o = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeBsdfTransparent'), n.new('ShaderNodeMixShader'), n.new('ShaderNodeOutputMaterial'); l.new(t.outputs[0], c.inputs[6]); l.new(c.outputs[2], d.inputs[0]); p = n.new('ShaderNodeLightPath'); q = n.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; l.new(g.outputs['Backfacing'], q.inputs[0]); l.new(p.outputs['Is Camera Ray'], q.inputs[1]); l.new(q.outputs[0], x.inputs[0]); l.new(d.outputs[0], x.inputs[1]); l.new(s.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); return m


def sahne(w3d, doku, lod, egim):
    bpy.ops.wm.read_factory_settings(use_empty=True); hasattr(bpy.types.Material, 'material_type') or importlib.import_module('bl_ext.nw.io_mesh_w3d').register(); bpy.ops.import_mesh.westwood_w3d(filepath=os.path.abspath(w3d)); sc = bpy.context.scene; uc = 0; ad0 = os.path.splitext(os.path.basename(w3d))[0]
    for o in list(bpy.data.objects):
        if o.type != 'MESH': continue
        ad = o.name.upper().split('.')[-1]; ilk = ad.startswith(('HOUSECOLOR1', 'TREADSL1', 'TREADSR1')) or ad.endswith('X1'); o.hide_render = ad.startswith(('TURRETFX', 'BURNERFX', 'MUZZLEFX')) or (ilk != bool(lod))
        d = next((t.image.name for q in o.data.materials for t in q.node_tree.nodes if t.type == 'TEX_IMAGE' and t.image), ad0 + '.tga'); o.data.materials.clear(); yol = os.path.join(doku, ad0 + '.tga'); o.data.materials.append(mat(yol, ad.startswith('HOUSECOLOR'))); uc += 0 if o.hide_render else len(o.data.polygons)
    if egim:
        for r in bpy.data.objects:
            if r.type == 'ARMATURE' and 'TURRETEL' in r.pose.bones: b = r.pose.bones['TURRETEL']; b.rotation_mode = 'XYZ'; b.rotation_euler = (0, -math.radians(egim), 0)
    me = bpy.data.meshes.new('yer'); me.from_pydata([(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [], [(0, 1, 2, 3)]); y = bpy.data.objects.new('yer', me); m = bpy.data.materials.new('y'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.27, .22, .14, 1); me.materials.append(m); sc.collection.objects.link(y)
    g = bpy.data.objects.new('g', bpy.data.lights.new('g', 'SUN')); g.data.energy = 3.4; g.data.angle = .01; g.rotation_euler = (math.radians(40), 0, math.radians(25)); sc.collection.objects.link(g); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .8, .9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    k = bpy.data.objects.new('k', bpy.data.cameras.new('k')); k.data.clip_end = 3000; sc.collection.objects.link(k); sc.camera = k; sc.render.engine = 'CYCLES'; sc.cycles.samples = 10; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Standard'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; return sc, k, uc


def cek(sc, k, yon, uzak, mm, hedef, boy, buyut=1):
    h = Vector(hedef); k.location = h + Vector(yon).normalized() * uzak; k.rotation_euler = (h - k.location).to_track_quat('-Z', 'Y').to_euler(); k.data.lens = mm; sc.render.resolution_x, sc.render.resolution_y = boy; sc.render.filepath = CIK + '.g.png'; bpy.ops.render.render(write_still=True); r = Image.open(sc.render.filepath).convert('RGB').copy(); os.remove(sc.render.filepath); return r.resize((boy[0] * buyut, boy[1] * buyut), 0) if buyut > 1 else r


a = lambda az, el: (math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)))
#            yön, uzaklık, mm, hedef, boy, büyütme.  İlk sıra: oyun ölçeği (2560x1440'ta 45°, kamera ~430 birim → ~6,5 px/birim), 3 kat büyütülmüş
BAKIS = [(a(-50, 45), 430, 411, (0, 0, 5), (240, 190), 2), (a(-50, 40), 95, 62, (1, 0, 5.5), (480, 380), 1), (a(130, 40), 95, 62, (0, 0, 5.5), (480, 380), 1)]
if KIP == 'tam': BAKIS += [(a(-90, 6), 95, 58, (2, 0, 6), (480, 380), 1), (a(4, 14), 95, 80, (0, 0, 6), (480, 380), 1), (a(-90, 89.5), 95, 58, (2, 0, 5), (480, 380), 1)]
S = []
for s in sys.argv[3:]:
    et, r = s.split('=', 1); p = r.split(':'); sc, k, uc = sahne(p[0], p[1], int(p[2]) if len(p) > 2 else 0, float(p[3]) if len(p) > 3 else 0); L = []; f = max(1, max((o.matrix_world @ Vector(c)).length for o in sc.objects if o.type == 'MESH' and o.name != 'yer' and not o.hide_render for c in o.bound_box) / 24)     # büyük birimde kamera uzaklaşır
    for b in BAKIS: y, uz, mm, h, boy, bu = b; im = cek(sc, k, y, uz * f, mm, h, boy, 1).resize((480, 380), 0) if bu == 1 else cek(sc, k, y, uz, mm / f, h, (round(boy[0] * f), round(boy[1] * f)), 1).resize((480, 380), 0 if f == 1 else 1); ImageDraw.Draw(im).text((8, 6), f'{et}  ({uc} ucgen)' + ('  oyun olcegi x3' if b[5] > 1 else ''), fill=(255, 255, 255), font_size=20); L.append(im)
    S.append(L)
W, H = S[0][0].size
if len(S) == 1: n = 3; T_ = Image.new('RGB', (W * n, H * math.ceil(len(S[0]) / n))); [T_.paste(im, (i % n * W, i // n * H)) for i, im in enumerate(S[0])]
else: T_ = Image.new('RGB', (W * len(S), H * len(S[0]))); [T_.paste(im, (i * W, j * H)) for i, L in enumerate(S) for j, im in enumerate(L)]
T_.save(CIK)
