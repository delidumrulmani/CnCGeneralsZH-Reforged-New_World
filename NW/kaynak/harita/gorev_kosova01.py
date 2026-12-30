"""Kosova 1 "İlk Mevzi" (Kosovo01_FirstStand). Kararlar D1-D12: notes/CONTEXT_G1.md §5.
mod: 'gorev' (kampanya, The_Player) | 'catisma' (çarpışma sınaması, <Local Player>)
yeni=False: geri sayım, inşa sınırı, kamera noktası ve tekil takım olmadan eski çıktı (regresyon sınaması)."""
import math
import dekor as _dk
from nwharita import *
from arazi import Arazi

_dk.KATALOG['NW_YikikBina'] = (51, 36, 'sabit'); _dk.KATALOG['NW_YikikKulube'] = (23, 17, 'sabit')      # moloz: yol bulmada ve çarpışmada engel değil (map_bas_01.ini)
AD, ETIKET_AD = 'Kosovo01_FirstStand', 'MAP:NW_Kosovo01'
# üç şerit ayrı bantlarda kalsın: Sol x≈2-6, Orta x≈8-12, Sağ x≈13-17
SOL = [(3, -3), (3, 0), (5.5, 5), (2, 10), (5.5, 15), (2, 20), (4.4, 25), (5, 27.2), (5.4, 28.5), (5.5, 28.8), (5.5, 29.1)]
ORTA = [(10, -3), (10, 0), (12.5, 6), (8, 12), (12.5, 18), (8, 24), (8.8, 26.8), (7.6, 28.7), (7.2, 28.9), (7, 29)]
SAG = [(16, -3), (16, 0), (13.5, 5), (17, 10), (13.5, 15), (17, 20), (14.2, 25), (12.4, 27.8), (9.6, 29), (8.2, 29.1), (8, 29.1)]
YOLLAR = {'Sol': SOL, 'Orta': ORTA, 'Sag': SAG}
US, INSA = (4, 12, 30, 33), (3, 16, 26, 38)               # üs güneybatıda, dağınık

# Sırplar ele geçirilmiş ABD ve Çin araçları kullanır (K1_M1_P04_L02). Piyade GLA (milis).
R_, RPG, TEK = 'GLAInfantryRebel', 'GLAInfantryTunnelDefender', 'GLAVehicleTechnical'
QUAD = 'AmericaVehicleHumvee'      # eski: GLA Quad Cannon
BUGGY = 'GLAVehicleRocketBuggy'
SCORP = MARA = 'AmericaTankCrusader'      # eski: GLA Scorpion, Marauder
BTR, T55 = 'ChinaVehicleTroopCrawler', 'ChinaTankBattleMaster'
WAVES = [
    {'Orta': [(R_, 6)]},
    {'Sol': [(R_, 5), (RPG, 2)], 'Sag': [(R_, 5), (RPG, 2)]},
    {'Orta': [(TEK, 2), (R_, 6)]},
    {'Sol': [(TEK, 2), (R_, 4), (RPG, 2)], 'Sag': [(TEK, 2), (R_, 4), (RPG, 2)]},
    {'Orta': [(BTR, 1), (QUAD, 2), (RPG, 4)]},
    {'Sol': [(BUGGY, 2), (TEK, 2), (R_, 4)], 'Orta': [(BTR, 1), (RPG, 4)], 'Sag': [(BUGGY, 2), (TEK, 2), (R_, 4)]},
    {'Sol': [(SCORP, 2), (RPG, 4)], 'Orta': [(QUAD, 2), (R_, 6)], 'Sag': [(SCORP, 2), (RPG, 4)]},
    {'Sol': [(SCORP, 2), (TEK, 2)], 'Orta': [(T55, 2), (BTR, 1)], 'Sag': [(SCORP, 2), (TEK, 2)]},
    {'Sol': [(T55, 2), (RPG, 4)], 'Orta': [(MARA, 2)], 'Sag': [(T55, 2), (RPG, 4)]},
    {'Sol': [(T55, 3), (QUAD, 2), (RPG, 4)], 'Orta': [(T55, 2), (BTR, 1)], 'Sag': [(T55, 3), (QUAD, 2), (RPG, 4)]},
]
DALGA = onbes(WAVES); KALIP = [j for _, j in DALGA]; WAVES = [d for d, _ in DALGA]      # 15 dalga
def _tasi(nerden, nereye, u, n):      # doğuş ağzı: son dalganın orta kolundan taşan birimler daha hafif bir dalgaya geçer
    for w, k in ((nerden, -n), (nereye, n)):
        t = {}
        for v, c in WAVES[w - 1]['Orta']: t[v] = t.get(v, 0) + c
        t[u] = t.get(u, 0) + k; WAVES[w - 1]['Orta'] = sirala([x for x in t.items() if x[1] > 0])
