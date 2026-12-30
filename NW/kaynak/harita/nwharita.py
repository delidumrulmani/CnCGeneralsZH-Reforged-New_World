"""
ZeroHour-NW görev haritası üreticisi — ortak modül (Kosova görevlerinin hepsi bunu kullanır).

Görev dosyası (gorev_kosovaNN.py) yalnız kendine özgü olanı verir: yollar, üs/inşa hücreleri, nesneler,
dalgalar, betikler. Arazi, doku, ağaç, takım kaydı, .map/.tga yazımı ve inşa sınırı buradadır.
Biçim kaynağı: WHeightMapEdit.cpp, Scripts.cpp, SidesList.cpp (bkz. mapfmt.py).
"""
import math, os, re, struct
import numpy as np
from scipy import ndimage
from mapfmt import write_map
from etiketler import METIN
from ses_sure import SES_SN
import kare_plani as kp
from scriptdefs import A as ATPL, C as CTPL, PT

BURASI = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ ölçüler
DW, DH = 20, 40          # tasarım hücresi (sütun x satır); satır 0 = kuzey
S = 4                    # tasarım hücresi başına yükseklik hücresi
B = 20                   # kenar payı (oynanamaz)
CELL = 10.0              # MAP_XY_FACTOR
HSCALE = CELL / 16.0     # MAP_HEIGHT_SCALE
PW, PH = DW * S, DH * S                 # 80 x 160 oynanabilir hücre = 800 x 1600 birim
W, H = PW + 2 * B, PH + 2 * B           # 120 x 200 köşe
UCURUM = 9.8             # PATHFIND_CLIFF_SLOPE_LIMIT_F

# İnşa sınırı: map.ini'de tanımlı, çizimi olmayan NW_InsaYasagi<N> kutuları (N tasarım hücresi kenarlı kare) inşaya kapalı
# her hücreyi örter. IMMOBILE ⇒ BuildAssistant::isLocationClearOfObjects "nesne var" der; NO_COLLIDE ⇒ birimler ve mermiler
# çarpmaz (PartitionData::friend_collidesWith); STRUCTURE değil ⇒ yol bulmada engel değil.
# Eski yol (map.ini GameData eşiği) KULLANILAMAZ: GlobalData::operator= boş, geçersiz kılma harita adını siler ve harita yüklenmez.
INSA_ESIK = 10.0         # oyunun kendi AllowedHeightVariationForBuilding değeri
YASAK_BOY = (8, 4, 2, 1)
TABANLAR = [('AmericaFireBase', 'kutu', 26.0, 26.0), ('AmericaPatriotBattery', 'daire', 12.0, 12.0),
            ('AmericaBarracks', 'kutu', 55.0, 45.0)]

def dxy(cx, row):
    """tasarım (sütun, satır) -> dünya (x, y) hücre merkezi"""
    return (cx + 0.5) * S * CELL, (DH - row - 0.5) * S * CELL

