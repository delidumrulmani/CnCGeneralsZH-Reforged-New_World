"""Çizgi roman karelerini pakete çevirir:  python3 kareler.py <png klasörü> <NW klasörü>
  <png klasörü>/sahne_s00_k1.png … sahne_s08_k4.png (1664x928; başka ölçü ortadan kırpılıp uydurulur)
  <NW klasörü>/kareler/doku/NWK<kod>.dds   2048x1024 DXT1, tek düzey (~1 MB); motor 2'nin kuvveti ister, tek düzey doku küçültülmez
  <NW klasörü>/kareler/model/NWK<kod>.w3d  resim levhası (2 üçgen) + siyah arka levha + KAMERA kemiği + ağır kamera hareketi
Eksik PNG: düz koyu yer tutucu, üstünde kare kodu. INI gerekmez: nesneler haritanın map.ini'sindedir (harita/kare_plani.ini)."""
import math, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'harita'))
from kare_plani import HEPSI, YER, TABAN_Z, ARALIK_Z, UZAKLIK, KEMIK, model

PNG_W, PNG_H = 1664, 928
DOKU_W, DOKU_H = 2048, 1024
SIYAH = 'NWKSiyah'
YARI_FOV = math.radians(25.0)             # motor: yatay 50°, 16:9'a dek; daha geniş ekranda dikey açı sabit kalır (W3DView.cpp ViewHorizontalFovForScreen)
YAKINLAS, KAY_X, KAY_Y = 2.4, 1.2, 0.5    # ağır hareket: %4 yakınlaşma ve hafif kayma (birim)
SURE, KARE_SN = 48, 5                      # bir gidiş-dönüş (sn), canlandırma karesi/sn
PAY = 0.985                                # en uzaktayken görüntü resmin %98,5'i
LEVHA_H = 2 * UZAKLIK * math.tan(YARI_FOV) * 9 / 16 / PAY
LEVHA_W = LEVHA_H * PNG_W / PNG_H
ARKA = 400.0                               # siyah levhanın yarı kenarı: 32:9'da bile kenarları kapatır
YON = [(1, 1), (-1, 1), (1, -1), (-1, -1)]

