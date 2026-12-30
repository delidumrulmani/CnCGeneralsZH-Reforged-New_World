"""Kosova 7 "Son Hesaplaşma" (Kosovo07_FinalShowdown). Kaynak: notes/faz2/gorevler/bolge1/GOREV-07-SON-HESAPLASMA.md
Birim eşlemesi: T-72 -> ChinaTankBattleMaster, Akrepler -> Rebel + Tunnel Defender, obüs/Grad -> GLAVehicleRocketBuggy, Scud -> GLAVehicleScudLauncher,
SiloMiloCommandTank -> Tank_ChinaTankBattleMaster (map_bas_07.ini ile büyütülür, yalnız bu haritada; başka hiçbir takım kullanmaz)."""
from ortak67 import *

AD, ETIKET_AD, ON = 'Kosovo07_FinalShowdown', 'MAP:NW_Kosovo07', 'MAP:NW_K07_'
YOLLAR = {'Bati': [(3, -3), (3, 0), (4.6, 5), (2, 10), (4.2, 15), (2.2, 20), (4.6, 25), (6.2, 27.5), (8, 28.6), (8.8, 29), (9.4, 29)],
          'Dogu': [(16, -3), (16, 0), (14.4, 4), (17, 9), (14.6, 14), (17, 19), (14.6, 23), (13.6, 25.4), (12.2, 27), (11.8, 27.4), (11.3, 27.8)],
          'Kuzey': [(9.5, -3), (9.5, 0), (10.6, 6), (8.4, 12), (10.6, 18), (8.8, 23), (9.5, 26.5), (9.5, 28.2), (9.5, 29)]}
US, INSA = [(7, 16, 26, 36)], [(3, 16, 23, 37)]
R_, RPG, TEK = 'GLAInfantryRebel', 'GLAInfantryTunnelDefender', 'GLAVehicleTechnical'
HUM, GRAD, SCUD, CR = 'AmericaVehicleHumvee', 'GLAVehicleRocketBuggy', 'GLAVehicleScudLauncher', 'AmericaTankCrusader'
BTR, T72, MILO = 'ChinaVehicleTroopCrawler', 'ChinaTankBattleMaster', 'Tank_ChinaTankBattleMaster'
AKREP = [(R_, 3), (R_, 3), (RPG, 3)]
DALGA = [
    {'Kuzey': [(TEK, 2), (R_, 3), (R_, 3)]},
    {'Dogu': AKREP},
    {'Bati': [(T72, 2)]},
    {'Kuzey': [(HUM, 2), (BTR, 1)], 'Dogu': [(RPG, 3), (R_, 3)]},
    {'Bati': [(T72, 2), (T72, 1)], 'Dogu': [(GRAD, 2), (R_, 3)]},
    {'Kuzey': [(CR, 2), (BTR, 1)], 'Dogu': AKREP},
    {'Bati': [(RPG, 3), (T72, 2), (T72, 1)], 'Dogu': [(GRAD, 2), (SCUD, 1)]},
    {'Kuzey': [(CR, 2), (HUM, 2)], 'Bati': [(T72, 2), (T72, 1)]},
    {'Bati': [(T72, 2), (T72, 2)], 'Dogu': AKREP + [(GRAD, 2)]},
    {'Bati': [(T72, 2), (T72, 2)], 'Kuzey': [(CR, 2), (CR, 1), (BTR, 1)], 'Dogu': AKREP + [(SCUD, 2)]}]
KORUMA = {'Kuzey': [(T72, 2), (T72, 2), (CR, 2)], 'Dogu': [(RPG, 3)]}      # fuzeciler doğudan: sıra taşmasın
KORUMA = artir([KORUMA])[0]
CEKIRDEK = onbes(DALGA, adet=DALGA_SAYISI - 1); DALGA = [d for d, _ in CEKIRDEK]; KALIP = [j for _, j in CEKIRDEK]      # 14 dalga; 15. dalga Silo Milo
ILK = 60.0
NATO = ILK + (DALGA_SAYISI - 1) * ARA         # 900 sn = ekranda 15:00; 15. dalgayla aynı an
KREDI_CARPAN = 1.5
TEST_SURE = 60.0
EK_YASAK = ['AmericaVehicleTomahawk', 'AmericaTankAvenger', 'AmericaTankMicrowave', 'AmericaVehicleSentryDrone', 'AmericaTankPaladin']

