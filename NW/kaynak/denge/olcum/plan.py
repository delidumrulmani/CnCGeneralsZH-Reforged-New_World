#!/usr/bin/env python3
"""Sinama plani (en cok 20 test). NW_RUN=<kurulu Run> python3 -B plan.py <paket koku/test>   -> Scenarios/turkiye_denge_*.txt, plan-denge.json
   Fiyatlar, sayilar ve model beklentileri kurulu paketten hesaplanir: birlesmeden sonra yeniden kosun. Duello modeli olculmus 11 duellonun 7'sinin kazananini tuttu."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from duello import *
T = sys.argv[1]; os.makedirs(T + '/Scenarios', exist_ok=True); P = []; f5 = lambda c, y: 5 * math.ceil(c * (1 + y / 100) / 5 - 1e-6); fiy = lambda n: D.things[n.lower()].cost
def yaz(ad, s): open(f'{T}/Scenarios/turkiye_denge_{ad}.txt', 'w', newline='\n').write(s.strip('\n') + '\n')
def plan(ad, a, b, sure, kom, bek, harita='7 2 -seed 7', al='-takeover ', sen=None, para=50000):
    P.append({'ad': 'dn' + ad.replace('_', ''), 'arguman': f'-headless -quickstart -autoskirmish 2 {al}-randommap {harita} -startingcash {para} -side 0 {a} -side 1 {b} -scenario turkiye_denge_{sen or ad}', 'sure': sure, 'komutlar': ['MACBEKLE 120'] + kom, 'beklenen': bek})
c = fiy('AmericaJetRaptor') if 'americajetraptor' in units['America'] else None; uc = 'AmericaJetRaptor'
if c is None: uc = next(D.things[n].name for n in units['America'] if 'AIRCRAFT' in D.things[n].kinds and D.things[n].cost > 0 and 'chinook' not in n); c = fiy(uc)
can = D.things['americatankcrusader'].health()
yaz('kademe', f'''# Kompozit Zirh uc kademe: can {can:g} -> +%5, +%10, +%15 (ust uste BINMEZ); hiz -%3, -%6, -%9. Ayni yol dort kez: arrive sureleri 1 : 1,03 : 1,06 : 1,10
30 spawn 0 AmericaPowerPlant 4 start0:-300:260 90
40 spawn 0 AmericaStrategyCenter 1 start0:0:350
60 spawn 0 AmericaTankCrusader 1 start0:150:-180
80 arrive 0 AmericaTankCrusader start0:270:170 25
80 move 0 AmericaTankCrusader start0:270:170
90 shiftupgrade 0 AmericaStrategyCenter Upgrade_NWAmericaCompositeArmor_L2
95 tally 0 AmericaStrategyCenter 1
100 shiftupgrade 0 AmericaStrategyCenter Upgrade_AmericaCompositeArmor
1500 tally 0 AmericaTankCrusader 1
1510 shiftupgrade 0 AmericaStrategyCenter Upgrade_NWAmericaCompositeArmor_L2
2900 tally 0 AmericaTankCrusader 1
2910 shiftupgrade 0 AmericaStrategyCenter Upgrade_NWAmericaCompositeArmor_L3
3400 move 0 AmericaTankCrusader start0:150:-180
4300 tally 0 AmericaTankCrusader 1
4400 arrive 0 AmericaTankCrusader start0:270:170 25
4400 move 0 AmericaTankCrusader start0:270:170''')
plan('kademe', 'FactionAmerica', 'FactionChina', 300, ['KOSTUR 5000 0', 'objects 0'], f'95: para 50000 (2. kademe 1. olmadan REDDEDILIR); 1500: can {can * 1.05:g}; 2900: {can * 1.1:g}; 4300: {can * 1.15:g}; son arrive suresi ilkinin 1,08-1,12 kati')
yaz('fiyat', f'''# Karsi Tedbirler: ucak fiyati +%9, 5'in katina yukari: {uc} {c:g} -> {f5(c, 9)}. Once ve sonra birer ucak; para farklari.
30 spawn 0 AmericaPowerPlant 4 start0:-300:260 90
30 spawn 0 AmericaAirfield 1 start0:-300:0
40 spawn 0 AmericaStrategyCenter 1 start0:0:350
90 tally 0 AmericaAirfield 1
100 produce 0 AmericaAirfield {uc} 1
110 tally 0 AmericaAirfield 1
600 shiftupgrade 0 AmericaAirfield Upgrade_AmericaCountermeasures
1890 tally 0 AmericaAirfield 1
1900 produce 0 AmericaAirfield {uc} 1
1910 tally 0 AmericaAirfield 1''')
plan('fiyat', 'FactionAmerica', 'FactionChina', 240, ['KOSTUR 2100 0', 'objects 0'], f'90-110 farki {c:g}; 1890-1910 farki {f5(c, 9)}')
m, w = fiy('GLAInfantryAngryMobNexus'), fiy('GLAInfantryWorker')
yaz('gla', f'''# Kalabaligi Silahlandir 3000 kr: Angry Mob {m:g} -> {f5(m, 9)}. Isci Ayakkabisi 1500 kr: Worker {w:g} -> {f5(w, 3)}.
30 spawn 0 GLABarracks 1 start0:-300:0
30 spawn 0 GLABlackMarket 1 start0:300:0
40 spawn 0 GLAPalace 1 start0:0:350
90 tally 0 GLABarracks 1
100 shiftupgrade 0 GLAPalace Upgrade_GLAArmTheMob
110 tally 0 GLABarracks 1
120 shiftupgrade 0 GLABlackMarket Upgrade_GLAWorkerShoes
130 tally 0 GLABarracks 1
1000 produce 0 GLABarracks GLAInfantryAngryMobNexus 1
1010 tally 0 GLABarracks 1
1020 produce 0 GLACommandCenter GLAInfantryWorker 1
1030 tally 0 GLABarracks 1''')
plan('gla', 'FactionGLA', 'FactionAmerica', 240, ['KOSTUR 1200 0', 'objects 0'], f'para dususleri: 3000; 1500; (Black Market geliri eklenir) {f5(m, 9)}; {f5(w, 3)}')
yaz('kilit', '''# Milliyetcilik 3750 kr, Red Guard uretimi %9 uzar. 95 ile 110 farki 3750.
30 spawn 0 ChinaPowerPlant 3 start0:-300:260 90
30 spawn 0 ChinaBarracks 1 start0:300:0
40 spawn 0 ChinaPropagandaCenter 1 start0:0:350
95 tally 0 ChinaBarracks 1
100 shiftupgrade 0 ChinaPropagandaCenter Upgrade_Nationalism
110 tally 0 ChinaBarracks 1
1600 produce 0 ChinaBarracks ChinaInfantryRedguard 5''')
plan('kilit', 'FactionChina', 'FactionAmerica', 240, ['KOSTUR 3000 0', 'objects 0'], '95-110 farki 3750; bes parti Red Guard cikar')
C = [('bmp_bm', 'Slth_GLATankBMP1', 'ChinaTankBattleMaster'), ('bmp_scorpion', 'Slth_GLATankBMP1', 'GLATankScorpion'), ('paladin_abrams', 'AmericaTankPaladin', 'AmericaTankCrusader'), ('abrams_bm', 'AmericaTankCrusader', 'ChinaTankBattleMaster'), ('ave_mig', 'AmericaTankAvenger', 'ChinaJetMIG'),
 ('m60t_bm', 'TurkiyeTankMBT', 'ChinaTankBattleMaster'), ('korkut_mig', 'TurkiyeVehicleAirDefense', 'ChinaJetMIG'), ('dragon_abrams', 'ChinaTankDragon', 'AmericaTankCrusader'), ('humvee_technical', 'AmericaVehicleHumvee', 'GLAVehicleTechnical'), ('m60t_scorpion', 'TurkiyeTankMBT', 'GLATankScorpion')]
OLC = {'bmp_bm': '; onceki OLCUM (4 e 3): BMP kazandi, model yanilmisti', 'bmp_scorpion': '; onceki OLCUM (4 e 4): BMP kazandi', 'paladin_abrams': '; onceki OLCUM (4 e 4): Paladin kazandi, model yanilmisti', 'ave_mig': '; onceki OLCUM (2 ye 4): Avenger oldu, para esit degildi'}
for ad, a, b in C:
    if a.lower() not in D.things or b.lower() not in D.things: print('atlandi', ad); continue
    fa, fb = fiy(a), fiy(b); n, k = min(((n, k) for n in range(2, 9) for k in range(2, 10)), key=lambda x: (abs(x[0] * fa / (x[1] * fb) - 1) > .04, abs(x[0] * fa + x[1] * fb - 9000)))
    R = [duello(a, n, b, k, dagit=g)[:2] for g in (1, 2, 4)]; ga = sum(x > y for x, y in R); bek = f'{a if ga > 1 else b} kazanir' + (', ucunde de' if ga in (0, 3) else ' (model kararsiz)') + '; model kalanlari ' + ', '.join(f'{x}-{y}' for x, y in R) + '. MODEL TAHMINI' + OLC.get(ad, '')
    yaz('d_' + ad, f'# Esit para: {n} x {a} ({n * fa:g}) / {k} x {b} ({k * fb:g}). {bek}\n30 spawn 0 {a} {n} 960 825 45\n30 spawn 1 {b} {k} 1300 1170 35\n' + ''.join(f'{q} attack 0 {a} 1 {b}\n{q} attack 1 {b} 0 {a}\n' for q in range(60, 1900, 120)) + ''.join(f'{q} tally 0 {a}\n{q} tally 1 {b}\n' for q in (150, 300, 600, 1100, 1950)))
    plan('d_' + ad, 'FactionAmerica', 'FactionChina', 200, ['KOSTUR 2000 0'], bek, '1 2 small -seed 1', para=20000)
yaz('yz', '# Bilgisayar maci: iki ordunun canli degeri (worth) ve parasi.\n' + ''.join(f'{k} tally {y} *\n' for k in (3000, 6000, 9000, 12000, 14900) for y in (0, 1)))
for ad, a, b, sd in (('yz_abd_cin', 'America', 'China', 7), ('yz_lazer_tank', 'AmericaLaserGeneral', 'ChinaTankGeneral', 21), ('yz_super_toksin', 'AmericaSuperWeaponGeneral', 'GLAToxinGeneral', 7), ('yz_hava_piyade', 'AmericaAirForceGeneral', 'ChinaInfantryGeneral', 21), ('yz_tr_nukleer', 'Turkiye', 'ChinaNukeGeneral', 7), ('yz_gizli_yikim', 'GLAStealthGeneral', 'GLADemolitionGeneral', 21)):
    plan(ad, 'Faction' + a, 'Faction' + b, 1100, ['KOSTUR 9000 3000', 'objects 0', 'objects 1', 'KOSTUR 6000 3000', 'objects 0', 'objects 1'], 'cokme ve uyusmazlik yok; iki taraf da birim uretir. Tek mac denge kaniti degildir', f'7 2 -seed {sd}', '-observer ', 'yz', 10000)
assert len(P) <= 20; json.dump({'no': 0, 'oncesi': ['paket', 'senaryo'], 'testler': P}, open(T + '/plan-denge.json', 'w'), indent=1, ensure_ascii=False); print(len(P), 'test'); [print(x['ad'], '|', x['beklenen']) for x in P]
