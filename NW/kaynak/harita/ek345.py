"""Görev 3-5 için nwharita eki (ortak modül değişmez): kent zemini, zorunlu dağ, düz sokak, dört kenardan doğuş,
kapalı devriye yolu, sayaç/bayrak kısayolları."""
import math
import numpy as np
from scipy import ndimage
import nwharita as n
from nwharita import *
from scriptdefs import PT

n.CLS_TEX['kent'] = 4                                   # kent: beton dokulu, düz, inşaya KAPALI hücre
n.CLS_TEX['duz'] = 0                                    # duz: karlı, düz, inşaya kapalı (köy yeri)
if 'kent' not in n.SEHIR: n.SEHIR = n.SEHIR + ('kent', 'duz')

# Zemin zenginleştirme dokuları (EA Terrain.ini adları); yalnız bu modülün haritalarında TEX'e eklenir
EK_TEX = [('DirtMediumType15Snow', 4, 6), ('SnowType7', 4, 2.5)]           # camur: her şeyin üstüne taşar; kar lekesi: betonun altında
TEX345 = n.TEX + EK_TEX
n.CLS_TEX.update(camur=len(n.TEX), leke=len(n.TEX) + 1)

R_, RPG, TEK = 'GLAInfantryRebel', 'GLAInfantryTunnelDefender', 'GLAVehicleTechnical'
HUMVEE, BTR, T55, HAVAN = 'AmericaVehicleHumvee', 'ChinaVehicleTroopCrawler', 'ChinaTankBattleMaster', 'GLAVehicleRocketBuggy'
CRUS, NISANCI = 'AmericaTankCrusader', 'AmericaInfantryPathfinder'
BIZ = 'team' + OYUNCU
KUZEY = math.pi / 2

# İnşa sınırı: nwharita.insa_yasagi (map.ini NW_InsaYasagi kutuları); 'insa'/'us' dışındaki her tasarım hücresi kapalıdır
INSA_SINIRI = True

# ------------------------------------------------------------------ betik kısayolları
def p(tip, v=0, r=0.0):
    return P(PT[tip], s=v) if isinstance(v, str) else P(PT[tip], v, r)
def betik(ad, ors, acts, comment='', oneshot=1, delay=0):
    """ors: koşul listesi ya da (VEYA için) koşul listelerinin listesi"""
    s = script(ad, [], acts, comment, oneshot, delay)
    s['ors'] = ors if ors and isinstance(ors[0], list) else [ors]
    return s
KUCUK_ESIT, BUYUK_ESIT = 1, 3                            # Parameter::LESS_EQUAL, GREATER_EQUAL
def bayrak(ad, v=1): return act('SET_FLAG', p('FLAG', ad), P(PT['BOOLEAN'], v))
def bayrakli(ad, v=1): return cond('FLAG', p('FLAG', ad), P(PT['BOOLEAN'], v))
def say_kur(ad, v): return act('SET_COUNTER', p('COUNTER', ad), P(PT['INT'], v))
def say_ekle(ad, v): return act('INCREMENT_COUNTER', P(PT['INT'], v), p('COUNTER', ad))
def say_azalt(ad, v): return act('DECREMENT_COUNTER', P(PT['INT'], v), p('COUNTER', ad))
def say_kosul(ad, k, v): return cond('COUNTER', p('COUNTER', ad), P(PT['COMPARISON'], k), P(PT['INT'], v))
def say_goster(ad, etiket): return act('DISPLAY_COUNTER', p('COUNTER', ad), p('LOCALIZED_TEXT', etiket))
def say_gizle(ad): return act('HIDE_COUNTER', p('COUNTER', ad))
def yok_edildi(ad): return cond('NAMED_DESTROYED', p('UNIT', ad))
def yasiyor(ad): return cond('NAMED_NOT_DESTROYED', p('UNIT', ad))
def takim_bitti(ad): return cond('TEAM_DESTROYED', p('TEAM', ad))
def alanda(birim, alan): return cond('NAMED_INSIDE_AREA', p('UNIT', birim), p('TRIGGER_AREA', alan))
def takim_alanda(t, alan): return cond('TEAM_INSIDE_AREA_PARTIALLY', p('TEAM', t), p('TRIGGER_AREA', alan), P(PT['SURFACES_ALLOWED'], 1))
def yuru(birim, wp): return act('MOVE_NAMED_UNIT_TO', p('UNIT', birim), p('WAYPOINT', wp))
def parla(ad, k=4): return act('NAMED_FLASH_WHITE', p('UNIT', ad), P(PT['INT'], k))
def cikar(takim_ad, wp): return act('CREATE_REINFORCEMENT_TEAM', p('TEAM', takim_ad), p('WAYPOINT', wp))
def yol_izle(takim_ad, yol): return act('TEAM_FOLLOW_WAYPOINTS', p('TEAM', takim_ad), p('WAYPOINT_PATH', yol), P(PT['BOOLEAN'], 0))
def saldir(takim_ad, hedef): return act('TEAM_ATTACK_NAMED', p('TEAM', takim_ad), p('UNIT', hedef))
def avlan(takim_ad): return act('TEAM_HUNT', p('TEAM', takim_ad))
def goster(etiket): return act('DISPLAY_TEXT', p('LOCALIZED_TEXT', etiket))

