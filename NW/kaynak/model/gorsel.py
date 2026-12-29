# Taraf görseli ve düğme resimleri: yalnız kendi modellerimizin (kaynak/*.blend) küçük Blender render'ı.
# Kişi, bayrak, marka yok. Lisans: GPL-3.0-or-later. Yazar: Delidumrul.   Kullanım: python -I gorsel.py <çıktı klasörü>
import math, os, sys, tempfile
import bpy
from mathutils import Matrix, Vector
from PIL import Image

CIKTI = os.path.abspath(sys.argv[1]); DOKU = os.path.join(CIKTI, 'Art', 'Textures'); GECICI = tempfile.mkdtemp()
GIZLI = ('TURRETUP01', 'HOUSECOLOR03', 'MUZZLEFX01', 'MUZZLEFXUP01')
RENK = (.72, .012, .02, 1)                                     # PreferredColor 227,10,23 (doğrusal)


def model(ad):
    """blend → [(mesh, dünya matrisi)]; takım parçaları boyanmış malzemeyle."""
    with bpy.data.libraries.load(os.path.join(CIKTI, 'kaynak', ad + '.blend')) as (k, h):
        h.objects = list(k.objects)
    kol = bpy.data.collections.new(ad); bpy.context.scene.collection.children.link(kol)
    for o in h.objects:
        kol.objects.link(o)
    bpy.context.view_layer.update()
    out = []
    for o in h.objects:
        if o.type != 'MESH' or o.name.split('.')[0] in GIZLI:
            continue
        me = o.data.copy(); m = me.materials[0].copy(); n, l = m.node_tree.nodes, m.node_tree.links
        b = n['Principled BSDF']; b.inputs['Roughness'].default_value = .7; b.inputs['Specular IOR Level'].default_value = .25
        t = next(x for x in n if x.type == 'TEX_IMAGE')
        if o.name.startswith('HOUSECOLOR'):
            c = n.new('ShaderNodeMix'); c.data_type = 'RGBA'; c.blend_type = 'MULTIPLY'; c.inputs[0].default_value = 1; c.inputs[7].default_value = RENK
            l.new(t.outputs[0], c.inputs[6]); l.new(c.outputs[2], b.inputs['Base Color'])
        me.materials[0] = m; out.append((me, o.matrix_world.copy()))
    bpy.context.scene.collection.children.unlink(kol)
    return out


def koy(parcalar, x, y, aci, z=0):
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(aci), 4, 'Z')
    for me, w in parcalar:
        o = bpy.data.objects.new('p', me); o.matrix_world = m @ w; SAHNE.objects.link(o)


def duz(ad, renk, puruz=0):
    m = bpy.data.materials.new(ad); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .1; b.inputs['Base Color'].default_value = (*renk, 1)
    if puruz:
        g = n.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value = puruz; g.inputs['Detail'].default_value = 8
        k = n.new('ShaderNodeTexCoord'); l.new(k.outputs['Object'], g.inputs['Vector'])
        c = n.new('ShaderNodeMix'); c.data_type = 'RGBA'; c.inputs[6].default_value = (*[v * .55 for v in renk], 1); c.inputs[7].default_value = (*[v * 1.45 for v in renk], 1)
        l.new(g.outputs[0], c.inputs[0]); l.new(c.outputs[2], b.inputs['Base Color'])
    return m


