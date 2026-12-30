"""Kosova 2 "Okul Kalkanı" (Kosovo02_SchoolShield). Kaynak: notes/faz2/gorevler/bolge1/GOREV-02-OKUL-KALKANI.md
Birim eşlemesi: BTR -> ChinaVehicleTroopCrawler, ZSU -> AmericaVehicleHumvee, havan -> GLAVehicleRocketBuggy."""
import math
import dekor as _dk
from nwharita import *
from arazi import Arazi

_dk.EK_OLCU['StanSchoolhouse02'] = (24, 24)          # map_bas_02.ini okulu 1,5 kat büyütür
AD, ETIKET_AD = 'Kosovo02_SchoolShield', 'MAP:NW_Kosovo02'
OKUL = 'StanSchoolhouse02'         # EA CivilianBuilding.ini: 2000 can, yıkılabilir, 10 kişilik garnizon, karlı modeli var
YOLLAR = {
    'Kuzey': [(5, -3), (5, 0), (2.5, 5), (7, 9), (3, 13), (7, 16), (9.3, 17.4), (9.5, 18), (9.6, 18.6)],
    'Dogu': [(23, 5), (19.4, 5), (15, 7), (17.5, 11), (13.5, 15), (15.5, 18.6), (12.4, 19.5), (11.2, 19.5), (10.4, 19.5)],
}
DOGUS = [(x, y) for x in (4, 5, 6) for y in range(0, 5)] + [(x, y) for x in (16, 17, 18, 19) for y in range(1, 6)]
US = [(9, 10, 19, 20), (13, 16, 25, 30)]       # okul meydanı · üs güneydoğuda: kışla ve santral
INSA = (3, 16, 14, 33)

