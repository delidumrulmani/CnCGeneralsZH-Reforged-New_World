# Zero Hour - NewWorld: Cin Piyade binalarina eklenen hoparlor kulesi (direk + dort huni). Lisans: GPL-3.0-or-later.
# Kodla cizilir; EA modeli ya da dokusu kullanilmaz. Direk binanin arka-sol kosesine gore kaydirilir: bina basina bir dosya.
# Kullanim: python -I uret_hoparlor.py <OpenSAGE.BlenderPlugin klasoru> <cikti klasoru>   (unite/ ve yerli/ yanda olmali)
import math, os, sys
_B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_B, os.path.join(_B, '..', 'unite'), os.path.join(_B, '..', 'yerli')]
import ortak2 as T
from ortak2 import O, A, Parca, Atlas
from uret_hoparlor_yer import YER
A.BUTCE.update({k: (300, 300, 2) for k in YER}); H = 30.0


def doku():
    at = Atlas((112, 116, 104), 71)
    T.karolar(at, (('metal', (74, 76, 72)), ('beton', (128, 124, 114)), ('huni', (150, 148, 138)), ('kara', (20, 20, 20)), ('takim', (228, 228, 228))), 4, 4, 50)
    T.sus(at); T.bitir(at, 'NWHoparlor', '')
    yol = os.path.join(A.CIKTI, 'Art', 'Textures', 'NWHoparlor.tga'); T.Image.open(yol).convert('RGB').resize((256, 256), T.Image.LANCZOS).save(yol); return at      # uv oranli


def kule(ad, yer):
    x, y = yer; p = Parca()
    p.kut(x - 2.2, x + 2.2, y - 2.2, y + 2.2, 0, 1.6, 'beton', alt=False)
    p.boru((x, y, 1.6), (x, y, H), .75, .5, 6, 'metal', None, 'metal')
    p.kut(x - 1.1, x + 1.1, y - 1.1, y + 1.1, 4, 7.5, 'metal')                     # kumanda kutusu
    for z, r in ((24.5, 1.0), (19.5, .9)): p.boru((x, y, z - .5), (x, y, z + .5), r, r, 6, 'metal', 'metal', 'metal')
    for i in range(4):
        a = math.radians(45 + 90 * i); z = 24.5 if i % 2 == 0 else 22.0; c, s = math.cos(a), math.sin(a); n = lambda d, h=0: (x + c * d, y + s * d, z + h)
        p.boru(n(.4), n(2.0), .45, .6, 6, 'metal', None, None); p.boru(n(2.0), n(5.6, -.5), .6, 2.5, 8, 'huni', 'metal', 'kara')   # govde, huni agzi
    t = Parca(); t.boru((x, y, 27.0), (x, y, 28.4), .85, .85, 6, 'takim', None, None); t.kut(x - 2.24, x + 2.24, y - 2.24, y + 2.24, .5, 1.1, 'takim', alt=False)
    k = O.Kurucu(ad, 'NWHoparlor', [('SMOKE01', (x, y, 24))]); k.koy('GOVDE', p); k.koy('HOUSECOLOR01', t); k.yaz()


if __name__ == '__main__':
    A.basla(); O.ATLAS = doku()
    for ad, yer in YER.items(): kule(ad, yer)
