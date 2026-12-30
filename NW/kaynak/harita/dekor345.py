"""Görev 3-5 arazisi ve yerleşimi: arazi.py. Koordinat: tasarım (sütun, satır).
Doku: 3 = dağ yamacında duvarlı avlulu iki köy, tarla, orman; 4 = kenar mahalle, sanayi, gar, meydan, park; 5 = apartmanlı merkez, yan sokaklar."""
import math, os, sys
import numpy as np
import arazi, dekor, dekor_olcu
import nwharita as n
from nwharita import dxy
dekor.EK_OLCU.update(dekor_olcu.OLCU)
APT = {'MogadishuHighrise02': (20, 32), 'AsiaApartment02': (27, 27), 'AsianApartment01': (21, 18), 'SovietBuilding': (51, 36), 'StanRestaurant01': (20, 25)}
dekor.KATALOG.update({k: (*v, 'yapi') for k, v in APT.items()})
SEHIR = [*APT, 'GermanTownHouse1', 'GermanTownHouse2', 'MogadishuHouse02', 'MogadishuHouse05', 'GermanPub01', 'StanSmallRetail01', 'StanSmallRetail02']
MAHALLE = ['MogadishuHouse01', 'MogadishuHouse02', 'MogadishuHouse05', 'MogadishuHouse06', 'GermanTownHouse1', 'GermanTownHouse2', 'FarmHouse', 'AsiaApartment02']
nk = lambda *c: [dxy(*q) for q in c]

def _tepe(ar, c, rx, ry, boy):
    """kilitli hücrelere dokunmadan düzensiz sırt yükselt"""
    x, y = dxy(*c); u = np.hypot((ar.X - x) / rx, (ar.Y - y) / ry) + (arazi.dalgali(ar.tohum + 60, 12) - .5) * .5
    k = (1 - arazi.yumusak(u, .25, 1.15)) * (1 - np.exp(-(ar.d / 3.2) ** 1.6)) * (.6 + .4 * arazi.sirt(ar.tohum + 61, 14)); ar._yaz_yukseklik(ar.h.hgt + boy * k)
def _kent_kenari(ar):
    """beton alanın kenarı düz çizgi olmasın: kenardan 0-4 hücre içeri kar/çim girer (yalnız görsel sınıf)"""
    from scipy import ndimage
    c = ar.h.ccls; kent = c == 'kent'; ic = ndimage.distance_transform_edt(kent | np.isin(c, ['yol', 'dogus', 'us', 'insa']))
    c[kent & (ic < 7 * arazi.dalgali(ar.tohum + 70, 10))] = 'cali'

def _cadde(ar, a, b, tip, birles=(True, True)):
    """düz devriye/cadde parçası; hafif kıvrım yok: araçlar bu eksende yürür"""
    ar.yol(nk(a, b), tip, birles, yumusat=False, oy=False)
def _mahalle(ar, yerler, evler, yikik, dukkan=0.0):
    """sokağa bağlı olmayan arka parsel evleri: (sütun, satır, yarıçap hücre, adet)"""
    for x, y, r, k in yerler:
        X, Y = dxy(x, y)
        for _ in range(k):
            for _ in range(14):
                q, u = ar.rng.uniform(0, 6.28), r * 40 * math.sqrt(ar.rng.random()); ad = str(ar.rng.choice(list(arazi.DUKKAN) if ar.rng.random() < dukkan else evler))
                if ar.ev(X + u * math.cos(q), Y + u * math.sin(q), ar.rng.choice([0, math.pi / 2, math.pi, -math.pi / 2]) + ar.rng.normal(0, .12), ar._can(yikik), ad): break