_tasi(15, 12, RPG, 2)
# doğuş ağzı: takım düzeni kuzeye ve doğuya açılır, bu hücreler düz ve yürünebilir
DOGUS = [(int(round(p[1][0])) + dx, r) for p in YOLLAR.values() for dx in (-1, 0, 1, 2, 3) for r in range(5)]

# köy düzlükleri: çekirdek köy (Sol-Orta arası), doğu mezrası, çiftlik, yol ağzı; gerisi tepe
DUZLUK = [(3.4, 9.6, 16.2, 23.0), (10.2, 15.6, 8.2, 14.4), (10.4, 15.4, 20.6, 25.4), (3.8, 7.0, 8.6, 12.0), (0.4, 3.4, 12.6, 16.8), (0, 1.8, 27, 34), (16.8, 19.6, 13, 17), (17.8, 20, 28, 38), (6.6, 10.2, 2, 6.4)]
def ortada_yer(ar, x, y, a):
    return not ar._yolda('NW_YikikBina', x, y, a) and ar.dk.uygun('NW_YikikBina', x, y, a)
def temizle(h, ar, x, y, r=170):
    """ortadaki yıkıntının çevresi: ayakta kalan her yapı aynı molozun küçüğüne döner, çit/duvar parçaları kalkar: araç ve birim içinden geçer"""
    kal = []; h.kulube = 0
    for o in h.objects:
        tur = _dk.KATALOG.get(o['name'], (0, 0, ''))[2]
        if o['name'] == 'NW_YikikBina' or tur not in ('yapi', 'cit') or math.dist((o['x'], o['y']), (x, y)) > r: kal.append(o); continue
        if tur == 'yapi': o['name'] = 'NW_YikikKulube'; o['props'] = [(k, t, 100 if k == 'objectInitialHealth' else v) for k, t, v in o['props']]; h.kulube += 1; kal.append(o)
    h.objects[:] = kal
KALKAN_EV = [(255, 645), (422, 614), (552, 684), (619, 752)]      # kullanıcı isteği: ortadaki dört ev ve avlu çitleri yok, savunma kurulabilsin
def evleri_kaldir(h):
    yapi = lambda o: _dk.KATALOG.get(o['name'], (0, 0, ''))[2]
    for x, y in KALKAN_EV: assert any(math.dist((o['x'], o['y']), (x, y)) < 4 and yapi(o) == 'yapi' for o in h.objects), (x, y)
    h.objects[:] = [o for o in h.objects if not any((yapi(o) == 'yapi' and math.dist((o['x'], o['y']), q) < 4) or (yapi(o) == 'cit' and math.dist((o['x'], o['y']), q) < 75) for q in KALKAN_EV)]
