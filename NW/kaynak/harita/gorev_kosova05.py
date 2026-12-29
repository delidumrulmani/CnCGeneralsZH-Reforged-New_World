"""Kosova 5 "Hayalet Keskin Nişancılar" (Kosovo05_GhostSnipers). Kaynak: GOREV-05-HAYALET-KESKIN-NISANCILAR.md;
konuşmalar CSV'de K1_M6_* (keskin nişancı görevi orada 6. sırada). Üs ve üretim yok."""
from ek345 import *

AD, ETIKET_AD, E = 'Kosovo05_GhostSnipers', 'MAP:NW_Kosovo05', 'MAP:NW_K05_'
YOLLAR = {
    'Kuzey': [(10, -3), (10, 0), (10, 6), (10, 13.6), (10, 14.5)],
    'Ana_Guney': duz((10, 24), (10, 36)), 'Gar_Cad': duz((4, 14), (16, 14)), 'Kuzey_Cad': duz((4, 6), (16, 6)),
    'Meydan_Cad': duz((4, 24), (16, 24)), 'Guney_Cad': duz((4, 32), (16, 32)), 'Bati_Cad': duz((4, 6), (4, 32)), 'Dogu_Cad': duz((16, 6), (16, 32)),
    'Ara_Sokak': duz((16, 32), (16, 38)), 'Meydan_Ic': duz((8.4, 14), (8.4, 24)),
}
DOGUS = [(x, y) for x in (9, 10, 11) for y in range(4)]
KENT = [(2, 18, 3, 35), (14, 18, 35, 38)]
# (bina, hücre, başlangıç canı %): 1. = saat kulesi yerine meydandaki yüksek kule; %55 = hasarlı ama garnizon alır
BINALAR = [('StanWatchTowerTall', (10, 19), 100), ('StanApartment01', (13, 28), 55), ('StanApartment02', (7, 28), 55),
           ('StanHotel01', (2.2, 19), 55), ('SovietGovernmentBuildingSmall', (18.1, 19), 55), ('StanHotel01', (7, 10), 55),
           ('StanApartment02', (13, 10), 55), ('EuroHighrise2', (7, 3), 55)]
# CivilianHighrise01/02 KULLANILMAZ: karlı modelleri (CBHigh01_S, CBHigh02_S) oyunda yok, bina görünmez olur (nwharita.KARSIZ)
ACI = {4: KUZEY}                                          # 5. bina (43 x 16) sokağa paralel dursun
# siviller: her kapalı turda iki grup; bir grup tümüyle vurulunca SIVIL_ARA sonra yenisi gelir. En çok 2 x 3 x 5 = 30 sivil.
TUR = {'A': [(4, 24), (10, 24), (10, 32), (4, 32)], 'B': [(10, 24), (16, 24), (16, 32), (10, 32)], 'C': [(4, 14), (16, 14), (16, 24), (4, 24)],
       'D': [(4, 6), (16, 6), (16, 14), (4, 14)], 'E': [(8.4, 14), (8.4, 24), (4, 24), (4, 14)]}
SIVIL = ['GenericMale01', 'GenericFemale01', 'GenericMale02', 'GenericFemale02', 'AmericanFarmer01']
SIVIL_ARA = 4.0
# 15 dalga kuralı burada uygulanmaz: üs, kışla ve para yok, 7 kişilik tim yenilenemez. İki takviye nişancı sayısına bağlı kalır.
WAVES = [({'Kuzey': [(R_, 3), (R_, 3)]}, 'av'), ({'Kuzey': [(TEK, 1), (R_, 3), (RPG, 2)]}, 'av')]
WAVES = [(d, WAVES[i][1]) for i, d in enumerate(artir([d for d, _ in WAVES]))]
ESIK = [3, 5]                                            # etkisiz nişancı sayısı -> takviye (belge 3, 6; aradaki boşluk %25 kısa)
TEST_SURE = 60.0

GOZLER = [(10, 19), (15.5, 36), (6.5, 28), (15, 11), (5, 8), (10, 4)]

