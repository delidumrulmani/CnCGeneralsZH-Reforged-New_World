"""Kareleri geri okuyup denetler:  python3 dogrula_kare.py <NW klasörü> [<önizleme klasörü>]
W3D ve DDS'yi üreticiden bağımsız çözer, KAMERA kemiğinden görülen görüntüyü 16:9, 4:3 ve 21:9 için hesaplar (oyunu çalıştırmaz),
haritaların betiklerini oynanış sırasıyla gezip her sözün hangi karede geçtiğini yazar. NW_KOD ister (harita/scriptdefs.py)."""
import math, os, re, struct, sys
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'harita'))
import kare_plani as kp
from mapfmt import read_map
KAP = {0x0, 0x2A, 0x2B, 0x30, 0x31, 0x38, 0x48, 0x100, 0x200, 0x700, 0x702}
s = lambda b: b.split(b'\0')[0].decode('ascii')
def parcala(b):
    i = 0
    while i < len(b):
        t, n = struct.unpack_from('<II', b, i); assert bool(n >> 31) == (t in KAP), hex(t); n &= 0x7fffffff; assert i + 8 + n <= len(b); yield t, b[i + 8:i + 8 + n]; i += 8 + n
def oku(yol):
    r = {'mesh': {}, 'alt': {}, 'kanal': {}}
    for t, g in parcala(open(yol, 'rb').read()):
        d = list(parcala(g))
        if t == 0x0:
            m = dict(d); h = m[0x1F]; ad = s(h[24:40]) + '.' + s(h[8:24]); u, v = struct.unpack_from('<II', h, 40); assert len(m[0x2]) == 12 * v and len(m[0x20]) == 32 * u
            tx = dict(parcala(dict(parcala(m[0x30]))[0x31])); uv = dict(parcala(dict(parcala(m[0x38]))[0x48]))[0x4A]
            r['mesh'][ad] = dict(v=np.frombuffer(m[0x2], '<f4').reshape(-1, 3), t=[struct.unpack_from('<3I', m[0x20], 32 * i) for i in range(u)], uv=np.frombuffer(uv, '<f4').reshape(-1, 2),
                                 doku=s(tx[0x32]), dozn=struct.unpack_from('<H', tx[0x33])[0], golge=m[0x29])
        elif t == 0x100: b = dict(d); r['ad'] = s(b[0x101][4:20]); r['pivot'] = [(s(b[0x102][i:i + 16]), *struct.unpack_from('<I3f', b[0x102], i + 16)) for i in range(0, len(b[0x102]), 60)]
        elif t == 0x200:
            for q, h in d:
                if q == 0x201: r['anim'] = (s(h[4:20]), s(h[20:36]), *struct.unpack_from('<II', h, 36))
                else: a, z, n, e, p, _ = struct.unpack_from('<6H', h); assert p == 2 and n == 1; r['kanal'][e] = np.frombuffer(h[12:], '<f4'); assert len(r['kanal'][e]) == z - a + 1 == r['anim'][2]
        elif t == 0x700:
            for q, h in parcala(dict(d)[0x702]):
                if q == 0x704: r['alt'][s(h[4:36])] = struct.unpack_from('<I', h)[0]
    return r
def goruntu(w, resim, en, boy, i):
    """motorun izdüşümü: yatay 50° (16:9'dan genişte dikey açı sabit), kamera -Z'ye bakar, +Y yukarı"""
    k = w['pivot'][2]; kam = np.array([w['kanal'][e][i] for e in range(3)]) + k[2:5]; oran = en / boy; tx = math.tan(math.radians(25)) * max(1, oran / (16 / 9)); ty = tx / oran
    X, Y = np.meshgrid((np.arange(en) + .5) / en * 2 - 1, 1 - (np.arange(boy) + .5) / boy * 2); g = np.full((boy, en, 3), 255, np.uint8); derin = np.full((boy, en), 1e9); g[...] = (255, 0, 255)
    for ad, m in w['mesh'].items():
        v = m['v'] + np.array(w['pivot'][w['alt'][ad]][2:5]); z = v[0, 2]; u = kam[2] - z; assert u > 10
        for t in m['t']: a, b, c = (v[j] for j in t); assert np.cross(b - a, c - a)[2] > 0, 'arka yüz'
        px, py = kam[0] + X * tx * u, kam[1] + Y * ty * u; ic = (px >= v[:, 0].min()) & (px <= v[:, 0].max()) & (py >= v[:, 1].min()) & (py <= v[:, 1].max()) & (u < derin)
        U = (px - v[0, 0]) / (v[2, 0] - v[0, 0]) * (m['uv'][2, 0] - m['uv'][0, 0]) + m['uv'][0, 0]; V = 1 - ((py - v[0, 1]) / (v[2, 1] - v[0, 1]) * (m['uv'][2, 1] - m['uv'][0, 1]) + m['uv'][0, 1])
        r = resim(m['doku']); h_, w_, _ = r.shape; q = r[np.clip((V * h_).astype(int), 0, h_ - 1), np.clip((U * w_).astype(int), 0, w_ - 1)]; g[ic] = q[ic]; derin[ic] = u
    assert not (g == (255, 0, 255)).all(2).any(), 'ekranda boşluk'
    ser = (boy - en / (16 / 9)) / 2
    if ser > 0: g[:int(ser)] = 0; g[boy - int(ser):] = 0                    # sinema şeridi (W3DDisplay::renderLetterBox)
    return g
