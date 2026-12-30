"""Görev 6-7'nin nwharita'ya eklediği parçalar (nwharita.py değişmez): tepeli harita, kenar paylı doğuş, sayaç/bayrak yardımcıları."""
import etiketler67                                   # METIN'i genişletir; nwharita'dan önce olmalı
from nwharita import *
KUCUK, KUCUK_ESIT, ESIT, BUYUK_ESIT, BUYUK = range(5)          # Scripts.h Parameter::ComparisonType
SAYAC = 'MAP:NW_K01_Sayac'                                     # 'Sonraki dalga:' bütün görevlerde aynı etiket
BIZ, KUZEY = 'team' + OYUNCU, math.pi / 2
def bayrak(ad, v): return act('SET_FLAG', P(5, s=ad), P(8, int(v)))
def bayrak_mi(ad, v): return cond('FLAG', P(5, s=ad), P(8, int(v)))
def sayi_mi(ad, k, n): return cond('COUNTER', P(4, s=ad), P(6, k), P(0, n))
def yok_oldu(ad): return cond('NAMED_DESTROYED', P(14, s=ad))
def goster(etiket): return act('DISPLAY_TEXT', P(25, s=etiket))
def doldur(takim, wp): return act('CREATE_REINFORCEMENT_TEAM', P(3, s=takim), P(7, s=wp))
def izle(takim, yol): return act('TEAM_FOLLOW_WAYPOINTS', P(3, s=takim), P(24, s=yol), P(8, 0))
def avlan(takim): return act('TEAM_HUNT', P(3, s=takim))
def ac(wp, r): return act('MAP_REVEAL_AT_WAYPOINT', P(7, s=wp), P(1, r=r), P(11, s=OYUNCU))

class TepeliHarita(Harita):
    """tepeler: 'insa' içinde yükseltilecek (x0, x1, y0, y1) dikdörtgenleri. Üstü düz kalır, çevresi RAMPA hücrede iner (uçurum eşiğinin altında).
    patika: arazi ve doku için yol, ama dalga yolu değil (waypoint üretmez)."""
    BOY, RAMPA = 40, 8
    def __init__(self, yollar, insa, us, dogus, tohum, tepeler=(), patika=(), kisit=True):
        self.tepeler, self.patika = list(tepeler), dict(patika)
        super().__init__({**yollar, **self.patika}, insa, us, dogus, tohum, kisit)
        self.dalga_yollari = {k: self.lane_pts[k] for k in yollar}
    def _insa_siniri(self):
        super()._insa_siniri()
        if not self.tepeler: return
        YY, XX = np.mgrid[0:H, 0:W]; ek = np.zeros((H, W))
        for x0, x1, y0, y1 in self.tepeler:
            ax, bx, ay, by = x0 * S + B, (x1 + 1) * S + B, (DH - y1 - 1) * S + B, (DH - y0) * S + B
            d = np.hypot(np.maximum(np.maximum(ax - XX, XX - bx), 0), np.maximum(np.maximum(ay - YY, YY - by), 0))
            ek = np.maximum(ek, self.BOY * np.clip(1 - d / self.RAMPA, 0, 1))
        us = np.isin(self.ccls, ['us']); assert not ek[us].any(), 'rampa üs düzlüğüne taşıyor'
        ic = self.insa_hucreleri(); self.hgt = np.clip(self.hgt.astype(int) + np.round(ek).astype(int), 0, 255).astype(np.uint8)
        c4 = np.stack([self.hgt[:-1, :-1], self.hgt[:-1, 1:], self.hgt[1:, :-1], self.hgt[1:, 1:]])
        assert (c4.max(0) == c4.min(0))[ic].all(), 'tepe üstü düz değil'
    def yol_noktalari(self, kuzey=150.0, dogu=85.0, guney=40.0, bati=0.0):
        """nwharita.yol_noktalari ile aynı adlar; yalnız dalga yolları, dört kenar paylı"""
        for ad, e in self.dalga_yollari.items():
            sec = []; son = None
            for x, y in e:
                wx, wy = (x + 0.5) * S * CELL, (DH - y - 0.5) * S * CELL
                if not (bati <= wx <= PW * CELL - dogu and guney <= wy <= PH * CELL - kuzey): continue
                if son is None or math.dist((wx, wy), son) >= 80: sec.append((wx, wy)); son = (wx, wy)
            self.dogus_wp[ad] = 'Dogus_' + ad; self.wp('Dogus_' + ad, *sec[0]); once = None
            for i, (x, y) in enumerate(sec):
                k = self.wp('Yol_%s_%02d' % (ad, i + 1), x, y, path='Yol_' + ad)
                if once: self.wp_links.append((once, k))
                once = k

def acilis(liste):
    """[([eylemler], bekleme sn)] -> Acilis1.. betikleri"""
    r = []
    for i, (acts, bekle) in enumerate(liste, 1):
        r.append(script('Acilis%d' % i, [sayac_doldu('Acilis%d' % i)], acts + ([sayac('Acilis%d' % (i + 1), bekle)] if bekle else []), comment='Acilis sinematigi'))
    return r
def konusma(ad, etiketler, son):
    """ad1, ad2 ... zinciri: her altyazı okunduktan sonra sıradaki; sonunda `son` sayacı dolar. (ilk eylemler, betikler) döner."""
    adim = lambda i: [soz(etiketler[i]), sayac(ad + str(i + 2) if i + 1 < len(etiketler) else son, yazi_araligi(etiketler[i]))]
    return adim(0), [script(ad + str(i + 1), [sayac_doldu(ad + str(i + 1))], adim(i)) for i in range(1, len(etiketler))]
def aciklama(dalga): return ', '.join('%s: %s' % (l, ' + '.join('%dx %s' % (n, u) for u, n in us)) for l, us in dalga.items())