def k03(h):
    ar = arazi.Arazi(h, tohum=2003, sertlik=1.0, duzluk=[(4.5, 11, 2.5, 10.2), (11, 17, 3.5, 10), (15, 19.6, 19, 28), (16, 19.6, 28, 35)]); ar.dk.yol_payi = 42; ar.dk.bos = 34
    _tepe(ar, (10, 12.4), 150, 95, 120)                                # sığınağın sırtını verdiği kaya
    ar.ana_yollar({'KuzeyBati': 'DirtRoadSnow', 'DoguSirti': 'DirtRoadSnow'})
    # kuzeybatı köyü: yoğun çekirdek; doğu köyü: vadi yolunun yamacında; kuzeydoğu: yakılmış mezra
    ar.sokak(nk((4.3, 6), (5.8, 6.6), (7.2, 5.6), (8.7, 6.2)), yikik=.35, sik=(40, 62), bosluk=.05)
    ar.sokak(nk((7.2, 5.8), (7.6, 7.6), (6.6, 9.6)), 'DirtRoad2', yikik=.4, bosluk=.1, sik=(44, 70), birles=(True, False))
    ar.sokak(nk((15.4, 27), (16.6, 25.4), (17.2, 23), (18.3, 21)), yikik=.45, sik=(42, 68), bosluk=.08)
    ar.sokak(nk((17, 9.6), (15.2, 8.3), (13.4, 8.4), (12.6, 6.6)), 'DirtRoad2', yikik=.75, bosluk=.15, sik=(48, 84), arac=.3)
    _mahalle(ar, [(7.5, 3.8, 1.6, 3), (9.3, 5.2, 1.2, 2), (12.3, 5.2, 1.5, 2), (18.3, 25, 1.2, 2), (17.7, 32, 1.4, 2), (18.4, 12.6, .8, 1), (1.6, 10, 1, 1)], [*arazi.EV], .4)
    ar.tarla(*dxy(9, 8.3), 95, 65, .25); ar.tarla(*dxy(17.7, 28.6), 90, 95, -.15); ar.tarla(*dxy(15, 6.3), 80, 60, .4)
    ar.park(*dxy(18.2, 23.2), 34, .3, cocuk=False)
    ar.barikat(*dxy(4.6, 16.2), -1.0); ar.barikat(*dxy(15.9, 27.6), 1.3)
    # depo alanı: gözcü kulesi, sandık, kum torbası
    ar.koy('WoodTower', *dxy(12.7, 17.2), 0, 60); ar.koy('WoodTower', *dxy(7.4, 17.1), .1, 25); ar.dk.mevzi(*dxy(12.8, 18.7), 0); ar.dk.mevzi(*dxy(7.3, 18.9), math.pi)
    for c in ((8, 16), (12.1, 16), (12.4, 19)): ar.serp(['Crate01', 'AmmoCache', 'CargoNet02', 'BigWoodenBarrels', '55GallonDrum'], *dxy(*c), 34, 2)
    for ad in h.lane_pts: ar.yol_izi(ad, son=.75)
    h.dekor_ozet = ar.bitir(kaya=30)