def dekor(h):
    """Kosova sınır vadisi: Sol ile Orta yol arasında köy çekirdeği (meydan, park, dükkân), doğuda yıkık mezra, güneydoğuda çiftlik,
    kuzeyde boş vadi ağzı ve terk edilmiş barikat. Kurgu yerleşim: gerçek bir yer, olay ya da anıt canlandırılmaz."""
    ar = Arazi(h, tohum=1998, sertlik=1.2, duzluk=DUZLUK); D = dxy
    ar.ana_yollar({'Orta': 'TwoLaneOld2Snow', 'Sol': 'DirtRoadSnow', 'Sag': 'GravelRoadSnow'})
    x, y, a = min(((x, y, a) for x in range(300, 521, 10) for y in range(700, 901, 10) for a in (0, .35, -.35, 1.57, 1.2)       # harita ortasına (400, 800) en yakın boş yer
                   if ortada_yer(ar, x, y, a)), key=lambda q: math.hypot(q[0] - 400, q[1] - 800))
    assert ar.koy('NW_YikikBina', x, y, a); h.yikinti = (x, y)
    KOY = ['FarmHouse', 'FarmHouse', 'GermanTownHouse1', 'GermanTownHouse2', 'MogadishuHouse01', 'MogadishuHouse05', 'Shack']
    A = [D(2.3, 19.2), D(4.4, 18.6), D(6.4, 19.3), D(8.4, 19.4), D(11.2, 20.1)]; B = [D(5.3, 15.8), D(6.1, 17.4), D(6.3, 19.2), D(5.9, 21.2), D(6.5, 23.0), D(8.1, 23.9)]   # Sol yoldan Orta yola
    C = [D(9.6, 9.4), D(11.6, 10.3), D(13.6, 10.6), D(16.7, 9.6)]; E = [D(12.7, 10.5), D(12.3, 12.2), D(12.7, 13.8), D(13.6, 15.1)]
    for pts, tip, bag in ((A, 'GravelRoadSnow', (True, True)), (C, 'GravelRoadSnow', (True, True)), (B, 'GravelRoadSnow', (True, True)), (E, 'GravelRoadSnow', (True, True))): ar.yol(pts, tip, bag, adim=120)   # önce bütün sokaklar
    ar.serp(['BurntRubble01', 'BurntRubble02', 'MoundRubble', 'CementChunks01', 'CementChunks02', 'WoodBeams01'], x, y, 82, 9); ar.serp(['BurntCarHulk', 'BurntTruckHulk'], x, y, 95, 2)
    m = (*D(6.4, 19.4), 230); ar.park(*D(8.3, 17.2), 42, .3)
    ar.tarla(*D(14.0, 24.4), 110, 60, .2); ar.tarla(*D(4.6, 21.8), 70, 80, .1); ar.tarla(*D(8.2, 5.2), 80, 60, -.25)
    ar.sokak(A, yikik=lambda t: .2 + .5 * t, sik=(46, 62), bosluk=.04, dukkan=.25, evler=KOY, merkez=m, birles=(True, True))
    ar.sokak(B, yikik=.35, sik=(46, 66), bosluk=.05, evler=KOY, merkez=m, birles=(False, False), arac=.4)
    ar.meydan(*D(7.4, 20.3), 34, 2)
    ar.sokak(C, yikik=.75, sik=(50, 80), bosluk=.1, evler=KOY, birles=(True, True), arac=.8)
    ar.sokak(E, yikik=.6, sik=(50, 76), bosluk=.1, evler=KOY, direk=False, arac=.3)
    ar.barikat(*D(14.6, 10.4), 0.1); temizle(h, ar, x, y)
    for x, y, a, c, e in ((13.3, 22.4, .25, 90, 'FarmHouse'), (5.2, 10.4, -.5, 22, 'FarmHouse'), (.7, 29.6, 1.5, 55, 'GermanTownHouse2'), (18.1, 15.4, -1.4, 20, 'MogadishuHouse01'), (1.5, 13.8, 1.3, 90, 'GermanTownHouse1'), (1.9, 15.9, 1.7, 24, 'FarmHouse'), (8.7, 3.0, .3, 50, 'FarmHouse'),
                          (18.8, 31.4, -1.5, 85, 'GermanTownHouse1'), (18.6, 35.8, -1.7, 25, 'MogadishuHouse05')): ar.ev(*D(x, y), a, c, e, avlu=1)
    ar.koy('BarnCoop', *D(12.0, 23.3), .3, 80); ar.koy('BarnShed', *D(5.0, 11.8), -.3, 30); ar.koy('Tractor', *D(12.4, 21.6), .9, 90)
    ar.koy('GuardTower', *D(1.6, 26.0), 0.2, 30); ar.koy('GuardTower', *D(18.2, 26.4), 2.9, 80)
    ar.yol_izi('Orta', bas=.14, son=.8); ar.yol_izi('Sol', (170, 300), .16, .75, .5); ar.yol_izi('Sag', (150, 260), .16, .75, .8)
    ar.dk.mevzi(*D(7, 25.2), math.pi / 2, 2); ar.dk.mevzi(*D(12.4, 25.6), math.pi / 2, 2)
    return ar.bitir()

