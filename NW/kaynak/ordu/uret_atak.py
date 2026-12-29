# Zero Hour - NewWorld: NWAtak (+_D, _P): ince gövdeli, art arda iki kabinli taarruz helikopteri; dört pal, sabit tekerlek, çenede üç namlulu top. Kodla sıfırdan; logo yok.
# unite/uret_heli.py kalıbını kendi ölçüleriyle kullanır.   Kullanım: python -I uret_atak.py <OpenSAGE.BlenderPlugin klasörü> <çıktı klasörü>      Lisans: GPL-3.0-or-later.
import math, os, sys
_B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_B, os.path.join(_B, '..', 'unite')]
sys.argv = [*sys.argv[:3], 'Apache']                           # tekerlekli iniş takımı ve dört pallı kol
import uret_heli as H
import ortak as O
from ortak import A, Parca
import butce

H.ANA, H.KOYU, H.ACIK, H.CIZ, H.KUM = (92, 100, 70), (54, 60, 42), (128, 136, 100), (46, 50, 36), (122, 104, 74)
H.ROTOR, H.KUYRUK, H.RY, H.KR, H.KIRIS = (1.0, 0, 15.6), (-22.0, -1.1, 13.4), 21.5, 4.0, 1.2
# (x, yarı genişlik, alt, üst, pah): sivri burun, alçak ön kabin, yüksek arka kabin, ince kuyruk
H.KES = [(20.8, .45, 5.4, 7.05, .25), (19.0, .95, 4.6, 7.5, .4), (16.0, 1.25, 4.1, 7.4, .45), (11.6, 1.4, 3.8, 7.9, .5), (6.0, 1.5, 3.7, 9.4, .5), (4.2, 1.55, 3.7, 10.7, .6), (-1.8, 1.55, 3.9, 11.0, .7), (-5.4, 1.35, 4.7, 10.2, .6), (-8.8, .95, 5.8, 9.2, .45), (-20.6, .5, 7.6, 8.9, .25)]
H.CK = [(18.0, .85, 6.9, 7.05, .1), (15.2, 1.05, 7.2, 9.3, .4), (11.8, 1.12, 7.4, 9.9, .4), (11.2, 1.12, 7.6, 10.9, .4), (7.6, 1.15, 8.4, 11.6, .45), (4.6, 1.1, 9.0, 11.2, .4)]
H.KANAT = dict(x=(2.8, .2), y=6.6, z=6.6); H.FUZE_Y, H.ROKET_Y, H.FX_ = 6.0, 3.6, 1.5
H.TOP, H.NAMLU = (17.0, 0, 4.2), (21.8, 0, 3.6); y = H.KANAT['z'] - 1.15
H.FZ = [(H.FX_, s * H.FUZE_Y, y) for s in (1, -1, 1, -1)]
H.KEMIK = [('PROPELLER01', H.ROTOR), ('PROPELLER02', H.KUYRUK), ('TURRET', H.TOP), ('MUZZLE01', H.NAMLU, 'TURRET'), ('TURRETFX01', H.NAMLU, 'TURRET')] + [(f'WEAPONA{i:02d}', q) for i, q in enumerate(H.FZ, 1)]
H.KEMIK += [('SMOKE01', (-3, 0, 11)), ('SMOKE02', (-6, 1.6, 9.8)), ('SMOKE03', (-12, 0, 9)), ('FLARE01', (-10, 1.2, 6.4)), ('FLARE02', (-10, -1.2, 6.4))]
_pal, _top = H.pallar, H.top


def kendi(islev):
    """Radar kubbesi ve tek namlulu top yerine sade göbek ve döner top kolu."""
    def f(*a, **k):
        H.AP = False
        try: return islev(*a, **k)
        finally: H.AP = True
    return f


def roketler():
    """Kısa kanadın iç pilonunda roket kovanları."""
    p = Parca(); z = H.KANAT['z'] - 1.4
    for s in (1, -1): p.boru((H.FX_ - 2.0, s * H.ROKET_Y, z), (H.FX_ + 2.2, s * H.ROKET_Y, z), .7, .7, 6, 'roket', None, 'kapak')
    return p


H.pallar, H.top = kendi(_pal), kendi(_top)


def uret(ad, hasar):
    O.ATLAS = H.kaplama(ad, hasar); O.IZ = {'yan': 'yan', 'ust': 'ust', 'alt': 'alt'}; k = O.Kurucu(ad, ad, H.KEMIK, taban=-30)
    g = H.govde(hasar); g.kat(roketler()); k.koy('GOVDE', g); k.koy('HOUSECOLOR01', H.takim()); k.koy('TURRET', H.top(), 'TURRET', dunya=False)
    k.koy('PROPELLER01', H.pallar(H.RY, H.KIRIS, 4, 'pal', kirik=hasar), 'PROPELLER01', dunya=False); k.koy('PROPELLER02', H.pallar(H.KR, .62, 2, 'kpal', dik=True, kalin=.12), 'PROPELLER02', dunya=False)
    f = Parca(); [f.kat(H.hellfire(i < 2).kaydir(H.FZ[i])) for i in range(4)]; k.koy('FUZELER', f)
    k.koy('TURRETFX01', O.alev_mesh(3.4, .75), 'TURRETFX01', dunya=False, mat=k.ates); k.dondur({'PROPELLER01': ((0, 0, 1), 24), 'PROPELLER02': ((0, 1, 0), 36)}, 60); k.yaz('HAM')
    if hasar: return
    k = O.Kurucu(ad + '_P', ad, [('PROPELLER01', (0, 0, 0))]); k.koy('PROPELLER01', H.pallar(H.RY, H.KIRIS, 4, 'pal'), 'PROPELLER01', dunya=False); k.dondur({'PROPELLER01': ((0, 0, 1), 24)}, 60); k.yaz('HAM')


if __name__ == '__main__':
    A.basla(); uret('NWAtak', False); uret('NWAtak_D', True)
