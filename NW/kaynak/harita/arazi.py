"""ZeroHour-NW doğal arazi ve yerleşim kütüphanesi. Kullanım: README.md
Üretilmiş bir nwharita.Harita (ya da alt sınıfı: Harita345, TepeliHarita) üzerinde çalışır; nwharita.py değişmez.
Kilitli yerler (yol koridoru, inşa/us/kent hücreleri, doğuş ağzı, tepeler) aynen kalır; gerisi yeniden yoğrulur.
EA içeriği kopyalanmaz: yalnız INI'de adı doğrulanmış nesne, yol ve doku adları."""
import json, math, os, re, struct, sys
import numpy as np
from scipy import ndimage
import nwharita as n
import dekor
from dekor import Dekor, EV, AHIR, DUKKAN, MOLOZ, AVLU, MESE, KATALOG, EK_OLCU

# ------------------------------------------------------------------ katalog ekleri (INIZH.big CivilianProp / CivilianUnit)
KATALOG.update({'Fountain1': (16, 16, 'kucuk'), 'StreetLamp': (4, 4, 'kucuk'), 'BusStop': (10, 5, 'kucuk'), 'ScareCrow': (4, 4, 'kucuk'),
                'MarketVender01': (10, 9, 'kucuk'), 'BurningTrashPile': (8, 7, 'kucuk'), 'HorseDrawnCart': (11, 4, 'arac'),
                'TruckWork': (16, 7, 'arac'), 'FarmerTruck': (11, 4, 'arac'), 'CarEuroVan2': (11, 5, 'arac')})
YANIK = ['BurntCarHulk', 'BurntCarHulk', 'BurntTruckHulk']
SAGLAM = ['CarCompact', 'CarSedan01', 'CarEuroVan1', 'CarEuroVan2', 'TruckFarmer', 'FarmerTruck', 'Tractor', 'TruckWork']
CAM = ['TreePineSnow', 'TreeSpruceSnow', 'TreeFir06Snow', 'TreeFir07Snow', 'TreeFir08Snow', 'TreePine3snow', 'TreePine4snow', 'TreePine5snow',
       'TreeSpruce03Snow', 'TreeSpruce04Snow']
CALI = ['Bush12Snow', 'Bush13Snow', 'Bush14Snow']
KAYA = {'RockClusterSmallSnow01': 8, 'RockClusterMediumSnow01': 14, 'RockClusterLargeSnow01': 22, 'Boulders': 8}
# Roads.ini: ad -> genişlik (birim)
YOL_TIP = {'TwoLaneOld2Snow': 60, 'TwoLaneOld3Snow': 60, 'TwoLane': 35, 'TwoLaneDark': 35, 'DirtRoadSnow': 60, 'DirtRoadTracks': 52, 'DirtRoad2': 33,
           'GravelRoadSnow': 33, 'GravelRoad': 33, 'Cobblestone': 30, 'DirtPath1': 10, 'DirtPath2': 10, 'Sidewalk2': 16, 'CrossWalk': 20}
# Dokusunda saydam uç karosu olmayan türler oyunda küt kesiliyor (22.12 görüntüleri): aynı genişlikte karşılığı çizilir
YOL_YERINE = {'DirtRoad2': 'GravelRoadSnow', 'Cobblestone': 'GravelRoadSnow', 'GravelRoad': 'GravelRoadSnow'}
P1, P2, KESKIN, BIRLES = 2, 4, 0x40, 0x80                 # MapObject.h FLAG_ROAD_*

# dokular: (Terrain.ini adı, genişlik, öncelik, önizleme rengi)
DOKU = {'kar': ('SnowType6', 4, 2, (226, 231, 237)), 'kar2': ('SnowType7', 4, 2.5, (208, 212, 216)), 'cim': ('GrassLargeType1Snow', 6, 3, (168, 178, 150)),
        'kuru': ('GrassMediumType27brown', 4, 3.5, (158, 146, 112)), 'beton': ('ConcreteMediumType1Snow', 4, 4, (178, 178, 182)),
        'toprak': ('DirtSnowType1', 4, 5, (152, 134, 112)), 'camur': ('DirtMediumType15Snow', 4, 6, (128, 110, 92)),
        'tarla': ('CropsType1', 4, 5.5, (150, 140, 82)), 'kaya': ('RocksMediumType1Snow', 4, 7, (128, 124, 120)), 'ucurum': ('CliffMediumType15snow', 4, 8, (100, 97, 96))}
ADLAR = list(DOKU)

def dalgali(tohum, olcek, sekil=None, kivrim=0.0):
    """0-1 arası düzgün gürültü (yüzdelik dağılımı eşit). olcek: hücre cinsinden dalga boyu; kivrim: alan bükme (hücre)."""
    sekil = sekil or (n.H, n.W); r = np.random.default_rng(tohum); t = np.zeros(sekil); g = 1.0
    for o in range(4):
        s = olcek / 2 ** o
        if s < 1.5: break
        a = ndimage.gaussian_filter(r.standard_normal(sekil), s / 2.6, mode='reflect'); t += g * a / a.std(); g *= 0.5
    if kivrim:
        dy, dx = [(dalgali(tohum + 91 + i, olcek * 1.3, sekil) - .5) * 2 * kivrim for i in (0, 1)]
        Y, X = np.mgrid[0:sekil[0], 0:sekil[1]]; t = ndimage.map_coordinates(t, [Y + dy, X + dx], order=1, mode='reflect')
    s = t.std(); return .5 * (1 + np.vectorize(math.erf)((t - t.mean()) / (s * math.sqrt(2))))
def sirt(tohum, olcek, kivrim=6.0):
    """sırt çizgili gürültü 0-1 (1 = sırt)"""
    a = 1 - np.abs(2 * dalgali(tohum, olcek, kivrim=kivrim) - 1); b = 1 - np.abs(2 * dalgali(tohum + 7, olcek * .45, kivrim=kivrim * .5) - 1)
    return np.clip(.72 * a + .28 * b * a, 0, 1)
def yumusak(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def poli_uzaklik(X, Y, pts):
    """(uzaklık, eğri boyunca konum) — parçalı doğruya"""
    en = np.full(np.shape(X), 1e9); yer = np.zeros(np.shape(X)); s = 0.0
    for p, q in zip(pts[:-1], pts[1:]):
        dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy) + 1e-9
        t = np.clip(((X - p[0]) * dx + (Y - p[1]) * dy) / L ** 2, 0, 1); d = np.hypot(X - p[0] - t * dx, Y - p[1] - t * dy)
        m = d < en; en = np.where(m, d, en); yer = np.where(m, s + t * L, yer); s += L
    return en, yer
def ornekle(pts, adim):
    """parçalı doğruyu eşit aralıkla örnekler (uçlar korunur)"""
    p = np.array(pts, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; k = max(1, int(round(s[-1] / adim)))
    t = np.linspace(0, s[-1], k + 1); return np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]
def egri(pts, adim=95):
    """denetim noktalarından geçen yumuşak yol (dünya birimi)"""
    if len(pts) < 3: return ornekle(pts, adim)
    p = [tuple(2 * np.array(pts[0], float) - np.array(pts[1], float))] + list(pts) + [tuple(2 * np.array(pts[-1], float) - np.array(pts[-2], float))]
    return ornekle(n.catmull(p, 24), adim)