def main(nw, cikti=None):
    dk = os.path.join(nw, 'kareler', 'doku'); bellek = {}
    def resim(tga):
        ad = tga[:-4] + '.dds'
        if ad not in bellek:
            b = open(os.path.join(dk, ad), 'rb').read(); im = Image.open(os.path.join(dk, ad)); w, h = im.size; assert b[84:88] == b'DXT1' and not (w & (w - 1) or h & (h - 1)) and len(b) == 128 + w * h // 2
            bellek[ad] = np.asarray(im.convert('RGB'))
        return bellek[ad]
    assert sorted(os.listdir(dk)) == sorted(kp.model(k) + '.dds' for k in kp.HEPSI + ['Siyah']) and sorted(os.listdir(os.path.join(nw, 'kareler', 'model'))) == sorted(kp.model(k) + '.w3d' for k in kp.HEPSI)
    for k in kp.HEPSI:
        m = kp.model(k); w = oku(os.path.join(nw, 'kareler', 'model', m + '.w3d')); assert w['ad'] == m and w['anim'][:2] == (m, m) and [p[0] for p in w['pivot']] == ['RootTransform', 'LEVHA', kp.KEMIK]
        assert set(w['alt']) == set(w['mesh']) == {m + '.RESIM', m + '.ARKA'} and w['mesh'][m + '.RESIM']['doku'] == m + '.tga' and all(q['dozn'] == 0x1C and q['golge'][5] == 0 for q in w['mesh'].values())
        n = w['anim'][2]
        for en, boy in ((320, 180), (256, 192), (448, 189), (640, 180)):
            for i in (0, n // 2): g = goruntu(w, resim, en, boy, i)
            if cikti and k in ('S00K1', 'S08K4') and en != 640: os.makedirs(cikti, exist_ok=True); Image.fromarray(goruntu(w, resim, en * 3, boy * 3, 0)).save(os.path.join(cikti, '%s_%dx%d.png' % (k, en, boy)))
        bellek.pop(m + '.dds')
    print('W3D + DDS geri okundu:', len(kp.HEPSI), 'kare; 16:9, 4:3, 21:9, 32:9 görüşünde boşluk ve ters yüz yok')
    for d in sorted(os.listdir(os.path.join(nw, 'haritalar'))):
        m = read_map(open(os.path.join(nw, 'haritalar', d, d + '.map'), 'rb').read()); ini = open(os.path.join(nw, 'haritalar', d, 'map.ini'), encoding='ascii').read()
        b = {x['name']: x for l in m['SidesList'][1]['scripts'] for _, x in l}; no = d[6:8]
        adlar = {dict((a, c) for a, _, c in o['props']).get('objectName'): o['name'] for o in m['ObjectsList'][1]}
        assert all(adlar[kp.nesne(k)] == kp.nesne(k) and 'Object %s\r\n' % kp.nesne(k) in open(os.path.join(nw, 'haritalar', d, 'map.ini'), newline='').read() for k in kp.gorev_kareleri(no))
        def gez(ad, dur, kim=None, satir=None):
            satir = []
            while ad:
                x = b[ad]; ad = None
                for q in x['act']:
                    v = [p[1] for p in q[2]]
                    if q[1] == 'CAMERA_ENABLE_SLAVE_MODE': kim = v[0][2][8:]
                    elif q[1] == 'CAMERA_DISABLE_SLAVE_MODE': kim = 'harita'
                    elif q[1] == 'SHOW_MILITARY_CAPTION': satir.append((v[0][2][8 if v[0][2].startswith('MAP:NW_' + 'Z') else 11:], kim))
                    elif q[1] == 'SET_MILLISECOND_TIMER' and re.match(dur, v[0][2]) and v[0][2] in b: ad = v[0][2]
            return satir
        zf = next(x for x in b if any(a[1] == 'CAMERA_LETTERBOX_BEGIN' for a in b[x]['act']) and x != 'Map_Init'); a1, a2 = gez('Map_Init', 'Brifing|Acilis'), gez(zf, 'Zafer')
        assert a1[-1] == ('Hedef', 'harita') and all(k for _, k in a1 + a2) and all(k != 'harita' for _, k in a2)
        def oz(l):
            r = []
            for e, k in l:
                if r and r[-1][0] == k: r[-1][1].append(e)
                else: r.append([k, [e]])
            return ' | '.join('%s: %s' % (k, ' '.join(e)) for k, e in r)
        print(no, oz(a1), '|| ZAFER', oz(a2))
if __name__ == '__main__': main(*sys.argv[1:3])
