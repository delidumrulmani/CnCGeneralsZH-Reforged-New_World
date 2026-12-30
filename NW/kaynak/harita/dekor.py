"""ZeroHour-NW ortak dekor kütüphanesi (Kosova haritaları). Kullanım ve kurallar: README.md
Harita nesnesi `h`: nwharita.Harita (h.nesne, h.lane_pts, h.design, h.ccls, h.hgt, h.objects).
Adlar ve ölçüler INIZH.big'den okundu (python3 dekor.py <Run> yeniden denetler). EA içeriği kopyalanmaz: yalnız ad."""
import math, re, sys
import numpy as np

# ------------------------------------------------------------------ katalog
# ad: (yarı x, yarı y, tür)   tür: 'yapi' = yol bulmada engel (STRUCTURE) · 'cit' = engel (FenceWidth; paletli ezer)
#                                  'kucuk' = engel değil, inşa edilince kendiliğinden kalkar (CLEARED_BY_BUILD)
#                                  'sabit' = yol bulmada engel değil ama inşayı durdurur
#                                  'arac'  = sivil araç (gerçek birim: seçilebilir, çarpışır)
EV = {   # hepsinin karlı + hasarlı karlı modeli INI'de var; garnizon alır (can > %35 ise)
    'FarmHouse': (25, 16), 'GermanCotage01': (39, 37), 'GermanTownHouse1': (25, 16), 'GermanTownHouse2': (27, 16),
    'MogadishuHouse01': (26, 21), 'MogadishuHouse02': (23, 32), 'MogadishuHouse05': (25, 28), 'MogadishuHouse06': (30, 21)}
AHIR = {'BarnShed': (22, 26), 'BarnCoop': (26, 34), 'Shack': (12, 16), 'RiverHouse01': (12, 16), 'QuonsetHut01': (19, 14)}
DUKKAN = {'StanSmallRetail01': (18, 20), 'StanSmallRetail02': (24, 20), 'StanConvenienceStore01': (15, 15),
          'StanConvenienceStore02': (20, 20), 'GermanPub01': (16, 19), 'StanGasStation02': (35, 33)}
KULE = {'WoodTower': (10, 11), 'GuardTower': (10, 12)}
DEPO = {'IndustrialBuilding01': (72, 31), 'IndustrialBuilding02': (61, 33), 'WaterfrontWherehouse01': (40, 22),
        'StanHanger01': (48, 23), 'VehicleHanger01': (23, 30)}
CADIR = {'Tent01': (18, 20), 'Tent02': (15, 15), 'Tent03': (15, 13), 'Tent04': (45, 26)}
YAPI = {**EV, **AHIR, **DUKKAN, **KULE, **DEPO, **CADIR, 'WaterTower': (14, 14), 'CarJunk01': (20, 3), 'CarJunk02': (20, 3)}
CIT = {  # ikinci değer: parça boyu = 2 x yarı x
    'PicketFence01': (16, 1), 'PicketFence02': (15, 1), 'WoodWall01': (15, 1), 'WoodWall02': (15, 1),
    'StoneWall01': (10, 2), 'StoneWall02': (15, 2), 'BrickWall01': (15, 1), 'BrickWall02': (13, 1),
    'ConcreteWall01': (15, 1), 'ChainLinkFence01': (14, 1), 'SandBagWall01': (13, 4), 'SandBagWall02': (13, 4), 'SandBagWallSmall': (9.5, 5),
    'BrokenWallPiece02': (18, 1), 'BrokenWallPiece03': (18, 1), 'BrokenWallPiece04': (18, 1), 'BrokenWallPiece05': (18, 1), 'SandbagPile01': (5, 1)}
KUCUK = {k: (4, 4) for k in (
    'BurntRubble01 BurntRubble02 MoundRubble CementChunks01 CementChunks02 TrashPile01 TrashPile02 Tire Tire02 TirePile '
    'WoodBeams01 WoodBeams02 Lumber Gravel Crate01 Crate02 StackedBoxes BigWoodenBarrels 55GallonDrum Barrel03 Cart '
    'OldWoodenWagon OldWoodenTelephonePoll OldStreetLamppost StreetLight03 StreetSign01 StreetSign02 HighwaySign01 '
    'Haystack CropBundle CropPile FeedingTroughs GardenWell OutHouse FirePit AmmoCache ConstructionBarricade RoadCone '
    'PoliceBarracades PlaygroundSet Slide Swing ParkBench TrashCan01 ConstructionSupplyPile ElectricalTransformer '
    'CargoNet02 TrashDumpster').split()}