def isaret(birim): return act('OBJECT_CREATE_RADAR_EVENT', p('UNIT', birim), P(PT['RADAR_EVENT_TYPE'], 4))          # 4 = RADAR_EVENT_INFORMATION: mini haritada halka, haritayı açmaz
def isaret_takim(t): return act('TEAM_CREATE_RADAR_EVENT', p('TEAM', t), P(PT['RADAR_EVENT_TYPE'], 4))

def zincir(on, adimlar, comment=''):
    """[(eylemler, etiket ya da None)] -> on1, on2 … ; ardışık yazı aralığı etiketin uzunluğundan.
    İlk adımı başlatan: sayac(on + '1', sn). Son adımın etiketi None olmalı ya da bekleme gerekmez."""
    b = []
    for i, (acts, etiket) in enumerate(adimlar, 1):
        acts = list(acts)
        if i < len(adimlar): acts.append(sayac('%s%d' % (on, i + 1), yazi_araligi(etiket) if etiket else 1.0))
        b.append(script('%s%d' % (on, i), [sayac_doldu('%s%d' % (on, i))], acts, comment=comment))
    return b
def acilis_sonu(kamera_wp):
    return [act('RESET_CAMERA', p('WAYPOINT', kamera_wp), P(1, r=1.5), P(1, r=0.5), P(1, r=0.5)),
            act('CAMERA_LETTERBOX_END'), act('ENABLE_INPUT')]
def yenilgi(ad, kosullar, etiket, comment):
    """Defeat_*: telsiz, sonra DEFEAT. Zafer başladıysa (Bitti) işlemez; test kopyası 'Defeat_' önekini kapatır."""
    ors = kosullar if isinstance(kosullar[0], list) else [kosullar]
    return [betik('Defeat_' + ad, [o + [bayrakli('Bitti', 0)] for o in ors],
                  [bayrak('Bitti'), soz(etiket), sayac('Yenilgi_' + ad, yazi_araligi(etiket))], comment),
            script('Defeat_Show_' + ad, [sayac_doldu('Yenilgi_' + ad)], [act('DEFEAT')])]