def uret(yol, test=False, dekor=None, olcum=None):
    h = TepeliHarita(YOLLAR, INSA, US, [(int(round(p[1][0])), r) for p in YOLLAR.values() for r in range(4)], tohum=2007)
    bx, by = 545.0, 330.0                      # Komuta Merkezi: güneydoğuda, dağınık üs
    for tip, x, y, a, ad in (('AmericaCommandCenter', bx, by, 1.82, 'NW_Karargah'), ('AmericaBarracks', 390, 212, 1.3, 'NW_Kisla')): h.nesne(tip, x, y, BIZ, a, ad, objectInitialHealth=US_CAN)
    for i, (x, y, a) in enumerate(((650, 505, .3), (644, 428, 1.25), (643, 212, 1.7), (572, 182, 1.1), (500, 150, 1.95), (636, 134, .8)), 1): h.nesne('AmericaPowerPlant', x, y, BIZ, a, 'NW_Santral_%d' % i, objectInitialHealth=US_CAN)
    bx, by = 420.0, 300.0                      # timin yeri: Komuta Merkezi'nin batısı
    ARAC = [('AmericaTankCrusader', 'NW_Tank_1', -55, 185), ('AmericaTankCrusader', 'NW_Tank_2', 25, 200), ('AmericaVehicleHumvee', 'NW_Humvee_1', -115, 140), ('AmericaVehicleHumvee', 'NW_Humvee_2', 90, 160)]
    for tip, ad, dx, dy in ARAC: h.nesne(tip, bx + dx, by + dy, 'team', KUZEY, ad)          # boş ve sahipsiz: Ranger biner. Hazır savunma ve araç üretimi yok
    TIM = [('AmericaInfantryColonelBurton', 'Mehmet', 0, 105), ('AmericaVehicleDozer', 'NW_Dozer_1', -60, 100)]
    TIM += [('AmericaInfantryRanger', 'NW_Ranger_%d' % (i + 1), -75 + 30 * i, 130) for i in range(6)]
    TIM += [('ChinaInfantryTankHunter', 'NW_Fuzeci_%d' % (i + 1), -45 + 30 * i, 150) for i in range(4)]
    for tip, ad, dx, dy in TIM: h.nesne(tip, bx + dx, by + dy, BIZ, KUZEY, ad)
    h.wp('Player_1_Start', bx, by + 115); h.wp('Waypoint_Player_Start', bx, by + 115)
    h.wp('InitialCameraPosition', bx, by + 60); h.wp('Waypoint_Main_Base', bx + 10, by + 90)
    h.yol_noktalari(dogu=0.0)
    d = {ad: next((o['x'], o['y']) for o in h.objects for k, _, v in o['props'] if k == 'waypointName' and v == 'Dogus_' + ad) for ad in YOLLAR}
    h.wp('Waypoint_Boss_Spawn', d['Kuzey'][0], d['Kuzey'][1] - 45)      # koruma taburunun önünde
    h.wp('Waypoint_Assault_Left', *d['Bati']); h.wp('Waypoint_Assault_Right', *d['Dogu'])
    h.wp('Waypoint_NATO_Airstrike', 60.0, 60.0)
    for i, (x, y) in enumerate(((3.4, 17), (15.6, 17), (9.8, 15)), 1): h.wp('Waypoint_NATO_Hedef_%d' % i, *dxy(x, y))
    h.wp('Waypoint_Cam_Bati', *dxy(4, 14))
    h.bitki()

    sides, teams = gorev_taraflari(); dalga_takim, b, saldir = [], [], []
    soyle = lambda k: soz(ON + k); sure = lambda k: yazi_araligi(ON + k)
    b.append(script('Map_Init', [TRUE], kisitlar(OYUNCU) + [sahipsiz(a[1]) for a in ARAC] + [act('TECHTREE_MODIFY_BUILDABILITY_OBJECT', P(15, s=o), P(35, 2)) for o in EK_YASAK] +
        [act('DISABLE_INPUT'), act('CAMERA_LETTERBOX_BEGIN')] + brifing_basla(h, ON),
        comment='insa ve uretim kisitlari; 2 tank ve 2 Humvee sahipsiz'))
    b += kredi(KREDI_CARPAN)
    b += brifing(ON, ('Ahmet1', 'Mehmet1', 'Ahmet2')) + acilis([
        ([soyle('Selim1')], sure('Selim1')),
        ([soyle('Ahmet3')], sure('Ahmet3')),
        ([act('RESET_CAMERA', P(7, s='Waypoint_Main_Base'), P(1, r=1.5), P(1, r=.5), P(1, r=.5)), act('CAMERA_LETTERBOX_END'), act('ENABLE_INPUT'),
          soyle('Hedef'), goster(ON + 'Hedef'), sayac('Dalga01', ILK), sayac_goster('Dalga01', SAYAC), sayac('Dalga15', NATO), sayac_goster('Dalga15', ON + 'Sayac'),
          sayac('Yaklasti', NATO - 45)], 0)])
    # ------------------------------------------------ aşama 1: ağır savunma
    def dalga(wi, d):
        r = []
        for yon, birim in d.items():
            tn = 'Dalga%02d_%s' % (wi, yon); teams.append(team(tn, DUSMAN, birim, home=h.dogus_wp[yon])); dalga_takim.append((wi, tn))
            r += [doldur(tn, h.dogus_wp[yon]), izle(tn, 'Yol_' + yon)]
        return r
    for wi, d in enumerate(DALGA, 1):
        a = dalga(wi, d) + [sayac_gizle('Dalga%02d' % wi)] + ([sayac('Dalga%02d' % (wi + 1), ARA), sayac_goster('Dalga%02d' % (wi + 1), SAYAC)] if wi < len(DALGA) else [])
        a += {KALIP.index(1) + 1: [soyle('Dogu')], KALIP.index(2) + 1: [soyle('Bati')]}.get(wi, [])
        b.append(script('Dalga%02d' % wi, [sayac_doldu('Dalga%02d' % wi)], a, comment=aciklama(d)))
    b.append(script('Yaklasti', [sayac_doldu('Yaklasti')], [soyle('Yaklasti')]))
    # ------------------------------------------------ aşama 2: NATO vuruşu + Silo Milo
    nato = lambda i: act('NAMED_FIRE_SPECIAL_POWER_AT_WAYPOINT', P(14, s='NW_Karargah'), P(30, s='SuperweaponA10ThunderboltMissileStrike'), P(7, s='Waypoint_NATO_Hedef_%d' % i))
    teams.append(team('Dalga15_Milo', DUSMAN, home=h.dogus_wp['Kuzey'])); dalga_takim.append((DALGA_SAYISI, 'Dalga15_Milo'))
    b.append(script('Dalga15', [sayac_doldu('Dalga15')], [sayac_gizle('Dalga15'), act('STOP_TIMER', P(4, s='Yaklasti')), nato(1), sayac('Nato2', 4.0), soyle('Nato')] + dalga(DALGA_SAYISI, KORUMA) + [
        act('CREATE_NAMED_ON_TEAM_AT_WAYPOINT', P(14, s='SiloMilo'), P(15, s=MILO), P(3, s='Dalga15_Milo'), P(7, s='Waypoint_Boss_Spawn')),
        izle('Dalga15_Milo', 'Yol_Kuzey'), ac('Waypoint_Boss_Spawn', 260.0),
        act('SET_COUNTER', P(4, s='Milo_Zirh'), P(0, 100)), act('DISPLAY_COUNTER', P(4, s='Milo_Zirh'), P(25, s=ON + 'Zirh')),
        bayrak('Milo_Geldi', 1), sayac('Milo1', sure('Nato'))], comment='sure doldu: NATO vurusu, Silo Milo ve koruma taburu'))
    b += [script('Nato2', [sayac_doldu('Nato2')], [nato(2), sayac('Nato3', 8.0)]), script('Nato3', [sayac_doldu('Nato3')], [nato(3)]),
          script('Milo1', [sayac_doldu('Milo1')], [kamera('Waypoint_Boss_Spawn', 4.0, 1.0, 1.0), soyle('Boss1'), sayac('Milo2', sure('Boss1'))]),
          script('Milo2', [sayac_doldu('Milo2')], [act('RESET_CAMERA', P(7, s='Waypoint_Main_Base'), P(1, r=2.0), P(1, r=.5), P(1, r=.5)), soyle('Boss2'), sayac('Milo3', sure('Boss2'))]),
          script('Milo3', [sayac_doldu('Milo3')], [soyle('Hedef2'), goster(ON + 'Hedef2')])]
    for t in range(90, 0, -10):                    # motorda patron can çubuğu yok: %10'luk basamaklarla ekran sayacı
        b.append(script('Milo_Zirh_%02d' % t, [cond('UNIT_HEALTH', P(14, s='SiloMilo'), P(6, KUCUK_ESIT), P(0, t))], [act('SET_COUNTER', P(4, s='Milo_Zirh'), P(0, t))]))
    b.append(script('Milo_Oldu', [yok_oldu('SiloMilo')], [act('SET_COUNTER', P(4, s='Milo_Zirh'), P(0, 0)), act('HIDE_COUNTER', P(4, s='Milo_Zirh'))]))
    for _, tn in dalga_takim:
        saldir.append(script('Saldiri_' + tn, [cond('TEAM_INSIDE_AREA_PARTIALLY', P(3, s=tn), P(9, s='Us_Alani'), P(36, 1))], [avlan(tn)]))
    b += saldir
    # ------------------------------------------------ zafer / yenilgi
    zb, zs = konusma('Zafer', [ON + 'Zafer%d' % i for i in range(1, 9)], 'Zafer_Bekle')
    yb = lambda k: [bayrak('Kaybetti', 1), soyle(k), sayac('Yenilgi_Bekle', sure(k))]
    b += [script('Victory_Condition', [bayrak_mi('Milo_Geldi', 1), bayrak_mi('Kaybetti', 0), yok_oldu('SiloMilo')] + [cond('TEAM_DESTROYED', P(3, s=tn)) for _, tn in dalga_takim],
                 [bayrak('Kazandi', 1)] + zb, comment='Silo Milo ve butun dalga takimlari yok', delay=2)] + zs + [
          script('Victory_Show', [sayac_doldu('Zafer_Bekle')], [act('VICTORY')]),
          script('Defeat_Condition', [yok_oldu('NW_Karargah'), bayrak_mi('Kaybetti', 0), bayrak_mi('Kazandi', 0)], yb('Yenilgi'), comment='karargah yikilirsa'),
          script('Defeat_Show', [sayac_doldu('Yenilgi_Bekle')], [act('DEFEAT')])]
    b += mehmet_yenilgi([bayrak_mi('Kazandi', 0), bayrak_mi('Kaybetti', 0)], [bayrak('Kaybetti', 1)])
    if olcum == 'albay': olcum_albay(b)
    takilma_onlemi(b, dalga_takim, 'Us_Alani')
    if test: test_kopyasi(b, dalga_takim, TEST_SURE)
    if dekor: dekor(h)
    # kolay ve orta: 9 dalga + Silo Milo (10.); NATO sayacı da kısalır
    orta_dalga(b, ON, n=ORTA_DALGA - 1, kalan=(DALGA_SAYISI,), hedef=False); nato_orta = ILK + (ORTA_DALGA - 1) * ARA
    sure_orta = lambda x: sayac('Dalga15', nato_orta) if x[1] == 'SET_MILLISECOND_TIMER' and sayac_eylemi(x, 'Dalga15') else sayac('Yaklasti', nato_orta - 45) if sayac_eylemi(x, 'Yaklasti') else x
    zorluk_ayir(b, next(s['name'] for s in b if any(sayac_eylemi(a, 'Dalga15') for a in s['act'])), lambda a, o: ([sure_orta(x) for x in a], o))
    h.yaz(yol, ETIKET_AD, sides, teams, [[], [], b, []], [('Us_Alani', 0, 19, 22, 39)])
    h.yol_ciftleri = [(ad, d[ad], (400, 435)) for ad in YOLLAR]
    return h