class Arazi:
    """tohum: rastgelelik. sertlik: kenar dağlarının yükseklik çarpanı. duzluk: köy düzlükleri [(x0,x1,y0,y1)] tasarım birimi
    (h.duzluk varsa kendiliğinden eklenir). kilit: ek korunan köşeler (H, W) bool. butce: haritadaki toplam nesne üst sınırı."""
    def __init__(self, h, tohum=1, sertlik=1.0, duzluk=(), kilit=None, butce=690):
        self.h, self.tohum, self.sertlik, self.butce = h, tohum, sertlik, butce
        self.rng = np.random.default_rng(tohum); self.duzluk = list(getattr(h, 'duzluk', ())) + list(duzluk)
        self.ek_kilit, self.yollar, self.tarlalar, self.parklar, self._dk = kilit, [], [], [], None
        self.YY, self.XX = np.mgrid[0:n.H, 0:n.W]; self.X, self.Y = (self.XX - n.B) * n.CELL, (self.YY - n.B) * n.CELL
        h.objects[:] = [o for o in h.objects if not o['name'].startswith(('Tree', 'Bush'))]          # bitkiyi bu kütüphane koyar
        self._kilit(); self._yogur()

    # ---------------------------------------------------------------- arazi
    def _kilit(self):
        h = self.h; cx = np.clip((self.XX - n.B) // n.S, 0, n.DW - 1); cy = n.DH - 1 - np.clip((self.YY - n.B) // n.S, 0, n.DH - 1)
        sinif = h.design[cy, cx]; sehir = np.isin(sinif, n.SEHIR); ic = np.zeros((n.H, n.W), bool); duz = h.insa_hucreleri()
        for dy in (0, 1):
            for dx in (0, 1): ic[dy:n.H - 1 + dy, dx:n.W - 1 + dx] |= duz
        self.uzak = np.full((n.H, n.W), 1e9); self.eksen = {}
        for ad, e in h.lane_pts.items():
            p = [((x + .5) * n.S * n.CELL, (n.DH - y - .5) * n.S * n.CELL) for x, y in e[::4]] + [((e[-1][0] + .5) * n.S * n.CELL, (n.DH - e[-1][1] - .5) * n.S * n.CELL)]
            p = self._kenara_uzat(p); self.eksen[ad] = p
            self.uzak = np.minimum(self.uzak, poli_uzaklik(self.X, self.Y, p)[0] / n.CELL)
        oyun = (self.XX >= n.B - 1) & (self.XX <= n.W - n.B) & (self.YY >= n.B - 1) & (self.YY <= n.H - n.B)      # tasarım ızgarası kenar payına taşmaz
        k = (sehir & oyun) | ic | (self.uzak < 5.0)
        for x0, x1, y0, y1 in getattr(h, 'tepeler', ()):                               # TepeliHarita: tepe + rampa
            r = getattr(h, 'RAMPA', 6) + 1
            k |= (h.ccls != 'dag') & (self.XX >= x0 * n.S + n.B - r) & (self.XX <= (x1 + 1) * n.S + n.B + r) & (self.YY >= (n.DH - y1 - 1) * n.S + n.B - r) & (self.YY <= (n.DH - y0) * n.S + n.B + r)
        if self.ek_kilit is not None: k |= self.ek_kilit
        self.K = k; self.insa_k = ic
        self.D = np.full((n.H, n.W), 0.0)
        for x0, x1, y0, y1 in self.duzluk:
            self.D[(self.XX >= n.B + x0 * n.S) & (self.XX <= n.B + x1 * n.S) & (self.YY >= n.B + (n.DH - y1) * n.S) & (self.YY <= n.B + (n.DH - y0) * n.S)] = 1
        self.D = np.clip(ndimage.gaussian_filter(self.D, 2.2) * 1.25, 0, 1)
    def _kenara_uzat(self, p):
        """yolun harita kenarına açılan ucunu yükseklik haritasının sonuna dek uzatır (vadi ağzı)"""
        p = [tuple(map(float, q)) for q in p]; PX, PY, pay = n.PW * n.CELL, n.PH * n.CELL, n.B * n.CELL
        for uc in (0, -1):
            a = np.array(p[uc]); b = np.array(p[1 if uc == 0 else -2]); v = a - b; L = np.hypot(*v)
            if L < 1e-6 or not (a[0] < 45 or a[0] > PX - 45 or a[1] < 45 or a[1] > PY - 45): continue
            v = v / L; q = a + v * (pay + 60) / max(abs(v).max(), .5); p = [tuple(q)] + p if uc == 0 else p + [tuple(q)]
        return p
    def _zar(self, K, T):
        """kilitli köşeler arasında gerilmiş zar: Laplace çözümü (her yerde sürekli taban)"""
        from scipy.sparse import coo_matrix, diags
        from scipy.sparse.linalg import spsolve
        H, W = K.shape; ix = np.arange(H * W).reshape(H, W); I, J = [], []
        for a, b in ((ix[:, :-1], ix[:, 1:]), (ix[:-1], ix[1:])):
            I += [a.ravel(), b.ravel()]; J += [b.ravel(), a.ravel()]
        I, J = np.concatenate(I), np.concatenate(J); A = coo_matrix((np.ones(len(I)), (I, J)), shape=(H * W,) * 2).tocsr(); L = diags(np.asarray(A.sum(1)).ravel()) - A
        k = K.ravel(); u = np.where(k, T.ravel(), 0.0).astype(float); f = ~k
        u[f] = spsolve(L[f][:, f].tocsc(), A[f][:, k] @ u[k]); return u.reshape(H, W)
    def _yogur(self):
        h, t = self.h, self.tohum; eski = h.hgt.astype(float); K = self.K
        eski[K & (self.uzak < 5) & ~self.insa_k] = np.minimum(eski, 62)[K & (self.uzak < 5) & ~self.insa_k] if not getattr(h, 'tepeler', ()) else eski[K & (self.uzak < 5) & ~self.insa_k]
        taban = self._zar(K, eski); d = ndimage.distance_transform_edt(~K)
        ex, ey = np.minimum(self.XX, n.W - 1 - self.XX), np.minimum(self.YY, n.H - 1 - self.YY)
        e = np.minimum(ex, ey * 1.0) + (dalgali(t + 1, 26) - .5) * 16                    # kenar uzaklığı, gürültüyle eğrilir
        E = 1 - yumusak(e, 8, 40)                                                          # 1 = dış kenar, 0 = vadi içi
        genis = 5 + 10 * dalgali(t + 2, 30)                                                # etek genişliği: yer yer dik, yer yer uzun
        etek = 1 - np.exp(-(d / genis) ** 1.7)
        buyuk, kucuk = dalgali(t + 3, 34, kivrim=6), dalgali(t + 4, 11, kivrim=3); sr = sirt(t + 5, 24)
        ic_tepe = 6 + 30 * yumusak(buyuk, .35, 1) * (.5 + .5 * kucuk)                      # vadi içi: alçak yuvarlak tepeler
        dag = 22 + 175 * self.sertlik * (.35 * buyuk + .65 * sr) * (.45 + .55 * dalgali(t + 6, 48))
        kab = (ic_tepe * (1 - E) + dag * E) * etek
        kab *= 1 - .9 * self.D * (1 - .6 * E)                                              # köy düzlüğü
        # kaya çıkması: yalnız yer yer basamaklanır
        self.kaya_maske = yumusak(dalgali(t + 8, 16, kivrim=4), .62, .8) * yumusak(kab, 22, 45)
        b = 24.0; q = kab / b + (dalgali(t + 9, 9) - .5) * .7; f = q - np.floor(q); bas = b * (np.floor(q) + yumusak(f, .33, .72)) - (q * b - kab)
        kab = kab * (1 - self.kaya_maske) + bas * self.kaya_maske
        yeni = taban + kab + (dalgali(t + 10, 4) - .5) * 5 * np.clip(d / 4, 0, 1) * (.35 + .65 * (1 - self.D))
        yeni = ndimage.gaussian_filter(yeni, .7) * .6 + yeni * .4
        w = np.clip(d / 3.0, 0, 1); yeni = np.where(K, eski, taban * (1 - w) + yeni * w)
        self._yaz_yukseklik(yeni); self.E, self.d, self.kabarti = E, d, kab
    def _yaz_yukseklik(self, z):
        h = self.h; h.hgt = np.clip(np.round(z), 0, 255).astype(np.uint8); h.hgt_kisitsiz = h.hgt.copy(); h.cliff = n.ucurum_maske(h.hgt); self._dk_gec()
        eg = self.egim(); c = h.ccls.copy(); bos = ~np.isin(c, n.SEHIR) & ~self.K
        c[bos] = 'cali'; c[bos & (np.pad(eg, ((0, 1), (0, 1)), mode='edge') > 7.5)] = 'dag'; h.ccls = c
    def _dk_gec(self):
        if self._dk is not None: self._dk.gecilmez = n.gecilmez_maske(self.h.hgt)
    def egim(self, yay=.8):
        """hücre eğimi (birim/hücre), H-1 x W-1"""
        z = ndimage.gaussian_filter(self.h.hgt.astype(float), yay) * n.HSCALE
        gx = (z[:-1, 1:] - z[:-1, :-1] + z[1:, 1:] - z[1:, :-1]) / 2; gy = (z[1:, :-1] - z[:-1, :-1] + z[1:, 1:] - z[:-1, 1:]) / 2; return np.hypot(gx, gy)

    # ---------------------------------------------------------------- yollar
    def yol(self, pts, tip='GravelRoadSnow', birles=(False, False), yumusat=True, oy=True, adim=120, keskin=False):
        """Motorun yol nesnesi (Roads.ini adı). pts: dünya birimi. birles: uç, başka tür yola saydam geçişle biner (FLAG_ROAD_JOIN).
        oy: yatak kesiti düzlenir (kilitli köşelere dokunmaz). Dönen: örneklenmiş noktalar"""
        assert tip in YOL_TIP, tip
        tip = YOL_YERINE.get(tip, tip)
        q = egri(pts, adim) if yumusat else np.array(pts, float); en = YOL_TIP[tip]
        if oy: self._yatak(q, en)
        self.yollar.append(dict(tip=tip, pts=[tuple(map(float, a)) for a in q], birles=tuple(birles), keskin=keskin, en=en)); return q
    def _yatak(self, q, en):
        z = self.h.hgt.astype(float); uz, yer = poli_uzaklik(self.X, self.Y, q); L = float(np.hypot(*np.diff(np.array(q), axis=0).T).sum())
        s = np.arange(0, L + 10, 10.0); p = np.array(q); sp = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        px, py = np.interp(s, sp, p[:, 0]), np.interp(s, sp, p[:, 1])
        prof = ndimage.map_coordinates(z, [py / n.CELL + n.B, px / n.CELL + n.B], order=1, mode='nearest'); prof = ndimage.gaussian_filter1d(prof, 4 if en > 20 else 1.5, mode='nearest')
        w = 1 - yumusak(uz, en / 2 + 6, en / 2 + (46 if en > 20 else 16)); w[self.K] = 0
        self._yaz_yukseklik(z * (1 - w) + np.interp(yer, s, prof) * w)
    def ana_yollar(self, tipler, uc=None):
        """uc: {ad: [ek noktalar]} yolun iç ucunu başka yere bağlar (yalnız görsel; dalga yolu değişmez).
        {h.lane_pts adı: yol tipi}: dalga yolunun tam üstüne gerçek yol; var olan yola 45 birim yaklaşınca ona bağlanıp biter"""
        for ad, tip in tipler.items():
            p = ornekle(list(self.eksen[ad]) + list((uc or {}).get(ad, ())), 120); kes = len(p); bag = False
            for i, a in enumerate(p):
                yakin = [(math.dist(a, b), tuple(b)) for y in self.yollar for b in ornekle(y['pts'], 12)]
                if i > 2 and yakin and min(yakin)[0] < 45: kes, bag = i, min(yakin)[1]; break
            p = list(map(tuple, p[:kes])) + ([tuple(bag)] if bag is not False else [])
            if len(p) > 1: self.yol(p, tip, (False, True), yumusat=False, oy=False)

    # ---------------------------------------------------------------- yerleşim
    @property
    def dk(self):
        """dekor.Dekor örneği (ilk kullanımda kurulur; görev nesneleri ve waypoint'ler o ana dek konmuş olmalı)"""
        if self._dk is None: self._dk = Dekor(self.h, tohum=self.tohum + 50, sinir=self.butce - 60)
        return self._dk
    def _bos(self, x, y, pay):
        return all(poli_uzaklik(np.array([x]), np.array([y]), y_['pts'])[0][0] > y_['en'] / 2 + pay for y_ in self.yollar)
    def _yolda(self, ad, x, y, a, pay=2):
        """nesnenin ayağı bir yolun üstüne biniyor mu"""
        rx, ry, _ = KATALOG[ad]; px, py = dekor._ayak(x, y, a, rx, ry)
        return any((poli_uzaklik(px, py, y_['pts'])[0] < y_['en'] * .42 + pay).any() for y_ in self.yollar)
    def koy(self, ad, x, y, a=0.0, can=None, yolda=False, **k):
        """tek dekor; yol nesnesinin üstüne binmez (yolda=True ile izin)"""
        if not yolda and self._yolda(ad, x, y, a) or KATALOG[ad][2] == 'yapi' and self._tarlada(ad, x, y, a): return False
        return self.dk.koy(ad, x, y, a, can, **k)
    def _tarlada(self, ad, x, y, a):
        px, py = dekor._ayak(x, y, a, *KATALOG[ad][:2])
        return any(((abs((px - X) * math.cos(A) + (py - Y) * math.sin(A)) < w) & (abs((py - Y) * math.cos(A) - (px - X) * math.sin(A)) < b)).any() for X, Y, w, b, A in self.tarlalar)
    def serp(self, adlar, x, y, r, adet=1, a=None, can=None, yolda=False, deneme=14, **k):
        """merkez çevresine rastgele adet nesne"""
        s = 0
        for _ in range(adet):
            for _ in range(deneme):
                q, d = self.rng.uniform(0, 2 * math.pi), r * math.sqrt(self.rng.random()); ad = str(self.rng.choice(list(adlar)))
                if self.koy(ad, x + d * math.cos(q), y + d * math.sin(q), self.rng.uniform(0, 6.28) if a is None else a + self.rng.normal(0, .1), can, yolda, **k): s += 1; break
        return s
    def _can(self, yikik, hasarli=.3):
        u = self.rng.random(); r = self.rng.integers
        return int(r(8, 30)) if u < yikik else int(r(40, 65)) if u < yikik + (1 - yikik) * hasarli else int(r(80, 100))
    def ev(self, x, y, a=0.0, can=100, ad=None, avlu=.6, cit=None):
        """ev + yaşam izi: moloz ya da avlu eşyası, bazen ahır, arka bahçe çiti, meyve ağacı"""
        ad = ad or str(self.rng.choice(list(EV))); rx, ry, _ = KATALOG[ad]
        if not self.koy(ad, x, y, a, can): return False
        self._yasam(ad, x, y, a, can, avlu, cit); return True
    def _yasam(self, ad, x, y, a, can, avlu, cit=None):
        """evin çevresi: moloz / avlu eşyası, ahır, çit, ağaç"""
        rx, ry, _ = KATALOG[ad]; c, s = math.cos(a), math.sin(a); yer = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
        if can <= 35:
            self.serp(MOLOZ, x, y, max(rx, ry) + 20, int(self.rng.integers(2, 5)))
            if self.rng.random() < .3: self.serp(YANIK, x, y, rx + 34)
        elif self.rng.random() < avlu:
            self.serp(AVLU, *yer(0, ry + 18), 18, int(self.rng.integers(1, 3)))
            if self.rng.random() < .35: self.koy(str(self.rng.choice(['BarnShed', 'Shack', 'RiverHouse01'])), *yer(self.rng.choice([-1, 1]) * (rx + 26), ry * .6), a + self.rng.normal(0, .15), can)
        if self.rng.random() < avlu * .8:                                                    # arka bahçe: üç yanı çitli, eksik parçalı
            cit = cit or str(self.rng.choice(['PicketFence01', 'StoneWall02', 'WoodWall01'])); L = KATALOG[cit][0]; gx, gy = rx + 10, ry + 44
            for u in np.arange(-gx + L, gx + 1, 2 * L):
                if self.rng.random() < .8: self.koy(cit, *yer(u, gy), a, pay=0)
            for yan in (-1, 1):
                for v in np.arange(ry + L, gy - L + 1, 2 * L):
                    if self.rng.random() < .75: self.koy(cit, *yer(yan * gx, v), a + math.pi / 2, pay=0)
        if self.rng.random() < .5: self.serp(MESE, *yer(0, ry + 26), 16)
    def sokak(self, pts, tip='GravelRoadSnow', yikik=.4, sik=(56, 96), geri=(6, 20), bosluk=.18, evler=None, dukkan=0.0, direk=True, arac=.5, birles=(True, False), ciz=True, merkez=None):
        """Gerçek yol + iki yanında düzensiz aralıklı evler. sik: ev aralığı (alt, üst); geri: yoldan çekilme; bosluk: boş parsel oranı;
        yikik: 0-1 ya da f(t) (t: sokak boyunca 0-1); dukkan: dükkân oranı; merkez: (x, y, r) — uzaklaştıkça evler seyrelir."""
        kay = [tuple(map(float, a)) for a in egri(pts, 120)]; ciz = ciz and not any(y['pts'] == kay for y in self.yollar)     # önceden ar.yol ile çizildiyse yineleme
        q = self.yol(pts, tip, birles) if ciz else np.array(kay); en = YOL_TIP[tip]; p = ornekle(q, 6); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; L = s[-1]; konan = []
        def yer(d):
            i = int(np.clip(np.searchsorted(s, d), 1, len(p) - 1)); t = p[i] - p[i - 1]; t = t / (np.hypot(*t) + 1e-9); return p[i], t, np.array([-t[1], t[0]]), math.atan2(t[1], t[0])
        for yan in (1, -1):
            d = self.rng.uniform(18, 45)
            while d < L - 12:
                o, t, nr, a = yer(d); seyrek = 0 if merkez is None else np.clip(math.dist(o, merkez[:2]) / merkez[2] - .5, 0, .8)
                yk = yikik(d / L) if callable(yikik) else yikik
                if self.rng.random() > bosluk + seyrek:
                    for _ in range(5):
                        ad = str(self.rng.choice(list(DUKKAN if self.rng.random() < dukkan else (evler or EV)))); g = en / 2 + self.rng.uniform(*geri) + KATALOG[ad][1]
                        yr = (ad, *(o + nr * yan * g), a + (0 if yan > 0 else math.pi) + self.rng.normal(0, .07), self._can(yk))
                        if self.koy(*yr): konan.append(yr); d += KATALOG[ad][0] - 20; break
                    else: d += 13; continue                                                   # yer yok: parseli biraz ötede dene
                elif self.rng.random() < .5: self.serp(MESE + CALI, *(o + nr * yan * (en / 2 + 28)), 16, 2)
                d += self.rng.uniform(*sik)
        for yr in konan: self._yasam(*yr, .6)                                                 # önce bütün evler, sonra eşya: moloz komşu parseli kapatmasın
        if direk:
            d = self.rng.uniform(8, 30)
            while d < L: o, t, nr, a = yer(d); self.koy('OldWoodenTelephonePoll', *(o + nr * (en / 2 + 5)), a); d += self.rng.uniform(70, 95)
        for _ in range(int(round(arac * L / 90))):
            o, t, nr, a = yer(self.rng.uniform(15, max(16, L - 15))); yk = yikik(.5) if callable(yikik) else yikik; yan = self.rng.choice([-1, 1])
            self.arac(*(o + nr * yan * (en / 2 + 2)), a, yanik=self.rng.random() < .35 + .5 * yk)
        return len(konan)
    def arac(self, x, y, a=None, yanik=False):
        """yanık ya da sağlam sivil araç (yol kenarında park; dalga yolundan ≥48)"""
        a = self.rng.uniform(0, 6.28) if a is None else a + (self.rng.uniform(-.8, .8) if yanik else self.rng.normal(0, .08) + self.rng.choice([0, math.pi]))
        return self.koy(str(self.rng.choice(YANIK if yanik else SAGLAM)), x, y, a, None if yanik else int(self.rng.integers(60, 100)), yolda=True, pay=1)
    def park(self, x, y, r=55, a=0.0, cocuk=True):
        """küçük park: çeşme, patika, bank, lamba, çocuk oyuncağı, ağaç halkası"""
        self.parklar.append((x, y, r)); R = self.rng; c, s = math.cos(a), math.sin(a); yer = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
        self.koy('Fountain1', x, y, a)
        self.yol([yer(-r, -6), yer(-r * .4, 5), yer(-19, 0)], 'DirtPath2', adim=30, oy=False); self.yol([yer(19, 0), yer(r * .5, -7), yer(r, 4)], 'DirtPath2', adim=30, oy=False)
        for u, v, k in ((-27, 14, .4), (25, 17, -.5), (4, -28, 3.1)): self.koy('ParkBench', *yer(u, v), a + k)
        for u, v in ((-34, -12), (33, 12)): self.koy('StreetLamp', *yer(u, v), a)
        if cocuk: self.koy('Swing', *yer(r * .62, -r * .55), a + .2); self.koy('Slide', *yer(r * .3, -r * .72), a - .5)
        for _ in range(int(r / 5)):
            q = R.uniform(0, 6.28); k = r * R.uniform(.78, 1.1); self.koy(str(R.choice(MESE + CALI[:1])), x + k * math.cos(q), y + k * math.sin(q), R.uniform(0, 6.28), pay=1)
        self.dk.kapali.append((x - r * .8, x + r * .8, y - r * .8, y + r * .8))              # sonradan gelen evler parka girmesin (parkı sokaktan önce kur)
    def tarla(self, x, y, w=120, b=80, a=0.0, cit=True):
        """ekili tarla: ürün dokusu, demetler, korkuluk, yer yer çit"""
        self.tarlalar.append((x, y, w / 2, b / 2, a)); c, s = math.cos(a), math.sin(a); yer = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
        self.koy('ScareCrow', *yer(self.rng.uniform(-w / 5, w / 5), self.rng.uniform(-b / 5, b / 5)), a)
        for u in np.arange(-w / 2 + 14, w / 2 - 8, 30):
            if self.rng.random() < .55: self.koy(str(self.rng.choice(['CropBundle', 'Haystack', 'CropPile'])), *yer(u, self.rng.uniform(-b / 3, b / 3)), self.rng.uniform(0, 6))
        if cit:
            for v, uu in ((-b / 2 - 3, 1), (b / 2 + 3, 1)):
                for u in np.arange(-w / 2 + 16, w / 2, 32):
                    if self.rng.random() < .5: self.koy('PicketFence01', *yer(u, v), a, pay=0)
    def meydan(self, x, y, r=40, tezgah=3):
        """dükkânlı küçük meydan: tezgâh, durak, araba"""
        self.serp(['MarketVender01'], x, y, r, tezgah); self.serp(['BusStop'], x, y, r); self.serp(['HorseDrawnCart', 'Cart', 'StackedBoxes', 'Crate01', 'TrashCan01'], x, y, r, tezgah)
    def barikat(self, x, y, a=0.0):
        """yolu yarım kapatan terk edilmiş barikat (a: yolun yönü)"""
        c, s = math.cos(a + math.pi / 2), math.sin(a + math.pi / 2)
        for u, ad in ((-19, 'CarJunk01'), (22, 'RoadBarricade01')): self.koy(ad, x + u * c, y + u * s, a + (math.pi / 2 if ad == 'CarJunk01' else 0) + self.rng.normal(0, .12), yolda=True, pay=0)
        self.serp(['BurningTrashPile', 'TirePile', 'WoodBeams01', '55GallonDrum'], x, y, 40, 3, yolda=True); self.arac(x + 40 * c + 14, y + 40 * s, a, True)
    def yol_izi(self, ad, aralik=(120, 210), bas=.05, son=.9, yanik=.6):
        """dalga yolu boyunca düzensiz döküntü: enkaz, direk hattı, çit artığı, tabela, moloz"""
        p = ornekle(self.eksen[ad], 6); s = np.arange(len(p)) * 6.0; L = s[-1]; d = L * bas
        while d < L * son:
            i = min(len(p) - 2, int(d / L * (len(p) - 1))); t = p[i + 1] - p[i]; t = t / np.hypot(*t); nr = np.array([-t[1], t[0]]); a = math.atan2(t[1], t[0]); yan = self.rng.choice([-1, 1]); u = self.rng.random()
            o = p[i] + nr * yan * self.rng.uniform(56, 74)
            if u < .5: self.arac(*o, a, self.rng.random() < yanik)
            elif u < .75: self.serp(MOLOZ + ['Tire', 'TirePile'], *o, 20, 2)
            else:
                for k in range(int(self.rng.integers(2, 4))): self.koy('PicketFence02', *(o + t * 31 * k), a + self.rng.normal(0, .08), pay=0)
            d += self.rng.uniform(*aralik)
        d = L * bas
        while d < L * son:
            i = min(len(p) - 2, int(d / L * (len(p) - 1))); t = p[i + 1] - p[i]; t = t / np.hypot(*t); self.koy('OldWoodenTelephonePoll', *(p[i] + np.array([-t[1], t[0]]) * 38), math.atan2(t[1], t[0])); d += 100

    # ---------------------------------------------------------------- zenginleştirme (23.12: nesne x1,8)
    EK_BUTCE = 550                                    # toplam ~1240: çoğu ağaç (mantık nesnesi değil)
    def zengin(self):
        """Var olan yerleşimin üstüne doğal kümeler: evlerin yanına yıkık komşu, odun, saman, çit, enkaz; yol kenarına hurda; tarla ve orman kıyısına
        yığın. Her nesne self.koy'dan geçer: dalga yolu, inşa alanı, doğuş ağzı, görev noktaları kapalı kalır. Yeni binaların hepsi yıkık (can <= %30):
        garnizona girilemez. Binası oynanışa giren harita (h.bina_ekleme = False, görev 5) yeni bina almaz. Yalnız oyunda çizildiği görülmüş adlar."""
        dk, R, h = self.dk, self.rng, self.h; self.butce += self.EK_BUTCE; dk.sinir = self.butce
        for o in h.objects:                                                                  # görev 1: ortadaki yıkıntının çevresi açık kalır
            for k, _, v in o['props']:
                if k == 'waypointName' and v.startswith('Dogus_'): dk.kapali.append((o['x'] - 60, o['x'] + 210, o['y'] - 60, o['y'] + 210))     # büyük dalganın düzeni taşmasın
            if o['name'] == 'NW_YikikBina': dk.kapali.append((o['x'] - 175, o['x'] + 175, o['y'] - 175, o['y'] + 175))
        yp = [(o['name'], o['x'], o['y'], o['angle']) for o in dk.eklenen if KATALOG[o['name']][2] == 'yapi' and not o['name'].startswith('CarJunk')]
        mantik = lambda: sum(KATALOG.get(o['name'], (0, 0, ''))[2] in ('yapi', 'cit', 'sabit', 'arac') for o in h.objects)
        dolu = lambda: mantik() >= n.MANTIK_SINIR - 60                                       # 60: görev nesneleri + çizgi roman kareleri
        say = dict(ev=0, hurda=0, yigin=0, cit=0); YIGIN = ['Lumber', 'WoodBeams01', 'Lumber']; SAMAN = ['Haystack', 'CropBundle', 'CropPile']
        def cit(x, y, a, k, ad, bosluk=.18):
            L = KATALOG[ad][0]
            for i in range(k):
                if R.random() > bosluk and not dolu(): say['cit'] += self.koy(ad, x + (i - k / 2) * 2 * L * math.cos(a), y + (i - k / 2) * 2 * L * math.sin(a), a + R.normal(0, .05), pay=0)
        if getattr(h, 'bina_ekleme', True):
            hedef = int(round(.8 * len(yp))) + 2; sira = list(R.permutation(len(yp)))
            for i in sira * 2:
                if say['ev'] >= hedef or dolu(): break
                ad, x, y, a = yp[i]; yeni = str(R.choice(['FarmHouse', 'GermanTownHouse1', 'GermanTownHouse2', 'MogadishuHouse01', 'MogadishuHouse05', 'Shack', 'RiverHouse01'])); rx, ry = KATALOG[ad][:2]; sx, sy = KATALOG[yeni][:2]
                for _ in range(8):
                    if R.random() < .6: u, v = R.choice([-1, 1]) * (rx + sx + R.uniform(12, 34)), R.uniform(-10, 10)       # aynı sıra
                    else: u, v = R.uniform(-22, 22), ry + sy + R.uniform(26, 48)                                             # arka parsel
                    X, Y = x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)
                    if self.koy(yeni, X, Y, a + R.normal(0, .12), int(R.integers(8, 30))):
                        say['ev'] += 1; self.serp(MOLOZ, X, Y, max(sx, sy) + 20, int(R.integers(2, 4))); yp.append((yeni, X, Y, a)); break
            for _ in range(1500):                                                            # yer kalmadıysa yeni mezra: yola yakın düzlükte 2-3 yıkık ev
                if say['ev'] >= hedef or dolu(): break
                x, y = R.uniform(45, n.PW * 10 - 45), R.uniform(45, n.PH * 10 - 45); u = dk.yol_uzaklik(x, y)
                if not 70 < u < 230: continue
                a = math.atan2(*(dk.eksen[np.hypot(dk.eksen[:, 0] - x, dk.eksen[:, 1] - y).argmin()] - (x, y))[::-1]) + math.pi / 2 + R.normal(0, .25)
                for k in range(int(R.integers(2, 4))):
                    ad = str(R.choice(['FarmHouse', 'MogadishuHouse01', 'GermanTownHouse1', 'Shack', 'RiverHouse01'])); X, Y = (x, y) if not k else (x + k * R.uniform(62, 78) * math.cos(a), y + k * R.uniform(62, 78) * math.sin(a))
                    if say['ev'] < hedef and self.koy(ad, X, Y, a + R.normal(0, .15), int(R.integers(8, 30))): say['ev'] += 1; self.serp(MOLOZ, X, Y, 46, int(R.integers(2, 4))); yp.append((ad, X, Y, a))
                    elif not k: break
        for ad, x, y, a in yp:                                                               # ev çevresi
            rx, ry = KATALOG[ad][:2]; yer = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)); yan = R.choice([-1, 1])
            if R.random() < .6: say['yigin'] += self.serp(YIGIN, *yer(yan * (rx + 9), R.uniform(-ry, ry) * .6), 7, 1, a + math.pi / 2)
            if R.random() < .45: say['yigin'] += self.serp(SAMAN if ad in ('FarmHouse', 'Shack', 'RiverHouse01') else ['Barrel03', '55GallonDrum', 'StackedBoxes', 'Crate01', 'TrashPile01'], *yer(-yan * (rx + 16), ry + 8), 13, int(R.integers(2, 4)))
            if R.random() < .4 and not dolu(): cit(*yer(0, ry + R.uniform(30, 46)), a, int(R.integers(2, 5)), str(R.choice(['PicketFence01', 'StoneWall02', 'WoodWall01'])))
            if R.random() < .3 and not dolu(): say['hurda'] += self.arac(*yer(R.uniform(-rx, rx), -ry - 14), a, True)
        for ad, p in self.eksen.items():                                                     # yol kenarı hurda kümeleri
            p = ornekle(p, 6); d = R.uniform(120, 200)
            while d / 6 < len(p) - 2 and not dolu():
                i = int(d / 6); t = p[i + 1] - p[i]; t = t / (np.hypot(*t) + 1e-9); nr = np.array([-t[1], t[0]]) * R.choice([-1, 1]); o = p[i] + nr * R.uniform(58, 86); a = math.atan2(t[1], t[0])
                say['hurda'] += self.arac(*o, a, R.random() < .8)
                if R.random() < .35: say['hurda'] += self.arac(*(o + t * R.uniform(26, 36) + nr * R.uniform(-4, 10)), a, True)
                say['yigin'] += self.serp(['Tire', 'TirePile', 'BurntRubble01', 'BurntRubble02', 'CementChunks01', 'TrashPile02'], *(o + nr * 6), 24, int(R.integers(1, 4))); d += R.uniform(170, 300)
        for x, y, w, b, a in self.tarlalar:                                                  # tarla kıyısı: çit sırası, saman öbeği
            for s_ in (-1, 1):
                if R.random() < .8: cit(x - s_ * (b + 5) * math.sin(a), y + s_ * (b + 5) * math.cos(a), a, int(2 * w / 32), 'PicketFence01', .35)
            say['yigin'] += self.serp(SAMAN, x + w * .8 * math.cos(a), y + w * .8 * math.sin(a), 26, 5)
        for _ in range(60):                                                                  # açık arazi: eski çit hattı, kesilmiş odun, çalılıkta tek enkaz
            x, y = R.uniform(30, n.PW * 10 - 30), R.uniform(30, n.PH * 10 - 30); a = R.uniform(0, 3.14); u = R.random()
            if u < .45: cit(x, y, a, int(R.integers(3, 7)), str(R.choice(['PicketFence02', 'StoneWall02'])), .3)
            elif u < .85: say['yigin'] += self.serp(YIGIN, x, y, 14, 3, a)
            elif not dolu(): say['hurda'] += self.arac(x, y, None, True)
        self.zengin_ozet = say; return say

    # ---------------------------------------------------------------- bitki ve kaya
    def _yasak_say(self):
        kap = ~np.isin(self.h.design, ['insa', 'us']); s = 0
        for k in n.YASAK_BOY:
            for r in range(n.DH - k + 1):
                for c in range(n.DW - k + 1):
                    if kap[r:r + k, c:c + k].all(): kap[r:r + k, c:c + k] = False; s += 1
        return s
    def nesne_say(self):
        """bugünkü toplam: nesneler + yol noktaları + inşa yasağı kutuları"""
        return len(self.h.objects) + sum(2 * (len(y['pts']) - 1) for y in self.yollar) + (self._yasak_say() if getattr(self.h, 'kisit', True) else 0)
    def kayalik(self, adet=22):
        """kaya çıkmaları ve dik yamaç diplerine kaya kümeleri"""
        eg = self.egim(); km = self.kaya_maske[:-1, :-1] + .5 * yumusak(eg, 5, 9); km = km * self._yakin_agirlik(6); km[self.K[:-1, :-1] | (eg < 2)] = 0; s = 0
        for _ in range(adet * 20):
            if s >= adet or km.sum() <= 0: break
            j, i = np.unravel_index(self.rng.choice(km.size, p=(km / km.sum()).ravel()), km.shape); x, y = (i - n.B + self.rng.random()) * n.CELL, (j - n.B + self.rng.random()) * n.CELL
            if self.uzak[j, i] < 6 or not self._bos(x, y, 26): continue
            ad = str(self.rng.choice(list(KAYA), p=[.35, .3, .2, .15])); self.h.nesne(ad, x, y, angle=self.rng.uniform(0, 6.28)); km[max(0, j - 2):j + 3, max(0, i - 2):i + 3] = 0; s += 1
        return s
    def _yakin_agirlik(self, r=8):
        """oynanabilir alanda 1, kenar payında dışarı doğru azalır"""
        dis = np.maximum.reduce([n.B - self.XX, self.XX - (n.W - 1 - n.B), n.B - self.YY, self.YY - (n.H - 1 - n.B), np.zeros_like(self.XX)]); return np.exp(-(dis / r) ** 2)[:-1, :-1]
    def ormanlar(self, toplam=None, kume=.8, calı=None):
        """Bitki: önce küme, sonra seyrek tek ağaç. toplam: haritanın bitki sonrası toplam nesnesi (varsayılan bütçe). Yamaçta çam, vadide yaprak döken."""
        adet = (toplam or self.butce) - self.nesne_say(); eg = self.egim(); t = self.tohum
        if adet <= 0: return 0
        g = dalgali(t + 20, 13, kivrim=4)[:-1, :-1]; yk = self._yakin_agirlik(7); E = self.E[:-1, :-1]
        uygun = ~self.K[:-1, :-1] & (eg < 11); yol = np.ones_like(uygun)
        Xm, Ym = self.X[:-1, :-1] + 5, self.Y[:-1, :-1] + 5
        for y in self.yollar: yol &= poli_uzaklik(Xm, Ym, y['pts'])[0] > y['en'] / 2 + 9
        for x, y, w, b, a in self.tarlalar:
            c, s = math.cos(a), math.sin(a); yol &= ~((abs((Xm - x) * c + (Ym - y) * s) < w + 6) & (abs((Ym - y) * c - (Xm - x) * s) < b + 6))
        if self._dk is not None:
            for x, y, a, rx, ry in self._dk.izler: yol &= np.hypot(Xm - x, Ym - y) > max(rx, ry) + 9
        for o in self.h.objects:
            if o['name'] in EK_OLCU: yol &= np.hypot(Xm - o['x'], Ym - o['y']) > max(EK_OLCU[o['name']]) + 14
        uygun &= yol; w = uygun * yk * yumusak(g, .55, .8) * (.25 + E + .5 * yumusak(eg, 1.5, 6)) * (1 - .7 * self.D[:-1, :-1])
        hucre = {}; konan = 0; R = self.rng; calı = CALI if calı is None else calı
        def koy(x, y, ad, ara):
            nonlocal konan
            i, j = int(x // n.CELL) + n.B, int(y // n.CELL) + n.B
            if not (1 <= i < n.W - 2 and 1 <= j < n.H - 2) or not uygun[j, i]: return False
            kx, ky = int(x // 20), int(y // 20)
            if any(math.dist((x, y), q) < ara for a in (-1, 0, 1) for b in (-1, 0, 1) for q in hucre.get((kx + a, ky + b), ())): return False
            hucre.setdefault((kx, ky), []).append((x, y)); self.h.nesne(ad, x, y, angle=R.uniform(0, 6.28)); konan += 1; return True
        for _ in range(4000):
            if konan >= adet * kume or w.sum() <= 0: break
            j, i = np.unravel_index(R.choice(w.size, p=(w / w.sum()).ravel()), w.shape); cx, cy = self.X[j, i] + 5, self.Y[j, i] + 5; m = int(R.integers(7, 22)); r = 9 * math.sqrt(m)
            cam = R.random() < .35 + .8 * E[j, i] + .1 * eg[j, i]; tur = list(R.choice(CAM, 3, replace=False)) if cam else MESE; uz = R.uniform(.55, 1); a = R.uniform(0, 3.14)
            for _ in range(m):
                if konan >= adet * kume: break
                u, v = R.normal(0, .55, 2) * r; v *= uz; koy(cx + u * math.cos(a) - v * math.sin(a), cy + u * math.sin(a) + v * math.cos(a), str(R.choice(calı)) if R.random() < .12 else str(R.choice(tur)), 11)
            w[max(0, j - 4):j + 5, max(0, i - 4):i + 5] *= .25
        w2 = uygun * yk * (.3 + yumusak(g, .3, .7)); ym = ndimage.distance_transform_edt(yol) ; w2 = w2 * np.where(ym < 4, 1.6, 1)
        for _ in range(9000):
            if konan >= adet or w2.sum() <= 0: break
            j, i = np.unravel_index(R.choice(w2.size, p=(w2 / w2.sum()).ravel()), w2.shape)
            koy(self.X[j, i] + R.uniform(0, 10), self.Y[j, i] + R.uniform(0, 10), str(R.choice(calı if R.random() < .4 else (CAM if R.random() < .3 + E[j, i] else MESE))), 24)
        return konan

    # ---------------------------------------------------------------- doku
    def _sinif(self):
        """hücre başına doku adı: eğim + yükseklik + nem gürültüsü; çim -> toprak -> kaya"""
        t = self.tohum; eg = self.egim(.9); ke = lambda a: a[:-1, :-1]; a, b, f = ke(dalgali(t + 30, 15, kivrim=4)), ke(dalgali(t + 31, 8, kivrim=2)), ke(dalgali(t + 32, 4))
        c = np.full(eg.shape, 'kar', dtype=object); s = eg + (f - .5) * 1.6 + (b - .5) * 1.4
        c[b > .6] = 'kar2'; c[(a > .56) & (b < .75)] = 'cim'; c[(a > .86) & (f > .3)] = 'kuru'; c[(a < .2) & (b > .3)] = 'toprak'
        c[(s > 3.0)] = 'cim'; c[(s > 3.4) & (a > .68)] = 'kuru'; c[s > 5.2] = 'toprak'; c[(s > 5.2) & (a < .22)] = 'kar2'; c[s > 7.2] = 'kaya'; c[s > 10.4] = 'ucurum'
        c[(ke(self.kaya_maske) > .55) & (s > 5.6)] = 'kaya'
        # orman altı: iğne yaprak ve kuru ot
        for o in self.h.objects:
            if o['name'].startswith('Tree'):
                i, j = int(o['x'] // n.CELL) + n.B, int(o['y'] // n.CELL) + n.B
                if 0 < i < n.W - 2 and 0 < j < n.H - 2 and c[j, i] in ('kar', 'kar2'): c[j, i] = 'cim'
        X, Y = ke(self.X) + 5, ke(self.Y) + 5
        for x, y, w, h_, an in self.tarlalar:
            co, si = math.cos(an), math.sin(an); u, v = (X - x) * co + (Y - y) * si, (Y - y) * co - (X - x) * si; ic = np.minimum(w - abs(u), h_ - abs(v)) + (b - .55) * 44 + (f - .5) * 14; c[ic > -14] = 'toprak'; c[ic > 0] = 'tarla'
        for x, y, r in self.parklar: c[np.hypot(X - x, Y - y) < r + (b - .5) * 40 + (f - .5) * 14] = 'cim'
        # inşa / kent zemini: yapı çevresi beton, arada donmuş toprak, çamur, kar
        hs = self.h.ccls[:-1, :-1]; insa = np.isin(hs, ['insa', 'us']); kent = np.isin(hs, ['kent'])
        k_ = lambda m, g: ndimage.distance_transform_edt(m) - ndimage.distance_transform_edt(~m) + (b - .5) * g + (f - .5) * 3 > 0 if m.any() else m
        insa, kent = k_(insa, 11), k_(kent, 9)                                                # sınır gürültüyle içeri-dışarı oynar: düz kenar kalmaz
        c[insa] = 'toprak'; c[insa & (a > .4)] = 'camur'; c[insa & (b > .6)] = 'kar2'; c[insa & (a < .2) & (b < .5)] = 'cim'; c[kent] = 'beton'; c[kent & (b > .6)] = 'camur'; c[kent & (b < .22)] = 'toprak'; c[kent & (a > .72)] = 'kar2'
        dz = ke(self.uzak) * n.CELL + (b - .5) * 50 + (f - .5) * 16; dis = ~insa & ~kent
        c[(dz < 62) & (a > .3) & dis] = 'cim'; c[(dz < 54) & dis] = 'kar2'; c[(dz < 46) & (a < .75) & dis] = 'camur'
        if self._dk is not None:
            for x, y, an, rx, ry in self._dk.izler:
                if rx > 11 and ry > 9: c[(np.hypot(X - x, Y - y) < max(rx, ry) + 4 + 16 * f) & ~np.isin(c, ['tarla'])] = 'toprak'
        for y in self.yollar:                                                                 # yatak ve banket: düzensiz genişlik
            u = poli_uzaklik(X, Y, y['pts'])[0]
            if y['en'] > 20: g = u - y['en'] / 2 - (b - .5) * 34 - (f - .5) * 14; c[g < 13] = 'toprak'; c[(g < 6) & (a > .28)] = 'camur'; c[(g < 9) & (b > .74)] = 'kar2'
        for o in self.h.objects:
            e = EK_OLCU.get(o['name'])
            if e is None: continue
            co, si = math.cos(o['angle']), math.sin(o['angle']); u, v = (X - o['x']) * co + (Y - o['y']) * si, (Y - o['y']) * co - (X - o['x']) * si; p = 10 + 22 * b; c[(abs(u) < e[0] + p) & (abs(v) < e[1] + p)] = 'beton'
        return self._gecis(self._temizle(np.vectorize(ADLAR.index)(c)))
    @staticmethod
    def _temizle(c):
        """tek hücrelik lekeleri komşusuna katar: geçiş karosu köşe/kenar olarak çizilebilsin"""
        for _ in range(3):
            y = np.pad(c, 1, mode='edge'); k = np.stack([y[1:-1, :-2], y[1:-1, 2:], y[:-2, 1:-1], y[2:, 1:-1]]); d = c.copy()
            for t in range(len(ADLAR)): d = np.where(((k == t).sum(0) >= 3) & (c != t), t, d)
            c = d
        return c
    @staticmethod
    def _kose(p):
        """hücre köşelerinde (0 GB, 1 GD, 2 KD, 3 KB) değen üç komşunun önceliği: 4 x 3 x H x W"""
        q = np.pad(p, 1, mode='edge'); al = lambda dx, dy: q[1 + dy:q.shape[0] - 1 + dy, 1 + dx:q.shape[1] - 1 + dx]
        return np.stack([np.stack([al(dx, 0), al(0, dy), al(dx, dy)]) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    @staticmethod
    def _katman(p):
        """(alt sınıf, üst sınıf, alt köşe maskesi, üst köşe maskesi, uygunsuz sınıf yükseltmesi). Motor hücre başına iki geçiş katmanı çizer (blend + extra)."""
        K = Arazi._kose(p); y = K > p; mn = np.where(y, K, 99).min((0, 1)); mx = np.where(y, K, -1).max((0, 1)); us = np.array([1, 2, 4, 8])[:, None, None]
        a = (y.any(1) * us).sum(0); b = ((K == mx).any(1) & y.any(1)); b = (b * us).sum(0) * (mx > mn); uc = (y & (K != mn) & (K != mx)).any((0, 1))
        kotu = lambda m: np.isin(m, (5, 10, 15)); cap = lambda m: np.isin(m, (1, 2, 4, 8, 7, 11, 13, 14)); don = lambda m: np.isin(m, (1, 4, 14, 11))
        yeni = np.where(kotu(b), mx, p); yeni = np.where((a > 0) & (uc | kotu(a) | (cap(a) & cap(b) & (don(a) != don(b)))), mn, yeni); return mn, mx, a, b, yeni
    @staticmethod
    def _gecis(c):
        """Her doku sınırı yumuşak geçişle çizilebilsin: iki katmanla anlatılamayan tek tük hücreyi komşu sınıfa yükseltir (sert karo kenarı kalmaz)."""
        sira = np.argsort(np.argsort([DOKU[a][2] for a in ADLAR])); p = sira[c]
        for _ in range(300):
            y = Arazi._katman(p)[4]
            if (y == p).all(): break
            p = y
        return np.argsort(sira)[p]
    def doku(self):
        """h.ctex/tile/blend/rest'i yazar (nwharita._doku yerine). Yalnız kullanılan dokular haritaya girer."""
        h = self.h; h.cliff = n.ucurum_maske(h.hgt); c = self._sinif(); var = sorted(set(c.ravel().tolist())); ys = {v: i for i, v in enumerate(var)}
        tex = [DOKU[ADLAR[v]] for v in var]; c = np.vectorize(ys.get)(c); W, H = n.W, n.H; ilk = np.r_[0, np.cumsum([t[1] ** 2 for t in tex])]; pri = [t[2] for t in tex]
        def karo(x, y, k): w = tex[k][1]; return (int(ilk[k] + (x // 2) % w + w * ((y // 2) % w)) << 2) + 2 * (y & 1) + (x & 1)
        tile, blend, ek = (np.zeros(W * H, np.int16) for _ in range(3)); liste, ix = [None], {}
        sira = np.argsort(np.argsort(pri)); geri = np.argsort(sira); mn, mx, ma, mb, yeni = self._katman(sira[c]); self.sert = int((yeni != sira[c]).sum())
        # köşe maskesi -> (yatay, dikey, sağ çapraz, sol çapraz, ters, uzun); WHeightMapEdit::blendSpecificTiles ile aynı anlam
        SEK = {9: (1, 0, 0, 0, 1, 0), 6: (1, 0, 0, 0, 0, 0), 3: (0, 1, 0, 0, 1, 0), 12: (0, 1, 0, 0, 0, 0), 2: (0, 0, 1, 0, 1, 0), 7: (0, 0, 1, 0, 1, 1), 4: (0, 0, 1, 0, 0, 0),
               14: (0, 0, 1, 0, 0, 1), 1: (0, 0, 0, 1, 1, 0), 11: (0, 0, 0, 1, 1, 1), 8: (0, 0, 0, 1, 0, 0), 13: (0, 0, 0, 1, 0, 1)}; CEVIR = (1, 4, 14, 11)
        def kayit(x, y, k, m, cev):
            v = list(SEK[m]); v[4] |= 2 if cev and (v[0] or v[1]) else 0; an = (karo(x, y, k), *v)
            if an not in ix: ix[an] = len(liste); liste.append(an)
            return ix[an]
        for y in range(H - 1):
            for x in range(W - 1):
                tile[y * W + x] = karo(x, y, int(c[y, x])); a, b = int(ma[y, x]), int(mb[y, x]); cev = a in CEVIR or b in CEVIR
                if a in SEK: blend[y * W + x] = kayit(x, y, int(geri[mn[y, x]]), a, cev and b in SEK)
                if b in SEK and a in SEK: ek[y * W + x] = kayit(x, y, int(geri[mx[y, x]]), b, cev)
        assert len(liste) < 16384 and ilk[-1] <= 1024, (len(liste), ilk[-1])
        cs = np.zeros((H, (W + 7) // 8), np.uint8)
        for y, x in zip(*np.nonzero(h.cliff)): cs[y, x >> 3] |= 1 << (x & 7)
        r = bytearray(cs.tobytes()) + struct.pack('<iiii', int(ilk[-1]), len(liste), 1, len(tex))
        for (ad, w, _, _), f in zip(tex, ilk): b = ad.encode(); r += struct.pack('<iiii', int(f), w * w, w, 0) + struct.pack('<H', len(b)) + b
        r += struct.pack('<ii', 0, 0)
        for b in liste[1:]: r += struct.pack('<i6Bii', *b, -1, 0x7ADA0000)
        h.ctex, h.tile, h.blend, h.extra, h.rest, h.nblend = c, tile, blend, ek, r, len(liste); self.tex = tex

    def _uclar(self, menzil=150.0):
        """boşta kalan yol uçları: yakındaki yola bağlanır (arada yapı yoksa); bağlanamayan uç saydam biter. Dönen: (bağlanan, saydam)"""
        PX, PY = n.PW * n.CELL, n.PH * n.CELL; bag = say = 0
        for k, y in enumerate(self.yollar):
            if y['en'] <= 20: continue
            for u in (0, -1):
                a = y['pts'][u]
                if not (0 < a[0] < PX and 0 < a[1] < PY): continue
                y['birles'] = (True, y['birles'][1]) if u == 0 else (y['birles'][0], True); en = None
                for j, z in enumerate(self.yollar):
                    if j == k or z['en'] <= 20: continue
                    q = ornekle(z['pts'], 8); d = np.hypot(q[:, 0] - a[0], q[:, 1] - a[1]); i = int(d.argmin())
                    if en is None or d[i] < en[0]: en = (float(d[i]), tuple(map(float, q[i])))
                if en is None or en[0] < 12: continue
                ic = y['pts'][1 if u == 0 else -2]; v, w = np.array(a) - ic, np.array(en[1]) - a; kos = float(v @ w / (np.hypot(*v) * np.hypot(*w) + 1e-9)); t = ornekle([a, en[1]], 6)
                dolu = self._dk is not None and any(np.hypot(*(t - (X, Y)).T).min() < max(rx, ry) + y['en'] / 2 - 4 for X, Y, _, rx, ry in self._dk.izler if min(rx, ry) > 9)
                if en[0] <= menzil and kos > -.2 and not dolu: y['pts'] = [en[1]] + y['pts'] if u == 0 else y['pts'] + [en[1]]; bag += 1
                else: say += 1
        return bag, say

    # ---------------------------------------------------------------- bitiş
    def bitir(self, agac=True, kaya=22, zengin=True):
        """ŞART, h.yaz'dan hemen önce: kaya + bitki (kalan bütçe), yol nesneleri, doku. Dönen: özet sözlüğü"""
        if zengin: self.zengin(); kaya = int(kaya * 1.5)
        uclar = self._uclar()
        if kaya: self.kayalik(kaya)
        nb = self.ormanlar() if agac else 0; self.doku(); h = self.h; ny = 0
        for y in self.yollar:
            son = len(y['pts']) - 2
            for i, (p, q) in enumerate(zip(y['pts'][:-1], y['pts'][1:])):
                for u, uc, bag in ((p, P1, y['birles'][0] and i == 0), (q, P2, y['birles'][1] and i == son)):
                    h.nesne(y['tip'], *u); h.objects[-1]['flags'] = uc | (BIRLES if bag else 0) | (KESKIN if y['keskin'] and uc == P1 else 0); ny += 1
        h._doku = self.doku                                                                   # Dekor.bitir() eski dokuyu geri yazmasın
        h._onizleme = lambda yol: tga(self, yol)
        return dict(yol_ucu=dict(baglanan=uclar[0], saydam=uclar[1]), toplam=self.nesne_say_son(), bitki=nb, yol_nesnesi=ny, yol=len(self.yollar), dekor=len(self._dk.eklenen) if self._dk else 0, red=self._dk.red if self._dk else 0, doku=[t[0] for t in self.tex], ucuncu_katman=int((h.extra != 0).sum()), sert_kenar=self.sert, ucurum_yuzde=round(100 * float(h.cliff[n.B:n.B + n.PH, n.B:n.B + n.PW].mean()), 1))
    def nesne_say_son(self): return len(self.h.objects) + (self._yasak_say() if getattr(self.h, 'kisit', True) else 0)

# ------------------------------------------------------------------ önizleme
def _dokular(rest):
    """BlendTileData kuyruğundan (ad, ilk karo, genişlik) listesi"""
    p = n.H * ((n.W + 7) // 8) + 12; k = struct.unpack_from('<i', rest, p)[0]; p += 4; r = []
    for _ in range(k):
        f, _, w, _ = struct.unpack_from('<iiii', rest, p); L = struct.unpack_from('<H', rest, p + 16)[0]; r.append((rest[p + 18:p + 18 + L].decode(), f, w)); p += 18 + L
    return r
def _golge(z):
    gy, gx = np.gradient(z.astype(float) * n.HSCALE / n.CELL); return np.clip((.45 * gx * -1 - .55 * gy * -1 + .75) / np.sqrt(1 + gx ** 2 + gy ** 2) / .75, .35, 1.4)
RENK = {t[0]: t[3] for t in DOKU.values()}
def tga(ar, yol):
    """<ad>.tga 128x128 (seçim ekranı küçük resmi), nwharita._onizleme ile aynı biçim"""
    from PIL import Image
    s = np.s_[n.B:n.B + n.PH, n.B:n.B + n.PW]; R = np.array([t[3] for t in ar.tex], float)[ar.h.ctex[s]] * _golge(ar.h.hgt)[s][..., None]; X, Y = ar.X[s] + 5, ar.Y[s] + 5
    for y in ar.yollar:
        if y['en'] > 20: R[poli_uzaklik(X, Y, y['pts'])[0] < y['en'] * .4] = (95, 88, 82)
    for o in ar.h.objects:
        i, j = int(o['x'] // n.CELL), int(o['y'] // n.CELL)
        if 0 <= i < n.PW and 0 <= j < n.PH:
            if o['name'].startswith('Tree'): R[j, i] = (62, 88, 66)
            elif o['name'] in EK_OLCU: R[max(0, j - 2):j + 3, max(0, i - 2):i + 3] = (60, 90, 200)
            elif KATALOG.get(o['name'], (0, 0, ''))[2] == 'yapi': R[j:j + 2, i:i + 2] = (150, 92, 70)
    a = np.asarray(Image.fromarray(R.clip(0, 255).astype(np.uint8)).resize((128, 128), Image.BILINEAR)); d = np.dstack([a[..., 2], a[..., 1], a[..., 0], np.full(a.shape[:2], 255, np.uint8)])
    open(yol, 'wb').write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, 128, 128, 32, 0) + d.astype(np.uint8).tobytes() + bytes(8) + b'TRUEVISION-XFILE.\x00')
def onizleme(harita, png, K=1.0, kenar=True, yollar=True, noktalar=()):
    """Bitmiş .map dosyasından renkli kuşbakışı PNG: yükseklik gölgesi + doku + yol + nesne. kenar: oynanamaz payı da çizer; yollar: dalga yolu çizgileri."""
    from PIL import Image, ImageDraw
    from mapfmt import read_map
    m = read_map(open(harita, 'rb').read()); hg = np.frombuffer(m['HeightMapData'][1]['data'], np.uint8).reshape(n.H, n.W); bt = m['BlendTileData'][1]
    ti = np.frombuffer(bt['tile'], '<i2').reshape(n.H, n.W) >> 2; tx = _dokular(bt['rest']); c = np.searchsorted([f for _, f, _ in tx], ti, 'right') - 1
    R = np.array([RENK.get(a, (170, 170, 170)) for a, _, _ in tx], float)[c]; R[-1], R[:, -1] = R[-2], R[:, -2]; g = int(4 * K) or 1; w, h = int(n.W * 10 * K), int(n.H * 10 * K); al = Image.BICUBIC
    rz = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((w, h), al))
    im = np.dstack([rz(ndimage.gaussian_filter(R[..., k], .5)) for k in range(3)]) * _g2(rz(ndimage.gaussian_filter(hg.astype(float), .4)), K)[..., None]
    im *= (1 + (np.random.default_rng(0).random((h, w)) - .5) * .07)[..., None]; im = Image.fromarray(im.clip(0, 255).astype(np.uint8)[::-1]); d = ImageDraw.Draw(im); o0 = n.B * 10 * K; XY = lambda x, y: (o0 + x * K, h - o0 - y * K)
    ob = m['ObjectsList'][1]; wid = {}; YR = {'Two': (92, 90, 90), 'Dir': (120, 98, 76), 'Gra': (140, 130, 118), 'Cob': (125, 120, 115), 'Sid': (170, 170, 170)}
    for p, q in zip(ob[:-1], ob[1:]):
        if p['flags'] & P1 and q['flags'] & P2:
            e = YOL_TIP.get(p['name'], 30) * .9 * K; f = YR.get(p['name'][:3], (120, 110, 100)); A, B_ = XY(p['x'], p['y']), XY(q['x'], q['y']); d.line([A, B_], fill=f, width=max(1, int(e)))
            for u in (A, B_): d.ellipse((u[0] - e / 2, u[1] - e / 2, u[0] + e / 2, u[1] + e / 2), fill=f)
    def kutu(o, rx, ry, f, ck=(35, 32, 30), kay=0):
        co, s = math.cos(o['angle']), math.sin(o['angle']); d.polygon([(a + kay, b + kay) for a, b in (XY(o['x'] + u * co - v * s, o['y'] + u * s + v * co) for u, v in ((-rx, -ry), (rx, -ry), (rx, ry), (-rx, ry)))], fill=f, outline=ck)
    agac = []
    for o in ob:
        p = {a: b for a, _, b in o['props']}; a = o['name']
        if 'waypointID' in p: wid[p['waypointID']] = (o['x'], o['y'], p['waypointName']); continue
        if a.startswith('NW_') or o['flags'] & 6: continue
        if a.startswith(('Tree', 'Bush')): agac.append(o); continue
        e, kt = EK_OLCU.get(a), KATALOG.get(a); can = p.get('objectInitialHealth', 100)
        if e: kutu(o, *e, (55, 60, 60), None, 4 * K); kutu(o, *e, (84, 112, 205))
        elif a in KAYA: x, y = XY(o['x'], o['y']); r = KAYA[a] * .7 * K; d.ellipse((x - r, y - r, x + r, y + r), fill=(120, 116, 112), outline=(70, 68, 66))
        elif kt:
            f = ((92, 60, 52) if can <= 35 else (186, 128, 84) if can <= 70 else (196, 78, 58)) if kt[2] == 'yapi' else (96, 74, 52) if kt[2] == 'cit' else (28, 26, 26) if 'Burnt' in a else (60, 130, 200) if kt[2] == 'arac' else (150, 118, 74)
            if a == 'Fountain1': f = (120, 180, 220)
            if kt[2] == 'yapi': kutu(o, kt[0], kt[1], (60, 60, 60), None, 4 * K)
            kutu(o, max(kt[0], 2), max(kt[1], 1), f)
        else: x, y = XY(o['x'], o['y']); d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(40, 70, 230))
    for o in agac:
        x, y = XY(o['x'], o['y']); r = (4 if o['name'][0] == 'B' else 7.5) * K; q = 3 * K; d.ellipse((x - r + q, y - r + q, x + r + q, y + r + q), fill=(88, 94, 92))
        f = (118, 124, 88) if o['name'][0] == 'B' else (112, 104, 76) if 'Oak' in o['name'] or 'Maple' in o['name'] else (52, 82, 60); d.ellipse((x - r, y - r, x + r, y + r), fill=f, outline=(40, 56, 44))
    if yollar:
        for a, b in m['WaypointsList'][1]: d.line([XY(*wid[a][:2]), XY(*wid[b][:2])], fill=(225, 40, 40), width=1)
        for x, y, a in wid.values():
            if a.startswith('Dogus_') or a == 'InitialCameraPosition': X, Y = XY(x, y); d.ellipse((X - 6, Y - 6, X + 6, Y + 6), fill=(230, 0, 0) if a[0] == 'D' else (0, 170, 220))
    for i, (x, y) in enumerate(noktalar, 1): X, Y = XY(x, y); d.ellipse((X - 9, Y - 9, X + 9, Y + 9), outline=(255, 0, 255), width=3); d.text((X + 11, Y - 6), str(i), fill=(255, 0, 255))
    d.rectangle((*XY(0, n.PH * 10), *XY(n.PW * 10, 0)), outline=(0, 0, 0)) if kenar else None
    if not kenar: im = im.crop((int(o0), int(o0), w - int(o0), h - int(o0)))
    os.makedirs(os.path.dirname(os.path.abspath(png)), exist_ok=True); im.save(png); return png
def _g2(z, K):
    gy, gx = np.gradient(z * n.HSCALE / (1 / K)); return np.clip(1 - .5 * (gx + gy), .45, 1.3)

def perspektif(harita, png, x, y, uzak=330.0, yuk=300.0, w=960, h=600):
    """Oyun kamerasına yakın eğik görünüm (kabaca): (x, y) noktasına güneyden bakar. Duvar/simetri denetimi için."""
    from PIL import Image
    gec = png + '.ust.png'; onizleme(harita, gec, K=1.0, yollar=False); ust = np.asarray(Image.open(gec)).astype(float)[::-1]; os.remove(gec)
    from mapfmt import read_map
    m = read_map(open(harita, 'rb').read()); Z = np.asarray(Image.fromarray(np.frombuffer(m['HeightMapData'][1]['data'], np.uint8).reshape(n.H, n.W).astype(np.float32) * n.HSCALE).resize((ust.shape[1], ust.shape[0]), Image.BICUBIC)).copy()
    for o in m['ObjectsList'][1]:                                                          # nesneler kaba blok olarak yükselir
        a = o['name']; k = KATALOG.get(a); e = EK_OLCU.get(a)
        if o['flags'] & 6 or a.startswith(('NW_', '*')) or not (k or e): continue
        yk = 26 if a.startswith('Tree') else 5 if a.startswith('Bush') else 30 if e else {'yapi': 24, 'cit': 6, 'arac': 7}.get(k[2], 4); rx, ry = e or (k[0], k[1]); r = 6 if a.startswith('Tree') else max(1, rx)
        px, py = dekor._ayak(o['x'], o['y'], o['angle'], r, 6 if a.startswith('Tree') else max(1, ry), 0, 1.0); i, j = np.clip((px + n.B * 10).astype(int), 0, Z.shape[1] - 1), np.clip((py + n.B * 10).astype(int), 0, Z.shape[0] - 1); Z[j, i] = Z[j, i].max() + yk
    cx, cy = x + n.B * 10, y + n.B * 10; cz = Z[int(np.clip(cy, 0, Z.shape[0] - 1)), int(np.clip(cx, 0, Z.shape[1] - 1))]; gx, gy, gz = cx, cy - uzak, cz + yuk; im = np.full((h, w, 3), (196, 206, 216), float); dolu = np.full(w, h); f = w / (2 * math.tan(math.radians(25)))
    eg = math.atan2(yuk, uzak); u = np.arange(w) - w / 2; d = 60.0
    while d < 1900:                                                                         # voksel uzayı: yakından uzağa sütun doldurma
        X_, Y_ = gx + u * d / f / math.cos(eg) * 1.0, np.full(w, gy + d); ok = (X_ >= 0) & (X_ < Z.shape[1] - 1) & (Y_ >= 0) & (Y_ < Z.shape[0] - 1); i, j = np.clip(X_.astype(int), 0, Z.shape[1] - 1), np.clip(Y_.astype(int), 0, Z.shape[0] - 1)
        dz = gz - Z[j, i]; ac = np.arctan2(dz, d) - eg; sy = np.clip((h / 2 + f * np.tan(np.clip(ac, -1.2, 1.2))).astype(int), 0, h)
        for k in np.nonzero(ok & (sy < dolu))[0]: im[sy[k]:dolu[k], k] = ust[j[k], i[k]]; dolu[k] = sy[k]
        d += 1.5 + d * .002
    Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(png); return png

# ------------------------------------------------------------------ görsel test kopyası
def goruntu_kopyasi(harita, kok, noktalar=None, sn=6.0):
    """Bitmiş <Ad>.map'ten <kok>/<Ad>_G/ üretir: düşman birimi, dalga, yenilgi, giriş yok; harita açık; kamera `noktalar`ı (dünya birimi, 6 adet)
    sırayla gösterir. <kok>/kareler.json'a {Ad_G: [her noktanın ortasındaki mantık karesi]} işlenir. Dönen: (yol, kareler)"""
    from mapfmt import read_map, write_map
    m = read_map(open(harita, 'rb').read()); kd = os.path.dirname(os.path.abspath(harita)); ad = os.path.basename(harita)[:-4] + '_G'; hd = os.path.join(kok, ad); ob = m['ObjectsList'][1]; yeni = []
    S = m['SidesList'][1]; ks = [{k: v for k, _, v in s['dict']} for s in S['sides']]; oyuncu = next(i for i, s in enumerate(ks) if s['playerIsHuman'])
    sahip = {}
    for t in S['teams']: t = {k: v for k, _, v in t}; sahip[t['teamName']] = t['teamOwner']
    for o in ob:
        p = {k: v for k, _, v in o['props']}
        if sahip.get(p.get('originalOwner'), '') == n.DUSMAN:
            if o['name'] not in EK_OLCU and KATALOG.get(o['name'], (0, 0, 'yok'))[2] == 'yok': continue
            o['props'] = [(k, t, 'team' if k == 'originalOwner' else v) for k, t, v in o['props']]
        yeni.append(o)
    ob[:] = yeni; kimlik = max(v for o in ob for k, _, v in o['props'] if k == 'waypointID'); noktalar = noktalar or [n.dxy(x, y) for x, y in ((10, 4), (5, 10), (14, 14), (6, 20), (14, 26), (10, 33))]
    kalip = next(o for o in ob if o['name'] == '*Waypoints/Waypoint')
    for i, (x, y) in enumerate(noktalar, 1):
        w = 'Goruntu_%d' % i; d = {'uniqueID': w, 'waypointName': w, 'waypointID': kimlik + i}
        ob.append(dict(kalip, x=float(x), y=float(y), z=0.0, props=[(k, t, d.get(k, v)) for k, t, v in kalip['props'] if k != 'waypointPathLabel1']))
    S['teams'] = [t for t in S['teams'] if not any(k == 'teamUnitType1' for k, _, _ in t)]
    b = [n.script('Goruntu_Basla', [n.TRUE], [n.act('MAP_REVEAL_ALL_PERM', n.P(11, s=n.OYUNCU)), n.act('DISABLE_INPUT'), n.sayac('Goruntu1', .2)], comment='yalniz goruntu kopyasi')]
    for i in range(1, len(noktalar) + 1):
        b.append(n.script('Goruntu%d' % i, [n.sayac_doldu('Goruntu%d' % i)], [n.kamera('Goruntu_%d' % i, 0)] + ([n.sayac('Goruntu%d' % (i + 1), sn)] if i < len(noktalar) else [])))
    S['scripts'] = [[('S', x) for x in b] if i == oyuncu else [] for i in range(len(S['scripts']))]
    os.makedirs(hd, exist_ok=True); yol = os.path.join(hd, ad + '.map'); open(yol, 'wb').write(write_map(m))
    for a, y in (('map.ini', 'map.ini'), ('map.str', 'map.str'), (ad[:-2] + '.tga', ad + '.tga')):
        if os.path.exists(os.path.join(kd, a)): open(os.path.join(hd, y), 'wb').write(open(os.path.join(kd, a), 'rb').read())
    # %150 hız: kare başına ort. 1,5 sayaç adımı (30 Hz) -> 1 oyun sn = 20 kare
    kareler = [int(round(20 * (.2 + i * sn + sn * .6))) + 2 for i in range(len(noktalar))]; j = os.path.join(kok, 'kareler.json'); v = json.load(open(j)) if os.path.exists(j) else {}
    v[ad] = kareler; json.dump(v, open(j, 'w'), indent=1, sort_keys=True); return yol, kareler
def yol_adlari(run):
    """INIZH.big Roads.ini'deki yol/köprü adları (dogrula.ea_adlari['Object']'e eklenir)"""
    from bigtool import big_list
    d, o = big_list(os.path.join(run, 'INIZH.big')); a, s = next(v for k, v in o.items() if k.lower() == 'data\\ini\\roads.ini')
    return set(re.findall(r'^(?:Road|Bridge)\s+(\S+)', d[a:a + s].decode('latin1'), re.M))