def catmull(pts, adim=60):
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = map(np.array, pts[i - 1:i + 3])
        for t in np.linspace(0, 1, adim, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(np.array(pts[-2], float))
    return np.array(out)

def noise(scale, seed):
    r = np.random.default_rng(seed)
    g = r.random((H // scale + 3, W // scale + 3))
    return ndimage.zoom(g, scale, order=3)[:H, :W]

# ------------------------------------------------------------------ motor kuralları (ölçüm ve doğrulama)
def zemin(hgt, x, y):
    """TerrainHeightSampling::getHeightMapHeight: hücre 0-2 köşegeniyle iki üçgen; x, y dünya birimi (dizi)."""
    hf = hgt.astype(float) * HSCALE
    xd, yd = np.asarray(x) / CELL, np.asarray(y) / CELL
    ix, iy = np.floor(xd).astype(int), np.floor(yd).astype(int)
    fx, fy = xd - ix, yd - iy
    ix, iy = np.clip(ix + B, 0, W - 2), np.clip(iy + B, 0, H - 2)
    p0, p1, p2, p3 = hf[iy, ix], hf[iy, ix + 1], hf[iy + 1, ix + 1], hf[iy + 1, ix]
    return np.where(fy > fx, p3 + (1 - fy) * (p0 - p3) + fx * (p2 - p3), p1 + fy * (p2 - p1) + (1 - fx) * (p0 - p1))

def ucurum_maske(hgt):
    hf = hgt.astype(float) * HSCALE
    c4 = np.stack([hf[:-1, :-1], hf[:-1, 1:], hf[1:, :-1], hf[1:, 1:]])
    return (c4.max(0) - c4.min(0)) > UCURUM

def gecilmez_maske(hgt):
    """Pathfinder::classifyMap: uçurum hücreleri bir adım genişler. Yalnız oynanabilir alan (PH x PW)."""
    u = ucurum_maske(hgt)[B:B + PH, B:B + PW]
    return ndimage.binary_dilation(u, np.ones((3, 3), bool))

def _ornek(yari_x, yari_y, adim=CELL):
    def eksen(y):
        v = list(np.arange(-y, y, adim)); return np.array(v + [y])
    a, b = np.meshgrid(eksen(yari_x), eksen(yari_y)); return a.ravel(), b.ravel()

def insa_edilebilir(hgt, taban, esik, merkez_x, merkez_y, acilar=np.arange(8) * math.pi / 8, pay=30.0):
    """isLocationLegalToBuild'in arazi kısmı (nesneler hariç); dönen dizi: en az bir açıda izin var mı."""
    _, tur, rx, ry = taban
    ox, oy = _ornek(rx, ry)
    if tur == 'daire':
        k = np.hypot(ox, oy) <= rx; ox, oy = ox[k], oy[k]
    gec = gecilmez_maske(hgt)
    izin = np.zeros(np.shape(merkez_x), bool)
    for a in acilar:
        x = np.asarray(merkez_x)[..., None] + ox * math.cos(a) - oy * math.sin(a)
        y = np.asarray(merkez_y)[..., None] + ox * math.sin(a) + oy * math.cos(a)
        z = zemin(hgt, x, y)
        ic = ((x >= pay) & (x <= PW * CELL - pay) & (y >= pay) & (y <= PH * CELL - pay)).all(-1)
        ci, ri = np.clip((x // CELL).astype(int), 0, PW - 1), np.clip((y // CELL).astype(int), 0, PH - 1)
        izin |= ic & ~gec[ri, ci].any(-1) & (z.max(-1) - z.min(-1) <= esik)
    return izin

# ------------------------------------------------------------------ betik yardımcıları
def P(ptype, i=0, r=0.0, s=''):
    return (ptype, (i, float(r), s))
def act(name, *params):
    tp = ATPL[name]; assert [p[0] for p in params] == tp['params'], (name, params, tp)
    return (tp['enum'], name, list(params))
def cond(name, *params):
    tp = CTPL[name]; assert [p[0] for p in params] == tp['params'], (name, params, tp)
    return (tp['enum'], name, list(params))
SESLI = set(open(os.path.join(BURASI, 'sesli.txt'), encoding='ascii').read().split())      # seslendirilen etiketler (DialogEvent adı = etiket)
def sesle(acts):
    """Yazının hemen ardına aynı adlı SPEECH_PLAY; bir betikte her ses bir kez. Olay ya da wav yoksa motor sessiz geçer, yazı kalır.
    0 = çakışma yok: önceki söz sürerken yenisi çalınmaz (GameAudio.cpp:588)."""
    r, calan = [], set()
    for a in acts:
        r.append(a)
        if a[1] not in ('SHOW_MILITARY_CAPTION', 'DISPLAY_TEXT'): continue
        ad = a[2][0][1][2].partition(':')[2]
        if ad in SESLI and ad not in calan: calan.add(ad); r.append(act('SPEECH_PLAY', P(PT['DIALOG'], s=ad), P(PT['BOOLEAN'], 0)))
    return r
def script(name, conds, acts, comment='', oneshot=1, delay=0):
    comment = comment.translate(str.maketrans('çğıöşüÇĞİÖŞÜâ', 'cgiosuCGIOSUa'))
    return dict(name=name, comment=comment, ccomment='', acomment='', active=1, oneshot=oneshot,
                easy=1, normal=1, hard=1, sub=0, delay=delay, ors=[conds], act=sesle(acts), actf=[])
TRUE = cond('CONDITION_TRUE')
def altyazi(etiket, ms): return act('SHOW_MILITARY_CAPTION', P(10, s=etiket), P(0, ms))
SINEMA = {on + k for on, l in (('MAP:NW_K01_', 'Ahmet1 Mehmet1 Selim1 Ahmet2 Mehmet2 Ahmet3'), ('MAP:NW_K02_', 'Mehmet1 Elena1 Drita1 Mehmet2 Ahmet1 Drita2 Drita3 Selim1 Ahmet2'),
    ('MAP:NW_K03_', 'Dren1 Mehmet1 Ahmet1 Selim1'), ('MAP:NW_K04_', 'Arben1 Mehmet1 Arben2 Ahmet1 Selim1'), ('MAP:NW_K05_', 'Ahmet1 Luan1 Mehmet1 Selim1 Mehmet2'),
    ('MAP:NW_K06_', 'Mehmet1 Anlatici1 Gozlemci1 Milorad1 Ahmet1 Milorad2 Mehmet2'), ('MAP:NW_K07_', 'Ahmet1 Mehmet1 Ahmet2 Selim1 Ahmet3')) for k in l.split()}
def sinemada(etiket): return etiket in SINEMA or re.search('_(Prolog|Hikaye|Brifing|Zafer)', etiket) is not None      # zafer konuşması da kareler üstünde, girdi kapalı
def ses_sn(etiket):
    """Seslendirmenin gerçek süresi; kayıt yoksa sözün uzunluğundan tahmin (ölçülen hız 10,7-18,7 harf/sn: yavaşa yakın alınır)."""
    return SES_SN.get(etiket.partition(':')[2]) or 0.4 + len(METIN[etiket].partition(': ')[2] or METIN[etiket]) / 12.5
def yazi_araligi(etiket):
    """Ardışık iki söz arası OYUN saniyesi (betik sayaçları ve kamera bu saati kullanır): ses biter + 0,5 gerçek sn; yazı da bitmiş olur.
    1 oyun sn = 20 kare. Oyuncu denetimdeyken motor 30 kare/sn yürür (1 oyun sn = 2/3 gerçek sn). DISABLE_INPUT sürerken ise 20 kare/sn'ye
    iner (GameEngine.cpp GameEngine_cinematicFramesPerSecond): ara sahnede 1 oyun sn = 1 GERÇEK sn'dir.
    Yazı: kare başına 1 harf + 4 kare (paket.ps1 Language.ini'de MilitaryCaptionSpeed = 0, MilitaryCaptionDelayMS = 100 yazar)."""
    kare_sn = 20.0 if sinemada(etiket) else 30.0
    return max(ses_sn(etiket) + 0.5, (len(METIN[etiket]) + 4) / kare_sn + 0.3) * kare_sn / 20.0
def soz(etiket):
    """Altyazı; ömrü (kare = ms x 30 / 1000) sıradaki söze dek + 2 oyun sn. Yeni söz eskisini hemen siler (InGameUI::militarySubtitle), üst üste binmez."""
    return altyazi(etiket, int(math.ceil((yazi_araligi(etiket) + 2.0) * 20 / 30 * 1000)))
def duyuru(etiket):
    """Söz + sol üst ileti listesi. DISPLAY_TEXT tek başına kullanılmaz: 10 punto, köşede, çıktığı anda solmaya başlar (InGameUI::fadeClassicMessages)."""
    return [soz(etiket), act('DISPLAY_TEXT', P(25, s=etiket))]
def sayac(ad, sn): return act('SET_MILLISECOND_TIMER', P(4, s=ad), P(1, r=sn))
def sayac_doldu(ad): return cond('TIMER_EXPIRED', P(4, s=ad))
def sayac_goster(ad, etiket): return act('DISPLAY_COUNTDOWN_TIMER', P(4, s=ad), P(25, s=etiket))
def sayac_gizle(ad): return act('HIDE_COUNTDOWN_TIMER', P(4, s=ad))
def kamera(yer, sn, bas=0, son=0): return act('MOVE_CAMERA_TO', P(7, s=yer), P(1, r=sn), P(1, r=0), P(1, r=bas), P(1, r=son))
KAMERA_PAY, US_GORUS = 20.0, 330.0
def brifing_basla(h, on, gorus=US_GORUS):
    """Map_Init'in son eylemleri: harita AÇILMAZ. Kamera InitialCameraPosition'a (oyuncunun kendi birliği) konur, konuşmalar çizgi roman kareleri
    üstünde geçer (kareler_uygula); 1 sn sonra Brifing1. gorus: kamera birliğe dönünce ekran siyah kalmasın diye yalnız bu noktanın çevresi
    bir kez açılır; içinde düşman ya da hedef varsa üretim durur."""
    x, y = next((o['x'], o['y']) for o in h.objects if ('waypointName', 3, 'InitialCameraPosition') in o['props'])
    for o in h.objects:
        p = {k: v for k, _, v in o['props']}; ad = p.get('objectName', '')
        if ad.startswith(('Yakit_', 'Keskin_')) or p.get('originalOwner', '').startswith(('Batarya', 'Muhafiz', 'Nisanci', 'Dalga')):
            assert math.dist((x, y), (o['x'], o['y'])) > gorus + 20, ('açılış görüşünde hedef var', ad, p['originalOwner'])
    h.son_wp = [('Brifing_Kamera', x, y + KAMERA_PAY)]      # yazarken eklenir: dekor yerleşimi değişmesin
    return [act('MAP_REVEAL_AT_WAYPOINT', P(7, s='InitialCameraPosition'), P(1, r=gorus), P(11, s=OYUNCU)), kamera('Brifing_Kamera', 0), sayac('Brifing1', 1.0)]
def brifing(on, once=()):
    """Görev brifingi: <on>Brifing* etiketleri METIN sırasıyla Brifing1.. zinciri olur; sonuncusu bitince Acilis1 başlar.
    Sıra: Prolog* (yalnız görev 1) + Hikaye* (anlatıcı) + once (brifingden önce gelen sözler) + Brifing*."""
    e = [k for k in METIN if k.startswith((on + 'Prolog', on + 'Hikaye'))] + [on + k for k in once] + [k for k in METIN if k.startswith(on + 'Brifing')]
    return _brifing(e)
def _brifing(e):
    return [script('Brifing%d' % i, [sayac_doldu('Brifing%d' % i)],
                   [soz(k), sayac('Brifing%d' % (i + 1) if i < len(e) else 'Acilis1', yazi_araligi(k))], comment='Gorev brifingi')
            for i, k in enumerate(e, 1)]

# ------------------------------------------------------------------ çizgi roman kareleri (kare_plani.py)
KAMERA_EYLEM = {'MOVE_CAMERA_TO', 'CAMERA_FOLLOW_NAMED', 'CAMERA_STOP_FOLLOW', 'RESET_CAMERA'}
def kare(k):
    """Tam ekran kare: kamera, kare nesnesinin KAMERA kemiğine kilitlenir (W3DView::buildCameraTransform kemiğin yerini olduğu gibi alır):
    yükseklik, eğim, yakınlık, arazi ve harita sınırı hiç karışmaz."""
    return act('CAMERA_ENABLE_SLAVE_MODE', P(PT['TEXT_STRING'], s=kp.nesne(k)), P(PT['TEXT_STRING'], s=kp.KEMIK))
def ekran(kareli):
    """Kare gösterilirken yağış, can çubuğu/simge ve sayaçlar kapalı; haritaya dönünce açık"""
    return [act('SHOW_WEATHER', P(8, int(not kareli))), act('OPTIONS_SET_DRAWICON_UI_MODE', P(8, int(not kareli))), act('DISABLE_COUNTDOWN_TIMER_DISPLAY' if kareli else 'ENABLE_COUNTDOWN_TIMER_DISPLAY')]
def kareler_uygula(h, ad_etiketi, betikler):
    """Hazır betiklere kareleri işler (yaz() çağırır): açılış sözleri ve zafer konuşması kare üstünde geçer, DONUS sözünde kamera oyuncunun
    birliğine döner. Kare süresi ayrıca tutulmaz: kare sözle birlikte değişir. Söz zinciri olmayan harita (ödül ölçümü) değişmez."""
    no = ad_etiketi[-2:]; on = 'MAP:NW_K%s_' % no
    soz_of = lambda s: [a[2][0][1][2] for a in s['act'] if a[1] == 'SHOW_MILITARY_CAPTION']
    if not any(s['name'] == 'Brifing1' for s in betikler): return
    x, y = h.son_wp[0][1:]
    for k in kp.gorev_kareleri(no): h.nesne(kp.nesne(k), x, y, BIZIM, 0.0, kp.nesne(k))
    dsoz, durak = kp.DONUS[no]; ac_, za = ({on + e: k for e, k in t[no]} for t in (kp.ACILIS, kp.ZAFER)); kalan = set(ac_) | set(za) | {on + dsoz}
    donus = [act('CAMERA_DISABLE_SLAVE_MODE')] + ekran(False) + [kamera(durak or 'Brifing_Kamera', 0)]
    for s in betikler:
        e = soz_of(s); acilis = re.match(r'(Brifing|Acilis)\d+$', s['name']); oyun = any(a[1] == 'ENABLE_INPUT' for a in s['act'])
        if s['name'] == 'Map_Init': s['act'] += ekran(True) + [kare(kp.ACILIS[no][0][1])]
        if acilis and not oyun: s['act'] = [a for a in s['act'] if a[1] not in KAMERA_EYLEM]
        for k in e:
            if k in ac_: assert acilis and not oyun, k; s['act'].insert(0, kare(ac_[k]))
            if k in za:
                assert not acilis, k; ilk = k == on + kp.ZAFER[no][0][0]
                s['act'][:0] = ([act('DISABLE_INPUT'), act('CAMERA_LETTERBOX_BEGIN')] + ekran(True) if ilk else []) + [kare(za[k])]
            if k == on + dsoz:
                assert acilis; s['act'][:0] = donus
            kalan.discard(k)
            pay = kp.SON_KARE_PAY.get(k[4:])
            if pay:
                i, z = next((i, a) for i, a in enumerate(s['act']) if a[1] == 'SET_MILLISECOND_TIMER'); s['act'][i] = sayac(z[2][0][1][2], z[2][1][1][1] + pay)
    assert not kalan, ('karesi olan söz betiklerde yok', kalan)

# ------------------------------------------------------------------ dozer / kışla / general gücü kısıtları (D3-D5)
YASAK_INSA = ['AmericaPowerPlant', 'AmericaStrategyCenter', 'AmericaBarracks', 'AmericaSupplyDropZone',
              'AmericaSupplyCenter', 'AmericaParticleCannonUplink', 'AmericaCommandCenter', 'AmericaWarFactory',
              'AmericaAirfield', 'AmericaInfantryMissileDefender', 'AmericaInfantryColonelBurton',
              'AmericaInfantryPathfinder', 'AmericaInfantryBiohazardTech']
GIZLI_GUC = ['SCIENCE_A10ThunderboltMissileStrike1', 'SCIENCE_A10ThunderboltMissileStrike2', 'SCIENCE_A10ThunderboltMissileStrike3', 'SCIENCE_PaladinTank', 'SCIENCE_StealthFighter', 'SCIENCE_SpyDrone', 'SCIENCE_Pathfinder',
             'SCIENCE_Paradrop1', 'SCIENCE_Paradrop2', 'SCIENCE_Paradrop3', 'SCIENCE_EmergencyRepair1',
             'SCIENCE_EmergencyRepair2', 'SCIENCE_EmergencyRepair3', 'SCIENCE_DaisyCutter',
             'SCIENCE_SpectreGunshipSolo']
BROSUR, PARASUT = 'SCIENCE_LeafletDrop', 'SCIENCE_Paradrop1'
GELISTIRME = [('Command_UpgradeAmericaRangerFlashBangGrenade', 'AmericaBarracks'), ('Command_UpgradeAmericaAdvancedControlRods', 'AmericaPowerPlant')]
def zorluk_notr():
    """Kurgu her zorlukta aynı: motorun kampanya çarpanları (GameData.ini: insan canı %150/100/80, düşman atış hızı %80/100/120)
    kapanır, düşmanın hedef seçimi hep 'orta' olur. Zorluğa bağlı olan: kredi() ve orta_dalga()
    (kolay ve orta 10 dalga, zor 15 dalga)."""
    return [act('OBJECT_ALLOW_BONUSES', P(8, 0)), act('CHOOSE_VICTIM_ALWAYS_USES_NORMAL', P(8, 1))]
KREDI = (4000, 2000, 2000)                # kolay, orta, zor
def kredi(carpan=1.0):
    """Başlangıç kredisi: üç betik, her biri yalnız kendi zorluğunda çalışır (ScriptEngine::executeScript)."""
    r = []
    for i, (ad, k) in enumerate((('Kolay', 'easy'), ('Orta', 'normal'), ('Zor', 'hard'))):
        s = script('Kredi_' + ad, [TRUE], [act('PLAYER_SET_MONEY', P(11, s=OYUNCU), P(0, int(KREDI[i] * carpan)))], comment='baslangic kredisi')
        s.update(easy=0, normal=0, hard=0); s[k] = 1; r.append(s)
    return r
ARA = 60.0                                # dalgalar arası: görev hızı 1x iken 60 gerçek sn = ekrandaki sayaçta 1:00 (1,5x hızda 40 sn)
KAT = 1.5                                 # bütün dalgalarda düşman sayısı katı
DALGA_SAYISI = 15                         # zor; kolay ve orta ORTA_DALGA'da biter
ORTA_DALGA = 10
DEGER = {'GLAInfantryRebel': 150, 'GLAInfantryTunnelDefender': 300, 'AmericaInfantryPathfinder': 600, 'GLAVehicleTechnical': 500, 'AmericaVehicleHumvee': 700, 'GLAVehicleRocketBuggy': 900,
         'AmericaTankCrusader': 900, 'ChinaTankBattleMaster': 800, 'ChinaVehicleTroopCrawler': 1400, 'GLAVehicleScudLauncher': 1200, 'AmericaVehicleComanche': 1500, 'ChinaJetMIG': 1200}      # EA BuildCost
def deger(d): return sum(DEGER[u] * k for l in d.values() for u, k in l)
def artir(dalgalar, kat=KAT):
    """[{şerit: [(birim, sayı)]}]: her birim türünün toplamı `kat` ile çarpılır; küsur sonraki dalgaya devreder"""
    kalan, r = {}, []
    for d in dalgalar:
        y = {}
        for l, us in d.items():
            s = {}
            for u, k in us: s[u] = s.get(u, 0) + k
            for u, k in s.items():
                t = k * kat + kalan.get((l, u), 0.0); s[u] = int(t); kalan[l, u] = t - s[u]
            y[l] = s
        sira = lambda l: sum(1 if 'Infantry' in u else 1.6 for u, _ in sirala(list(y[l].items())))      # doğuş ağzı dar: uzun kolun son piyade sırası dalganın kısa koluna geçer
        while True:
            uzun, kisa = max(y, key=sira), min(y, key=sira); piyade = [u for u in y[uzun] if 'Infantry' in u]
            if sira(uzun) <= 7 or sira(uzun) - sira(kisa) <= 1 or not piyade: break
            u = piyade[-1]; n = min(3, y[uzun][u]); y[uzun][u] -= n; y[kisa][u] = y[kisa].get(u, 0) + n
            if not y[uzun][u]: del y[uzun][u]
        r.append({l: sirala(list(s.items())) for l, s in y.items()})
    return r
def onbes(kalip, son=1.4, adet=DALGA_SAYISI, sirali=True):
    """Elle yazılmış kısa dalga dizisini (kalip: [{şerit: [(birim, sayı)]}]) `adet` dalgaya yayar. Her dalga kalıptaki sırasının birim türlerini ve
    şeritlerini kullanır; sayılar 1 katından `son` katına düz artar, aynı kalıp yinelenince her şeritte en ucuz tür en az bir artar.
    sirali: ilk kalıp yerinde kalır, ötekiler değerine göre dizilir (güç düşmesin). Dönen: [(dalga, kalıbın özgün sırası)]"""
    r = []; once = None; S = [0] + sorted(range(1, len(kalip)), key=lambda j: deger(kalip[j])) if sirali else range(len(kalip))
    for i in range(adet):
        j = S[int(round(i * (len(kalip) - 1) / (adet - 1)))]; f = 1 + (son - 1) * i / (adet - 1); d = {}
        for l, us in kalip[j].items():
            s = d[l] = {}
            for u, k in us: s[u] = s.get(u, 0) + k
            for u in s: s[u] = max(1, int(s[u] * f + .5))
            if once and once[0] == j:
                for u in s: s[u] = max(s[u], once[1][l][u])
                if s == once[1][l]: s[min(s, key=DEGER.get)] += 1
        once = (j, d); r.append(({l: list(s.items()) for l, s in d.items()}, j))
    return list(zip(artir([d for d, _ in r]), [j for _, j in r]))
def kisitlar(oyuncu, acik=(), gelistirme=True, brosur=True):
    """acik: YASAK_INSA'dan bu görevde serbest bırakılanlar. gelistirme=False: cephanelik görevi (3) bitene dek yükseltme düğmeleri ve
    Paraşütçü yok. brosur=False: Broşür hiç yok (görev 4). Yalnız Nakit Ödülü baştan verilir (güç modülleri Mehmet'te, map_ortak.ini)."""
    return zorluk_notr() + nakit_odulu(oyuncu) + genel_guc(oyuncu, gelistirme, brosur) + [
        act('TECHTREE_MODIFY_BUILDABILITY_OBJECT', P(15, s='ChinaInfantryTankHunter'), P(35, 1)),
        # bina ele gecirme yukseltmesi map.ini ile acik: kisladaki satin alma dugmesi gereksiz
        act('COMMANDBAR_REMOVE_BUTTON_OBJECTTYPE', P(38, s='Command_UpgradeAmericaRangerCaptureBuilding'),
            P(15, s='AmericaBarracks')),
    ] + [act('TECHTREE_MODIFY_BUILDABILITY_OBJECT', P(15, s=o), P(35, 2)) for o in YASAK_INSA if o not in acik] + (
        [] if gelistirme else [act('COMMANDBAR_REMOVE_BUTTON_OBJECTTYPE', P(38, s=d), P(15, s=b)) for d, b in GELISTIRME])
def genel_guc(oyuncu, parasut, brosur=True):
    """Güçler hazır verilmez: Paraşütçü 1 (3 yıldız) ve Broşür (5 yıldız) generaller ekranından puanla alınır (Rank.ini, Science.ini).
    Kapalı olanlar ekranda hiç görünmez."""
    gizli = [s for s in GIZLI_GUC if not (parasut and s == PARASUT)] + ([] if brosur else [BROSUR])
    return [act('PLAYER_SCIENCE_AVAILABILITY', P(11, s=oyuncu), P(31, s=sc), P(49, s='Hidden')) for sc in gizli] + [
        act('COMMANDBAR_REMOVE_BUTTON_OBJECTTYPE', P(38, s=d), P(15, s='AmericaInfantryColonelBurton')) for d, var in (('Command_LeafletDrop', brosur), ('Command_Paradrop', parasut)) if not var]
def nakit_odulu(oyuncu):
    return [act('PLAYER_GRANT_SCIENCE', P(11, s=oyuncu), P(31, s=sc))
            for sc in ('SCIENCE_CashBounty1', 'SCIENCE_CashBounty2', 'SCIENCE_CashBounty3')]

# ------------------------------------------------------------------ taraf / takım kayıtları
def side(name, disp, faction, human, allies='', enemies='', color=None):
    d = [('playerName', 3, name), ('playerIsHuman', 0, human), ('playerDisplayName', 4, disp),
         ('playerFaction', 3, faction), ('playerAllies', 3, allies), ('playerEnemies', 3, enemies)]
    if color is not None: d.append(('playerColor', 1, color))
    return dict(dict=d, build=[])

def team(name, owner, units=(), single=True, home=''):
    """units verilirse dalga takımı. single=True önemli: tekil olmayan takım son birimi ölünce silinir
    (TeamPrototype::updateState), TEAM_DESTROYED silinmiş takımda hep YANLIŞ döner ve zafer gelmez."""
    d = [('teamName', 3, name), ('teamOwner', 3, owner), ('teamIsSingleton', 0, single)]
    if units or not single:
        d += [('teamExecutesActionsOnCreate', 0, False), ('teamDescription', 3, ''), ('teamMaxInstances', 1, 1),
              ('teamProductionPriority', 1, 0), ('teamProductionPrioritySuccessIncrease', 1, 0),
              ('teamProductionPriorityFailureDecrease', 1, 0), ('teamInitialIdleFrames', 1, 0),
              ('teamHome', 3, home), ('teamAggressiveness', 1, 2), ('teamDestroyedThreshold', 2, 0.0)]
        for i in range(7):
            ut, n = units[i] if i < len(units) else ('<none>', 0)
            d += [('teamUnitType%d' % (i + 1), 3, ut), ('teamUnitMinCount%d' % (i + 1), 1, n),
                  ('teamUnitMaxCount%d' % (i + 1), 1, n)]
    return d

OYUNCU, DUSMAN = 'The_Player', 'Sirp_Kuvvetleri'
# Haritadaki toplam nesne sınırı bizim seçimimiz; motorda harita nesnesi sayısına sınır yok. Bağlayıcı olanlar: ağaç <= 4000, tür <= 64, görünür ağaç
# köşesi 8 x 30000 (~730 ağaç/tampon; W3DTreeBuffer.h MAX_TREES, MAX_TYPES, MAX_BUFFERS). OPTIMIZED_TREE mantık nesnesi olmaz (GameLogic.cpp:2549).
# Maliyet mantık nesnesinde: bina, çit, enkaz en çok MANTIK_SINIR.
NESNE_SINIR, MANTIK_SINIR = 1300, 420
BIZIM = 'team' + OYUNCU
def gorev_taraflari():
    """neutral, PlyrCivilian, The_Player, Sirp_Kuvvetleri + varsayılan takımları"""
    return ([side('', 'Neutral', '', False), side('PlyrCivilian', 'PlyrCivilian', 'FactionCivilian', False),
             side(OYUNCU, 'Yüzbaşı Mehmet', 'FactionAmerica', True, enemies=DUSMAN),
             side(DUSMAN, 'Sırp Kuvvetleri', 'FactionGLA', False, enemies='The_Player PlyrCivilian',
                  color=0xFFB01010 - 0x100000000)],
            [team('team', ''), team('teamPlyrCivilian', 'PlyrCivilian'),
             team('team' + OYUNCU, OYUNCU), team('team' + DUSMAN, DUSMAN)])

# ------------------------------------------------------------------ dokular
TEX = [('SnowType6', 4, 2), ('DirtSnowType1', 4, 5), ('RocksMediumType1Snow', 4, 1),
       ('GrassLargeType1Snow', 6, 3), ('ConcreteMediumType1Snow', 4, 4)]
CLS_TEX = {'cali': 0, 'yol': 1, 'dogus': 1, 'dag': 2, 'orman': 3, 'insa': 4, 'us': 4}
TREES = ['TreePineSnow', 'TreeSpruceSnow', 'TreeFir06Snow', 'TreeFir07Snow', 'TreeFir08Snow',
         'TreePine3snow', 'TreePine4snow', 'TreePine5snow', 'TreeSpruce03Snow', 'TreeSpruce04Snow']
BUSHES = ['Bush12Snow', 'Bush13Snow', 'Bush14Snow']
SEHIR = ('yol', 'dogus', 'insa', 'us')

def isik():
    """GlobalLighting (sürüm 3). Değerler bu proje için seçildi: kış öğleden sonrası; güneş batı-güneybatıda, ufuktan ~25° yukarıda,
    sıcak soluk sarı; mavi gökyüzü dolgusu ve zayıf zemin yansıması. Dört saat dilimi de aynı ışığı taşır."""
    def birim(x, y, z): u = math.sqrt(x * x + y * y + z * z); return x / u, y / u, z / u
    gunes = (0.36, 0.39, 0.45, 1.00, 0.91, 0.78, *birim(0.82, 0.40, -0.425))       # ortam, yayınık, ışının yönü
    gok = (0.0, 0.0, 0.0, 0.13, 0.16, 0.22, *birim(-0.55, -0.45, -0.70)); zemin_ = (0.0, 0.0, 0.0, 0.08, 0.08, 0.09, *birim(0.25, -0.80, -0.55))
    v = (gunes + gunes + (gok + zemin_) + (gok + zemin_)) * 4                         # arazi, nesne, nesnenin 2 ek ışığı, arazinin 2 ek ışığı
    return 3, struct.pack('<i216f', 2, *v) + struct.pack('<I', 0x7FA4ACBA)            # 2 = öğleden sonra; gölge rengi ARGB, yumuşak mavi-gri

KARSIZ = {'CivilianHighrise01', 'CivilianHighrise02'}        # karlı modeli olmayan yapı: karlı haritada GÖRÜNMEZ (günlük: Failed to create Render Object: cbhigh01_s)

class Harita:
    """yollar: {ad: nokta listesi}; insa/us: [(x0, x1, y0, y1)] kapsayıcı tasarım hücreleri; dogus: [(x, satır)]
    kisit: inşa sınırı (map.ini'deki NW_InsaYasagi nesneleriyle birlikte çalışır)."""
    def __init__(self, yollar, insa, us, dogus, tohum, kisit=True, duzluk=()):
        self.duzluk = duzluk                          # yerleşim düzlükleri [(x0, x1, y0, y1)] tasarım birimi; dağ olmaz, inşaya kapalı
        self.yollar, self.kisit, self.tohum = yollar, kisit, tohum
        self.rng = np.random.default_rng(tohum)
        self.objects = []; self.uid = 0; self.wpn = 0; self.wp_links = []; self.dogus_wp = {}
        self._tasarim(insa, us, dogus); self._arazi(); self._doku()

    # ---------- tasarım ızgarası
    def _tasarim(self, insa, us, dogus):
        d = np.full((DH, DW), 'cali', dtype=object)
        self.lane_pts = {}
        for ad, p in self.yollar.items():
            e = self.lane_pts[ad] = catmull(p)
            prev = None
            for x, y in e:                              # 1 hücre genişliğinde, 4-bağlantılı
                cx, cy = int(round(x)), int(round(y))
                if prev is not None and prev != (cx, cy) and prev[0] != cx and prev[1] != cy:
                    if 0 <= prev[0] < DW and 0 <= cy < DH:
                        d[cy, prev[0]] = 'yol'          # köşeyi doldur
                if 0 <= cx < DW and 0 <= cy < DH:
                    d[cy, cx] = 'yol'
                prev = (cx, cy)
        for x0, x1, y0, y1 in insa:
            b = d[y0:y1 + 1, x0:x1 + 1]; b[b != 'yol'] = 'insa'
        for x0, x1, y0, y1 in us: d[y0:y1 + 1, x0:x1 + 1] = 'us'
        for x, y in dogus: d[y, x] = 'dogus'
        self.design = d

    # ---------- köşe sınıfları ve yükseklik
    def _arazi(self):
        design = self.design
        YY, XX = np.mgrid[0:H, 0:W]
        cxv = np.clip((XX - B) // S, 0, DW - 1)
        cyv = DH - 1 - np.clip((YY - B) // S, 0, DH - 1)      # köşe Y yukarı, tasarım satırı aşağı
        vcls = design[cyv, cxv]
        vyol = np.isin(vcls, ['yol', 'dogus'])
        vduz = np.isin(vcls, SEHIR)
        uzak = np.full((H, W), 1e9)                            # yola uzaklık (köşe birimi)
        for e in self.lane_pts.values():
            for x, y in e[::2]:
                wx, wy = (x + 0.5) * S * CELL, (DH - y - 0.5) * S * CELL
                vx, vy = wx / CELL + B, wy / CELL + B
                uzak = np.minimum(uzak, (XX - vx) ** 2 + (YY - vy) ** 2)
        uzak = np.sqrt(uzak)
        n1 = 0.6 * noise(12, 1) + 0.3 * noise(5, 2) + 0.1 * noise(2, 3)
        n2 = 0.7 * noise(8, 7) + 0.3 * noise(3, 8)
        kenar = np.minimum(XX, W - 1 - XX) / (W / 2)
        dag_skor = n1 + 0.30 * (1 - kenar) + 0.05 * uzak
        agiz = ndimage.distance_transform_edt(vcls != 'dogus')     # doğuş ağzının yanında dağ yok: uçurum taşmasın
        ccls = np.where(vduz, vcls,
               np.where((dag_skor > 1.00) & (uzak > 6.5) & ((agiz > 6) | (not self.kisit)), 'dag',
               np.where((n2 > 0.50) & (uzak > 3.2), 'orman', 'cali')))
        ccls = np.where((~vduz) & (uzak < 3.2), 'cali', ccls)
        m_yer = np.zeros((H, W), bool)
        for x0, x1, y0, y1 in self.duzluk:
            m_yer |= (XX >= B + x0 * S) & (XX <= B + x1 * S) & (YY >= B + (DH - y1) * S) & (YY <= B + (DH - y0) * S)
        m_yer &= ~vduz
        ccls = np.where(m_yer & (ccls != 'orman'), 'cali', ccls)

        base = np.full((H, W), 64.0)
        m_cali = ccls == 'cali'; m_orman = ccls == 'orman'; m_dag = ccls == 'dag'
        m_kent = np.isin(ccls, ['insa', 'us'])
        base[m_cali] += (n1[m_cali] - 0.5) * 8 + 3
        base[m_orman] += n1[m_orman] * 14 + 4
        base[vyol] = 60.0
        base[m_kent] = 64.0
        base = ndimage.gaussian_filter(base, 1.8)
        # yol koridoru düz: uçurum bayrağı yola taşmasın, tanklar takılmasın
        kor = uzak < 5.0
        base[kor] = 60.0 + (n1[kor] - 0.5) * 1.5
        base[vyol] = np.minimum(base[vyol], 61.0)
        base[m_kent] = 64.0
        yer_ic = ndimage.binary_erosion(m_yer, iterations=1)
        base[yer_ic] = 63.0 + (n1[yer_ic] - 0.5) * 3
        d_in = ndimage.distance_transform_edt(m_dag)
        mheight = 64 + 26 + np.minimum(d_in * 16, 110) + noise(10, 4) * 35
        self.hgt = np.clip(np.where(m_dag, np.maximum(base, mheight), base), 0, 255).astype(np.uint8)
        self.ccls = ccls
        self.hgt_kisitsiz = self.hgt.copy()
        if self.kisit: self._insa_siniri()
        self.cliff = ucurum_maske(self.hgt)

    def insa_hucreleri(self):
        """İnşaya açık yükseklik hücreleri (H-1 x W-1): 'insa' ve 'us' tasarım hücreleri."""
        return np.isin(self.ccls[:-1, :-1], ['insa', 'us'])

    def _insa_siniri(self):
        """İnşa hücrelerinin dört köşesi tam düz (64)"""
        ic = self.insa_hucreleri()
        for dy in (0, 1):
            for dx in (0, 1): self.hgt[dy:H - 1 + dy, dx:W - 1 + dx][ic] = 64

    def insa_yasagi(self):
        """inşaya kapalı tasarım hücrelerini en az sayıda kareyle ört; z: kutu tabanı mutlak 0 (tepedekiler de aşağıyı kapatır)"""
        kap = ~np.isin(self.design, ['insa', 'us'])
        for k in YASAK_BOY:
            for r in range(DH - k + 1):
                for c in range(DW - k + 1):
                    if not kap[r:r + k, c:c + k].all(): continue
                    kap[r:r + k, c:c + k] = False
                    x, y = (c + k / 2) * S * CELL, (DH - r - k / 2) * S * CELL
                    self.nesne('NW_InsaYasagi%d' % k, x, y)
                    self.objects[-1]['z'] = -float(zemin(self.hgt, x, y))
        assert not kap.any()

    def insa_merkezi(self, x, y):
        """Taban merkezi inşaya açık hücrede mi"""
        ic = self.insa_hucreleri()
        return ic[(np.asarray(y) // CELL).astype(int) + B, (np.asarray(x) // CELL).astype(int) + B]

    # ---------- dokular
    def _doku(self):
        cliff = self.cliff
        first = []; t = 0
        for name, w, _ in TEX: first.append(t); t += w * w
        pri = [p for _, _, p in TEX]
        ctex = np.vectorize(CLS_TEX.get)(self.ccls[:-1, :-1])
        ctex = np.where(cliff & (ctex != 1) & (ctex != 4), 2, ctex)
        fsw = (W + 7) // 8
        cliffstate = np.zeros((H, fsw), np.uint8)
        for y, x in zip(*np.nonzero(cliff)): cliffstate[y, x >> 3] |= 1 << (x & 7)

        def tile_ndx(x, y, tc):
            w = TEX[tc][1]
            n = first[tc] + ((x // 2) % w) + w * ((y // 2) % w)
            return (n << 2) + 2 * (y & 1) + (x & 1)
        N = W * H
        tile = np.zeros(N, np.int16); blend = np.zeros(N, np.int16)
        blended = [None]; bl_index = {}
        for y in range(H - 1):
            for x in range(W - 1):
                tc = int(ctex[y, x])
                tile[y * W + x] = tile_ndx(x, y, tc)
                best = None
                for dx, dy, kind in ((-1, 0, 'h'), (1, 0, 'h'), (0, -1, 'v'), (0, 1, 'v'),
                                     (-1, -1, 'd'), (1, -1, 'd'), (-1, 1, 'd'), (1, 1, 'd')):
                    sx, sy = x + dx, y + dy
                    if not (0 <= sx < W - 1 and 0 <= sy < H - 1): continue
                    nc = int(ctex[sy, sx])
                    if pri[nc] <= pri[tc]: continue
                    score = (pri[nc], kind != 'd')
                    if best is None or score > best[0]: best = (score, nc, sx, sy, kind)
                if best:
                    _, nc, sx, sy, kind = best
                    info = dict(ndx=tile_ndx(x, y, nc), horiz=0, vert=0, rd=0, ld=0, inv=0, longd=0)
                    if kind == 'h': info['horiz'] = 1; info['inv'] = int(sx < x)
                    elif kind == 'v': info['vert'] = 1; info['inv'] = int(sy < y)
                    else:
                        info['rd' if sx > x else 'ld'] = 1; info['inv'] = int(sy < y)
                    key = tuple(info.values())
                    if key not in bl_index:
                        bl_index[key] = len(blended); blended.append(info)
                    blend[y * W + x] = bl_index[key]
        assert len(blended) < 16384, len(blended)
        rest = bytearray(cliffstate.tobytes())
        rest += struct.pack('<iii', t, len(blended), 1)
        rest += struct.pack('<i', len(TEX))
        for (name, w, _), f in zip(TEX, first):
            rest += struct.pack('<iiii', f, w * w, w, 0)
            nb = name.encode(); rest += struct.pack('<H', len(nb)) + nb
        rest += struct.pack('<ii', 0, 0)
        for b in blended[1:]:
            rest += struct.pack('<i6Bii', b['ndx'], b['horiz'], b['vert'], b['rd'], b['ld'],
                                b['inv'], b['longd'], -1, 0x7ADA0000)
        self.ctex, self.tile, self.blend, self.rest, self.nblend = ctex, tile, blend, rest, len(blended)

    # ---------- nesneler ve waypoint'ler
    def _props(self, owner, extra=()):
        self.uid += 1
        return [('objectInitialHealth', 1, 100), ('objectEnabled', 0, True), ('objectIndestructible', 0, False),
                ('objectUnsellable', 0, False), ('objectPowered', 0, True), ('objectRecruitableAI', 0, True),
                ('objectTargetable', 0, False), ('originalOwner', 3, owner)] + list(extra)

    def nesne(self, name, x, y, owner='team', angle=0.0, ad=None, extra=(), **ozellik):
        """ad: betikte kullanılan objectName; ozellik: varsayılan nesne özelliğini değiştirir (objectInitialHealth=30)."""
        assert name not in KARSIZ, name
        p = self._props(owner, ([('objectName', 3, ad)] if ad else []) + list(extra))
        assert set(ozellik) <= {k for k, _, _ in p}, ozellik
        p = [(k, t, ozellik.get(k, v)) for k, t, v in p]
        p += [('uniqueID', 3, '%s %d' % (name, self.uid)), ('objectLayer', 3, '')]
        self.objects.append(dict(x=float(x), y=float(y), z=0.0, angle=float(angle), flags=0, name=name, props=p))

    def wp(self, name, x, y, path=None):
        self.wpn += 1
        p = self._props('team') + [('uniqueID', 3, name), ('objectLayer', 3, ''),
                                   ('waypointID', 1, self.wpn), ('waypointName', 3, name)]
        if path: p.append(('waypointPathLabel1', 3, path))
        self.objects.append(dict(x=float(x), y=float(y), z=0.0, angle=0.0, flags=0,
                                 name='*Waypoints/Waypoint', props=p))
        return self.wpn

    def yol_noktalari(self, ust=40.0, sag=0.0):
        """Her yol için Dogus_<ad> + bağlı Yol_<ad>_NN zinciri; ust/sag: doğuş noktasının kenardan payı (birim)."""
        for ad, e in self.lane_pts.items():
            sel = []; last = None
            for x, y in e:
                wx, wy = (x + 0.5) * S * CELL, (DH - y - 0.5) * S * CELL
                if wy > PH * CELL - ust or wx > PW * CELL - sag: continue
                if last is None or math.dist((wx, wy), last) >= 80:
                    sel.append((wx, wy)); last = (wx, wy)
            self.dogus_wp[ad] = 'Dogus_' + ad
            self.wp('Dogus_' + ad, *sel[0])
            prev = None
            for i, (x, y) in enumerate(sel):
                wid = self.wp('Yol_%s_%02d' % (ad, i + 1), x, y, path='Yol_' + ad)
                if prev: self.wp_links.append((prev, wid))
                prev = wid

    def bitki(self):
        rng = self.rng
        yakin = ndimage.binary_dilation(np.isin(self.design, SEHIR), iterations=1)
        for row in range(DH):
            for cx in range(DW):
                if self.design[row, cx] in SEHIR: continue
                x0, y0 = cx * S * CELL, (DH - row - 1) * S * CELL
                # köşe sınıfına göre: ormanda ağaç, çalılıkta çalı, dağda seyrek ağaç
                k = self.ccls[min(B + (DH - row - 1) * S + S // 2, H - 2), min(B + cx * S + S // 2, W - 2)]
                if k == 'orman':
                    for _ in range(int(rng.integers(1, 3))):
                        self.nesne(str(rng.choice(TREES)), x0 + rng.uniform(4, 36), y0 + rng.uniform(4, 36),
                                   angle=rng.uniform(0, 6.283))
                elif k == 'cali' and not yakin[row, cx] and rng.random() < 0.35:
                    self.nesne(str(rng.choice(BUSHES)), x0 + rng.uniform(5, 35), y0 + rng.uniform(5, 35),
                               angle=rng.uniform(0, 6.283))
                elif k == 'dag' and rng.random() < 0.06:
                    self.nesne(str(rng.choice(TREES)), x0 + rng.uniform(5, 35), y0 + rng.uniform(5, 35),
                               angle=rng.uniform(0, 6.283))

    # ---------- yaz
    def yaz(self, yol, ad_etiketi, sides, teams, script_lists, alanlar):
        """alanlar: [(ad, x0, x1, y0, y1)] tasarım hücresi dikdörtgenleri (tetik alanı)"""
        if self.kisit: self.insa_yasagi()
        for w in getattr(self, 'son_wp', ()): self.wp(*w)
        for l in script_lists: kareler_uygula(self, ad_etiketi, l)
        polys = []
        for i, (ad, x0, x1, y0, y1) in enumerate(alanlar):
            ax0, ay0 = int(x0 * S * CELL), int((DH - y1 - 1) * S * CELL)
            ax1, ay1 = int((x1 + 1) * S * CELL), int((DH - y0) * S * CELL)
            polys.append(dict(name=ad, layer='', id=i + 1, water=0, river=0, rstart=0,
                              pts=[(ax0, ay0, 0), (ax1, ay0, 0), (ax1, ay1, 0), (ax0, ay1, 0)]))
        N = W * H
        m = {'_order': ['HeightMapData', 'BlendTileData', 'WorldInfo', 'SidesList', 'ObjectsList',
                        'PolygonTriggers', 'GlobalLighting', 'WaypointsList']}
        m['HeightMapData'] = (4, dict(w=W, h=H, border=B, bounds=[(PW, PH)], data=self.hgt.tobytes()))
        m['BlendTileData'] = (8, dict(n=N, tile=self.tile.tobytes(), blend=self.blend.tobytes(),
                                      extra=self.extra.tobytes() if hasattr(self, 'extra') else bytes(2 * N), cliff=bytes(2 * N), rest=bytes(self.rest)))
        m['WorldInfo'] = (1, [('weather', 1, 1), ('mapName', 3, ad_etiketi), ('compression', 1, 1)])
        m['SidesList'] = (3, dict(sides=sides, teams=teams, scripts=[[('S', s) for s in l] for l in script_lists]))
        m['ObjectsList'] = (3, self.objects)
        m['PolygonTriggers'] = (4, polys)
        m['GlobalLighting'] = isik()
        m['WaypointsList'] = (1, self.wp_links)
        data = write_map(m)
        os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
        open(yol, 'wb').write(data)
        self._onizleme(yol[:-4] + '.tga')
        print('yazildi', yol, len(data), 'bayt | nesne', len(self.objects), '| blend', self.nblend,
              '| takim', len(teams), '| betik', sum(map(len, script_lists)))

    def _onizleme(self, yol):
        """<ad>.tga 128x128 32 bit: oynanabilir alan 128x128'e gerilir (MapUtil.cpp, MapPreview.cpp)"""
        from PIL import Image
        RENK = {0: (232, 236, 240), 1: (140, 105, 70), 2: (105, 100, 95), 3: (70, 110, 75), 4: (175, 175, 180)}
        tc = self.ctex[B:B + PH, B:B + PW]
        hp = (self.hgt_kisitsiz.astype(float) * HSCALE)[B:B + PH, B:B + PW]
        gy, gx = np.gradient(hp)
        gol = np.clip(1.0 + (-gx - gy) * 0.06, 0.55, 1.25)
        img = np.zeros((PH, PW, 3))
        for k, c in RENK.items(): img[tc == k] = c
        img *= gol[..., None]
        img[self.cliff[B:B + PH, B:B + PW]] *= 0.7
        for o in self.objects:
            x, y = int(o['x'] / CELL), int(o['y'] / CELL)
            if 0 <= x < PW and 0 <= y < PH and o['name'].startswith(('America', 'Stan')):
                img[max(0, y - 2):y + 3, max(0, x - 2):x + 3] = (60, 90, 200)
        im = Image.fromarray(img.clip(0, 255).astype(np.uint8)).resize((128, 128), Image.BILINEAR)
        a = np.asarray(im)                         # satır 0 = güney (y=0): TGA alt-sol başlangıç
        bgra = np.dstack([a[..., 2], a[..., 1], a[..., 0], np.full(a.shape[:2], 255, np.uint8)])
        hdr = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, 128, 128, 32, 0)
        foot = bytes(8) + b'TRUEVISION-XFILE.\x00'
        open(yol, 'wb').write(hdr + bgra.astype(np.uint8).tobytes() + foot)

    def izgara(self):
        harf = {'cali': '.', 'orman': 'T', 'dag': 'M', 'yol': '=', 'us': 'B', 'dogus': 'S', 'insa': '+'}
        return ''.join(''.join(harf[self.design[r, c]] for c in range(DW)) + '\n' for r in range(DH))

def sirala(birimler, en=3):
    """Doğuş düzeni sıra başına 2,25R doğuya açılır: kalabalık türü en çok `en` (araçta 2) birimlik sıralara böl (7 yuva sınırı)."""
    for ek in range(6):                       # 7 yuvaya sığmıyorsa sıraları birer genişlet
        e = lambda u: en + ek if 'Infantry' in u else 2 + ek // 3
        r = [(u, min(e(u), n - i)) for u, n in birimler for i in range(0, n, e(u))]
        if len(r) <= 7 and (ek > 1 or sum(1 if 'Infantry' in u else 1.6 for u, _ in r) <= 8.5): return r      # derin düzen doğuş ağzından taşar
    raise AssertionError(birimler)

# ------------------------------------------------------------------ takılma önlemi
AV_SURE, AV_ARA, TEMIZ_SURE = 240.0, 120.0, 600.0        # oyun sn; en uzun yol piyade hızıyla ~90
def takilma_onlemi(betikler, dalga_takimlari, alan=None, eylem=None):
    """Alan tetiğine girmeden ya da hedefi ölünce boşta kalan takım dalgayı kilitlemesin: doğuştan AV_SURE sonra ve her AV_ARA'da
    yeniden saldırır (eylem(takım) verilmezse TEAM_HUNT). alan verilirse (zafer bütün dalgaların ölmesine bağlıysa) TEMIZ_SURE sonra
    hâlâ tümüyle alan dışındaki takım ulaşılmaz sayılır ve yok edilir."""
    r = []
    for wi, tn in dalga_takimlari:
        d = next(s for s in betikler if s['name'] == 'Dalga%02d' % wi)
        var = cond('TEAM_HAS_UNITS', P(3, s=tn))
        d['act'].append(sayac('Av_' + tn, AV_SURE))
        r.append(script('Av_' + tn, [sayac_doldu('Av_' + tn), var], [eylem(tn) if eylem else act('TEAM_HUNT', P(3, s=tn)), sayac('Av_' + tn, AV_ARA)],
                        oneshot=0, comment='Bosta kalan takim yeniden saldirir'))
        if alan:
            d['act'].append(sayac('Temiz_' + tn, TEMIZ_SURE))
            r.append(script('Temiz_' + tn, [sayac_doldu('Temiz_' + tn), var, cond('TEAM_OUTSIDE_AREA_ENTIRELY', P(3, s=tn), P(9, s=alan), P(36, 1))],
                            [act('TEAM_KILL', P(3, s=tn))], comment='Yolda sikisip kalan takim zaferi kilitlemez', delay=1))
    betikler += r

# ------------------------------------------------------------------ yenilgi ve üs yardımcıları
US_CAN = 50                               # oyuncunun başlangıç binalarının canı (%); korunacak yapılar (okul, depo, hastane) 100 kalır
MEHMET_SOZU = 'MAP:NW_K03_YenilgiMehmet'                     # kullanıcı onayı: yedi görevde aynı etiket, aynı ses
def mehmet_yenilgi(ek_kosul=(), ek_eylem=()):
    """Komutan ölürse söz, sonra yenilgi (yedi görev). 'Bitti' bayrağı zaferle ve öteki yenilgilerle yarışmayı önler."""
    return [script('Defeat_Mehmet', [cond('NAMED_DESTROYED', P(14, s='Mehmet')), cond('FLAG', P(5, s='Bitti'), P(8, 0)), *ek_kosul],
                   [act('SET_FLAG', P(5, s='Bitti'), P(8, 1)), *ek_eylem, soz(MEHMET_SOZU), sayac('Yenilgi_Mehmet', yazi_araligi(MEHMET_SOZU))], comment='Komutan olurse yenilgi'),
            script('Defeat_Show_Mehmet', [sayac_doldu('Yenilgi_Mehmet')], [act('DEFEAT')])]
def olcum_albay(b):
    """Yalnız ölçüm haritası: açılış bitince Mehmet ölür"""
    next(s for s in b if any(a[1] == 'ENABLE_INPUT' for a in s['act']))['act'].append(sayac('Olcum_Albay', 5.0))
    b.append(script('Olcum_Albay', [sayac_doldu('Olcum_Albay')], [act('NAMED_KILL', P(14, s='Mehmet'))]))
def santral_kalmadi(n_):
    """Santrallerin hepsi yıkılır ve yenisi kurulamazsa Patriot/Fire Base önkoşulu kalkar: kurulabilir ama elektriksiz ateş etmez"""
    return script('Santral_Kalmadi', [cond('NAMED_DESTROYED', P(14, s=a)) for a in n_],
                  [act('TECHTREE_MODIFY_BUILDABILITY_OBJECT', P(15, s=o), P(35, 1)) for o in ('AmericaPatriotBattery', 'AmericaFireBase')])

def sahipsiz(ad):
    """Boş araç: sürücüsüz ve tarafsız; yanına giden ilk piyade (Ranger) biner ve araç oyuncunun olur (PhysicsUpdate.cpp)."""
    return act('NAMED_SET_UNMANNED_STATUS', P(14, s=ad))

# ------------------------------------------------------------------ zorluk: kolay ve orta kısa, zor tam
def zorluk_ayir(b, ad, degis):
    """`ad` betiği yalnız zorda kalır; degis(eylemler, koşul grupları) ile kurulan `ad`_Orta kopyası kolay ve ortada çalışır."""
    i = next(i for i, s in enumerate(b) if s['name'] == ad); z = b[i]; o = dict(z); o['name'] = ad + '_Orta'
    o['act'], o['ors'] = degis(list(z['act']), [list(g) for g in z['ors']]); z.update(easy=0, normal=0, hard=1); o.update(easy=1, normal=1, hard=0); b.insert(i + 1, o)
def etiket_degis(acts, eski, yeni):
    f = lambda s: yeni if s == eski else yeni.partition(':')[2] if s == eski.partition(':')[2] else s
    return sesle([(e, n, [(t, (i, r, f(s))) for t, (i, r, s) in ps]) for e, n, ps in acts if n != 'SPEECH_PLAY'])
def sayac_eylemi(a, ad): return a[1] in ('SET_MILLISECOND_TIMER', 'DISPLAY_COUNTDOWN_TIMER') and any(q[1][2] == ad for q in a[2])
def orta_dalga(b, on, n=ORTA_DALGA, son=DALGA_SAYISI, kalan=(), hedef=True):
    """Kolay ve ortada n. dalga sondur: sayaç zinciri orada durur, son dalganın bayrağı ve duyurusu oraya geçer, zafer çıkmayan takımları
    beklemez. kalan: ortada da gelen yüksek numaralı dalgalar (görev 7: Silo Milo). hedef: görev yazısının 10 dalgalı kopyası gösterilir."""
    bitis = [] if kalan else [a for a in next(s for s in b if s['name'] == 'Dalga%02d' % son)['act'] if a[1] in ('SET_FLAG', 'SHOW_MILITARY_CAPTION', 'DISPLAY_TEXT', 'SPEECH_PLAY')]
    sonra = 'Dalga%02d' % (n + 1)
    def dalga(a, o): r = [x for x in a if not sayac_eylemi(x, sonra)]; assert len(r) == len(a) - 2, (on, len(a), len(r)); return r + bitis, o
    zorluk_ayir(b, 'Dalga%02d' % n, dalga)
    def zafer(a, o):
        yok = lambda c: c[1] == 'TEAM_DESTROYED' and re.match(r'Dalga(\d\d)_', c[2][0][1][2]) and n < int(c[2][0][1][2][5:7]) and int(c[2][0][1][2][5:7]) not in kalan
        return a, [[c for c in g if not yok(c)] for g in o]
    zorluk_ayir(b, 'Victory_Condition', zafer)
    if hedef:
        ad = next(s['name'] for s in b if any(a[1] == 'ENABLE_INPUT' for a in s['act']))
        zorluk_ayir(b, ad, lambda a, o: (etiket_degis(a, on + 'Hedef', on + 'HedefOrta'), o))

# ------------------------------------------------------------------ test kopyası (paket dışı)
def test_kopyasi(betikler, dalga_takimlari, sure):
    """Oynamadan bütün dalgalar ve zafer yolu ölçülebilsin: yenilgi betikleri kapanır; her dalga takımı
    doğuşundan `sure` sn sonra TEAM_KILL ile (öldürücü hasar, silme değil) yok edilir."""
    for s in betikler:
        if s['name'].startswith('Defeat_'): s['active'] = 0
    for wi, tn in dalga_takimlari:
        dalga = next(s for s in betikler if s['name'] == 'Dalga%02d' % wi)
        if not any(a[1] == 'SET_MILLISECOND_TIMER' and a[2][0][1][2] == 'Test%02d' % wi for a in dalga['act']):
            dalga['act'].append(sayac('Test%02d' % wi, sure))
        ad = 'Test_Yok_Et_%02d' % wi
        s = next((s for s in betikler if s['name'] == ad), None)
        if s is None: betikler.append(script(ad, [sayac_doldu('Test%02d' % wi)], [], comment='yalniz test kopyasi')); s = betikler[-1]
        s['act'].append(act('TEAM_KILL', P(3, s=tn)))
