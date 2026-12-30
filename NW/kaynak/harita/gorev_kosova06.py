"""Kosova 6 "Semadaki Kalkan" (Kosovo06_SkyShield). Kaynak: notes/faz2/gorevler/bolge1/GOREV-06-SEMADAKI-KALKAN.md
Birim eşlemesi: Mi-24 -> AmericaVehicleComanche, Su-25 -> ChinaJetMIG (hava alanı yok: cephanesi bitince döner ve düşer)."""
from ortak67 import *
from scriptdefs import PT
OBJ_BAYRAK = PT['OBJECT_PANEL_FLAG']

AD, ETIKET_AD, ON = 'Kosovo06_SkyShield', 'MAP:NW_Kosovo06', 'MAP:NW_K06_'
YOLLAR = {'Guney': [(10, 43), (10, 39.4), (8.5, 35), (11, 30.5), (9.5, 26.5), (9.5, 25.2), (9.5, 24.5)]}
PATIKA = {'Ana_Kuzey': [(9.5, 19), (9.7, 17), (12.4, 14.5), (12, 10), (12.6, 6), (12.4, 2.5), (12.7, 0), (12.7, -3)],
          'Ana_Bati': [(8, 19), (7, 17), (5.8, 14), (6.2, 9.5), (6.4, 5), (6, 2.5), (5.8, 0), (5.8, -3)],
          'P1': [(7, 4), (6.3, 4), (5.4, 3.7), (5, 3.6), (4, 3.6)], 'P2': [(13, 3), (12.4, 3), (11.6, 2.7), (11, 2.6), (10, 2.6)],
          'P3': [(12, 5.5), (12.6, 5.4), (13.6, 4.9), (14, 4.6), (15, 4.6)], 'P4': [(7, 10), (6, 10), (5, 10.4), (4, 10.6), (3, 10.6)],
          'P5': [(12, 11), (12.4, 11), (13.6, 10.8), (14, 10.6), (15, 10.6)], 'P6': [(13, 12), (12.2, 12), (11.5, 11.8), (11, 11.6), (10, 11.6)],
          'P7': [(7, 19), (6, 19), (4, 18.6), (3, 18.5), (2, 18.5)], 'P8': [(12, 20), (13, 20), (15, 20.4), (16, 20.5), (17, 20.5)],
          'P9': [(11, 29.5), (10, 29.4), (7, 28.4), (5, 28.5), (4, 28.5)], 'P10': [(10, 30.5), (11, 30.4), (13, 30.6), (14, 30.5), (15, 30.5)]}
TEPE = [(3, 4, 3, 4), (9, 10, 2, 3), (15, 16, 4, 5), (2, 3, 10, 11), (15, 16, 10, 11),
        (9, 10, 11, 12), (1, 2, 18, 19), (17, 18, 20, 21), (3, 4, 28, 29), (15, 16, 30, 31)]
US = [(5, 14, 17, 24)]
# santraller ve kışla: üssün dört yol ağzı (kuzey, batı, doğu, güney) açık kalır
SANTRAL = [(572, 648, 1.2), (502, 642, 1.95), (300, 888, .4), (236, 882, 1.3), (572, 890, 1.0), (445, 642, 1.45), (576, 718, 1.75)]      # (x, y, açı): dağınık, çoğu doğuda
R_, RPG, TEK = 'GLAInfantryRebel', 'GLAInfantryTunnelDefender', 'GLAVehicleTechnical'
HUM, BUGGY, CR = 'AmericaVehicleHumvee', 'GLAVehicleRocketBuggy', 'AmericaTankCrusader'
BTR, T55 = 'ChinaVehicleTroopCrawler', 'ChinaTankBattleMaster'
HIND, SU = 'AmericaVehicleComanche', 'ChinaJetMIG'
HAVA = {'Kuzey': 'Hava_Dogus_Heli', 'Dogu': 'Hava_Dogus_Jet'}
# iki hava yolu da haritanın kuzey kenarının ötesinden (oynanan alanın 190 birim dışı) başlar, kenardan içeri uçar ve orada avlanmaya geçer:
# harita dışındaki birim harita içindekini hedef alamaz (PartitionFilterLiveMapEnemies)
HAVA_YER = {'Kuzey': ((200.0, 1790.0), (240.0, 1480.0)), 'Dogu': ((640.0, 1790.0), (600.0, 1480.0))}
# süreli dalgalar: Guney = karadan sızma, Kuzey/Dogu = hava devriyesi
DALGA = [
    {'Guney': [(R_, 3), (RPG, 2)]}, {'Kuzey': [(HIND, 1)]}, {'Guney': [(TEK, 2), (R_, 3)]}, {'Dogu': [(SU, 1)]},
    {'Kuzey': [(HIND, 1)]}, {'Guney': [(BTR, 1), (RPG, 2)]}, {'Dogu': [(SU, 2)]}, {'Guney': [(HUM, 2), (R_, 3)]},
    {'Kuzey': [(HIND, 1)], 'Dogu': [(SU, 1)]}, {'Guney': [(RPG, 2), (HUM, 1), (BTR, 1)]}, {'Dogu': [(SU, 2)]},
    {'Guney': [(CR, 1), (R_, 3)]}, {'Kuzey': [(HIND, 2)]}, {'Guney': [(T55, 1), (RPG, 2)]},
    {'Kuzey': [(HIND, 1)], 'Dogu': [(SU, 2)]}, {'Guney': [(T55, 2), (R_, 3)]}]
