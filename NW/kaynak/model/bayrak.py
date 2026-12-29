# Zero Hour - NewWorld: NWTurkiye.tga (bayrak ve yuvarlak arma) üreticisi.
# Türk bayrağının kamuya açık geometrisi kodla çizilir; hazır görsel kullanılmaz. Lisans: GPL-3.0-or-later. Yazar: Delidumrul.
# Kullanım: python -I bayrak.py <NWTurkiye.tga>
import math, struct, sys
import numpy as np

N, K = 256, 16                                   # doku kenarı; kenar yumuşatma için piksel başına K×K örnek
KIRMIZI, BEYAZ = (227, 10, 23), (255, 255, 255)


def ayyildiz(x, y, g, ox, oy):
    """g = bayrak eni. Dış daire g/2, iç daire 0,4g (merkezi 0,0625g ileride), yıldız dairesi g/4."""
    dis = np.hypot(x - ox, y - oy) <= g / 4
    ic = np.hypot(x - ox - .0625 * g, y - oy) <= g / 5
    r, mx = g / 8, ox + .0625 * g - g / 5 + g / 3 + g / 8
    kol = [np.cos(2 * math.pi * k / 5) * (mx - x) + np.sin(2 * math.pi * k / 5) * (y - oy) for k in range(5)]
    # beş köşeli yıldız: noktanın, beş kenar doğrusundan en az dördünün iç yanında olması
    ig = r * math.cos(2 * math.pi / 5)
    kenar = sum((k <= ig).astype(int) for k in kol)
    return dis & ~ic | (kenar >= 4)


s = (np.arange(N * K) + .5) / K
x, y = np.meshgrid(s, s)
bayrak = (x < 240) & (y < 160)
arma = np.hypot(x - 44, y - 208) <= 44
ak = bayrak & ayyildiz(x, y, 160, 80, 80) | arma & ayyildiz(x, y, 88, 29, 208)
kutu = lambda m: m.reshape(N, K, N, K).mean((1, 3))
alfa, beyaz = kutu(bayrak | arma), kutu(ak)
oran = np.divide(beyaz, alfa, out=np.zeros_like(beyaz), where=alfa > 0)[..., None]
rgb = np.where(alfa[..., None] > 0, np.array(KIRMIZI) * (1 - oran) + np.array(BEYAZ) * oran, 0)
bgra = np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], alfa * 255]).round().astype(np.uint8)
with open(sys.argv[1], 'wb') as f:               # 32 bit, sıkıştırmasız, alttan yukarı
    f.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, N, N, 32, 8) + bgra[::-1].tobytes())