def dalga_betikleri(h, dalgalar, etiket_on, hedefler, alan, ilk=None, ara=None, kosul=None, ek=None):
    """dalgalar: [({şerit: birimler}, hedef anahtarı)]; hedefler: {anahtar: takım -> eylem}. ilk/ara: süreli akış;
    kosul(i): süre yerine koşul listesi. ek: {i: ek eylemler}. Dönen: (betikler, takım kayıtları, [(i, takım)])"""
    b, kayit, dt = [], [], []
    for wi, (dalga, hedef) in enumerate(dalgalar, 1):
        acts = []
        for lane, units in dalga.items():
            tn = 'Dalga%02d_%s' % (wi, lane)
            kayit.append(team(tn, DUSMAN, units, home=h.dogus_wp[lane])); dt.append((wi, tn))
            acts += [cikar(tn, h.dogus_wp[lane])]
            if any(u == NISANCI for u, _ in units):      # oyuncunun gizlilik algılayıcısı yok: görünür kalsınlar
                acts.append(act('TEAM_SET_STEALTH_ENABLED', p('TEAM', tn), P(PT['BOOLEAN'], 0)))
            acts.append(yol_izle(tn, 'Yol_' + lane))
        if kosul is None:
            acts.append(sayac_gizle('Dalga%02d' % wi))
            if wi < len(dalgalar): acts += [sayac('Dalga%02d' % (wi + 1), ara), sayac_goster('Dalga%02d' % (wi + 1), etiket_on + 'Sayac')]
        if wi == len(dalgalar): acts += duyuru(etiket_on + 'SonDalga')
        acts += (ek or {}).get(wi, [])
        desc = ', '.join('%s: %s' % (l, ' + '.join('%dx %s' % (k, u) for u, k in us)) for l, us in dalga.items())
        b.append(script('Dalga%02d' % wi, kosul(wi) if kosul else [sayac_doldu('Dalga%02d' % wi)], acts, comment=desc))
    for wi, tn in dt:
        b.append(script('Saldiri_' + tn, [takim_alanda(tn, alan)], hedefler[dalgalar[wi - 1][1]](tn), comment='Savunma alanina giren takim saldirir'))
    return b, kayit, dt

def duz(a, b):
    """iki uç arasında düz sokak (catmull denetim noktaları)"""
    a, b = np.array(a, float), np.array(b, float)
    return [tuple(a - (b - a)), tuple(a), tuple(b), tuple(b + (b - a))]