def sahne(gunes, gunes_rengi, guc):
    global SAHNE
    SAHNE = bpy.data.collections.new('s'); bpy.context.scene.collection.children.link(SAHNE)
    g = bpy.data.objects.new('g', bpy.data.lights.new('g', 'SUN')); g.data.energy, g.data.color, g.data.angle = guc, gunes_rengi, .02
    g.rotation_euler = [math.radians(q) for q in gunes]; SAHNE.objects.link(g)
    me = bpy.data.meshes.new('yer'); me.from_pydata([(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [], [(0, 1, 2, 3)]); me.materials.append(YER)
    SAHNE.objects.link(bpy.data.objects.new('yer', me))


def tepeler(uzak, yuk, mat, faz):
    n = 90; v = []
    for i in range(n + 1):
        a = math.radians(70 + 220 * i / n); h = yuk * (1 + .45 * math.sin(i * .37 + faz) + .3 * math.sin(i * .91 + 2 * faz) + .12 * math.sin(i * 2.3 + faz))
        v += [(uzak * math.cos(a), uzak * math.sin(a), -5), (uzak * 1.15 * math.cos(a), uzak * 1.15 * math.sin(a), h)]
    me = bpy.data.meshes.new('t'); me.from_pydata(v, [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]); me.materials.append(mat)
    SAHNE.objects.link(bpy.data.objects.new('t', me))


def cek(goz, hedef, mm, w, h, ornek, ad):
    sc = bpy.context.scene
    k = bpy.data.objects.new('k', bpy.data.cameras.new('k')); k.data.lens, k.data.clip_end = mm, 9000; SAHNE.objects.link(k); sc.camera = k
    k.location = goz; k.rotation_euler = (Vector(hedef) - Vector(goz)).to_track_quat('-Z', 'Y').to_euler()
    sc.cycles.samples = ornek; sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = os.path.join(GECICI, ad + '.png'); bpy.ops.render.render(write_still=True)
    r = Image.open(sc.render.filepath).convert('RGB')
    bpy.context.scene.collection.children.unlink(SAHNE)
    return r


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links      # gökyüzü: dikey geçiş
kr = n.new('ShaderNodeTexCoord'); ay = n.new('ShaderNodeSeparateXYZ'); ra = n.new('ShaderNodeValToRGB')
l.new(kr.outputs['Generated'], ay.inputs[0]); l.new(ay.outputs[2], ra.inputs[0]); l.new(ra.outputs[0], n['Background'].inputs[0])
e = ra.color_ramp.elements; e[0].position, e[0].color = 0, (.86, .56, .34, 1); e[1].position, e[1].color = .5, (.10, .20, .40, 1)
q = e.new(.12); q.color = (.62, .54, .50, 1)
n['Background'].inputs[1].default_value = .8
YER = duz('yer', (.24, .18, .10), .05)
arge, mrap = model('NWArGe'), model('NWMrap')

# --- taraf görseli: 5:4; seçim ekranı ortadaki kareyi keser, özne orada
sahne((62, 0, 62), (1, .82, .62), 4.6)
tepeler(1500, 120, duz('t1', (.20, .17, .16)), .4); tepeler(900, 42, duz('t2', (.16, .13, .085)), 2.1)
koy(arge, -92, 4, 8)
koy(mrap, 22, -6, -4); koy(mrap, -12, 24, 4); koy(mrap, -14, -32, -10)
ordu = cek((78, -23, 16), (-22, -1, 11.5), 41, 1020, 816, 40, 'ordu').resize((510, 408), Image.LANCZOS)
t = Image.new('RGB', (512, 512)); t.paste(ordu, (0, 0)); t.save(os.path.join(DOKU, 'NWTurkiyeOrdu.tga')); ordu.save(os.path.join(GECICI, 'o.png'))

# --- düğmeler: 5:4 (EA _L 120x96, düğme 60x48)
t = Image.new('RGB', (512, 256))
for i, (parca, goz, hedef, mm) in enumerate(((arge, (190, -150, 120), (0, -2, 11), 74), (mrap, (46, -33, 24), (0.5, 0, 7.2), 58))):
    sahne((48, 0, 25), (1, .93, .82), 4.2); koy(parca, 0, 0, 0)
    r = cek(goz, hedef, mm, 400, 320, 32, f'd{i}')
    t.paste(r.resize((200, 160), Image.LANCZOS), (i * 202, 0)); t.paste(r.resize((100, 80), Image.LANCZOS), (404, i * 82))
t.save(os.path.join(DOKU, 'NWTurkiyeDugme.tga'))