def k04(h):
    ar = arazi.Arazi(h, tohum=2014, sertlik=.8, duzluk=[(1.5, 9, 1.5, 10), (11, 19, 0, 39), (10, 19, 34, 38.5)]); ar.dk.yol_payi = 36; ar.dk.bos = 24; _kent_kenari(ar)
    ar.ana_yollar({'Kuzey': 'TwoLaneOld2Snow', 'Dogu': 'TwoLaneOld2Snow'})
    _cadde(ar, (15, 19.4), (15, 7), 'GravelRoadSnow', (True, False)); _cadde(ar, (15, 20), (15, 34.8), 'GravelRoadSnow', (True, False)); _cadde(ar, (11, 6), (3, 6), 'DirtRoad2', (True, False)); _cadde(ar, (11, 6), (16.8, 6), 'GravelRoadSnow', (True, False))
    _cadde(ar, (11, 35), (17.8, 35), 'DirtRoad2', (False, False))
    P = lambda ad: ar.eksen[ad][::max(1, len(ar.eksen[ad]) // 6)]
    # ayırt edici yapılar: benzinlik, sanayi, gar deposu, oto sanayi
    ar.serp(['StanGasStation02'], *dxy(3, 3.3), 45, 1, 0, 30); ar.serp(['IndustrialBuilding02'], *dxy(17.3, 7.8), 40, 1, 0, 25); ar.serp(['IndustrialBuilding01'], *dxy(12.6, 8.2), 50, 1, .1, 55)
    ar.serp(['WaterfrontWherehouse01', 'StanHanger01'], *dxy(17.6, 26), 45, 1, 0, 60); ar.serp(['ShippingContainer01', 'ShippingContainer02'], *dxy(17.6, 21.5), 45, 2, .1)
    ar.serp(['VehicleHanger01', 'StanHanger01'], *dxy(12.6, 33), 45, 1, 0, 40); ar.serp(['CarJunk01', 'CarJunk02'], *dxy(13.5, 37), 75, 4); ar.serp(arazi.YANIK, *dxy(16.5, 37.2), 60, 3)
    # ara sokaklar ve ev sıraları
    ar.sokak(nk((15.2, 27.6), (13.6, 28.2), (12.4, 30), (12.7, 31.6)), yikik=.45, evler=MAHALLE, sik=(52, 80)); ar.sokak(nk((15.3, 28.6), (17, 28.4), (18.6, 30)), yikik=.55, evler=MAHALLE, sik=(54, 88))
    ar.sokak(nk((15, 24), (13.2, 23.6), (12.2, 25)), 'Cobblestone', yikik=.6, evler=MAHALLE, dukkan=.3); ar.sokak(nk((5, 6.3), (5.6, 8.2), (7.6, 9.6)), yikik=.5, evler=MAHALLE)
    ar.sokak(P('Gar_Cad'), 'TwoLaneOld3Snow', yikik=lambda t: .3 + .4 * abs(t - .5) * 2, evler=MAHALLE, dukkan=.4, sik=(48, 82), bosluk=.12, ciz=False)
    ar.sokak(P('Sanayi_Cad'), 'DirtRoadSnow', yikik=.6, evler=MAHALLE, dukkan=.2, sik=(50, 90), bosluk=.15, ciz=False)
    _mahalle(ar, [(13, 9.6, 1.3, 2), (17.6, 4, 1, 1), (12.7, 22, 1.4, 2), (17.6, 28, 1.3, 2), (17.6, 16, 1, 1), (4, 8.6, 1.6, 2), (13, 34, 1.4, 1)], MAHALLE, .55, .2)
    ar.park(*dxy(12.8, 17.3), 46, .2); ar.meydan(*dxy(13, 14.7), 36); ar.tarla(*dxy(2.8, 9.5), 85, 60, .2)
    ar.barikat(*dxy(15, 17.6), math.pi / 2); ar.barikat(*dxy(10.6, 7.3), -1.2)
    for ad in ('Kuzey', 'Dogu', 'Gar_Cad'): ar.yol_izi(ad, son=.8, yanik=.65)
    for c in ((13.3, 3.8), (17.8, 15), (13, 21.6)): ar.serp(arazi.MOLOZ, *dxy(*c), 45, 4)
    h.dekor_ozet = ar.bitir(kaya=18)

def k05(h):
    ar = arazi.Arazi(h, tohum=2025, sertlik=.75, duzluk=[(1, 19, 2, 39)], butce=655)          # 30 sivil betikle doğar
    ar.dk.yol_payi = 34; ar.dk.bos = 20; _kent_kenari(ar)
    ar.ana_yollar({'Kuzey': 'TwoLaneOld2Snow'})
    # güzergâh aynı, caddeler farklı: iki geniş asfalt, dar taş ve stabilize yan caddeler
    for a, b, tip in (((10, 24), (10, 36), 'TwoLaneOld2Snow'), ((4, 24), (16, 24), 'TwoLaneOld2Snow'), ((4, 14), (16, 14), 'TwoLaneOld3Snow'), ((4, 6), (4, 14), 'Cobblestone'), ((4, 14), (4, 24), 'GravelRoadSnow'),
                      ((4, 24), (4, 32), 'GravelRoadSnow'), ((16, 6), (16, 14), 'GravelRoadSnow'), ((16, 14), (16, 24), 'Cobblestone'), ((16, 24), (16, 38), 'DirtRoad2'), ((4, 6), (10, 6), 'Cobblestone'),
                      ((10, 6), (16, 6), 'GravelRoadSnow'), ((4, 32), (10, 32), 'GravelRoadSnow'), ((10, 32), (16, 32), 'Cobblestone')): _cadde(ar, a, b, tip)
    ar.park(*dxy(12.6, 17.2), 50, .15); ar.meydan(*dxy(8, 21.2), 42, 4)
    ar.sokak(nk((4, 28.6), (2.8, 28.2), (1.6, 29.4)), 'Cobblestone', yikik=.5, evler=MAHALLE); ar.sokak(nk((16, 10), (17.4, 10.6), (18.6, 9.4)), 'Cobblestone', yikik=.4, evler=MAHALLE)
    ar.sokak(nk((10, 33.6), (7.8, 34.3), (5, 33.9), (3, 35.4)), yikik=.55, evler=MAHALLE, sik=(52, 86)); ar.sokak(nk((16, 26.5), (17.6, 27), (18.8, 28.6)), 'Cobblestone', yikik=.6, evler=MAHALLE)
    ar.sokak(nk((10, 4.4), (12.4, 3.9), (14.6, 2.9)), yikik=.5, evler=MAHALLE)
    for ad, yk, dk_ in (('Meydan_Cad', .2, .5), ('Gar_Cad', .35, .3), ('Bati_Cad', .4, .15), ('Dogu_Cad', .45, .2), ('Kuzey_Cad', .6, .15), ('Guney_Cad', .5, .2), ('Ana_Guney', .3, .4), ('Kuzey', .5, .2)):
        ar.sokak([ar.eksen[ad][0], ar.eksen[ad][-1]], 'TwoLaneOld2Snow', yikik=yk, evler=SEHIR, dukkan=dk_, sik=(46, 84), bosluk=.12, ciz=False, arac=.3)
    _mahalle(ar, [(2, 10, 1.2, 1), (18.2, 23.5, 1, 1), (18.3, 33, 1, 1), (2, 24, 1, 1), (13, 3.6, 1.2, 1), (5, 3.8, 1.4, 1)], MAHALLE, .5)
    ar.barikat(*dxy(10, 26.6), math.pi / 2); ar.barikat(*dxy(13.2, 14), 0.0); ar.dk.mevzi(*dxy(8.4, 17), math.pi / 2)
    for c in ((7, 16.6), (13, 21.5), (7.2, 30.4), (13, 30.2), (12.6, 35), (6.5, 12)): ar.serp(arazi.MOLOZ, *dxy(*c), 45, 4); ar.serp(arazi.YANIK, *dxy(*c), 50, 1)
    for c in ((12.4, 21.4), (7.6, 17.4), (7, 7.6), (13.2, 26)): ar.serp(arazi.MESE, *dxy(*c), 45, 5)
    h.dekor_ozet = ar.bitir(kaya=14)