# ------------------------------------------------------------------ harita
class Harita345(Harita):
    """kent/zorla_dag: [(x0, x1, y0, y1)] tasarım hücreleri; dag/orman: gürültü eşikleri (9 = hiç)."""
    def __init__(self, yollar, insa, us, dogus, tohum, kisit=True, kent=(), zorla_dag=(), duz_yer=(), dag=1.0, orman=0.5):
        self.kent, self.duz_yer, self.zorla_dag, self.dag_esik, self.orman_esik = kent, duz_yer, zorla_dag, dag, orman
        super().__init__(yollar, insa, us, dogus, tohum, kisit)

    def _tasarim(self, insa, us, dogus):
        super()._tasarim(insa, us, dogus)
        for sinif, yerler in (('kent', self.kent), ('duz', self.duz_yer)):
            for x0, x1, y0, y1 in yerler:
                b = self.design[y0:y1 + 1, x0:x1 + 1]; b[b == 'cali'] = sinif

    def _arazi(self):
        """Harita._arazi'nin eşikleri değişken, zorunlu dağlı hâli; yol ve kent düz kalır."""
        YY, XX = np.mgrid[0:H, 0:W]
        cxv = np.clip((XX - B) // S, 0, DW - 1); cyv = DH - 1 - np.clip((YY - B) // S, 0, DH - 1)
        vcls = self.design[cyv, cxv]
        vyol, vduz = np.isin(vcls, ['yol', 'dogus']), np.isin(vcls, n.SEHIR)
        uzak = np.full((H, W), 1e9)
        for e in self.lane_pts.values():
            for x, y in e[::2]:
                uzak = np.minimum(uzak, (XX - (x + 0.5) * S - B) ** 2 + (YY - (DH - y - 0.5) * S - B) ** 2)
        uzak = np.sqrt(uzak)
        zor = np.zeros((H, W), bool)
        for x0, x1, y0, y1 in self.zorla_dag: zor |= (cxv >= x0) & (cxv <= x1) & (cyv >= y0) & (cyv <= y1)
        n1 = 0.6 * noise(12, self.tohum) + 0.3 * noise(5, self.tohum + 1) + 0.1 * noise(2, self.tohum + 2)
        n2 = 0.7 * noise(8, self.tohum + 3) + 0.3 * noise(3, self.tohum + 4)
        kenar = np.minimum(XX, W - 1 - XX) / (W / 2)
        d_duz = ndimage.distance_transform_edt(~vduz)          # dağ düz alanlara yanaşmasın
        dag = ((n1 + 0.30 * (1 - kenar) + 0.05 * uzak > self.dag_esik) & (uzak > 6.5) & (d_duz > 3.0)) | (zor & (uzak > 6.5))
        ccls = np.where(vduz, vcls, np.where(dag, 'dag', np.where((n2 > self.orman_esik) & (uzak > 3.2), 'orman', 'cali')))
        ccls = np.where((~vduz) & (uzak < 3.2), 'cali', ccls)
        m_cali, m_orman, m_dag = ccls == 'cali', ccls == 'orman', ccls == 'dag'
        m_kent = np.isin(ccls, ['insa', 'us', 'kent', 'duz'])
        base = np.full((H, W), 64.0)
        base[m_cali] += (n1[m_cali] - 0.5) * 8 + 3; base[m_orman] += n1[m_orman] * 14 + 4
        base[vyol] = 60.0; base[m_kent] = 64.0
        base = ndimage.gaussian_filter(base, 1.8)
        kor = uzak < 5.0
        base[kor] = 60.0 + (n1[kor] - 0.5) * 1.5
        base[vyol] = np.minimum(base[vyol], 61.0); base[m_kent] = 64.0
        d_in = ndimage.distance_transform_edt(m_dag)
        mh = 64 + 26 + np.minimum(d_in * 16, 110) + noise(10, self.tohum + 5) * 35
        self.hgt = np.clip(np.where(m_dag, np.maximum(base, mh), base), 0, 255).astype(np.uint8)
        self.ccls = ccls; self.hgt_kisitsiz = self.hgt.copy()
        if self.kisit: self._insa_siniri()
        self.cliff = ucurum_maske(self.hgt)

    def zemin_isle(self, patikalar=(), beton=2.2, camur=0.52, kar=0.60, tohum=0):
        """Görsel zemin; yükseklik, inşa hücreleri ve geçiş değişmez. İnşa/kent alanı: yapı çevresi beton, araç izi çamur
        (patikalar: dünya birimi nokta listeleri), arada donmuş toprak ve kar lekeleri; yol kenarına da çamur/kar serpilir."""
        import dekor
        YY, XX = np.mgrid[0:H, 0:W]; X, Y = (XX - B + .5) * CELL, (YY - B + .5) * CELL       # hücre merkezleri
        a, k = noise(9, self.tohum + 40 + tohum), noise(5, self.tohum + 41 + tohum)
        a, k = .7 * a + .3 * noise(3, self.tohum + 42), .75 * k + .25 * noise(3, self.tohum + 43)
        c = self.ccls.astype(object).copy(); kent = np.isin(c, ['kent']); insa = np.isin(c, ['insa', 'us']); yol = np.isin(c, ['yol', 'dogus']); acik = np.isin(c, ['cali', 'duz'])
        c[insa & (a > camur - .08)] = 'camur'; c[insa & (a <= camur - .08)] = 'cali'; c[insa & (k > kar + .06)] = 'leke'
        c[kent & (a > camur + .18)] = 'camur'; c[kent & (k > kar)] = 'leke'
        c[yol & (k > kar + .08)] = 'leke'; c[yol & (a > camur + .12)] = 'camur'
        yk = ndimage.binary_dilation(yol, iterations=2) & acik; c[yk & (a > camur)] = 'camur'; c[acik & ~yk & (k > kar + .02)] = 'leke'
        for o in self.objects:                                                              # yapı çevresi beton
            e = dekor.EK_OLCU.get(o['name'])
            if e is None: continue
            co, si = math.cos(-o['angle']), math.sin(-o['angle']); u, v = (X - o['x']) * co - (Y - o['y']) * si, (X - o['x']) * si + (Y - o['y']) * co
            pay = beton * CELL * (.55 + .9 * a); c[(abs(u) < e[0] + pay) & (abs(v) < e[1] + pay) & (insa | kent)] = 'us'
        for p in patikalar:
            for q, r in zip(p, p[1:]):
                q, r = np.array(q, float), np.array(r, float); dd = r - q; t = np.clip(((X - q[0]) * dd[0] + (Y - q[1]) * dd[1]) / (dd @ dd), 0, 1)
                c[(np.hypot(X - q[0] - t * dd[0], Y - q[1] - t * dd[1]) < 9 + 9 * k) & ~np.isin(c, ['dag', 'orman'])] = 'camur'
        self.zemin_cls = c; self._doku()

    def _doku(self):
        """nwharita._doku, ek dokularla ve görsel sınıf haritasıyla"""
        asil, tex = self.ccls, n.TEX
        try:
            n.TEX = TEX345
            if getattr(self, 'zemin_cls', None) is not None: self.ccls = self.zemin_cls
            super()._doku()
        finally: self.ccls, n.TEX = asil, tex

    def _onizleme(self, yol):
        asil = self.ctex; self.ctex = np.where(asil == n.CLS_TEX['camur'], 1, np.where(asil == n.CLS_TEX['leke'], 0, asil))
        try: super()._onizleme(yol)
        finally: self.ctex = asil

    def dogus_yollari(self, adlar, bat=30.0, dog=85.0, kuz=150.0, gun=40.0):
        """Harita.yol_noktalari'nın dört kenarlı hâli: doğuş düzeni doğuya ve kuzeye açılır, o kenarlarda pay büyük"""
        for ad in adlar:
            sel, last = [], None
            for x, y in self.lane_pts[ad]:
                wx, wy = (x + 0.5) * S * CELL, (DH - y - 0.5) * S * CELL
                if not (bat <= wx <= PW * CELL - dog and gun <= wy <= PH * CELL - kuz): continue
                if last is None or math.dist((wx, wy), last) >= 80: sel.append((wx, wy)); last = (wx, wy)
            self.dogus_wp[ad] = 'Dogus_' + ad; self.wp('Dogus_' + ad, *sel[0]); prev = None
            for i, q in enumerate(sel, 1):
                wid = self.wp('Yol_%s_%02d' % (ad, i), *q, path='Yol_' + ad)
                if prev: self.wp_links.append((prev, wid))
                prev = wid

    def devriye(self, ad, koseler, adim=160.0):
        """kapalı döngü: Devriye_<ad>_NN, son nokta ilke bağlı (motor bağı izler, durmaz)"""
        pts = []
        for a, b in zip(koseler, koseler[1:] + koseler[:1]):
            a, b = np.array(dxy(*a)), np.array(dxy(*b)); k = max(1, int(round(math.dist(a, b) / adim)))
            pts += [tuple(a + (b - a) * i / k) for i in range(k)]
        ids = [self.wp('Devriye_%s_%02d' % (ad, i), *q, path='Devriye_' + ad) for i, q in enumerate(pts, 1)]
        self.wp_links += list(zip(ids, ids[1:] + ids[:1])); return pts

    def izgara(self):
        harf = {'cali': '.', 'orman': 'T', 'dag': 'M', 'yol': '=', 'us': 'B', 'dogus': 'S', 'insa': '+', 'kent': ':', 'duz': ','}
        r = []
        for y in range(DH):
            sat = ''
            for x in range(DW):
                k = self.design[y, x]
                if k == 'cali': k = self.ccls[B + (DH - y - 1) * S + 2, B + x * S + 2]
                sat += harf[k]
            r.append('%2d %s' % (y, sat))
        return '\n'.join(r)