DALGA = [d for d, _ in onbes(DALGA, son=1.6, sirali=False)]      # 15 dalga: tepe sayısına bağlı ek dalgalar kalktı, güçleri buraya eklendi
ILK = 90.0
IKMAL, IKMAL_ARA, KALKAN_SURE, INSAAT_SABIR = 1000, 50.0, 30.0, 60.0      # dalga arası yarıya indi: toplam ikmal aynı kalsın diye ara 100 -> 50
TEST_SURE, TEST_TEPE = 15.0, 125.0       # test tepeleri süreli dalgaların hepsini kapsayacak kadar aralıklı

def uret(yol, test=False, dekor=None, olcum=None):
    h = TepeliHarita(YOLLAR, US + TEPE, US, [(10, y) for y in range(37, 40)], tohum=2006, tepeler=TEPE, patika=PATIKA)
    bx, by = 350.0, 690.0                                    # timin yeri; Komuta Merkezi doğuda, kışla güneybatıda
    h.nesne('AmericaCommandCenter', 490.0, 806.0, BIZ, 1.78, 'NW_Karargah', objectInitialHealth=US_CAN)
    h.nesne('AmericaBarracks', 290.0, 664.0, BIZ, 1.3, 'NW_Kisla', objectInitialHealth=US_CAN)
    for i, (x, y, a) in enumerate(SANTRAL, 1): h.nesne('AmericaPowerPlant', x, y, BIZ, a, 'NW_Santral_%d' % i, objectInitialHealth=US_CAN)
    TIM = [('AmericaVehicleDozer', 'NW_Dozer_1', -50, 100), ('AmericaInfantryColonelBurton', 'Mehmet', 0, 110)]          # tek kepçe; ölürse yenisini oyuncu Komuta Merkezi'nden alır
    TIM += [('AmericaInfantryRanger', 'NW_Ranger_%d' % (i + 1), -75 + 50 * i, 85) for i in range(4)]
    TIM += [('ChinaInfantryTankHunter', 'NW_Fuzeci_%d' % (i + 1), -25 + 50 * i, 85) for i in range(2)]
    for tip, ad, dx, dy in TIM: h.nesne(tip, bx + dx, by + dy, BIZ, KUZEY, ad)
    h.wp('Player_1_Start', bx, by + 95); h.wp('Waypoint_Player_Start', bx, by + 95)
    h.wp('InitialCameraPosition', 385, 730); h.wp('Waypoint_HQ_Pos', 400, 800)
    for i, (x0, x1, y0, y1) in enumerate(TEPE, 1): h.wp('Waypoint_Hill_%d' % i, *dxy((x0 + x1) / 2, (y0 + y1) / 2))
    for y, (dis, ic) in HAVA_YER.items(): h.wp(HAVA[y], *dis); h.wp(HAVA[y].replace('Dogus', 'Giris'), *ic)
    h.yol_noktalari()
    h.wp('Waypoint_GroundSupport', *dxy(10, 38))
    h.bitki()

    sides, teams = gorev_taraflari(); dalga_takim, b, saldir = [], [], []
    soyle = lambda k: soz(ON + k); sure = lambda k: yazi_araligi(ON + k)
    # ------------------------------------------------ kuruluş: para, görüş, hava hedef önceliği
    onc = lambda ad, n: act('SET_ATTACK_PRIORITY_THING', P(28, s='Hava_Oncelik'), P(15, s=ad), P(0, n))
    b.append(script('Map_Init', [TRUE], kisitlar(OYUNCU) + [
        act('SET_COUNTER', P(4, s='Tepe'), P(0, 0)),
        act('SET_DEFAULT_ATTACK_PRIORITY', P(28, s='Hava_Oncelik'), P(0, 5)),
        onc('AmericaVehicleDozer', 40), onc('AmericaPatriotBattery', 30), onc('AmericaPowerPlant', 12)] +
        [act('DISABLE_INPUT'), act('CAMERA_LETTERBOX_BEGIN')] + brifing_basla(h, ON),
        comment='insa kisitlari (santral kurulamaz), hava hedef onceligi: insaat ekibi, batarya, santral'))
    b += kredi()
    # santrallerin hepsi yıkılırsa Patriot'un önkoşulu kaybolur; görev kilitlenmesin: kurulabilir kalır ama elektriksiz ateş etmez
    b.append(script('Santral_Kalmadi', [yok_oldu('NW_Santral_%d' % i) for i in range(1, len(SANTRAL) + 1)],
                    [act('TECHTREE_MODIFY_BUILDABILITY_OBJECT', P(15, s=o), P(35, 1)) for o in ('AmericaPatriotBattery', 'AmericaFireBase')]))
    b += brifing(ON) + acilis([
        ([soyle('Mehmet1')], sure('Mehmet1')),
        ([soyle('Anlatici1')], sure('Anlatici1')),
        ([soyle('Gozlemci1')], sure('Gozlemci1')),
        ([soyle('Milorad1')], sure('Milorad1')),
        ([soyle('Ahmet1')], sure('Ahmet1')),
        ([soyle('Milorad2')], sure('Milorad2')),
        ([soyle('Mehmet2')], sure('Mehmet2')),
        ([act('RESET_CAMERA', P(7, s='Waypoint_HQ_Pos'), P(1, r=1.5), P(1, r=.5), P(1, r=.5)), act('CAMERA_LETTERBOX_END'), act('ENABLE_INPUT'),
          soyle('Hedef'), goster(ON + 'Hedef'), act('DISPLAY_COUNTER', P(4, s='Tepe'), P(25, s=ON + 'Sayac')),
          sayac('Dalga01', ILK), sayac_goster('Dalga01', SAYAC), sayac('Ikmal', IKMAL_ARA)] + [ac('Waypoint_Hill_%d' % i, 130.0) for i in range(1, 11)], 0)])      # yalnız inşa yerleri, denetim oyuncuya geçince: karanlıkta inşa yok; düşman yok
    b.append(script('Ikmal', [sayac_doldu('Ikmal'), bayrak_mi('Kazandi', 0)],
                    [act('PLAYER_GIVE_MONEY', P(11, s=OYUNCU), P(0, IKMAL)), sayac('Ikmal', IKMAL_ARA)], oneshot=0, comment='havadan ikmal'))
    # ------------------------------------------------ tepe sayacı
    b.append(script('Insaat_Durumu', [cond('TEAM_SOME_HAVE_OBJECT_STATUS', P(3, s=BIZ), P(40, s='UNDER_CONSTRUCTION'))], [bayrak('Insaat', 1)], oneshot=0,
                    comment='temel atilmis ama bitmemis yapi varken ilan baslamaz'))
    b[-1]['actf'] = [bayrak('Insaat', 0)]
    alan = [('Tepe_%02d' % i, x0 - .2, x1 + .2, y0 - .2, y1 + .2) for i, (x0, x1, y0, y1) in enumerate(TEPE, 1)]
    for i in range(1, 11):
        var = lambda k, n: cond('PLAYER_HAS_COMPARISON_UNIT_TYPE_IN_TRIGGER_AREA', P(11, s=OYUNCU), P(6, k), P(0, n), P(15, s='AmericaPatriotBattery'), P(9, s='Tepe_%02d' % i))
        f = 'Tepe_%02d_Dolu' % i
        b += [script('Tepe_%02d_Var' % i, [var(BUYUK_ESIT, 1), bayrak_mi(f, 0)], [bayrak(f, 1), act('INCREMENT_COUNTER', P(0, 1), P(4, s='Tepe'))], oneshot=0),
              script('Tepe_%02d_Yok' % i, [var(KUCUK, 1), bayrak_mi(f, 1)], [bayrak(f, 0), act('DECREMENT_COUNTER', P(0, 1), P(4, s='Tepe'))], oneshot=0)]
    # ------------------------------------------------ 15 süreli dalga
    def dalga(wi, d):
        r = []
        for yon, birim in d.items():
            tn = 'Dalga%02d_%s' % (wi, yon); hv = yon in HAVA; w = HAVA.get(yon) or h.dogus_wp[yon]
            teams.append(team(tn, DUSMAN, birim, home=w)); dalga_takim.append((wi, tn)); r.append(doldur(tn, w))
            if hv:
                r += [act('TEAM_APPLY_ATTACK_PRIORITY_SET', P(3, s=tn), P(28, s='Hava_Oncelik')), act('MOVE_TEAM_TO', P(3, s=tn), P(7, s=w.replace('Dogus', 'Giris')))]
                saldir.append(script('Saldiri_' + tn, [cond('TEAM_INSIDE_AREA_PARTIALLY', P(3, s=tn), P(9, s='Harita_Ici'), P(36, 3))], [avlan(tn)], comment='haritaya giren ucak avlanir'))
            else:
                r.append(izle(tn, 'Yol_' + yon))
                saldir.append(script('Saldiri_' + tn, [cond('TEAM_INSIDE_AREA_PARTIALLY', P(3, s=tn), P(9, s='Savunma_Alani'), P(36, 1))], [avlan(tn)]))
        return r
    for wi, d in enumerate(DALGA, 1):
        a = dalga(wi, d) + [sayac_gizle('Dalga%02d' % wi)] + ([sayac('Dalga%02d' % (wi + 1), ARA), sayac_goster('Dalga%02d' % (wi + 1), SAYAC)] if wi < len(DALGA) else [bayrak('Son_Dalga_Cikti', 1)]) + ([soyle('Kara')] if wi == 1 else [])
        b.append(script('Dalga%02d' % wi, [sayac_doldu('Dalga%02d' % wi), bayrak_mi('Kazandi', 0), bayrak_mi('Kalkan', 0)], a, comment=aciklama(d)))
    b.append(script('Ilk_Tepe', [sayi_mi('Tepe', BUYUK_ESIT, 1)], [soyle('IlkTepe')]))
    b += saldir
    # ------------------------------------------------ kalkan: 10 tepe aynı anda ayakta
    zb, zs = konusma('Zafer', [ON + 'Zafer1', ON + 'Zafer2', ON + 'Zafer3'], 'Zafer_Bekle')
    yb, _ = konusma('Yenilgi', [ON + 'Yenilgi'], 'Yenilgi_Bekle')
    b += [script('Kalkan_Basla', [sayi_mi('Tepe', BUYUK_ESIT, 10), bayrak_mi('Son_Dalga_Cikti', 1), bayrak_mi('Insaat', 0), bayrak_mi('Kalkan', 0), bayrak_mi('Kaybetti', 0)],
                 [bayrak('Kalkan', 1), bayrak('Insaat_Bekle', 0), sayac('Kalkan_Sure', KALKAN_SURE), sayac_goster('Kalkan_Sure', ON + 'KalkanSayac'), soyle('Kalkan')], oneshot=0),
          script('Kalkan_Boz', [bayrak_mi('Kalkan', 1), sayi_mi('Tepe', KUCUK, 10), bayrak_mi('Kazandi', 0)],
                 [bayrak('Kalkan', 0), act('STOP_TIMER', P(4, s='Kalkan_Sure')), sayac_gizle('Kalkan_Sure'), soyle('Kayip')], oneshot=0),
          script('Victory_Condition', [sayac_doldu('Kalkan_Sure'), bayrak_mi('Kalkan', 1), sayi_mi('Tepe', BUYUK_ESIT, 10), bayrak_mi('Kaybetti', 0)],
                 [bayrak('Kazandi', 1), sayac_gizle('Kalkan_Sure'), act('HIDE_COUNTER', P(4, s='Tepe'))] + zb)] + zs + [
          script('Victory_Show', [sayac_doldu('Zafer_Bekle')], [act('VICTORY')]),
          script('Defeat_Condition', [yok_oldu('NW_Karargah'), bayrak_mi('Kazandi', 0)], [bayrak('Kaybetti', 1)] + yb, comment='karargah yikilirsa yenilgi'),
          script('Defeat_Show', [sayac_doldu('Yenilgi_Bekle')], [act('DEFEAT')])]
    # yarım kalmış bir temel (ekibi ölmüş, unutulmuş) ilanı sonsuza dek bekletmesin: on tepe doluyken en çok INSAAT_SABIR beklenir
    kb = next(s for s in b if s['name'] == 'Kalkan_Basla')
    kb['ors'].append([sayi_mi('Tepe', BUYUK_ESIT, 10), bayrak_mi('Son_Dalga_Cikti', 1), bayrak_mi('Insaat_Bekle', 1), sayac_doldu('Insaat_Sabir'), bayrak_mi('Kalkan', 0), bayrak_mi('Kaybetti', 0)])
    b += [script('Insaat_Bekle', [sayi_mi('Tepe', BUYUK_ESIT, 10), bayrak_mi('Insaat', 1), bayrak_mi('Insaat_Bekle', 0), bayrak_mi('Kalkan', 0)],
                 [bayrak('Insaat_Bekle', 1), sayac('Insaat_Sabir', INSAAT_SABIR)], oneshot=0),
          script('Insaat_Bekle_Boz', [sayi_mi('Tepe', KUCUK, 10), bayrak_mi('Insaat_Bekle', 1)], [bayrak('Insaat_Bekle', 0)], oneshot=0)]
    b += mehmet_yenilgi([bayrak_mi('Kazandi', 0), bayrak_mi('Kaybetti', 0)], [bayrak('Kaybetti', 1)])
    if olcum == 'albay': olcum_albay(b)
    if olcum == 'guc': b[0]['act'] += [act('PLAYER_GRANT_SCIENCE', P(11, s=OYUNCU), P(31, s=sc)) for sc in (BROSUR, PARASUT)]      # yalnız görüntü: simge + sayaç
    if test:
        test_kopyasi(b, dalga_takim, TEST_SURE)
        # Oyuncu yok: üs ve bataryalar yıkılmaz yapılır. Bu kopya yalnız sayaç -> ilan -> zafer yolunu ölçer, zorluğu ölçmez.
        yikilmaz = act('TEAM_AFFECT_OBJECT_PANEL_FLAGS', P(3, s=BIZ), P(OBJ_BAYRAK, s='Indestructible'), P(8, 1))
        b[0]['act'].append(yikilmaz)
        for i in range(1, 11):
            b.append(script('Test_Tepe_%02d' % i, [sayac_doldu('TestTepe%02d' % i)],
                            [act('CREATE_UNNAMED_ON_TEAM_AT_WAYPOINT', P(15, s='AmericaPatriotBattery'), P(3, s=BIZ), P(7, s='Waypoint_Hill_%d' % i)), yikilmaz] +
                            ([sayac('TestTepe%02d' % (i + 1), TEST_TEPE)] if i < 10 else []), comment='yalniz test kopyasi'))
        next(s for s in b if s['name'] == 'Acilis8')['act'].append(sayac('TestTepe01', TEST_TEPE))
    if dekor: dekor(h)
    orta_dalga(b, ON)
    h.yaz(yol, ETIKET_AD, sides, teams, [[], [], b, []], [('Savunma_Alani', 0, 19, 0, 33), ('Harita_Ici', 0, 19, 0, 39)] + alan)
    h.yol_ciftleri = [('tepe %d' % i, (350, 895), dxy((t[0] + t[1]) / 2, (t[2] + t[3]) / 2)) for i, t in enumerate(TEPE, 1)]
    h.yol_ciftleri.append(('Guney', dxy(10, 38), (400, 895)))
    return h