ILK_DALGA = 90.0                          # oyuncu denetimi aldıktan sonra: ekranda 1:00
TEST_SURE = 110.0

def uret(yol, test=False, mod='gorev', yeni=True, olcum=None):
    CAT = mod == 'catisma'
    yeni = yeni and not CAT                       # geri sayım ve inşa sınırı yalnız görev sürümünde
    PLAYER = '<Local Player>' if CAT else OYUNCU
    ENEMY = 'SkirmishGLA' if CAT else DUSMAN
    SIVIL = 'teamPlyrCivilian'                    # harabe ve tim sivil doğar; tim adıyla oyuncuya devredilir
    h = Harita(YOLLAR, [INSA], [US], DOGUS if yeni else [(int(round(p[1][0])), r) for p in YOLLAR.values() for r in (0, 1)],
               tohum=1998, kisit=yeni, duzluk=DUZLUK if yeni else ())

    # ---------------------------------------------------------------- nesneler
    bx, by = 235.0, 250.0                                  # karargâh
    TX, TY = 340.0, 110.0                                  # timin girdiği yer: üssün güneyi
    kuzey = math.pi / 2
    # Harabe sınır karargâhı — sivil sahipli, %20 (karargâh: yenilgi ona bağlı) ve %15 can, Ranger ile ele geçirilir
    for tip, x, y, a, ad in (('AmericaCommandCenter', bx, by, 1.35, 'NW_Karargah'),
                             ('AmericaPowerPlant', 395, 205, 1.95, 'NW_Santral_1'),
                             ('AmericaPowerPlant', 158, 95, 1.2, 'NW_Santral_2'),
                             ('AmericaBarracks', 478, 325, -1.25, 'NW_Kisla')):
        h.nesne(tip, x, y, SIVIL, a, ad, objectInitialHealth=20 if ad == 'NW_Karargah' else 15)
    # Tim: 1 dozer, 4 Ranger, Albay Burton (= Yüzbaşı Mehmet)
    h.nesne('AmericaVehicleDozer', TX - 70, TY - 35, SIVIL, kuzey, 'NW_Dozer')
    for i in range(4):
        h.nesne('AmericaInfantryRanger', TX - 30 + i * 34, TY - 30, SIVIL, kuzey, 'NW_Ranger_%d' % (i + 1))
    h.nesne('AmericaInfantryColonelBurton', TX + 20, TY, SIVIL, kuzey, 'Mehmet')

    h.wp('Player_1_Start', TX, TY)   # lobide seçilebilmesi için oynanabilir alanda olmalı
    h.wp('Waypoint_Player_Start', TX, TY)
    h.wp('Waypoint_HQ_Pos', bx, by)
    h.wp('Waypoint_Supply_01', 610, 100)
    for ad, (x, y) in {'Tim_Mehmet': (345, 345), 'Tim_Dozer': (372, 278), 'Tim_R1': (322, 250), 'Tim_R2': (338, 275),
                       'Tim_R3': (328, 312), 'Tim_R4': (368, 325)}.items():
        h.wp(ad, x, y)
    h.wp('Waypoint_Cam_Pan_End', 340, 300)
    if CAT:   # rakibin oyun tarafından verilen üssü kenar payında kalır (ulaşılmaz, erken zafer olmaz)
        h.wp('Player_2_Start', -110.0, -110.0)
        # Çatışma kuralı VICTORY_NOBUILDINGS: harabeler sivil olduğu için oyuncuya kenar payında seçilemez,
        # yıkılamaz bir 'çapa' bina verilir; yenilgiyi yalnız karargâh betiği belirler.
        h.nesne('AmericaBarracks', 940.0, 820.0, SIVIL, kuzey, 'NW_Capa',
                extra=[('objectSelectable', 0, False)], objectIndestructible=True)
    h.yol_noktalari(ust=150.0 if yeni else 40.0)      # doğuş düzeni (en çok 95 birim kuzeye) harita içinde kalsın
    if yeni: h.wp('InitialCameraPosition', TX, TY)       # motor açılış kamerası (GameLogic.cpp)
    h.bitki()
    h.dekor_ozet = dekor(h) if yeni else None
    if yeni: evleri_kaldir(h)

    # ---------------------------------------------------------------- taraflar, takımlar
    if CAT:
        sides = [side('', 'Neutral', '', False), side('PlyrCivilian', 'PlyrCivilian', 'FactionCivilian', False),
                 side('SkirmishAmerica', 'SkirmishAmerica', 'FactionAmerica', False),
                 side('SkirmishGLA', 'SkirmishGLA', 'FactionGLA', False)]
        teams = [team('team', ''), team('teamPlyrCivilian', 'PlyrCivilian'),
                 team('teamSkirmishAmerica', 'SkirmishAmerica'), team('teamSkirmishGLA', 'SkirmishGLA')]
    else:
        sides, teams = gorev_taraflari()
    wave_teams = []
    for wi, wave in enumerate(WAVES, 1):
        for lane, units in wave.items():
            tn = 'Dalga%02d_%s' % (wi, lane)
            teams.append(team(tn, ENEMY, sirala(units) if yeni else units, single=yeni, home=h.dogus_wp[lane]))
            wave_teams.append((wi, tn))

    # ---------------------------------------------------------------- betikler
    TIM_BIRIM = (['NW_Capa'] if CAT else []) + ['NW_Dozer', 'NW_Ranger_1', 'NW_Ranger_2', 'NW_Ranger_3', 'NW_Ranger_4', 'Mehmet']
    scr = [script('Map_Init', [TRUE],
        [act('NAMED_TRANSFER_OWNERSHIP_PLAYER', P(14, s=n), P(11, s=PLAYER)) for n in TIM_BIRIM] +
        ([act('TEAM_DELETE', P(3, s='teamplayer0'))] if CAT else []) + kisitlar(PLAYER, gelistirme=False) + [act('TECHTREE_MODIFY_BUILDABILITY_OBJECT', P(15, s='AmericaPatriotBattery'), P(35, 2))] + [     # bu görevde Patriot yok
        act('DISABLE_INPUT'), act('CAMERA_LETTERBOX_BEGIN')] +
        (brifing_basla(h, 'MAP:NW_K01_') if yeni else [sayac('Acilis1', 1.0)]),
        comment='Cin fuzecisi, insa kisitlari, tim devri, odul ve brosur')] + kredi()

    if yeni: scr += brifing('MAP:NW_K01_')

    # Açılış (GOREV-01 §3.1): girdi kilitli, sinema şeridi; kamera vadiden karargâha kayar (Ahmet telsizi),
    # sonra timi izler; tim harabe binaların önüne yürür; konuşmalar biter, kamera üsse döner, girdi açılır.
    TIM_HEDEF = {'Mehmet': 'Tim_Mehmet', 'NW_Dozer': 'Tim_Dozer', 'NW_Ranger_1': 'Tim_R1', 'NW_Ranger_2': 'Tim_R2',
                 'NW_Ranger_3': 'Tim_R3', 'NW_Ranger_4': 'Tim_R4'}
    # Eski sürümün sabit süreleri yalnız yeni=False için; yeni sürüm yazının uzunluğundan hesaplar.
    yazi = lambda et, ms: soz(et) if yeni else altyazi(et, ms)
    sure = lambda et, sn: yazi_araligi(et) if yeni else sn
    kam = lambda et, sn: round(0.8 * yazi_araligi(et), 1) if yeni else sn
    parla = lambda ad, n: act('NAMED_FLASH_WHITE', P(14, s=ad), P(0, n))
    ACILIS = [   # ([eylemler], sonraki konuşmaya bekleme sn)
        ([yazi('MAP:NW_K01_Ahmet1', 7000)], sure('MAP:NW_K01_Ahmet1', 7.5)),
        ([act('CAMERA_FOLLOW_NAMED', P(14, s='Mehmet'), P(8, 1))] +
         [act('MOVE_NAMED_UNIT_TO', P(14, s=u), P(7, s=w)) for u, w in TIM_HEDEF.items()] +
         [yazi('MAP:NW_K01_Mehmet1', 5000)], sure('MAP:NW_K01_Mehmet1', 5.5)),
        ([yazi('MAP:NW_K01_Selim1', 6000), parla('NW_Santral_1', 4), parla('NW_Santral_2', 4), parla('NW_Kisla', 4)], sure('MAP:NW_K01_Selim1', 6.5)),
        ([act('CAMERA_STOP_FOLLOW'), kamera('Waypoint_HQ_Pos', 2.5, 0.8, 0.8), parla('NW_Karargah', 6),
          yazi('MAP:NW_K01_Ahmet2', 7000)], sure('MAP:NW_K01_Ahmet2', 7.5)),
        ([yazi('MAP:NW_K01_Mehmet2', 4000)], sure('MAP:NW_K01_Mehmet2', 4.5)),
        ([yazi('MAP:NW_K01_Ahmet3', 5000)], sure('MAP:NW_K01_Ahmet3', 5.5)),
        ([act('RESET_CAMERA', P(7, s='Waypoint_Cam_Pan_End'), P(1, r=1.5), P(1, r=0.5), P(1, r=0.5)),
          act('CAMERA_LETTERBOX_END'), act('ENABLE_INPUT'), yazi('MAP:NW_K01_Hedef', 10000),
          act('DISPLAY_TEXT', P(25, s='MAP:NW_K01_Hedef'))] +
         ([sayac_goster('Dalga01', 'MAP:NW_K01_Sayac')] if yeni else []), 0)]
    for i, (acts, bekle) in enumerate(ACILIS, 1):
        if bekle: acts = acts + [sayac('Acilis%d' % (i + 1), bekle)]
        scr.append(script('Acilis%d' % i, [sayac_doldu('Acilis%d' % i)], acts, comment='Acilis sinematigi'))
    scr.append(script('Us_Ele_Gecirildi', [cond('NAMED_OWNED_BY_PLAYER', P(14, s='NW_Karargah'), P(11, s=PLAYER))],
                      [yazi('MAP:NW_K01_UsAlindi', 7000)], comment='Nakit Odulu baslangicta verildi: savunmanin karargahtan once oldurdugu de sayilir', delay=1))

    # ilk dalga oyuncu denetimi aldığı an sayılmaya başlar
    dsc = [script('Dalga_Init', [sayac_doldu('Acilis%d' % len(ACILIS))] if yeni else [TRUE], ([
        act('PLAYER_RELATES_PLAYER', P(11, s='<This Player>'), P(11, s='PlyrCivilian'), P(19, 0)),
        act('PLAYER_RELATES_PLAYER', P(11, s='PlyrCivilian'), P(11, s='<This Player>'), P(19, 0)),
    ] if CAT else []) + [sayac('Dalga01', ILK_DALGA)], comment='Sirplar harabe karargaha da dusman; ilk dalga sayaci')]
    for wi, wave in enumerate(WAVES, 1):
        acts = []
        for lane in wave:
            tn = 'Dalga%02d_%s' % (wi, lane)
            acts.append(act('CREATE_REINFORCEMENT_TEAM', P(3, s=tn), P(7, s=h.dogus_wp[lane])))
            acts.append(act('TEAM_FOLLOW_WAYPOINTS', P(3, s=tn), P(24, s='Yol_' + lane), P(8, 0)))
        if wi == 1: acts.append(yazi('MAP:NW_K01_Dalga1', 6000))
        if KALIP.index(4) == wi - 1: acts += [yazi('MAP:NW_K01_Selim2', 5000), sayac('Dalga05_Mehmet', sure('MAP:NW_K01_Selim2', 5.5))]
        if yeni: acts.append(sayac_gizle('Dalga%02d' % wi))
        if wi < len(WAVES):
            acts.append(sayac('Dalga%02d' % (wi + 1), ARA))
            if yeni: acts.append(sayac_goster('Dalga%02d' % (wi + 1), 'MAP:NW_K01_Sayac'))
        else:
            acts += [act('SET_FLAG', P(5, s='Son_Dalga_Cikti'), P(8, 1)), *duyuru('MAP:NW_K01_SonDalga')]
        desc = ', '.join('%s: %s' % (l, ' + '.join('%dx %s' % (n, u) for u, n in us)) for l, us in wave.items())
        dsc.append(script('Dalga%02d' % wi, [sayac_doldu('Dalga%02d' % wi)], acts, comment=desc))
    for wi, tn in wave_teams:
        dsc.append(script('Saldiri_' + tn, [cond('TEAM_INSIDE_AREA_PARTIALLY', P(3, s=tn), P(9, s='Us_Alani'), P(36, 1))],
                          [act('TEAM_HUNT', P(3, s=tn))], comment='Us alanina giren takim avlanmaya geoer'))
    scr.append(script('Defeat_Condition', [cond('NAMED_DESTROYED', P(14, s='NW_Karargah')), cond('FLAG', P(5, s='Bitti'), P(8, 0))],
                      [act('SET_FLAG', P(5, s='Bitti'), P(8, 1)), yazi('MAP:NW_K01_Yenilgi', 6000), sayac('Yenilgi_Bekle', sure('MAP:NW_K01_Yenilgi', 6.0))],
                      comment='Karargah yikilirsa yenilgi (once telsiz)'))
    scr.append(script('Defeat_Show', [sayac_doldu('Yenilgi_Bekle')], [act('DEFEAT')]))
    dsc.append(script('Victory_Condition', [cond('FLAG', P(5, s='Son_Dalga_Cikti'), P(8, 1))] +
                      [cond('TEAM_DESTROYED', P(3, s=tn)) for _, tn in wave_teams] + [cond('FLAG', P(5, s='Bitti'), P(8, 0))],
                      [act('SET_FLAG', P(5, s='Bitti'), P(8, 1)), yazi('MAP:NW_K01_Zafer', 9000), sayac('Zafer_Bekle', sure('MAP:NW_K01_Zafer', 9.0))],
                      comment='15. dalgadan sonra tum dusman yok edilince zafer', delay=2))
    dsc.append(script('Dalga05_Mehmet', [sayac_doldu('Dalga05_Mehmet')], [yazi('MAP:NW_K01_Mehmet3', 7000)],
                      comment='Ele gecirilmis ABD + Cin araclari'))
    dsc.append(script('Victory_Show', [sayac_doldu('Zafer_Bekle')], [act('VICTORY')]))
    if CAT: listeler = [[], scr, [], dsc]            # neutral, PlyrCivilian, SkirmishAmerica, SkirmishGLA
    else:
        hepsi = scr + dsc
        hepsi += mehmet_yenilgi()
        if olcum == 'albay': olcum_albay(hepsi)
        if yeni: takilma_onlemi(hepsi, wave_teams, 'Us_Alani')
        if test: test_kopyasi(hepsi, wave_teams, TEST_SURE)
        orta_dalga(hepsi, 'MAP:NW_K01_')
        listeler = [[], [], hepsi, []]               # neutral, PlyrCivilian, The_Player, Sirp_Kuvvetleri
    h.yaz(yol, ETIKET_AD, sides, teams, listeler, [('Us_Alani', *INSA)])
    return h
