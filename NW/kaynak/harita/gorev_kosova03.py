"""Kosova 3 "Cephanelik Baskını" (Kosovo03_BunkerRaid). Kaynak: GOREV-03-CEPHANELIK-BASKINI.md, FAZ2.md §3 Harita 3.
Kapı ilerlemesi yüzde sayacıdır; mühendis kapı alanındayken artar, ikisi de ölünce durur, yenileri üsten gelir.
Kilitlenme önlemi: kapıdan uzak kalan mühendis geri çağrılır, tek ölen sessizce yenilenir, boşta kalan düşman saldırıya döner."""
from ek345 import *

AD, ETIKET_AD, E = 'Kosovo03_BunkerRaid', 'MAP:NW_Kosovo03', 'MAP:NW_K03_'
DEPO, MUH = 'NuclearBunker', 'AmericaInfantryBiohazardTech'     # sığınak (2000 can) · teknisyen kıyafetli birim
YOLLAR = {
    'KuzeyBati': [(3, -3), (3, 0), (4.5, 5), (2.5, 10), (4, 15), (6.5, 19), (8.7, 20.8), (9.6, 21), (10, 21)],
    'DoguSirti': [(23, 9), (19.4, 9), (15.8, 11.5), (17.5, 15.5), (14, 19.3), (11.5, 21), (10.6, 21), (10, 21)],
}
DOGUS = [(x, y) for x in (2, 3, 4) for y in range(5)] + [(x, y) for x in (17, 18, 19) for y in range(5, 11)]      # arkadan (güney) yol yok: hepsi önden gelir
US, INSA = [(9, 14, 27, 33)], (2, 14, 21, 34)       # üs güneydoğuda: kışla + 2 santral, Komuta Merkezi yok
DAG = [(7, 13, 11, 14)]                                          # sığınağın sırtını verdiği kaya
BANT = (8, 12, 15, 20)
# belge §3.2: eşik (%), yön, birlik. Havan timi -> RocketBuggy, BTR-70 -> Troop Crawler, keskin nişancı -> Pathfinder
WAVES = [
    ({'KuzeyBati': [(R_, 3), (R_, 3), (R_, 2), (NISANCI, 2)]}, 'muhendis'),
    ({'DoguSirti': [(HAVAN, 2), (R_, 3), (R_, 3)]}, 'depo'),
    ({'DoguSirti': [(TEK, 2), (BTR, 1)]}, 'av'),
    ({'KuzeyBati': [(BTR, 1), (R_, 3), (R_, 3)], 'DoguSirti': [(HAVAN, 2), (R_, 3), (R_, 3)]}, 'depo'),
    ({'DoguSirti': [(BTR, 1), (T55, 1), (R_, 3), (RPG, 3)]}, 'depo'),
]
DALGA = onbes([w for w, _ in WAVES]); WAVES = [(d, WAVES[j][1]) for d, j in DALGA]      # 15 dalga
ADIM, ILK_ADIM = 10.0, 30.0                             # %1 = 10 sn: kesintisiz 100 = 17 dk; 15. dalga 880. sn'de
ADIM_ORTA = 6.5                                        # kolay ve orta: 10. dalga 580. sn'de, kapı 680. sn'de açılır
ILK_DALGA = 40.0                                        # dalgalar öteki görevlerdeki gibi sayaçla gelir (Boşluk ile erken çağrılır); kapı kendi hızında açılır
YENI_MUH = 45.0
UZAK_MUH, YEDEK_MUH, KALAN_ARA = 20.0, 60.0, 60.0      # kapıda mühendis yokken geri çağırma · tek ölenin yenilenmesi · takımsız düşmanın avı
SAHIPSIZ = 'team' + DUSMAN                              # BTR'den inen askerler dalga takımına değil buraya düşer (TransportContain.cpp createPayload)
TEST_SURE = 70.0

GOZLER = [(10, 18), (5, 26), (6.5, 8), (13.5, 8), (16, 22), (13, 31)]   # görüntü kopyası kamera noktaları