R_, RPG = 'GLAInfantryRebel', 'GLAInfantryTunnelDefender'
BTR, ZSU, HAVAN = 'ChinaVehicleTroopCrawler', 'AmericaVehicleHumvee', 'GLAVehicleRocketBuggy'
# (dalga, hedef): 'okul' = savunma alanına girince okula saldırır, 'av' = önüne çıkanı avlar (kuleler, barikat)
# Piyade sıraları 3'er: doğuş düzeni sıra başına 22,5 birim doğuya açılır, yol ağzından taşmasın.
WAVES = [
    ({'Kuzey': [(R_, 3), (R_, 3), (R_, 3), (R_, 1), (RPG, 2)]}, 'okul'),
    ({'Dogu': [(BTR, 1), (R_, 3), (R_, 3)]}, 'av'),
    ({'Kuzey': [(BTR, 1), (RPG, 2)], 'Dogu': [(BTR, 1), (RPG, 2)]}, 'okul'),
    ({'Kuzey': [(ZSU, 1), (R_, 3), (R_, 3), (R_, 2)]}, 'av'),
    ({'Dogu': [(BTR, 2), (HAVAN, 1)]}, 'okul'),
    ({'Kuzey': [(BTR, 1), (R_, 3), (R_, 2), (RPG, 3)], 'Dogu': [(BTR, 2), (R_, 3), (R_, 1), (RPG, 3)]}, 'okul'),
]
DALGA = onbes([w for w, _ in WAVES]); WAVES = [(d, WAVES[j][1]) for d, j in DALGA]      # 15 dalga; hedef kalıptan gelir
# belge §3.2: 01:30, 03:30, ... 11:30. Süre açılış bitip oyuncu denetimi alınca başlar; yoksa ilk dalga
# açılıştan ~8 oyun saniyesi sonra gelirdi (konuşmalar ~80 oyun saniyesi).
# kasaba: iki yol arasındaki mahalle, batı-güney-doğu çevre yolu; köşeler ve kuzeybatı tepe
DUZLUK = [(0.6, 3, 17.5, 35), (17, 19.6, 20.5, 35), (2.5, 18, 34, 40), (8.2, 14.2, 3.6, 12.8), (4.4, 6.6, 11.6, 13.6)]
def dekor(h):
    """Kasaba kenarı: kuzeyde iki sokaklı mahalle, okulu dolanan çevre yolu, güneyde park ve dükkânlar, köşelerde tarla ve orman.
    Okul meydanında küçük eşya (inşa edilince kalkar). Kurgu yerleşim: gerçek bir yer, olay ya da anıt canlandırılmaz."""
    ar = Arazi(h, tohum=1999, sertlik=1.2, duzluk=DUZLUK); D = dxy
    ar.ana_yollar({'Kuzey': 'DirtRoadSnow', 'Dogu': 'TwoLaneOld2Snow'}, uc={'Dogu': [D(10.2, 18.4), D(9.7, 18.1)]})     # iki yol okulun önünde birleşir
    KENT = ['GermanTownHouse1', 'GermanTownHouse2', 'MogadishuHouse01', 'MogadishuHouse02', 'MogadishuHouse05', 'MogadishuHouse06', 'FarmHouse']
    A = [D(6.7, 8.8), D(8.8, 8.6), D(11, 7.9), D(13, 7.4), D(14.9, 7.1)]; B = [D(16.3, 6.2), D(14.2, 4.4), D(11.9, 4.2), D(10.8, 5.6), D(11, 7.9), D(11.6, 10.4), D(12.6, 12.6), D(14, 14.2)]   # iki ucu Doğu yolunda
    ar.yol(A, 'GravelRoadSnow', (True, True), adim=120); ar.yol(B, 'GravelRoadSnow', (True, True), adim=120)      # önce bütün sokaklar
    m = (*D(11, 8.2), 190); ar.park(*D(9.0, 11.0), 40, -.2); ar.park(*D(9.6, 38.1), 44, .1)
    ar.tarla(*D(4.4, 38.3), 110, 70, .15); ar.tarla(*D(16.4, 38.4), 80, 70, -.2); ar.tarla(*D(13.4, 2.0), 120, 60, -.2)
    ar.sokak(A, yikik=lambda t: .6 - .3 * t, sik=(50, 72), dukkan=.3, evler=KENT, merkez=m, birles=(True, True), bosluk=.1)
    ar.sokak(B, yikik=.45, sik=(50, 78), evler=KENT, merkez=m, birles=(False, False), arac=.5)
    ar.sokak([D(3.3, 13.9), D(2.1, 16), D(1.5, 18.4), D(1.3, 21), D(1.7, 25), D(1.3, 29), D(1.6, 33), D(3.4, 35.9), D(7, 36.5), D(11, 36.2), D(15, 36.6), D(17.6, 35), D(18.4, 32), D(18.1, 28), D(18.5, 24), D(17.4, 20.6), D(15.4, 18.4)],
             yikik=lambda t: .25 + .35 * abs(2 * t - 1), sik=(54, 104), geri=(3, 9), dukkan=.18, evler=KENT, birles=(True, True), bosluk=.15, arac=.45)
    ar.meydan(*D(12.6, 37.6), 30, 2)
    ar.barikat(*D(12.8, 7.5), -.1)
    for x, y, a, c, e in ((5.5, 12.5, .4, 25, 'FarmHouse'), (.8, 9.3, 1.2, 30, 'Shack'), (9, 1.6, .2, 85, 'FarmHouse')): ar.ev(*D(x, y), a, c, e, avlu=1)
    ar.yol_izi('Kuzey', (130, 230), .15, .6); ar.yol_izi('Dogu', (120, 220), .15, .6)
    ox, oy = D(9.5, 19.5)
    # çocuk parkı: okulun hemen batısında, üç yanı çitli bahçe
    PARK = [('PlaygroundSet', -92, -22, .3), ('Swing', -68, -58, 0), ('Swing', -118, -58, .1), ('Slide', -118, -18, 1.2), ('Slide', -70, 6, -.6), ('ParkBench', -94, 14, 0), ('ParkBench', -94, -72, math.pi),
            ('StreetLamp', -56, -34, 0), ('StreetLamp', -130, -40, 0)]
    PARK += [('PicketFence01', x, y, a) for x, y, a in [(-138, v, math.pi / 2) for v in (-68, -44, -20, 4)] + [(u, -86, 0) for u in (-124, -100, -76, -52)]]
    # doğrudan konur: dekor kuralı okul çevresini boş tutar, park ise bilerek okula bitişik. Yola binen parça atlanır.
    h.park = 0
    for ad, dx, dy, a in PARK:
        if ar._yolda(ad, ox + dx, oy + dy, a): continue
        h.nesne(ad, ox + dx, oy + dy, angle=a % (2 * math.pi)); ar.dk.izler.append((ox + dx, oy + dy, a, *_dk.KATALOG[ad][:2])); h.park += 1
    assert h.park >= 14, h.park
    for ad, dx, dy, a in (('ParkBench', 52, -44, 0), ('StreetLamp', 42, 44, 0), ('StreetLamp', -42, 44, 0), ('Crate01', 45, -65, 0.5), ('StackedBoxes', 60, -75, 0)): ar.koy(ad, ox + dx, oy + dy, a, insa_ici=True)
    return ar.bitir()

