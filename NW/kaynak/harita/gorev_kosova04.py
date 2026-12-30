"""Kosova 4 "Sahra Hastanesi" (Kosovo04_FieldHospital). Kaynak: GOREV-04-SAHRA-HASTANESI.md, FAZ2.md §3 Harita 4.
Yakıt sayacı 28 oyun sn'de 2 azalır; 4 depo +30. Zafer: 4 depo + 2 batarya + 15 dalga."""
from ek345 import *

AD, ETIKET_AD, E = 'Kosovo04_FieldHospital', 'MAP:NW_Kosovo04', 'MAP:NW_K04_'
HASTANE = 'TechHospital'                                 # 2000 can, karlı modeli var, çevresindeki piyadeyi iyileştirir
YOLLAR = {
    'Kuzey': [(9.5, -3), (9.5, 0), (11, 6), (9.3, 11), (9.6, 15), (8, 17.6), (7.2, 18), (6.9, 18)],
    'Dogu': [(23, 20), (19.4, 20), (15, 19.5), (11.5, 20.5), (8.5, 19.2), (7.3, 18.8), (6.9, 18.8)],
    'Sanayi_Cad': duz((3, 6), (17, 6)), 'Gar_Cad': duz((15, 7), (15, 35)), 'Oto_Sanayi_Cad': duz((11, 35), (18, 35)),
}
DOGUS = [(x, y) for x in (8, 9, 10, 11) for y in range(5)] + [(x, y) for x in (16, 17, 18, 19) for y in range(16, 21)]
INSA, US = (2, 10, 15, 33), [(2, 9, 27, 32)]             # üs batıda, hastanenin güneyinde: kışla + 2 santral, Komuta Merkezi yok
KENT = [(12, 17, 1, 5), (11, 14, 11, 14)]                 # beton: kuzey sanayi avlusu, şehir meydanı
DUZ = [(3, 6, 3, 6), (16, 18, 10, 14), (15, 18, 21, 25), (12, 18, 32, 37)]      # düz ama doğal zemin: depo ve batarya çevresi
# (ad, waypoint hücresi, alan yarıçapı hücre, muhafız)
DEPOLAR = [((4.5, 4.3), [(R_, 3)]), ((17.2, 23.5), [(R_, 3), (RPG, 2)]), ((16.8, 33.2), [(TEK, 1), (R_, 3)]), ((12.3, 12.7), [(R_, 3), (R_, 1)])]
BATARYALAR = [((17, 12.2), [(R_, 3), (RPG, 2)]), ((14.5, 2.8), [(R_, 3), (R_, 2), (RPG, 1)])]   # park tepesi, kuzey sanayi
WAVES = [
    ({'Kuzey': [(R_, 3), (R_, 3), (RPG, 2)]}, 'hastane'),
    ({'Dogu': [(TEK, 2), (R_, 3)]}, 'av'),
    ({'Kuzey': [(BTR, 1), (RPG, 2)], 'Dogu': [(R_, 3), (R_, 3)]}, 'hastane'),
    ({'Kuzey': [(HUMVEE, 2), (R_, 3), (R_, 3)]}, 'av'),
    ({'Dogu': [(T55, 1), (BTR, 1), (RPG, 2)]}, 'hastane'),
    ({'Kuzey': [(BTR, 1), (R_, 3), (R_, 3)], 'Dogu': [(T55, 1), (HUMVEE, 1), (RPG, 3)]}, 'hastane'),
]
DALGA = onbes([w for w, _ in WAVES]); WAVES = [(d, WAVES[j][1]) for d, j in DALGA]      # 15 dalga
ILK_DALGA, TEST_SURE = 100.0, 60.0
YAKIT0, AZALMA, PERIYOT, DEPO_YAKIT, UYARI = 60, 2, 28.0, 30, 20    # 60 -> ilk depo için 840 oyun sn (9:20); dört depoyla 2520: 15. dalga 1990'da çıkar
SALVO, SALVO_ARA = 4.0, 60.0
YASAK_ARAC = ['AmericaVehicleTomahawk', 'AmericaTankPaladin', 'AmericaTankAvenger', 'AmericaTankMicrowave', 'AmericaVehicleSentryDrone']

