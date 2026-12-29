# Birim portresi (200x160) ve düğmesi (100x80), 5:4; yalnız kendi modellerimizin render'ı. Kişi, bayrak, marka yok. Lisans: GPL-3.0-or-later.
# Kullanım: python -I gorsel.py <çıktı klasörü> <model> [<model> ...]
import math, os, sys, tempfile
import bpy
from mathutils import Matrix, Vector
from PIL import Image, ImageEnhance, ImageFilter
CIKTI = os.path.abspath(sys.argv[1]); DOKU = os.path.join(CIKTI, 'Art', 'Textures'); GECICI = tempfile.mkdtemp()
RENK = (.72, .012, .02, 1)
#        göz, hedef, mm, yükseklik, yunuslama/yatış (derece), gizli
AYAR = {'NWF16': ((58, -40, 30), (-.5, 0, 5.8), 84, 40, (-6, 20), ('BURNERFX01', 'LANDINGGEAR')),
        'NWTank': ((46, -34, 21), (4.0, -1.0, 5.6), 58, 0, (0, 0), ('TURRETFX01',)),
        'NWApache': ((56, -44, 20), (0, -1, 8.6), 56, 40, (5, 10), ('TURRETFX01',)),
        'NWCobra': ((54, -44, 20), (0, -1, 8.6), 58, 40, (5, 10), ('TURRETFX01',)),
        'NWTB2': ((40, -34, 20), (-.6, 0, 5.0), 74, 40, (-5, 16), ('LANDINGGEAR',)),
        'NWKizilelma': ((56, -40, 30), (0, 0, 5.6), 80, 40, (-7, 20), ('BURNERFX01', 'LANDINGGEAR')),
        'NWFirtina': ((46, -36, 20), (4.6, -1.0, 6.6), 52, 0, (0, 0), ('TURRETFX01',)),
        'NWKasirga': ((48, -38, 22), (.6, 0, 6.6), 62, 0, (0, 0), ()),
        'NWM60T': ((46, -34, 21), (4.6, -1.0, 6.0), 56, 0, (0, 0), ('TURRETFX01',)),
        'NWKorkut': ((44, -36, 20), (2.4, -.6, 7.6), 60, 0, (0, 0), ('MUZZLEFX01', 'MUZZLEFX02')),
        'NWKaplan': ((44, -36, 22), (.4, 0, 6.6), 66, 0, (0, 0), ()),
        'NWCobra2': ((42, -36, 18), (.6, 0, 7.8), 66, 0, (0, 0), ('MUZZLEFX01',)),
        'NWAmbulans': ((42, -36, 18), (.6, 0, 7.2), 66, 0, (0, 0), ()),
        'NWAtak': ((54, -44, 20), (0, -1, 8.6), 58, 40, (5, 10), ('TURRETFX01',)),
        'NWAkinci': ((66, -50, 34), (0, 0, 7.0), 62, 40, (-5, 14), ()),
        'NWTayfun': ((48, -38, 22), (.6, 0, 6.4), 62, 0, (0, 0), ()),
        'NWTayfunUs': ((150, -120, 96), (2, 0, 4), 52, 0, (0, 0), ())}


def malz(ad, renk):
    m = bpy.data.materials.new(ad); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*renk, 1); b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .1
    return m


for ad in sys.argv[2:]:
    goz, hedef, mm, yuk, (yun, yat), gizli = AYAR[ad]
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    with bpy.data.libraries.load(os.path.join(CIKTI, 'kaynak', ad + '.blend')) as (k, h): h.objects = list(k.objects)
    for o in h.objects: sc.collection.objects.link(o)
    sc.frame_set(3); bpy.context.view_layer.update()
    m0 = Matrix.Translation((0, 0, yuk)) @ Matrix.Rotation(math.radians(yun), 4, 'Y') @ Matrix.Rotation(math.radians(yat), 4, 'X')
    for o in h.objects:
        if o.type == 'ARMATURE': o.hide_render = True
        if o.type != 'MESH': continue
        if o.name.split('.')[0] in gizli: o.hide_render = True; continue
        m = o.data.materials[0].copy(); n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = .55; b.inputs['Specular IOR Level'].default_value = .3
        if o.name.startswith('HOUSECOLOR'):
            t = next(x for x in n if x.type == 'TEX_IMAGE'); c = n.new('ShaderNodeMix'); c.data_type = 'RGBA'; c.blend_type = 'MULTIPLY'; c.inputs[0].default_value = 1; c.inputs[7].default_value = RENK
            l.new(t.outputs[0], c.inputs[6]); l.new(c.outputs[2], b.inputs['Base Color'])
        p = bpy.data.objects.new('p', o.data.copy()); p.data.materials[0] = m; p.matrix_world = m0 @ o.matrix_world; sc.collection.objects.link(p); o.hide_render = True
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links
    kr, ay, ra = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeValToRGB'); l.new(kr.outputs['Generated'], ay.inputs[0]); l.new(ay.outputs[2], ra.inputs[0]); l.new(ra.outputs[0], n['Background'].inputs[0])
    e = ra.color_ramp.elements; ra.color_ramp.interpolation = 'EASE'
    if yuk: e[0].position, e[0].color, e[1].position, e[1].color = .25, (.30, .38, .46, 1), .62, (.50, .60, .70, 1)       # havada: alttaki pus
    else: e[0].position, e[0].color, e[1].position, e[1].color = 0, (.80, .56, .36, 1), .5, (.12, .22, .42, 1)
    n['Background'].inputs[1].default_value = .9
    if not yuk:
        me = bpy.data.meshes.new('yer'); me.from_pydata([(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [], [(0, 1, 2, 3)]); me.materials.append(malz('yer', (.25, .19, .11))); sc.collection.objects.link(bpy.data.objects.new('yer', me))
    g = bpy.data.objects.new('g', bpy.data.lights.new('g', 'SUN')); g.data.energy, g.data.color, g.data.angle = 4.6, (1, .93, .82), .02; g.rotation_euler = [math.radians(q) for q in (46, 0, 22)]; sc.collection.objects.link(g)
    k = bpy.data.objects.new('k', bpy.data.cameras.new('k')); k.data.lens, k.data.clip_end = mm, 9000; sc.collection.objects.link(k); sc.camera = k
    G, H = Vector(goz) + Vector((0, 0, yuk)), Vector(hedef) + Vector((0, 0, yuk)); k.location = G; k.rotation_euler = (H - G).to_track_quat('-Z', 'Y').to_euler()
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.view_settings.view_transform = 'Standard'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
    sc.render.resolution_x, sc.render.resolution_y = 400, 320; sc.render.filepath = os.path.join(GECICI, ad + '.png'); bpy.ops.render.render(write_still=True)
    r = ImageEnhance.Contrast(Image.open(sc.render.filepath).convert('RGB')).enhance(1.12); t = Image.new('RGB', (256, 256)); f = ImageFilter.UnsharpMask(1, 70, 0)
    t.paste(r.resize((200, 160), Image.LANCZOS).filter(f), (0, 0)); t.paste(r.resize((100, 80), Image.LANCZOS).filter(f), (0, 162)); t.save(os.path.join(DOKU, ad + 'Resim.tga')); t.save(os.path.join(CIKTI, '..', 'onizle', ad + 'Resim.png'))