SABIT = {'BurntCarHulk': (11, 5), 'BurntTruckHulk': (14, 5), 'RoadBarricade01': (4, 16), 'ShippingContainer01': (29, 8),
         'ShippingContainer02': (29, 8), 'RubbleMound': (8, 8), 'Boulders': (8, 8),
         'RockClusterSmallSnow01': (8, 8), 'RockClusterMediumSnow01': (14, 14), 'RockClusterLargeSnow01': (22, 22)}
ARAC = {'CarCompact': (11, 4), 'CarSedan01': (11, 4), 'CarEuroVan1': (11, 5), 'TruckFarmer': (14, 6), 'Tractor': (11, 4), 'TourBus': (27, 6)}
AGAC = {k: (3, 3) for k in ('TreePineSnow TreeSpruceSnow TreeFir06Snow TreeFir07Snow TreeFir08Snow TreePine3snow TreePine4snow '
        'TreePine5snow TreeSpruce03Snow TreeSpruce04Snow TreeOak01Snow TreeOak02Snow TreeMaple03Snow TreeMaple04Snow '
        'Bush12Snow Bush13Snow Bush14Snow').split()}
KATALOG = {}
for _d, _t in ((YAPI, 'yapi'), (CIT, 'cit'), (KUCUK, 'kucuk'), (SABIT, 'sabit'), (ARAC, 'arac'), (AGAC, 'kucuk')):
    for _k, _v in _d.items(): KATALOG[_k] = (*_v, _t)
KATALOG.update(OutHouse=(4, 5, 'kucuk'), TrashDumpster=(9, 7, 'kucuk'))
CAM = ['TreePineSnow', 'TreeSpruceSnow', 'TreeFir06Snow', 'TreeFir07Snow', 'TreeFir08Snow', 'TreePine4snow', 'TreeSpruce03Snow']
MESE = ['TreeOak01Snow', 'TreeOak02Snow', 'TreeMaple03Snow', 'TreeMaple04Snow']
CALI = ['Bush12Snow', 'Bush13Snow', 'Bush14Snow']
MOLOZ = ['BurntRubble01', 'BurntRubble02', 'MoundRubble', 'CementChunks01', 'CementChunks02', 'TrashPile01', 'TrashPile02', 'WoodBeams01', 'Lumber']
AVLU = ['Haystack', 'CropPile', 'GardenWell', 'OutHouse', 'FeedingTroughs', 'OldWoodenWagon', 'Cart', 'Barrel03', 'Lumber', 'Crate01']
SOKAK_ESYA = ['TrashCan01', 'StackedBoxes', 'Crate02', 'TirePile', '55GallonDrum', 'TrashDumpster', 'ParkBench']
# Haritaya konmaz: LifetimeUpdate / SlowDeath ile saniyeler içinde silinir
YASAK = re.compile(r'(Hulk|DeadHull|RubbleHull)$|Stump$|^DestroyedMilitiaTank$|^CINE_'); IZINLI_HULK = {'BurntCarHulk', 'BurntTruckHulk'}

HUCRE = 10.0
def _kose(x, y, a, rx, ry):
    c, s = math.cos(a), math.sin(a)
    return [(x + u * c - v * s, y + u * s + v * c) for u, v in ((-rx, -ry), (rx, -ry), (rx, ry), (-rx, ry))]
def _ayak(x, y, a, rx, ry, pay=0.0, adim=5.0):
    """dikdörtgen ayak izinin örnek noktaları"""
    rx, ry = rx + pay, ry + pay
    u, v = np.meshgrid(np.linspace(-rx, rx, max(2, int(2 * rx / adim) + 1)), np.linspace(-ry, ry, max(2, int(2 * ry / adim) + 1)))
    c, s = math.cos(a), math.sin(a)
    return (x + u * c - v * s).ravel(), (y + u * s + v * c).ravel()