def dizilim(units, x, y):
    """haritada hazır duran takım: 28 birim aralıklı sıralar"""
    r = [(u, x + (j - (k - 1) / 2) * 28, y - i * 26) for i, (u, k) in enumerate(units) for j in range(k)]
    return r

GOZLER = [(6, 20), (5, 27), (4.5, 6), (14.5, 5), (14, 13), (14.5, 28)]

def uret(yol, test=False, dekor=None, olcum=None):
    h = Harita345(YOLLAR, [INSA], US, DOGUS, tohum=2004, kisit=INSA_SINIRI, kent=KENT, duz_yer=DUZ, dag=1.30, orman=0.62)
    ox, oy = dxy(5, 18.4)
    h.nesne(HASTANE, ox, oy, BIZ, 0.0, 'Hastane', objectUnsellable=True)
    h.nesne('AmericaBarracks', 318, 352, BIZ, 1.05, 'NW_Kisla', objectInitialHealth=US_CAN)
    h.nesne('AmericaPowerPlant', 142, 470, BIZ, .55, 'NW_Santral_1', objectInitialHealth=US_CAN)
    h.nesne('AmericaPowerPlant', 186, 322, BIZ, 1.9, 'NW_Santral_2', objectInitialHealth=US_CAN)
    TX, TY = 250.0, 590.0                                                   # tim üssün kuzeyinde: deponun, bataryanın görüşü dışında
    TIM = {'Mehmet': ('AmericaInfantryColonelBurton', TX + 10, TY + 20), 'NW_Dozer': ('AmericaVehicleDozer', TX - 75, TY - 20)}
    for i, dx_ in enumerate((110, 150), 1): h.nesne('AmericaVehicleHumvee', ox + dx_, oy - 80, 'team', KUZEY, 'NW_Humvee_%d' % i)      # boş ve sahipsiz: Ranger biner
    for i in range(4):
        TIM['NW_Ranger_%d' % (i + 1)] = ('AmericaInfantryRanger', TX - 30 + i * 28, TY - 15)
    for ad, (tip, x, y) in TIM.items(): h.nesne(tip, x, y, BIZ, KUZEY, ad)
    h.wp('Player_1_Start', TX, TY); h.wp('Waypoint_Player_Start', TX, TY)
    h.wp('InitialCameraPosition', TX, TY - 30); h.wp('Waypoint_Hospital_Pos', ox + 55, oy)

    h.gozler = [dxy(*c) for c in GOZLER]
    sides, teams = gorev_taraflari()
    alanlar = [('Hastane_Alani', *INSA)]
    for i, (c, muhafiz) in enumerate(DEPOLAR, 1):
        x, y = dxy(*c)
        h.nesne('FuelTank', x, y, 'team', 0.0, 'Yakit_%d' % i, objectIndestructible=True); h.wp('Waypoint_Fuel_Depot_%d' % i, x, y)
        alanlar.append(('Depo_%d' % i, c[0] - .5, c[0] + .5, c[1] - .5, c[1] + .5))      # 80 x 80 birim, merkezi depo
        t = 'Muhafiz_%d' % i; teams.append(team(t, DUSMAN))
        for u, ux, uy in dizilim(muhafiz, x, y + 62): h.nesne(u, ux, uy, t, -KUZEY)
    for i, (c, muhafiz) in enumerate(BATARYALAR, 1):
        x, y = dxy(*c); h.wp('Waypoint_Enemy_Artillery_%d' % i, x, y)
        for t in ('Batarya_%d', 'Batarya_%d_Muhafiz'): teams.append(team(t % i, DUSMAN))
        for u, ux, uy in dizilim([(HAVAN, 3)], x, y): h.nesne(u, ux + (ux - x) * .3, uy, 'Batarya_%d' % i, math.pi)
        for u, ux, uy in dizilim(muhafiz, x, y - 45): h.nesne(u, ux, uy, 'Batarya_%d_Muhafiz' % i, math.pi)
    h.dogus_yollari(['Kuzey', 'Dogu']); h.bitki()
    if dekor: dekor(h)

    b = [script('Map_Init', [TRUE], kisitlar(OYUNCU, brosur=False) + [sahipsiz('NW_Humvee_1'), sahipsiz('NW_Humvee_2')] + [act('TECHTREE_MODIFY_BUILDABILITY_OBJECT', p('OBJECT_TYPE', o), P(35, 2)) for o in YASAK_ARAC] +
            [say_kur('Yakit', YAKIT0), act('RADAR_FORCE_ENABLE'), act('DISABLE_INPUT'), act('CAMERA_LETTERBOX_BEGIN')] +
            brifing_basla(h, E),
            comment='insa kisitlari; iki Humvee sahipsiz; arac uretimi yok')] + kredi()
    son = acilis_sonu('Waypoint_Hospital_Pos') + [soz(E + 'Hedef'), goster(E + 'Hedef'), bayrak('Basladi'), say_goster('Yakit', E + 'Yakit'),
          sayac('Yakit_Adim', PERIYOT), sayac('Dalga01', ILK_DALGA), sayac_goster('Dalga01', E + 'Sayac'),
          sayac('Batarya_1_Sure', 35.0), sayac('Batarya_2_Sure', 65.0)]
    son.append(sayac('Hedef_Isaret', 2.0))                    # harita açılmaz: hedefler mini haritada halkayla gösterilir
    if test: son += [sayac('TestDepo%d' % i, 120.0 * i) for i in range(1, 5)] + [sayac('TestBatarya%d' % i, 520.0 + 60 * i) for i in (1, 2)]
    b += brifing(E)
    b += zincir('Acilis', [
        ([soz(E + 'Arben1'), kamera('Waypoint_Hospital_Pos', round(.8 * yazi_araligi(E + 'Arben1'), 1), 1.0, 1.5), parla('Hastane')], E + 'Arben1'),
        ([soz(E + 'Mehmet1')], E + 'Mehmet1'),
        ([soz(E + 'Arben2')], E + 'Arben2'),
        ([soz(E + 'Ahmet1')], E + 'Ahmet1'),
        ([soz(E + 'Selim1'), parla('NW_Humvee_1'), parla('NW_Humvee_2')], E + 'Selim1'),
        (son, None)], 'Acilis sinematigi')
    b.append(betik('Hedef_Isaret', [sayac_doldu('Hedef_Isaret'), bayrakli('Bitti', 0)], [isaret('Yakit_%d' % i) for i in range(1, 5)] + [isaret_takim('Batarya_%d' % i) for i in (1, 2)] + [sayac('Hedef_Isaret', 60.0)], 'Kalan hedefler mini haritada', oneshot=0))
    # yakıt
    b.append(betik('Yakit_Azal', [sayac_doldu('Yakit_Adim'), bayrakli('Bitti', 0)], [say_azalt('Yakit', AZALMA), sayac('Yakit_Adim', PERIYOT)], '28 sn de 2', oneshot=0))
    b.append(script('Yakit_Uyari', [say_kosul('Yakit', KUCUK_ESIT, UYARI), bayrakli('Basladi'), bayrakli('Bitti', 0)], [soz(E + 'Arben3'), parla('Hastane', 6)]))
    for i in range(1, 5):
        ors = [[cond('SKIRMISH_PLAYER_HAS_UNITS_IN_AREA', p('SIDE', OYUNCU), p('TRIGGER_AREA', 'Depo_%d' % i)), bayrakli('Basladi')]]
        if test: ors.append([sayac_doldu('TestDepo%d' % i)])
        b.append(betik('Depo_%d_Alindi' % i, ors, [say_ekle('Yakit', DEPO_YAKIT), bayrak('Depo_%d' % i), act('NAMED_DELETE', p('UNIT', 'Yakit_%d' % i)), *duyuru(E + 'DepoAlindi')]))
    # bataryalar: dakikada bir kısa salvo; menzil map.ini'deki NW_ObusRoketi
    for i in (1, 2):
        t = 'Batarya_%d' % i
        b.append(betik(t + '_Ates', [sayac_doldu(t + '_Sure'), bayrakli('Bitti', 0)], [saldir(t, 'Hastane'), sayac(t + '_Sure', SALVO_ARA), sayac(t + '_Dur', SALVO), bayrak(t + '_Atiyor')], 'Hastaneye salvo', oneshot=0))
        b.append(betik(t + '_Dur', [sayac_doldu(t + '_Dur'), bayrakli(t + '_Atiyor')], [act('TEAM_STOP', p('TEAM', t)), bayrak(t + '_Atiyor', 0)], 'Salvo biter', oneshot=0))
        b.append(script(t + '_Sustu', [takim_bitti(t), bayrakli('Basladi')], duyuru(E + 'BataryaSustu'), delay=1))
        if test: b.append(script('Test_Batarya_%d' % i, [sayac_doldu('TestBatarya%d' % i)], [act('TEAM_KILL', p('TEAM', t))]))
    b.append(script('Salvo_Uyari', [bayrakli('Batarya_1_Atiyor')], [soz(E + 'Ahmet2')]))
    db, kayit, dt = dalga_betikleri(h, WAVES, E, {'hastane': lambda t: [saldir(t, 'Hastane')], 'av': lambda t: [avlan(t)]}, 'Hastane_Alani', ILK_DALGA, ARA, ek={DALGA_SAYISI: [bayrak('Son_Dalga_Cikti')]})
    b += db; teams += kayit
    b += yenilgi('Yakit', [say_kosul('Yakit', KUCUK_ESIT, 0), bayrakli('Basladi')], E + 'YenilgiYakit', 'Jeneratorun yakiti bitti')
    b += yenilgi('Hastane', [yok_edildi('Hastane')], E + 'YenilgiHastane', 'Hastane yikildi')
    b.append(script('Victory_Condition', [bayrakli('Depo_%d' % i) for i in range(1, 5)] + [takim_bitti('Batarya_1'), takim_bitti('Batarya_2'), bayrakli('Son_Dalga_Cikti')] + [takim_bitti(t) for _, t in dt] + [bayrakli('Bitti', 0)],
                    [bayrak('Bitti'), sayac('Zafer1', 1.0)], comment='4 depo + 2 batarya + 15 dalga', delay=1))
    b += mehmet_yenilgi() + [santral_kalmadi(['NW_Santral_1', 'NW_Santral_2'])]
    takilma_onlemi(b, dt, 'Hastane_Alani')
    if olcum == 'albay': olcum_albay(b)
    b += zincir('Zafer', [([soz(E + 'Zafer1')], E + 'Zafer1'), ([soz(E + 'Zafer2')], E + 'Zafer2'), ([soz(E + 'Zafer3')], E + 'Zafer3'), ([soz(E + 'Zafer4')], E + 'Zafer4'), ([act('VICTORY')], None)], 'Zafer konusmalari')
    if test: test_kopyasi(b, dt, TEST_SURE)
    h.dalga_hedef = {a: (ox + 55, oy) for a in ('Kuzey', 'Dogu')}
    h.oyuncu_hedef = {'Depo_%d' % i: dxy(*c) for i, (c, _) in enumerate(DEPOLAR, 1)} | {'Batarya_%d' % i: dxy(*c) for i, (c, _) in enumerate(BATARYALAR, 1)}
    orta_dalga(b, E)
    h.yaz(yol, ETIKET_AD, sides, teams, [[], [], b, []], alanlar)
    return h