ILK_DALGA = 90.0
TEST_SURE = 100.0

def uret(yol, test=False, olcum=None):
    h = Harita(YOLLAR, [INSA], US, DOGUS, tohum=1999, duzluk=DUZLUK)
    ox, oy = dxy(9.5, 19.5)                                # okul = harita merkezi (400, 800)
    bx, by = 568.0, 425.0                                  # kışla; komuta merkezi yok: tek kışla, tek santral, ikisi de yeniden kurulamaz
    kuzey, BIZ = math.pi / 2, 'team' + OYUNCU
    h.nesne(OKUL, ox, oy, BIZ, 0.0, 'Okul', objectUnsellable=True)
    h.nesne('AmericaBarracks', bx, by, BIZ, 1.95, 'NW_Kisla', objectInitialHealth=US_CAN)
    h.nesne('AmericaPowerPlant', 640, 545, BIZ, 1.3, 'NW_Santral', objectInitialHealth=US_CAN)
    # tim okulda başlar, üs uzakta (Albay'ın uyarısı)
    TIM = {'Mehmet': ('AmericaInfantryColonelBurton', ox, oy - 50), 'NW_Dozer': ('AmericaVehicleDozer', ox, oy - 110),
           'NW_Ranger_1': ('AmericaInfantryRanger', ox - 50, oy - 30), 'NW_Ranger_2': ('AmericaInfantryRanger', ox - 50, oy + 40),
           'NW_Ranger_3': ('AmericaInfantryRanger', ox + 60, oy + 45), 'NW_Ranger_4': ('AmericaInfantryRanger', ox + 50, oy - 40)}
    for ad, (tip, x, y) in TIM.items(): h.nesne(tip, x, y, BIZ, kuzey, ad)

    h.wp('Player_1_Start', ox, oy - 80)
    h.wp('Waypoint_Player_Start', ox, oy - 80)
    h.wp('InitialCameraPosition', ox, oy - 90)                  # motor açılış kamerası (GameLogic.cpp)
    h.wp('Waypoint_HQ_Pos', bx, by)
    h.wp('Waypoint_School_Pos', ox, oy)
    h.yol_noktalari(ust=150.0, sag=85.0)                   # doğuş düzeni kuzeye ve doğuya açılır
    h.bitki()
    h.dekor_ozet = dekor(h)

    sides, teams = gorev_taraflari()
    dalga_takim = []
    for wi, (wave, hedef) in enumerate(WAVES, 1):
        for lane, units in wave.items():
            tn = 'Dalga%02d_%s' % (wi, lane)
            teams.append(team(tn, DUSMAN, units, home=h.dogus_wp[lane]))
            dalga_takim.append((wi, tn))

    # ---------------------------------------------------------------- açılış
    b = [script('Map_Init', [TRUE], kisitlar(OYUNCU, gelistirme=False) + [act('RADAR_FORCE_ENABLE'),
            act('DISABLE_INPUT'), act('CAMERA_LETTERBOX_BEGIN')] + brifing_basla(h, 'MAP:NW_K02_'), comment='insa kisitlari: kepce kisla ve santral kuramaz; komuta merkezi yok, mini harita betikle acik')] + kredi()
    b += brifing('MAP:NW_K02_', ('Elena1',))      # Albay brifingde Elena'nın sesini anıyor: söz önce duyulsun
    yazi = lambda k: soz('MAP:NW_K02_' + k)
    sure = lambda k: yazi_araligi('MAP:NW_K02_' + k)
    ACILIS = [
        ([yazi('Mehmet1')], sure('Mehmet1')),
        ([yazi('Drita1')], sure('Drita1')),
        ([yazi('Mehmet2')], sure('Mehmet2')),
        ([yazi('Ahmet1')], sure('Ahmet1')),
        ([yazi('Ahmet2'), act('NAMED_FLASH_WHITE', P(14, s='NW_Dozer'), P(0, 4))], sure('Ahmet2')),
        ([yazi('Drita2')], sure('Drita2')),
        ([yazi('Drita3'), act('NAMED_FLASH_WHITE', P(14, s='Okul'), P(0, 4))], sure('Drita3')),
        ([yazi('Selim1')], sure('Selim1')),
        ([act('RESET_CAMERA', P(7, s='Waypoint_School_Pos'), P(1, r=1.5), P(1, r=0.5), P(1, r=0.5)),
          act('CAMERA_LETTERBOX_END'), act('ENABLE_INPUT'), yazi('Hedef'),
          act('DISPLAY_TEXT', P(25, s='MAP:NW_K02_Hedef')), sayac('Dalga01', ILK_DALGA),
          sayac_goster('Dalga01', 'MAP:NW_K02_Sayac')], 0)]
    for i, (acts, bekle) in enumerate(ACILIS, 1):
        if bekle: acts = acts + [sayac('Acilis%d' % (i + 1), bekle)]
        b.append(script('Acilis%d' % i, [sayac_doldu('Acilis%d' % i)], acts, comment='Acilis sinematigi'))

    # ---------------------------------------------------------------- dalgalar
    for wi, (wave, hedef) in enumerate(WAVES, 1):
        acts = []
        for lane in wave:
            tn = 'Dalga%02d_%s' % (wi, lane)
            acts += [act('CREATE_REINFORCEMENT_TEAM', P(3, s=tn), P(7, s=h.dogus_wp[lane])),
                     act('TEAM_FOLLOW_WAYPOINTS', P(3, s=tn), P(24, s='Yol_' + lane), P(8, 0))]
        acts.append(sayac_gizle('Dalga%02d' % wi))
        if wi < len(WAVES):
            sonraki = 'Dalga%02d' % (wi + 1)
            acts += [sayac(sonraki, ARA), sayac_goster(sonraki, 'MAP:NW_K02_Sayac')]
        else:
            acts += [act('SET_FLAG', P(5, s='Son_Dalga_Cikti'), P(8, 1)), *duyuru('MAP:NW_K02_SonDalga')]
        desc = ', '.join('%s: %s' % (l, ' + '.join('%dx %s' % (n, u) for u, n in us)) for l, us in wave.items())
        b.append(script('Dalga%02d' % wi, [sayac_doldu('Dalga%02d' % wi)], acts, comment=desc))
    for wi, tn in dalga_takim:
        saldir = (act('TEAM_ATTACK_NAMED', P(3, s=tn), P(14, s='Okul')) if WAVES[wi - 1][1] == 'okul'
                  else act('TEAM_HUNT', P(3, s=tn)))
        b.append(script('Saldiri_' + tn, [cond('TEAM_INSIDE_AREA_PARTIALLY', P(3, s=tn), P(9, s='Okul_Alani'), P(36, 1))],
                        [saldir], comment='Savunma alanina giren takim saldirir'))

    # ---------------------------------------------------------------- yenilgi / zafer
    b += [script('Defeat_Condition', [cond('NAMED_DESTROYED', P(14, s='Okul')), cond('FLAG', P(5, s='Bitti'), P(8, 0))],
                 [act('SET_FLAG', P(5, s='Bitti'), P(8, 1)), yazi('Yenilgi'), sayac('Yenilgi_Bekle', sure('Yenilgi'))], comment='Okul yikilirsa yenilgi (once telsiz)'),
          script('Defeat_Show', [sayac_doldu('Yenilgi_Bekle')], [act('DEFEAT')]),
          script('Victory_Condition', [cond('FLAG', P(5, s='Son_Dalga_Cikti'), P(8, 1))] +
                 [cond('TEAM_DESTROYED', P(3, s=tn)) for _, tn in dalga_takim] + [cond('FLAG', P(5, s='Bitti'), P(8, 0))],
                 [act('SET_FLAG', P(5, s='Bitti'), P(8, 1)), yazi('Zafer1'), sayac('Zafer2', sure('Zafer1'))], comment='15. dalgadan sonra tum dusman yok edilince zafer', delay=2),
          script('Zafer2', [sayac_doldu('Zafer2')], [yazi('Zafer2'), sayac('Zafer3', sure('Zafer2'))]),
          script('Zafer3', [sayac_doldu('Zafer3')], [yazi('Zafer3'), sayac('Zafer_Bekle', sure('Zafer3'))]),
          script('Victory_Show', [sayac_doldu('Zafer_Bekle')], [act('VICTORY')])]
    b += mehmet_yenilgi() + [santral_kalmadi(['NW_Santral'])]
    if olcum == 'albay': olcum_albay(b)
    takilma_onlemi(b, dalga_takim, 'Okul_Alani')
    if test: test_kopyasi(b, dalga_takim, TEST_SURE)
    orta_dalga(b, 'MAP:NW_K02_')
    h.yaz(yol, ETIKET_AD, sides, teams, [[], [], b, []], [('Okul_Alani', *INSA)])
    return h