def engel_hucreleri(nesneler, PW=80, PH=160):
    """(PH, PW) bool: STRUCTURE ve çit ayak izleri (yol bulma ızgarası). Katalogda olmayan yapılar için EK_OLCU'ya bak."""
    m = np.zeros((PH, PW), bool)
    for o in nesneler:
        k = KATALOG.get(o['name']); 
        if k is None:
            e = EK_OLCU.get(o['name'])
            if e is None: continue
            k = (*e, 'yapi')
        if k[2] not in ('yapi', 'cit'): continue
        x, y = _ayak(o['x'], o['y'], o['angle'], k[0], k[1])
        i, j = (x // HUCRE).astype(int), (y // HUCRE).astype(int)
        ok = (i >= 0) & (i < PW) & (j >= 0) & (j < PH); m[j[ok], i[ok]] = True
    return m
# görev yapıları (dekor değil): çakışma ve yol denetimi için (yarı x, yarı y) — INIZH FactionBuilding/CivilianBuilding/TechBuildings
EK_OLCU = {'AmericaCommandCenter': (60, 70), 'AmericaPowerPlant': (22, 30), 'AmericaBarracks': (55, 45), 'StanSchoolhouse02': (16, 16),
           'TechHospital': (35, 58), 'AmericaSupplyCenter': (44, 45), 'AmericaWarFactory': (53, 60), 'TechOilDerrick': (23, 21)}

class Dekor:
    """yol_payi: engel olan dekorun kenarı ile dalga yolu ekseni arası en az uzaklık (birim).
    Dogus_* waypoint'lerinin doğuş düzeni alanı (doğuya 120, kuzeye 120 birim) kendiliğinden boş kalır.
    kapali: ek yasak dikdörtgenler [(x0, x1, y0, y1)] dünya birimi. sinir: bitki + dekor toplamı üst sınırı."""
    def __init__(self, h, tohum=7, yol_payi=48.0, kucuk_payi=24.0, bos=45.0, sinir=350, kapali=()):
        self.h, self.rng, self.sinir, self.kapali = h, np.random.default_rng(tohum), sinir, list(kapali)
        self.yol_payi, self.kucuk_payi, self.bos = yol_payi, kucuk_payi, bos
        import nwharita as n
        self.n = n; self.PX, self.PY = n.PW * HUCRE, n.PH * HUCRE
        self.eksen = np.concatenate([np.array([((x + .5) * n.S * HUCRE, (n.DH - y - .5) * n.S * HUCRE) for x, y in e])
                                     for e in h.lane_pts.values()]) if h.lane_pts else np.zeros((0, 2))
        self.insa = np.isin(h.ccls[n.B:n.B + n.PH, n.B:n.B + n.PW], ['insa', 'us'])   # hücre sol-alt köşesine göre
        self.gecilmez = n.gecilmez_maske(h.hgt)
        self.korunan = [o for o in h.objects if not o['name'].startswith(('Tree', 'Bush'))]
        for o in h.objects:
            if any(k == 'waypointName' and v.startswith('Dogus_') for k, _, v in o['props']):
                self.kapali.append((o['x'] - 35, o['x'] + 120, o['y'] - 35, o['y'] + 120))
        self.eklenen, self.red, self.izler = [], 0, []            # izler: (x, y, a, rx, ry)
        self.bitki_say = len(h.objects) - len(self.korunan)

    # ---------- maske
    def yol_uzaklik(self, x, y):
        if not len(self.eksen): return np.full(np.shape(x), 1e9)
        return np.sqrt(((np.asarray(x)[..., None] - self.eksen[:, 0]) ** 2 + (np.asarray(y)[..., None] - self.eksen[:, 1]) ** 2).min(-1))
    def uygun(self, ad, x, y, a=0.0, pay=3.0, insa_ici=False):
        rx, ry, tur = KATALOG[ad]
        px, py = _ayak(x, y, a, rx, ry, pay)
        if px.min() < 12 or py.min() < 12 or px.max() > self.PX - 12 or py.max() > self.PY - 12: return False
        if any((px >= x0).any() and (px <= x1).any() and (py >= y0).any() and (py <= y1).any() and
               ((px >= x0) & (px <= x1) & (py >= y0) & (py <= y1)).any() for x0, x1, y0, y1 in self.kapali): return False
        i, j = (px // HUCRE).astype(int), (py // HUCRE).astype(int)
        if self.insa[j, i].any() and not (insa_ici and tur == 'kucuk'): return False     # inşa alanı boş kalır
        if self.gecilmez[j, i].any() and ad not in AGAC: return False
        if self.yol_uzaklik(px, py).min() < (self.kucuk_payi if tur == 'kucuk' else self.yol_payi): return False
        z = self.n.zemin(self.h.hgt, px, py)
        if z.max() - z.min() > (6.0 if tur == 'yapi' else 9.0): return False             # yamaçta havada kalmasın
        for o in self.korunan:
            wp = o['name'].startswith('*'); e = EK_OLCU.get(o['name'], (12, 12))
            if wp and any(v.startswith('Yol_') for k, _, v in o['props'] if k == 'waypointName'): continue   # yol payı zaten korur
            r = 25.0 if wp else max(e) + self.bos * (0.5 if tur == 'kucuk' else 1.0)
            if np.hypot(px - o['x'], py - o['y']).min() < r: return False
        for X, Y, A, RX, RY in self.izler:                                               # dekorlar üst üste binmez
            c, s = math.cos(-A), math.sin(-A); u, v = (px - X) * c - (py - Y) * s, (px - X) * s + (py - Y) * c
            if ((abs(u) <= RX) & (abs(v) <= RY)).any(): return False
            qx, qy = _ayak(X, Y, A, RX, RY); c, s = math.cos(-a), math.sin(-a)
            u, v = (qx - x) * c - (qy - y) * s, (qx - x) * s + (qy - y) * c
            if ((abs(u) <= rx + pay) & (abs(v) <= ry + pay)).any(): return False
        return True
    def koy(self, ad, x, y, a=0.0, can=None, zorunlu=False, insa_ici=False, pay=3.0):
        """Tek nesne. Uygun değilse False (zorunlu=True ise hata). can: % (≤35: yıkık model, garnizon almaz)."""
        assert ad in KATALOG and (ad in IZINLI_HULK or not YASAK.search(ad)), ad
        if self.bitki_say + len(self.eklenen) >= self.sinir or not self.uygun(ad, x, y, a, pay, insa_ici):
            assert not zorunlu, ('yer yok', ad, x, y); self.red += 1; return False
        rx, ry, tur = KATALOG[ad]
        if tur != 'kucuk' or rx > 6: self._ac(x, y, a, rx, ry)
        self.h.nesne(ad, x, y, angle=a % (2 * math.pi), **({} if can is None else dict(objectInitialHealth=int(can))))
        self.eklenen.append(self.h.objects[-1]); self.izler.append((x, y, a, rx, ry)); return True
    def _ac(self, x, y, a, rx, ry):
        """ayak izindeki üretici ağaçlarını kaldır"""
        c, s = math.cos(-a), math.sin(-a); kal = []
        for o in self.h.objects:
            u, v = (o['x'] - x) * c - (o['y'] - y) * s, (o['x'] - x) * s + (o['y'] - y) * c
            if o['name'].startswith(('Tree', 'Bush')) and o not in self.eklenen and abs(u) < rx + 6 and abs(v) < ry + 6: self.bitki_say -= 1
            else: kal.append(o)
        self.h.objects[:] = kal
    def _sec(self, l): return str(self.rng.choice(list(l)))
    def dene(self, adlar, x, y, r, a=None, can=None, deneme=25, **k):
        """merkez çevresinde (yarıçap r) uygun yer ara"""
        for _ in range(deneme):
            q, d = self.rng.uniform(0, 2 * math.pi), r * math.sqrt(self.rng.random()); ad = self._sec(adlar)
            aa = self.rng.uniform(0, 2 * math.pi) if a is None else a + self.rng.normal(0, .06)
            if self.koy(ad, x + d * math.cos(q), y + d * math.sin(q), aa, can, **k): return self.eklenen[-1]
        return None

    # ---------- kümeler (hepsi maskeye uyar; dönen değer: eklenen nesne sayısı)
    def yikinti(self, x, y, r=40, ev=1, moloz=6, enkaz=1, evler=None):
        """yıkık yapı + moloz + yanık araç"""
        b = len(self.eklenen)
        for _ in range(ev): self.dene(evler or EV, x, y, r * .6, can=self.rng.integers(8, 30))
        for _ in range(moloz): self.dene(MOLOZ, x, y, r)
        for _ in range(enkaz): self.dene(['BurntCarHulk', 'BurntTruckHulk'], x, y, r * 1.3)
        return len(self.eklenen) - b
    def avlu(self, x, y, a=0.0, ev=None, can=None, cit='PicketFence01', esya=3, ahir=True):
        """Kosova köy avlusu: ev, ahır, çevre duvarı/çiti (bir yanı açık), avlu eşyası"""
        b = len(self.eklenen); ev = ev or self._sec(EV); rx, ry, _ = KATALOG[ev]
        if not self.koy(ev, x, y, a, can): return 0
        c, s = math.cos(a), math.sin(a); yer = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
        if ahir: self.koy(self._sec(['BarnShed', 'Shack', 'RiverHouse01', 'BarnCoop']), *yer(rx + 34, ry * .2), a, can)
        if cit:
            L = KATALOG[cit][0]; gx, gy = rx + 14, ry + 30
            for u in np.arange(-gx + L, gx + 1, 2 * L): self.koy(cit, *yer(u, -gy), a, pay=0)
            for v in np.arange(-gy + L, gy - L + 1, 2 * L): self.koy(cit, *yer(-gx - 2, v + 2), a + math.pi / 2, pay=0)
        for _ in range(esya): self.dene(AVLU, *yer(0, -ry - 14), 20)
        return len(self.eklenen) - b
    def koy_kumesi(self, x, y, r=130, ev=6, yikik=0.5, a=0.0, cit=('PicketFence01', 'StoneWall02', 'WoodWall01')):
        """dağınık köy: ev avluları (yikik oranında yıkık) + ağaç + moloz"""
        b = len(self.eklenen); say = 0
        for _ in range(ev * 14):
            if say >= ev: break
            q, d = self.rng.uniform(0, 2 * math.pi), r * math.sqrt(self.rng.random()); yk = self.rng.random() < yikik
            k = self.avlu(x + d * math.cos(q), y + d * math.sin(q), a + self.rng.choice([0, math.pi / 2, math.pi]) + self.rng.normal(0, .12),
                          can=self.rng.integers(8, 30) if yk else self.rng.integers(75, 100), cit=self._sec(cit), esya=1 if yk else 2, ahir=self.rng.random() < .5)
            if k:
                say += 1; o = self.izler[-k]
                if yk: self.yikinti(o[0], o[1], 48, ev=0, moloz=3, enkaz=0)
        self.orman(x, y, r, ev, MESE); return len(self.eklenen) - b
    def sokak(self, p, q, ev_aralik=62, uzaklik=42, yikik=0.4, evler=None, direk=True, boya=True):
        """p->q düz sokak: iki yanda evler/dükkânlar (yüzü yola), direkler, döküntü; boya: zemini toprak yol yapar (dokulari_yenile gerekir)"""
        b = len(self.eklenen); p, q = np.array(p, float), np.array(q, float); L = np.hypot(*(q - p)); t = (q - p) / L; nrm = np.array([-t[1], t[0]])
        a = math.atan2(t[1], t[0]); evler = evler or [*EV, *DUKKAN]
        if boya: self.zemin_boya(p, q)
        for yan in (1, -1):
            for d in np.arange(ev_aralik / 2, L, ev_aralik):
                yk = self.rng.random() < yikik
                for _ in range(6):
                    ad = self._sec(evler); o = p + t * (d + self.rng.uniform(-6, 6)) + nrm * yan * (uzaklik * .55 + KATALOG[ad][1] + self.rng.uniform(0, 8))
                    if self.koy(ad, *o, a + (0 if yan < 0 else math.pi), self.rng.integers(8, 30) if yk else self.rng.integers(75, 100)):
                        if yk: self.yikinti(*(p + t * d + nrm * yan * uzaklik * .5), 22, ev=0, moloz=2, enkaz=0)
                        break
        if direk:
            for d in np.arange(10, L, 75): self.koy('OldWoodenTelephonePoll', *(p + t * d + nrm * uzaklik * .38), a)
        for _ in range(int(L // 80)): self.dene(SOKAK_ESYA, *(p + t * self.rng.uniform(0, L) + nrm * uzaklik * .3 * self.rng.choice([-1, 1])), 8)
        return len(self.eklenen) - b
    def yol_kenari(self, ad, aralik=110, bas=0.0, son=1.0, direk=True, enkaz=0.35, cit=0.25, tabela=True):
        """h.lane_pts[ad] boyunca: telefon direği dizisi, yer yer yanık araç, yıkık çit, tabela. bas/son: yolun 0-1 aralığı"""
        b = len(self.eklenen); n = self.n; e = np.array([((x + .5) * n.S * HUCRE, (n.DH - y - .5) * n.S * HUCRE) for x, y in self.h.lane_pts[ad]])
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(e, axis=0).T))]); yan = 1; ilk = True
        for d in np.arange(s[-1] * bas, s[-1] * son, aralik):
            i = min(np.searchsorted(s, d), len(e) - 2); t = e[i + 1] - e[i]; t = t / (np.hypot(*t) + 1e-9); nrm = np.array([-t[1], t[0]]); a = math.atan2(t[1], t[0])
            if direk: self.koy('OldWoodenTelephonePoll', *(e[i] + nrm * 32), a)
            if self.rng.random() < enkaz: self.koy(self._sec(['BurntCarHulk', 'BurntTruckHulk', 'BurntCarHulk']), *(e[i] - nrm * yan * 66), a + self.rng.uniform(-.7, .7))
            if self.rng.random() < cit:
                for k in range(3): self.koy(self._sec(['PicketFence01', 'PicketFence02']), *(e[i] + nrm * yan * 62 + t * 34 * k), a, pay=0)
            if tabela and ilk and self.koy('HighwaySign01', *(e[i] - nrm * 34), a): ilk = False
            yan = -yan
        return len(self.eklenen) - b
    def orman(self, x, y, r=60, n=12, turler=None):
        b = len(self.eklenen)
        for _ in range(n): self.dene(turler or CAM + CALI, x, y, r, deneme=6)
        return len(self.eklenen) - b
    def mevzi(self, x, y, a=0.0, parca=3):
        """terk edilmiş kum torbası mevzisi (a: baktığı yön)"""
        b = len(self.eklenen); c, s = math.cos(a), math.sin(a)
        for k in range(parca):
            v = (k - (parca - 1) / 2) * 27; self.koy('SandBagWall01', x - v * s, y + v * c, a + math.pi / 2, pay=0)
        self.dene(['AmmoCache', 'Crate01', '55GallonDrum'], x - 16 * c, y - 16 * s, 8); return len(self.eklenen) - b

    # ---------- zemin, denetim
    def zemin_boya(self, p, q, en=16.0):
        """p-q şeridini toprak yol dokusu yapar (yükseklik ve inşa hücreleri değişmez)"""
        n = self.n; YY, XX = np.mgrid[0:n.H, 0:n.W]; X, Y = (XX - n.B) * HUCRE, (YY - n.B) * HUCRE; p, q = np.array(p, float), np.array(q, float); d = q - p
        t = np.clip(((X - p[0]) * d[0] + (Y - p[1]) * d[1]) / (d @ d), 0, 1); m = np.hypot(X - p[0] - t * d[0], Y - p[1] - t * d[1]) < en
        self.h.ccls = np.where(m & np.isin(self.h.ccls, ['cali', 'orman']), 'yol', self.h.ccls); self.boyali = True
    def bitir(self):
        """zemini yeniden doku; özet döndür"""
        if getattr(self, 'boyali', False): self.h._doku()
        say = {}
        for o in self.eklenen: say[o['name']] = say.get(o['name'], 0) + 1
        return dict(dekor=len(self.eklenen), bitki=self.bitki_say, tur=len(say), red=self.red, engel=int(engel_hucreleri(self.eklenen).sum()), say=say)