# ---------------------------------------------------------------- DXT1
def dxt1(rgb):
    """rgb: H x W x 3 uint8 -> DXT1 blokları. Ana eksende uçlar + en küçük kareler düzeltmesi (iki tur)."""
    h, w, _ = rgb.shape
    b = rgb.reshape(h // 4, 4, w // 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 3).astype(np.float32); n = len(b)
    m = b.mean(1, keepdims=True); d = b - m; cov = np.einsum('nik,nil->nkl', d, d)
    v = np.ones((n, 3), np.float32)
    for _ in range(8): v = np.einsum('nkl,nl->nk', cov, v) + 1e-6; v /= np.linalg.norm(v, axis=1, keepdims=True)
    t = np.einsum('nik,nk->ni', d, v)
    uc = [m[:, 0] + v * t.max(1)[:, None], m[:, 0] + v * t.min(1)[:, None]]
    A = np.array([1, 0, 2 / 3, 1 / 3], np.float32); OLC = np.array([31, 63, 31], np.float32); en = None
    for tur in range(3):
        q = [np.clip(np.rint(u / 255 * OLC), 0, OLC).astype(np.int64) for u in uc]
        k = [(x[:, 0] << 11) | (x[:, 1] << 5) | x[:, 2] for x in q]
        deg = k[0] < k[1]; k0, k1 = np.where(deg, k[1], k[0]), np.where(deg, k[0], k[1])
        def ac(c):
            r, g, bb = c >> 11, (c >> 5) & 63, c & 31
            return np.stack([(r << 3) | (r >> 2), (g << 2) | (g >> 4), (bb << 3) | (bb >> 2)], 1).astype(np.float32)
        e0, e1 = ac(k0), ac(k1)
        pal = np.stack([e0, e1, (2 * e0 + e1) / 3, (e0 + 2 * e1) / 3], 1)
        er = ((b[:, :, None] - pal[:, None]) ** 2).sum(3); ix = er.argmin(2); hata = er.min(2).sum(1)
        ix[k0 == k1] = 0
        if en is None: en = [hata, k0, k1, ix]
        else:
            iyi = hata < en[0]
            en = [np.where(iyi, hata, en[0]), np.where(iyi, k0, en[1]), np.where(iyi, k1, en[2]), np.where(iyi[:, None], ix, en[3])]
        if tur == 2: break
        a = A[ix]; c = 1 - a; aa, cc, ab = (a * a).sum(1), (c * c).sum(1), (a * c).sum(1); det = aa * cc - ab * ab
        ax, cx = np.einsum('ni,nik->nk', a, b), np.einsum('ni,nik->nk', c, b); g = np.abs(det) > 1e-4; dd = np.where(g, det, 1)[:, None]
        uc = [np.where(g[:, None], (cc[:, None] * ax - ab[:, None] * cx) / dd, e0).clip(0, 255), np.where(g[:, None], (aa[:, None] * cx - ab[:, None] * ax) / dd, e1).clip(0, 255)]
    bit = (en[3].astype(np.uint64) << (2 * np.arange(16, dtype=np.uint64))).sum(1).astype('<u4')
    cik = np.zeros(n, dtype=[('a', '<u2'), ('b', '<u2'), ('i', '<u4')]); cik['a'], cik['b'], cik['i'] = en[1], en[2], bit
    return cik.tobytes(), 10 * math.log10(255 ** 2 / max(float(en[0].sum()) / (n * 48), 1e-9))
def dds(rgb):
    h, w, _ = rgb.shape; veri, psnr = dxt1(rgb)
    return b'DDS ' + struct.pack('<7I44x', 124, 0x81007, h, w, len(veri), 0, 1) + struct.pack('<2I4s5I', 32, 4, b'DXT1', 0, 0, 0, 0, 0) + struct.pack('<5I', 0x1000, 0, 0, 0, 0) + veri, psnr

def yer_tutucu(k):
    im = Image.new('RGB', (PNG_W, PNG_H), (26, 30, 38)); d = ImageDraw.Draw(im); y = lambda b: ImageFont.load_default(b)
    d.rectangle((24, 24, PNG_W - 25, PNG_H - 25), outline=(120, 128, 140), width=4)      # kenar payı görünsün
    d.line((PNG_W // 2, 0, PNG_W // 2, 40), fill=(200, 60, 60), width=4); d.text((60, 50), 'UST SOL', font=y(40), fill=(120, 128, 140))
    d.text((PNG_W / 2, PNG_H / 2 - 60), k, font=y(260), fill=(214, 206, 188), anchor='mm'); d.text((PNG_W / 2, PNG_H / 2 + 130), 'KARE CIZILIYOR', font=y(56), fill=(150, 150, 150), anchor='mm')
    return im
def resim(yol):
    im = Image.open(yol).convert('RGB'); w, h = im.size
    if w * PNG_H != h * PNG_W:
        kw, kh = min(w, h * PNG_W / PNG_H), min(h, w * PNG_H / PNG_W); im = im.crop(tuple(round(v) for v in ((w - kw) / 2, (h - kh) / 2, (w + kw) / 2, (h + kh) / 2)))
    return im

# ---------------------------------------------------------------- W3D (w3d_file.h)
def P(t, veri, alt=False): return struct.pack('<II', t, len(veri) | (0x80000000 if alt else 0)) + veri
def ad(s, n=16): b = s.encode('ascii'); assert len(b) < n, s; return b.ljust(n, b'\0')
def levha(kap, isim, w, h, z, doku):
    """+Z'ye bakan dikdörtgen; üst kenar +Y. Işık yok: birincil gradyan kapalı (yalnız doku), malzeme de kendinden aydınlık."""
    x, y = w / 2, h / 2; v = [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]; uv = [(0, 0), (1, 0), (1, 1), (0, 1)]; yc = math.hypot(x, y)
    bas = struct.pack('<II', 0x40002, 0) + ad(isim) + ad(kap) + struct.pack('<4IiII2I', 2, 4, 1, 0, 0, 0, 0, 7, 1) + struct.pack('<10f', -x, -y, z, x, y, z, 0, 0, z, yc)
    mal = struct.pack('<I', 0) + bytes((0, 0, 0, 0)) * 3 + bytes((255, 255, 255, 0)) + struct.pack('<3f', 1, 1, 0)
    golge = bytes((3, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0))           # LEQUAL, derinlik yazar, opak, gradyan KAPALI, doku açık
    return P(0x0, P(0x1F, bas) + P(0x2, b''.join(struct.pack('<3f', *p) for p in v)) + P(0x3, struct.pack('<3f', 0, 0, 1) * 4) +
             P(0x20, b''.join(struct.pack('<4I4f', *t, 13, 0, 0, 1, z) for t in ((0, 1, 2), (0, 2, 3)))) + P(0x22, struct.pack('<4I', 0, 1, 2, 3)) +
             P(0x28, struct.pack('<4I', 1, 1, 1, 1)) + P(0x29, golge) +
             P(0x2A, P(0x2B, P(0x2C, isim.encode() + b'\0') + P(0x2D, mal), True), True) +
             P(0x30, P(0x31, P(0x32, doku.encode() + b'.tga\0') + P(0x33, struct.pack('<HHIf', 0x4 | 0x8 | 0x10, 0, 1, 0)), True), True) +      # NO_LOD | CLAMP_U | CLAMP_V
             P(0x38, P(0x39, struct.pack('<I', 0)) + P(0x3A, struct.pack('<I', 0)) + P(0x48, P(0x49, struct.pack('<I', 0)) + P(0x4A, b''.join(struct.pack('<2f', *c) for c in uv)), True), True), True)
def hareket(k):
    """kameranın kemikteki yerine eklenen (x, y, z): gidiş-dönüş, uçlarda yumuşak"""
    sx, sy = YON[HEPSI.index(k) % 4]; n = SURE * KARE_SN
    s = [(1 - math.cos(2 * math.pi * i / n)) / 2 for i in range(n + 1)]
    return [(sx * KAY_X * a, sy * KAY_Y * a, -YAKINLAS * a) for a in s]
def w3d(k):
    m, z = model(k), TABAN_Z + ARALIK_Z * YER[k]
    piv = lambda isim, ust, zz: ad(isim) + struct.pack('<I3f3f4f', ust, 0, 0, zz, 0, 0, 0, 0, 0, 0, 1)
    agac = P(0x100, P(0x101, struct.pack('<I', 0x40001) + ad(m) + struct.pack('<I3f', 3, 0, 0, 0)) + P(0x102, piv('RootTransform', 0xFFFFFFFF, 0) + piv('LEVHA', 0, z) + piv(KEMIK, 0, z + UZAKLIK)), True)
    h = hareket(k); kan = b''.join(P(0x202, struct.pack('<6H', 0, len(h) - 1, 1, e, 2, 0) + b''.join(struct.pack('<f', p[e]) for p in h)) for e in range(3))
    can = P(0x200, P(0x201, struct.pack('<I', 0x40001) + ad(m) + ad(m) + struct.pack('<II', len(h), KARE_SN)) + kan, True)
    alt = [('RESIM', levha(m, 'RESIM', LEVHA_W, LEVHA_H, 0, m)), ('ARKA', levha(m, 'ARKA', 2 * ARKA, 2 * ARKA, -2, SIYAH))]
    hlod = P(0x700, P(0x701, struct.pack('<II', 0x10000, 1) + ad(m) + ad(m)) + P(0x702, P(0x703, struct.pack('<If', 2, 3.4028234663852886e38)) +
             b''.join(P(0x704, struct.pack('<I', 1) + ad(m + '.' + i, 32)) for i, _ in alt), True), True)
    return agac + can + b''.join(x for _, x in alt) + hlod
def kadraj_denetimi():
    """her kare ve her an için 16:9 görüş resmin içinde kalmalı; dönen: en az ve en çok kırpılan pay (%)"""
    r = []
    for k in HEPSI:
        for x, y, z in hareket(k):
            gx = (UZAKLIK + z) * math.tan(YARI_FOV); gy = gx * 9 / 16
            assert abs(x) + gx <= LEVHA_W / 2 and abs(y) + gy <= LEVHA_H / 2, (k, x, y, z)
            r.append(100 * (1 - gx * gy * 4 / (LEVHA_W * LEVHA_H)))
    return min(r), max(r)

def main(png, nw):
    dk, md = (os.path.join(nw, 'kareler', a) for a in ('doku', 'model')); os.makedirs(dk, exist_ok=True); os.makedirs(md, exist_ok=True)
    var = {a.lower(): os.path.join(png, a) for a in os.listdir(png)} if os.path.isdir(png) else {}
    bilinen = {'sahne_%s_%s.png' % (k[:3].lower(), k[3:].lower()) for k in HEPSI}
    for a in sorted(var):
        if a.startswith('sahne_') and a not in bilinen: print('UYARI: tanınmayan ad, atlandı:', a)
    top, eksik = 0, []
    for k in HEPSI:
        a = 'sahne_%s_%s.png' % (k[:3].lower(), k[3:].lower()); im = resim(var[a]) if a in var else yer_tutucu(k)
        if a not in var: eksik.append(k)
        b, psnr = dds(np.asarray(im.resize((DOKU_W, DOKU_H), Image.LANCZOS))); w = w3d(k)
        open(os.path.join(dk, model(k) + '.dds'), 'wb').write(b); open(os.path.join(md, model(k) + '.w3d'), 'wb').write(w); top += len(b) + len(w)
        print(k, 'yer tutucu' if a not in var else '%dx%d' % Image.open(var[a]).size, 'PSNR %.1f dB' % psnr)
    b, _ = dds(np.zeros((16, 16, 3), np.uint8)); open(os.path.join(dk, SIYAH + '.dds'), 'wb').write(b); top += len(b)
    print('kırpma payı %%%.1f - %%%.1f' % kadraj_denetimi(), '| toplam %.1f MB' % (top / 1e6), '| yer tutucu %d/%d: %s' % (len(eksik), len(HEPSI), ' '.join(eksik)))
    assert top <= 60e6
if __name__ == '__main__': main(*sys.argv[1:3])