def uret(yol, test=False, dekor=None, olcum=None):
    h = Harita345(YOLLAR, [], [], DOGUS, tohum=2005, kisit=False, kent=KENT, dag=1.30, orman=0.62)
    sx, sy = dxy(16, 37)
    TIM = [('Mehmet', 'AmericaInfantryColonelBurton', 0, 60)] + \
          [('NW_Ranger_%d' % (i + 1), 'AmericaInfantryRanger', -30 + (i % 3) * 30, 32 - (i // 3) * 24) for i in range(3)] + \
          [('NW_Izci_1', NISANCI, -45, 55), ('NW_Ambulans', 'AmericaVehicleMedic', 0, -45),        # keskin nişancı; sıhhiye (oyunda sağlıkçı piyade yok)
           ('NW_Dron', 'AmericaVehicleSentryDrone', 45, 55)]                                       # silahsız keşif dronu: gizliyi 225 birimden görür
    for ad, tip, dx_, dy_ in TIM: h.nesne(tip, sx + dx_, sy + dy_, 'Tim', KUZEY, ad)
    h.wp('Player_1_Start', sx, sy); h.wp('Waypoint_Infiltration_Start', sx, sy); h.wp('InitialCameraPosition', sx, sy)
    h.gozler = [dxy(*c) for c in GOZLER]
    sides, teams = gorev_taraflari()
    sivil = lambda i, t, d, w: [act('CREATE_UNNAMED_ON_TEAM_AT_WAYPOINT', p('OBJECT_TYPE', SIVIL[(i + j) % len(SIVIL)]), p('TEAM', t), p('WAYPOINT', w)) for j in range(3)] + [yol_izle(t, 'Devriye_' + d)]
    teams += [team('Tim', OYUNCU), team('Nisancilar', DUSMAN)]
    import dekor_olcu
    h.nisanci = []
    for i, (tip, c, can) in enumerate(BINALAR):
        x, y = dxy(*c); a = ACI.get(i, 0.0); rx, ry = dekor_olcu.OLCU[tip]
        yy = rx if a else ry
        h.nesne(tip, x, y, 'team', a, 'Bina_%d' % (i + 1), objectInitialHealth=can)
        h.nesne(NISANCI, x, y - yy - 22, 'Nisancilar', -KUZEY, 'Keskin_%d' % (i + 1)); h.nisanci.append((x, y - yy - 22))
        h.wp('Waypoint_ClockTower' if i == 0 else 'Waypoint_Sniper_Roof_%d' % i, x, y - yy - 22)
    gruplar = []                                             # (takım, tur, doğduğu waypoint)
    for d, kose in TUR.items():
        k = len(h.devriye(d, kose))
        for j in (0, 1): gruplar.append(('Sivil_%s%d' % (d, j + 1), d, 'Devriye_%s_%02d' % (d, 1 + j * (k // 2)))); teams.append(team(gruplar[-1][0], 'PlyrCivilian'))
    h.dogus_yollari(['Kuzey']); h.bitki()
    h.bina_ekleme = False                      # keskin nişancı binaları ve görüş hatları: yeni bina yok
    if dekor: dekor(h)

    b = [script('Map_Init', [TRUE], zorluk_notr() + genel_guc(OYUNCU, True) + [act('PLAYER_SET_MONEY', p('SIDE', OYUNCU), P(PT['INT'], 0)), say_kur('Nisanci_Sayi', 0)] +
            [act('NAMED_GARRISON_SPECIFIC_BUILDING', p('UNIT', 'Keskin_%d' % i), p('UNIT', 'Bina_%d' % i)) for i in range(1, 9)] +
            [a for i, (t, d, w) in enumerate(gruplar) for a in sivil(i, t, d, w)] +
            [act('DISABLE_INPUT'), act('CAMERA_LETTERBOX_BEGIN')] + [act('RADAR_FORCE_ENABLE')] + brifing_basla(h, E, 280.0), comment='Para yok; nisancilar gizlice binalara girer, siviller sokaga cikar')]
    son = acilis_sonu('Waypoint_Infiltration_Start') + [soz(E + 'Hedef'), goster(E + 'Hedef'), say_goster('Nisanci_Sayi', E + 'Sayi'), bayrak('Basladi')]
    son += [sayac('Gir_Birak', 20.0)]
    if test: son += [sayac('TestKeskin%d' % i, 40.0 * i) for i in range(1, 9)]
    b += brifing(E)
    b += zincir('Acilis', [
        ([soz(E + 'Ahmet1')], E + 'Ahmet1'),
        ([soz(E + 'Luan1'), ], E + 'Luan1'),
        ([soz(E + 'Mehmet1')], E + 'Mehmet1'),
        ([soz(E + 'Selim1')], E + 'Selim1'), ([soz(E + 'Mehmet2')], E + 'Mehmet2'), (son, None)], 'Acilis sinematigi')
    for i in range(1, 9):
        b.append(script('Nisanci_%d' % i, [yok_edildi('Keskin_%d' % i)], [say_ekle('Nisanci_Sayi', 1)]))
        if test: b.append(script('Test_Keskin_%d' % i, [sayac_doldu('TestKeskin%d' % i)], [act('NAMED_KILL', p('UNIT', 'Keskin_%d' % i))]))
    # garnizon güvencesi: binası boş kalan nişancı 5 sn'de bir yeniden girer; denetim oyuncuya geçtikten 20 sn sonra hâlâ dışarıdaysa ya da binası
    # yıkıldıysa gizliliği kapanır: görünür ve vurulabilir, görev kilitlenmez
    bos = lambda i: cond('NAMED_BUILDING_IS_EMPTY', p('UNIT', 'Bina_%d' % i))
    b[0]['act'].append(sayac('Gir_Yine', 5.0))
    for i in range(1, 9):
        gir = act('NAMED_GARRISON_SPECIFIC_BUILDING', p('UNIT', 'Keskin_%d' % i), p('UNIT', 'Bina_%d' % i))
        b.append(betik('Gir_Yine_%d' % i, [sayac_doldu('Gir_Yine'), bos(i), yasiyor('Keskin_%d' % i), bayrakli('Gorunur_%d' % i, 0)], [gir], 'Binasi bos kalan nisanci yeniden girer', oneshot=0))
        b.append(betik('Gorunur_%d' % i, [[sayac_doldu('Gir_Birak'), bos(i), yasiyor('Keskin_%d' % i)], [yok_edildi('Bina_%d' % i), yasiyor('Keskin_%d' % i)]],
                       [bayrak('Gorunur_%d' % i), act('NAMED_SET_STEALTH_ENABLED', p('UNIT', 'Keskin_%d' % i), P(PT['BOOLEAN'], 0))], 'Disarida kalan nisanci gorunur olur'))
    b.append(betik('Gir_Yine', [sayac_doldu('Gir_Yine')], [sayac('Gir_Yine', 5.0)], oneshot=0))
    if olcum == 'albay': olcum_albay(b)
    if olcum == 'nisanci':                                   # yalnız ölçüm: 30. oyun sn'de içi dolu her bina +1 kredi (beklenen 8)
        b[0]['act'] += [sayac('Olcum_Bos', 30.0), sayac('Olcum_Say', 31.0)]
        for i in range(1, 9):
            b.append(betik('Olcum_Bos_%d' % i, [sayac_doldu('Olcum_Bos'), bos(i)], [bayrak('Olcum_Bos_%d' % i)]))
            b.append(betik('Olcum_Say_%d' % i, [sayac_doldu('Olcum_Say'), bayrakli('Olcum_Bos_%d' % i, 0)], [act('PLAYER_GIVE_MONEY', p('SIDE', OYUNCU), P(PT['INT'], 1))]))
    # siviller bitmez: grubun son üyesi ölünce sayaç, sonra yeni grup (nişancılar menzildeki sivile kendiliğinden ateş eder)
    for i, (t, d, w) in enumerate(gruplar):
        b.append(betik(t + '_Oldu', [takim_bitti(t), bayrakli('Bekle_' + t, 0)], [bayrak('Bekle_' + t), sayac('Yeni_' + t, SIVIL_ARA)], 'Sivil grubu vuruldu', oneshot=0))
        b.append(betik(t + '_Yeni', [sayac_doldu('Yeni_' + t), bayrakli('Bekle_' + t)], sivil(i, t, d, w) + [bayrak('Bekle_' + t, 0)] +
                       ([act('PLAYER_GIVE_MONEY', p('SIDE', OYUNCU), P(PT['INT'], 3))] if olcum == 'sivil' else []), 'Yeni sivil grubu', oneshot=0))
    db, kayit, dt = dalga_betikleri(h, WAVES, E, {'av': lambda t: [act('TEAM_ATTACK_TEAM', p('TEAM', t), p('TEAM', 'Tim'))]}, 'Meydan_Alani', kosul=lambda i: [say_kosul('Nisanci_Sayi', BUYUK_ESIT, ESIK[i - 1])], ek={1: [soz(E + 'Ahmet2')]})
    b += db; teams += kayit
    b += yenilgi('Tim', [takim_bitti('Tim'), bayrakli('Basladi')], E + 'Yenilgi', 'Tim tumuyle yok olursa yenilgi (Mehmet son olense de)')
    b += mehmet_yenilgi([cond('TEAM_HAS_UNITS', p('TEAM', 'Tim'))])       # timde sağ kalan varken Mehmet ölürse; iki koşul da ölüyü saymaz (Team.cpp hasAnyUnits/hasAnyObjects)
    b.append(script('Victory_Condition', [say_kosul('Nisanci_Sayi', BUYUK_ESIT, 8), bayrakli('Bitti', 0)], [bayrak('Bitti'), sayac('Zafer1', 1.0)], comment='8 keskin nisanci'))
    b += zincir('Zafer', [([soz(E + 'Zafer1')], E + 'Zafer1'), ([soz(E + 'Zafer2')], E + 'Zafer2'), ([act('VICTORY')], None)], 'Zafer konusmalari')
    if test: test_kopyasi(b, dt, TEST_SURE)
    h.dalga_hedef = {'Kuzey': dxy(10, 14)}
    h.oyuncu_hedef = {'Keskin_%d' % i: q for i, q in enumerate(h.nisanci, 1)}
    h.yaz(yol, ETIKET_AD, sides, teams, [[], [], b, []], [('Meydan_Alani', 3, 17, 11, 27)])
    return h