def yol_denetimi(hgt, nesneler, ciftler, yaricap=1):
    """ciftler: [(ad, (x0, y0), (x1, y1))]. Uçurum + yapı/çit engelleriyle 8 yönlü yol; yaricap: birim yarıçapı (hücre).
    Hedef bir yapının içindeyse 9 hücre yakını yeter. Dönen: yolu olmayanlar"""
    from scipy import ndimage
    import nwharita as n
    k = n.gecilmez_maske(hgt) | engel_hucreleri(nesneler, n.PW, n.PH)
    acik = ~ndimage.binary_dilation(k, np.ones((2 * yaricap + 1,) * 2, bool)) if yaricap else ~k
    et, _ = ndimage.label(acik, np.ones((3, 3))); kotu = []
    def yakin(p, r):
        i, j = int(p[0] // HUCRE), int(p[1] // HUCRE); b = et[max(0, j - r):j + r + 1, max(0, i - r):i + r + 1]; return set(b[b > 0].tolist())
    for ad, a, b in ciftler:
        ic = 0 <= a[0] < n.PW * HUCRE and 0 <= a[1] < n.PH * HUCRE
        if not ic or k[int(a[1] // HUCRE), int(a[0] // HUCRE)] or not (yakin(a, yaricap) & yakin(b, 9)): kotu.append(ad)
    return kotu

def katalog_denetle(run):
    """INIZH.big'de her ad var mı, modeli yazılı mı, ölçüsü/türü katalogla aynı mı"""
    from bigtool import big_list
    import os
    d, o = big_list(os.path.join(run, 'INIZH.big')); D = {}
    for ad, (a, s) in o.items():
        if ad.lower().endswith('.ini') and 'object' in ad.lower():
            t = re.sub(r';.*|//.*', '', d[a:a + s].decode('latin1').replace('\r', ''))
            for m in re.finditer(r'^(Object|ObjectReskin)[ \t]+(\S+)[ \t]*(\S*)[^\n]*\n(.*?)(?=^(?:Object|ObjectReskin)[ \t]|\Z)', t, re.S | re.M): D[m[2]] = (m[3], m[4])
    def al(ad, k):
        while ad in D:
            m = re.search(r'^\s*%s\s*=\s*(.*?)\s*$' % k, D[ad][1], re.M)
            if m: return m[1]
            ad = D[ad][0]
    hata = []
    for ad, (rx, ry, tur) in KATALOG.items():
        if ad not in D: hata.append((ad, 'nesne yok')); continue
        if not (al(ad, 'Model') or al(ad, 'ModelName')): hata.append((ad, 'model yok'))
        kind, cit = al(ad, 'KindOf') or '', al(ad, 'FenceWidth')
        g = 'yapi' if 'STRUCTURE' in kind.split() else 'cit' if cit else 'arac' if 'VEHICLE' in kind else 'kucuk' if 'CLEARED_BY_BUILD' in kind or 'SHRUBBERY' in kind else 'sabit'
        if g != tur: hata.append((ad, 'tür', g, tur))
        r = al(ad, 'GeometryMajorRadius')
        if tur in ('yapi', 'cit') and abs(float(r) - rx) > .01: hata.append((ad, 'yarı x', r, rx))
        zincir, x = '', ad
        while x in D: zincir, x = zincir + D[x][1], D[x][0]
        if 'LifetimeUpdate' in zincir: hata.append((ad, 'LifetimeUpdate: silinir'))
    for ad, v in EK_OLCU.items():
        r = (al(ad, 'GeometryMajorRadius'), al(ad, 'GeometryMinorRadius'))
        if tuple(float(x) for x in r) != tuple(map(float, v)): hata.append((ad, 'EK_OLCU', r, v))
    return hata
if __name__ == '__main__':
    h = katalog_denetle(sys.argv[1]); print(len(KATALOG), 'ad;', 'hata' if h else 'hepsi INIZH.big ile uyumlu'); print(*h, sep='\n'); sys.exit(bool(h))