def uret(yol, test=False, dekor=None, olcum=None):
    h = Harita345(YOLLAR, [INSA], US, DOGUS, tohum=2003, kisit=INSA_SINIRI, kent=[BANT], zorla_dag=DAG, dag=1.02, orman=0.42)
    dx, dy = dxy(10, 17)
    h.nesne(DEPO, dx, dy, BIZ, -KUZEY, 'Depo', objectUnsellable=True, objectIndestructible=test)      # test kopyası zafer yolunu ölçer
    h.nesne('AmericaBarracks', 500, 330, BIZ, 1.25, 'NW_Kisla', objectInitialHealth=US_CAN)
    h.nesne('AmericaPowerPlant', 556, 462, BIZ, .85, 'NW_Santral_1', objectInitialHealth=US_CAN)
    h.nesne('AmericaPowerPlant', 382, 268, BIZ, 1.95, 'NW_Santral_2', objectInitialHealth=US_CAN)
    # tim deponun önünde başlar
    TIM = {'Mehmet': ('AmericaInfantryColonelBurton', 'Tim_Mehmet', dx, dy - 115), 'NW_Dozer': ('AmericaVehicleDozer', 'Tim_Dozer', dx - 90, dy - 150),
           'Muhendis_1': (MUH, 'Tim_Muh1', dx - 20, dy - 78), 'Muhendis_2': (MUH, 'Tim_Muh2', dx + 20, dy - 78)}
    for i in range(4): TIM['NW_Ranger_%d' % (i + 1)] = ('AmericaInfantryRanger', 'Tim_R%d' % (i + 1), dx - 75 + i * 50, dy - 135)
    for ad, (tip, w, wx, wy) in TIM.items(): h.nesne(tip, wx, wy, BIZ, KUZEY, ad); h.wp(w, wx, wy)
    h.wp('Player_1_Start', dx, dy - 165); h.wp('Waypoint_Player_Base', dx, dy - 165)
    h.wp('InitialCameraPosition', dx, dy - 150)
    h.wp('Waypoint_Bunker_Door', dx, dy - 90); h.wp('Muhendis_Cikis', 440, 455); h.wp('Muhendis_Cikis2', 470, 460)
    h.dogus_yollari(YOLLAR)
    for ad, w in (('KuzeyBati', 'Spawn_NW'), ('DoguSirti', 'Spawn_EastRidge')):
        h.wp('Waypoint_' + w, *next((o['x'], o['y']) for o in h.objects if ('waypointName', 3, 'Dogus_' + ad) in o['props']))
    h.bitki()
    if dekor: dekor(h)

    h.gozler = [dxy(*c) for c in GOZLER]
    sides, teams = gorev_taraflari()
    b = [script('Map_Init', [TRUE], kisitlar(OYUNCU, gelistirme=False) + [say_kur('Kapi_Ilerleme', 0),
            act('RADAR_FORCE_ENABLE'), act('DISABLE_INPUT'), act('CAMERA_LETTERBOX_BEGIN')] + brifing_basla(h, E), comment='insa kisitlari; komuta merkezi yok, mini harita betikle acik')] + kredi()
    b += brifing(E)
    b += zincir('Acilis', [
        ([soz(E + 'Dren1')], E + 'Dren1'),
        ([soz(E + 'Mehmet1'), parla('Depo')], E + 'Mehmet1'),
        ([soz(E + 'Ahmet1')], E + 'Ahmet1'),
        ([soz(E + 'Selim1'), parla('Muhendis_1'), parla('Muhendis_2')], E + 'Selim1'),
        (acilis_sonu('Waypoint_Bunker_Door') + [soz(E + 'Hedef'), goster(E + 'Hedef'), say_goster('Kapi_Ilerleme', E + 'Ilerleme'),
            sayac('Kapi_Adim', ILK_ADIM), sayac('Dalga01', ILK_DALGA), sayac_goster('Dalga01', E + 'Sayac'), sayac('Muhendis_Uzak', UZAK_MUH), sayac('Kalan_Av', KALAN_ARA)], None)], 'Acilis sinematigi')
    # kapı kilidi: sayaç dolduysa ve bir mühendis kapıdaysa +%1; mühendis yokken sayaç dolmuş bekler (duraklama)
    b.append(betik('Kapi_Ilerleme', [[sayac_doldu('Kapi_Adim'), bayrakli('Bitti', 0), alanda(m, 'Kapi_Alani')] for m in ('Muhendis_1', 'Muhendis_2')],
                   [say_ekle('Kapi_Ilerleme', 1), sayac('Kapi_Adim', ADIM)], 'Muhendis kapidayken ilerler', oneshot=0))
    b.append(betik('Muhendis_Yok', [yok_edildi('Muhendis_1'), yok_edildi('Muhendis_2'), bayrakli('Muhendis_Bekle', 0), bayrakli('Bitti', 0)],
                   [bayrak('Muhendis_Bekle'), soz(E + 'MuhYok'), sayac('Yeni_Muhendis', YENI_MUH), sayac_goster('Yeni_Muhendis', E + 'MuhSayac')],
                   'Ilerleme durur, yeni ekip yola cikar', oneshot=0))
    b.append(betik('Muhendis_Geldi', [sayac_doldu('Yeni_Muhendis'), bayrakli('Muhendis_Bekle')],
                   [act('CREATE_NAMED_ON_TEAM_AT_WAYPOINT', p('UNIT', m), p('OBJECT_TYPE', MUH), p('TEAM', BIZ), p('WAYPOINT', w))
                    for m, w in (('Muhendis_1', 'Muhendis_Cikis'), ('Muhendis_2', 'Muhendis_Cikis2'))] +
                   [yuru('Muhendis_1', 'Tim_Muh1'), yuru('Muhendis_2', 'Tim_Muh2'), sayac_gizle('Yeni_Muhendis'), bayrak('Muhendis_Bekle', 0), bayrak('Yedek_1', 0), bayrak('Yedek_2', 0), soz(E + 'MuhGeldi')],
                   'Yeni muhendisler ustan kapiya yurur', oneshot=0))
    # tek ölen mühendis, öteki yaşarken sessizce yenilenir
    for i, w in ((1, 'Muhendis_Cikis'), (2, 'Muhendis_Cikis2')):
        m, y = 'Muhendis_%d' % i, 'Yedek_%d' % i
        b.append(betik('Muhendis_%d_Eksik' % i, [yok_edildi(m), yasiyor('Muhendis_%d' % (3 - i)), bayrakli(y, 0), bayrakli('Bitti', 0)],
                       [bayrak(y), sayac('Sure_' + y, YEDEK_MUH)], 'Tek olen muhendisin yerine', oneshot=0))
        b.append(betik('Muhendis_%d_Yedek' % i, [sayac_doldu('Sure_' + y), bayrakli(y), bayrakli('Muhendis_Bekle', 0), bayrakli('Bitti', 0)],
                       [act('CREATE_NAMED_ON_TEAM_AT_WAYPOINT', p('UNIT', m), p('OBJECT_TYPE', MUH), p('TEAM', BIZ), p('WAYPOINT', w)),
                        yuru(m, 'Tim_Muh%d' % i), bayrak(y, 0)], 'Yedek muhendis kapiya yurur', oneshot=0))
    # yaşayan mühendis kapıda değilse (oyuncu çekti, bir binaya girdi, yolu kesildi) geri çağrılır: önce binadan çıkar, sonra yürür
    b.append(betik('Muhendis_Kapida', [[alanda(m, 'Kapi_Alani')] for m in ('Muhendis_1', 'Muhendis_2')], [sayac('Muhendis_Uzak', UZAK_MUH)], 'Uzaklik sayaci sifirlanir', oneshot=0))
    b.append(betik('Muhendis_Cagir', [[sayac_doldu('Muhendis_Uzak'), yasiyor(m), bayrakli('Bitti', 0)] for m in ('Muhendis_1', 'Muhendis_2')],
                   [act('NAMED_EXIT_BUILDING', p('UNIT', m)) for m in ('Muhendis_1', 'Muhendis_2')] + [sayac('Muhendis_Uzak', UZAK_MUH), sayac('Muhendis_Yuru', 1.0), bayrak('Muhendis_Yuru')],
                   'Kapida kimse yokken geri cagrilir', oneshot=0))
    b.append(betik('Muhendis_Yuru', [sayac_doldu('Muhendis_Yuru'), bayrakli('Muhendis_Yuru')], [yuru('Muhendis_1', 'Tim_Muh1'), yuru('Muhendis_2', 'Tim_Muh2'), bayrak('Muhendis_Yuru', 0)], oneshot=0))
    b.append(betik('Kalan_Av', [sayac_doldu('Kalan_Av'), cond('TEAM_HAS_UNITS', p('TEAM', SAHIPSIZ)), bayrakli('Bitti', 0)], [avlan(SAHIPSIZ), sayac('Kalan_Av', KALAN_ARA)],
                   'BTR yolculari ustte bekleyip her yeni muhendisi oldurmesin: saldirir ya da olur', oneshot=0))
    db, kayit, dt = dalga_betikleri(h, WAVES, E, {'muhendis': lambda t: [avlan(t), saldir(t, 'Muhendis_1')], 'depo': lambda t: [saldir(t, 'Depo')], 'av': lambda t: [avlan(t)]},
                                    'Depo_Alani', ilk=ILK_DALGA, ara=ARA,
                                    ek={1: [soz(E + 'Dalga1')]})
    b += db; teams += kayit
    takilma_onlemi(b, dt, eylem=lambda t: saldir(t, 'Depo') if WAVES[int(t[5:7]) - 1][1] == 'depo' else avlan(t))
    b.append(script('Yuzde_Elli', [say_kosul('Kapi_Ilerleme', BUYUK_ESIT, 50), bayrakli('Bitti', 0)], [soz(E + 'Selim2')]))
    b += yenilgi('Depo', [yok_edildi('Depo')], E + 'Yenilgi', 'Depo yikilirsa yenilgi')
    # Albay Burton modeli = Yüzbaşı Mehmet: ölünce görev biter.
    b += mehmet_yenilgi()
    b.append(santral_kalmadi(['NW_Santral_1', 'NW_Santral_2']))
    if olcum == 'albay': olcum_albay(b)
    b.append(script('Victory_Condition', [say_kosul('Kapi_Ilerleme', BUYUK_ESIT, 100), bayrakli('Bitti', 0)],
                    [bayrak('Bitti'), sayac('Zafer1', 0.5), parla('Depo', 6)], comment='Kapi acildi: kalan dusman beklenmez'))
    b += zincir('Zafer', [([soz(E + 'Zafer1')], E + 'Zafer1'), ([soz(E + 'Zafer2')], E + 'Zafer2'), ([soz(E + 'Zafer3')], E + 'Zafer3'),
                          ([act('VICTORY')], None)], 'Zafer konusmalari')
    if test:
        test_kopyasi(b, dt, TEST_SURE)
        for s in b:                                      # BTR yolcuları dalga takımında değil: onlar da ölmeli
            if s['name'].startswith('Test_Yok_Et_'): s['act'].append(sayac('Test_Kalan', 2.0))
        b.append(script('Test_Kalan', [sayac_doldu('Test_Kalan')], [act('TEAM_KILL', p('TEAM', SAHIPSIZ)), act('STOP_TIMER', p('COUNTER', 'Test_Kalan'))], oneshot=0, comment='yalniz test kopyasi'))
    h.dalga_hedef = {a: (dx, dy - 90) for a in YOLLAR}
    orta_dalga(b, E, hedef=False)
    zorluk_ayir(b, 'Kapi_Ilerleme', lambda a, o: ([sayac('Kapi_Adim', ADIM_ORTA) if sayac_eylemi(x, 'Kapi_Adim') else x for x in a], o))
    h.yaz(yol, ETIKET_AD, sides, teams, [[], [], b, []], [('Kapi_Alani', 9.0, 11.0, 18.3, 19.9), ('Depo_Alani', 4, 15, 14, 26)])
    return h
