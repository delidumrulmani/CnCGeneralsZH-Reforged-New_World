#!/usr/bin/env python3
"""v2-abd1 metinleri: python3 metin.py <NW/unite> <kurulu Run>. Lisans: GPL-3.0-or-later.
   Var olan etiket ortak.str/turkce.str icinde yerinde degisir; yeni etiket abd1-ortak.str/abd1-turkce.str'ye yazilir (baska katmanlarla cakismasin).
   Kural: model kodu (F-16, SR-71, B-52 ...) oyuncuya gorunmez; her gelistirme kazanci ve bedeliyle anlatilir."""
import re,sys
K,RUN=sys.argv[1:3];N=' \\n \\n ';B=' \\n Cost: ',' \\n Bedeli: '
GH=('Strong vs: structures \\n Weak vs: fighters, anti-air units','Güçlü: binalar \\n Zayıf: avcı uçakları, uçaksavar birlikleri')
JT=('Strong vs: tanks, structures, aircraft \\n Weak vs: missile infantry, anti-air defenses','Güçlü: tanklar, binalar, hava araçları \\n Zayıf: füzeli piyade, uçaksavar savunmaları')
S=[
# ---- jetler
('OBJECT:NWF16','Viper','Viper'),('CONTROLBAR:ConstructNWF16','&Viper','&Viper'),
('OBJECT:NWTomcat','Tomcat','Tomcat'),('CONTROLBAR:ConstructNWTomcat','&Tomcat','&Tomcat'),
('CONTROLBAR:ToolTipConstructNWTomcat','Interceptor with swept wings. Its four missiles have the longest range of all American fighters'+N+JT[0],'Kanatları geriye açılan önleme uçağı. Dört füzesi, Amerikan avcı uçakları içinde en uzun menzillisidir'+N+JT[1]),
('OBJECT:NWBlackWidow','BlackWidow','BlackWidow'),('CONTROLBAR:ConstructNWBlackWidow','&BlackWidow','&BlackWidow'),
('CONTROLBAR:ToolTipConstructNWBlackWidow','Heavy fighter that carries four missiles inside its body \\n Becomes stealthy with the Radar-Absorbent Coating'+N+JT[0],'Dört füzesini gövdesinin içinde taşıyan ağır avcı uçağı \\n Radar Emici Kaplama ile gizlenir'+N+JT[1]),
('OBJECT:NWHornet','Hornet','Hornet'),('CONTROLBAR:ConstructNWHornet','&Hornet','&Hornet'),
('CONTROLBAR:ToolTipConstructNWHornet','Four missiles at half the price of the Raptor \\n Its load and its health are 30 percent lower'+N+JT[0],"Raptor'un yarı fiyatına dört füze taşır \\n Buna karşılık yükü ve canı yüzde 30 azdır"+N+JT[1]),
('OBJECT:NWF22','Raptor','Raptor'),('OBJECT:KingRaptor','Raptor','Raptor'),('CONTROLBAR:ConstructNWF22','Ra&ptor','Ra&ptor'),('CONTROLBAR:ConstructAmericaJetKingRaptor','Ra&ptor','Ra&ptor'),
('CONTROLBAR:ToolTipConstructNWF22','Fires six missiles at ground and air targets and detects stealth units \\n Becomes stealthy with the Radar-Absorbent Coating'+N+'Strong vs: aircraft, tanks, light vehicles \\n Weak vs: missile infantry, anti-air defenses','Kara ve hava hedeflerine altı füze atar, gizli birlikleri görür \\n Radar Emici Kaplama ile kendisi de gizlenir'+N+'Güçlü: hava araçları, tanklar, hafif araçlar \\n Zayıf: füzeli piyade, uçaksavar savunmaları'),
('HELP:KingRaptor-01','TIP: \\n The Raptor carries extra missiles and has heavier armor','İPUCU: \\n Raptor fazladan füze taşır ve daha sağlamdır'),
('SCIENCE:AirForceTalent7B','Raptor Armour','Raptor Zırhı'),('CONTROLBAR:ToolTipAirForceTalent7B','Raptors gain 20 percent more health and Blackbirds 30 percent.',"Raptor'ların canı yüzde 20, Blackbird'lerinki yüzde 30 artar."),
('CONTROLBAR:ToolTipAirForceTalent10A','Raptors and Comanches leave the Airfield as Elite units.',"Raptor ve Comanche'lar Hava Üssünden Elit olarak çıkar."),('SCIENCE:AirForceTalent7BShort','Raptor +20%, Blackbird +30% HP',"Raptor yüzde 20, Blackbird yüzde 30 can"),('SCIENCE:AirForceTalent10AShort','Raptor, Comanche built Elite','Raptor ve Comanche Elit doğar'),
('CONTROLBAR:AirF_TooltipUSAUpgradeLaserMissiles','Raptor, Hornet and Stealth Fighter missiles do 12% more damage','Raptor, Hornet ve Hayalet Avcı füzeleri yüzde 12 daha fazla hasar verir'),
('CONTROLBAR:ToolTipUpgradeNWLaserMissiles','Fighter and Stealth Fighter missiles do 25% more damage','Avcı uçaklarının ve Hayalet Avcının füzeleri yüzde 25 daha fazla hasar verir'),
('CONTROLBAR:ToolTipUSATalent8B','Attack helicopters, fighters and Stealth Fighters gain 20 to 25 percent more health and repair themselves out of combat.','Saldırı helikopterleri, avcı uçakları ve Stealth Fighter yüzde 20-25 can kazanır ve çatışma dışında kendini tamir eder.'),('SCIENCE:USATalent8BShort','Aircraft +20-25% HP + self-repair','Uçaklar yüzde 20-25 can + kendi tamir'),
('OBJECT:NWCobra','Cobra','Cobra'),('CONTROLBAR:ConstructNWCobra','&Cobra','&Cobra'),('OBJECT:NWApache','Apache','Apache'),('CONTROLBAR:ConstructNWApache','Apa&che','Apa&che'),
# ---- Blackbird
*[(e,'Blackbird','Blackbird') for e in('OBJECT:NWSr71','OBJECT:Aurora','OBJECT:AirF_Aurora')],*[(e,'&Blackbird','&Blackbird') for e in('CONTROLBAR:ConstructNWSr71','CONTROLBAR:ConstructAmericaJetAurora')],
# ---- gelistirmeler
('CONTROLBAR:ToolTipUpgradeNWFirePorts','Infantry inside a Humvee can fire out of it'+B[0]+'Humvees drive 9 percent slower and cost 9 percent more',"Humvee'nin içindeki askerler dışarı ateş eder"+B[1]+"Humvee'ler yüzde 9 yavaşlar ve yüzde 9 pahalanır"),
('CONTROLBAR:ToolTipUpgradeNWFuelTanks','Viper, Tomcat and Hornet carry a quarter more missiles, 5 instead of 4'+B[0]+'they fly 9 percent slower and cost 9 percent more','Viper, Tomcat ve Hornet dörtte bir fazla füze taşır: 4 yerine 5'+B[1]+'bu uçaklar yüzde 9 yavaşlar ve yüzde 9 pahalanır'),
('UPGRADE:NWRadarCoating','Radar-Absorbent Coating','Radar Emici Kaplama'),('CONTROLBAR:UpgradeNWRadarCoating','Radar-Absorbent Coati&ng','Radar Emici Kapl&ama'),
('CONTROLBAR:ToolTipUpgradeNWRadarCoating','The bombers called in by general powers become stealthy; only detectors reveal them'+B[0]+'these bombers fly 9 percent slower','General güçleriyle gelen bombardıman uçakları gizlenir, onları ancak dedektörler görür'+B[1]+'bu uçaklar yüzde 9 yavaşlar'),
('CONTROLBAR:ToolTipUpgradeNWRadarCoatingRaptor','Raptors and the bombers called in by general powers become stealthy. Raptors show up while they fire'+B[0]+'these aircraft fly 9 percent slower and Raptors cost 9 percent more',"Raptor'lar ve general güçleriyle gelen bombardıman uçakları gizlenir. Raptor, ateş ederken görünür"+B[1]+"bu uçaklar yüzde 9 yavaşlar, Raptor'lar yüzde 9 pahalanır"),
('CONTROLBAR:ToolTipUpgradeNWRadarCoatingWidow','BlackWidows and the bombers called in by general powers become stealthy. BlackWidows show up while they fire'+B[0]+'these aircraft fly 9 percent slower and BlackWidows cost 9 percent more',"BlackWidow'lar ve general güçleriyle gelen bombardıman uçakları gizlenir. BlackWidow, ateş ederken görünür"+B[1]+"bu uçaklar yüzde 9 yavaşlar, BlackWidow'lar yüzde 9 pahalanır"),
('CONTROLBAR:ToolTipUpgradeNWMoreFlares','Aircraft carry about 30 percent more decoy flares. Needs Countermeasures; aircraft in the air get them when they rearm'+B[0]+'fighters, the Blackbird and the Comanche cost 9 percent more','Uçaklar yaklaşık yüzde 30 fazla hedef yanıltma fişeği taşır. Karşı Tedbirler ile işler; havadaki uçaklar ikmalde alır'+B[1]+"avcı uçakları, Blackbird ve Comanche yüzde 9 pahalanır"),
*[x for i,h,c in((1,5,3),(2,10,6),(3,15,9)) for x in((f'UPGRADE:NWEngines{i}',f'New-Generation Engines {i}',f'Yeni Nesil Motorlar {i}'),(f'CONTROLBAR:UpgradeNWEngines{i}',f'New-Generation &Engines {i}',f'Yeni Nesil &Motorlar {i}'),
 (f'CONTROLBAR:ToolTipUpgradeNWEngines{i}',f'Level {i} of 3. Fighters, the Blackbird and the Comanche fly {h} percent faster than at the start'+B[0]+f'they cost {c} percent more than at the start',f'3 kademenin {i}. kademesi. Avcı uçakları, Blackbird ve Comanche başlangıca göre yüzde {h} hızlanır'+B[1]+f'başlangıca göre yüzde {c} pahalanırlar'))],
('CONTROLBAR:ToolTipUpgradeNWConverters','Every power plant, standing or new, gives about 25 percent more power: 4 to 5, 7 to 9, natural gas 5 to 6'+B[0]+'new power plants cost 9 percent more','Var olan ve yeni bütün santraller yaklaşık yüzde 25 fazla enerji verir: 4 yerine 5, 7 yerine 9, doğal gazda 5 yerine 6'+B[1]+'yeni santraller yüzde 9 pahalanır'),
('CONTROLBAR:ToolTipConstructNWComancheRadar','Stealthy from the start; shows up while it attacks. Rearms in the air \\n Rocket Pods take its stealth away'+N+'Strong vs: tanks, light vehicles, infantry \\n Weak vs: missile infantry, anti-air defenses','Baştan beri gizlidir, saldırırken görünür. Havada yeniden silahlanır \\n Roket Kovanları gizliliğini kaldırır'+N+'Güçlü: tanklar, hafif araçlar, piyade \\n Zayıf: füzeli piyade, uçaksavar savunmaları'),
('CONTROLBAR:ToolTipUpgradeNWRocketPodsRadar','Comanches get outer pods and can fire a rocket barrage along with their missiles'+B[0]+'they lose their stealth and fly 9 percent slower',"Comanche'lere dış kovan takılır; füzelerinin yanında roket yağdırırlar"+B[1]+"gizlilikleri kalkar ve yüzde 9 yavaşlarlar"),
('CONTROLBAR:ToolTipUpgradeNWAfterburner','Fighters, the Stealth Fighter and the Blackbird fly 10 percent faster'+B[0]+'they lose 10 percent of their health','Avcı uçakları, Hayalet Avcı ve Blackbird yüzde 10 hızlanır'+B[1]+'bu uçakların canı yüzde 10 azalır'),
('OBJECT:B52','Bomber','Bombardıman Uçağı'),
# ---- dronlar
('OBJECT:NWQuadDrone','Avcı','Avcı'),('UPGRADE:NWQuadDrone','Avcı','Avcı'),('CONTROLBAR:ConstructNWQuadDrone','&Avcı','A&vcı'),
('CONTROLBAR:ToolTipConstructNWQuadDrone','Four-rotor drone with a machine gun; attacks what its vehicle attacks. Costs 15 percent more than the Repair Drone and does not repair \\n A vehicle carries one drone at a time'+N+'Strong vs: infantry \\n Weak vs: tanks, missile infantry','Makineli tüfekli, dört pervaneli dron; aracının saldırdığı hedefe saldırır. Tamir Dronundan yüzde 15 pahalıdır ve tamir etmez \\n Bir araç aynı anda tek dron taşır'+N+'Güçlü: piyade \\n Zayıf: tanklar, füzeli piyade'),
# ---- Sihhiye, Hercules
('CONTROLBAR:ToolTipUSABuildMedic','Heals infantry around it and inside it. Cleans up toxins and radiation \\n Does not repair vehicles; the Hercules does that'+N+'Unarmed','Çevresindeki ve içindeki askerleri iyileştirir. Zehri ve radyasyonu temizler \\n Araç tamir etmez, o iş Hercules\'indir'+N+'Silahsız'),
('OBJECT:NWHercules','Hercules','Hercules'),('CONTROLBAR:ConstructNWHercules','&Hercules','&Hercules'),
('CONTROLBAR:ToolTipConstructNWHercules','Armored recovery vehicle. Stops, raises its crane and repairs every ground vehicle around it \\n Cannot repair on the move; does not heal infantry. Carries three soldiers'+N+'Unarmed','Zırhlı kurtarma aracı. Durup vincini kaldırır ve çevresindeki bütün kara araçlarını tamir eder \\n Yürürken tamir edemez, asker iyileştirmez. Üç asker taşır'+N+'Silahsız'),
('CONTROLBAR:NWFieldRepair','&Field Repair','Saha &Tamiri'),
('CONTROLBAR:ToolTipNWFieldRepair','Stops here, sets up in 2 seconds and repairs ground vehicles around it until it is ordered to move \\n Needs 2 seconds to pack up before it can drive','Olduğu yerde durur, 2 saniyede açılır ve yeni emir alana kadar çevresindeki kara araçlarını tamir eder \\n Yola çıkmadan önce 2 saniyede toplanır'),
# ---- Paladin, Avenger, Sheridan
('CONTROLBAR:ToolTipUSATalent7A','Abrams tanks take a fifth more damage before they die, 420 to 516, and Paladins 500 to 600.',"Abrams'ların canı beşte bir artar, 420'den 516'ya. Paladin'lerinki 500'den 600'e."),
('CONTROLBAR:ToolTipConstructNWAvenger','Fires eight small missiles at aircraft and helicopters and shoots down incoming missiles. Cannot attack ground units'+N+'Strong vs: aircraft, missiles \\n Weak vs: vehicles, infantry','Uçak ve helikopterlere sekiz küçük füze atar, gelen füzeleri de havada vurur. Yere ateş edemez'+N+'Güçlü: hava araçları, füzeler \\n Zayıf: araçlar, piyade'),
('OBJECT:NWSheridan','Sheridan','Sheridan'),('CONTROLBAR:ConstructNWSheridan','Sherida&n','Sherida&n'),
('CONTROLBAR:ToolTipNWLaserDesignate','Paint an enemy structure with a laser for 5.5 seconds; two Tomahawk missiles then come in from off the map and hit the marked spot \\n Burton is visible while the laser is on. Ready again after 20 seconds','Düşman binasını 5,5 saniye lazerle işaretleyin; ardından harita dışından gelen iki Tomahawk füzesi işaretli noktayı vurur \\n Lazer açıkken Burton görünür. 20 saniye sonra yeniden hazır olur'),
# ---- Buyuk Havalimani
('OBJECT:NWBomberAirfield','Large Airfield','Büyük Havalimanı'),('CONTROLBAR:ConstructNWBomberAirfield','&Large Airfield','&Büyük Havalimanı'),
('CONTROLBAR:ToolTipConstructNWBomberAirfield','One wide runway and two large hangars. Builds only the Lancer and the Fortress \\n Requires the Strategy Center'+N+'Power used: 1','Tek geniş pist ve iki büyük hangar. Yalnız Lancer ve Fortress üretir \\n Strateji Merkezi gerektirir'+N+'Harcanan Enerji: 1'),
('OBJECT:NWB1','Lancer','Lancer'),('OBJECT:NWB52','Fortress','Fortress'),('CONTROLBAR:ConstructNWB1','&Lancer','&Lancer'),('CONTROLBAR:ConstructNWB52','&Fortress','&Fortress'),
('CONTROLBAR:ToolTipConstructNWB1','Fast carpet bomber. Drops 12 bombs in a line in one pass, then returns to rearm \\n The only upgrade it takes is Countermeasures. You can own 4 Lancers and Fortresses in all'+N+'Strong vs: structures, vehicles \\n Weak vs: fighters, anti-air units','Hızlı bombardıman uçağı. Tek geçişte hat boyunca 12 bomba bırakır, sonra ikmale döner \\n Yalnız Karşı Tedbirler geliştirmesini alır. Lancer ve Fortress toplamı en çok 4 olabilir'+N+'Güçlü: binalar, araçlar \\n Zayıf: avcı uçakları, uçaksavar birlikleri'),
('CONTROLBAR:ToolTipConstructNWB52','Slow, sturdy carpet bomber. Drops 24 bombs in a wide line in one pass, then returns to rearm \\n The only upgrade it takes is Countermeasures. You can own 4 Lancers and Fortresses in all'+N+'Strong vs: structures, vehicles \\n Weak vs: fighters, anti-air units','Yavaş ve sağlam bombardıman uçağı. Tek geçişte geniş bir hatta 24 bomba bırakır, sonra ikmale döner \\n Yalnız Karşı Tedbirler geliştirmesini alır. Lancer ve Fortress toplamı en çok 4 olabilir'+N+'Güçlü: binalar, araçlar \\n Zayıf: avcı uçakları, uçaksavar birlikleri'),
('GUI:BioFeatures_Pos0','Raptor and Hornet fighters \\n Stealthy Comanches \\n Lancer and Fortress bombers \\n Laser-guided Tomahawk strikes \\n Sheridan light tank \\n New-Generation Engines \\n Spectre Gunship at a lower rank \\n Starts with the Stealth Fighter',"Raptor ve Hornet avcı uçakları \\n Baştan gizli Comanche'ler \\n Lancer ve Fortress bombardıman uçakları \\n Lazer işaretli Tomahawk atışı \\n Sheridan hafif tankı \\n Yeni Nesil Motorlar \\n Daha düşük rütbede Spectre Savaş Uçağı \\n Hayalet Avcı ile başlar"),
]
def oku(p):return {m[1]:m[2].strip()[1:-1] for m in re.finditer(r'(?m)^([A-Za-z_]+:\S+)\n((?:.*\n)*?)END',open(p,encoding='utf-8-sig').read().replace('\r',''))}
PA,GE=oku(RUN+'/Data/Patch.str'),oku(RUN+'/Data/Turkish/Generals.str')
# kodu yalniz adda gecen uzun cumleler: gorunen metin kurulu halden alinir, kod silinir
for e in('TOOLTIP:LegacySound','TOOLTIP:ProRules','CONTROLBAR:ToolTipConstructNWSr72','CONTROLBAR:ToolTipUSABuildFuelAirAurora'):
    f=lambda s:s.replace('SR-71 Blackbird','Blackbird').replace("SR-71'in","Blackbird'ün").replace("SR-71'den","Blackbird'den").replace('SR-71','Blackbird')
    S.append((e,f(PA[e]),f(GE[e])))
KOD=re.compile(r'\b(SR-71|YF-?\d|F-?\d\d|F/A|M551|M88|M1128|B-?1\b|B-?52|AH-\d|M109)')
ad=[x[0] for x in S];assert len(ad)==len(set(ad)),[x for x in ad if ad.count(x)>1]
for e,a,b in S:
    assert a.count('&')==b.count('&')<=(1 if e.startswith('CONTROLBAR:') else 99) and a.count('\\n')==b.count('\\n') and not KOD.search(a+b),e
    if e not in('CONTROLBAR:AirF_TooltipUSAUpgradeLaserMissiles','CONTROLBAR:ToolTipUpgradeNWLaserMissiles'):assert '%' not in a+b or e in PA,e
for f,i in(('ortak',1),('turkce',2)):
    p=f'{K}/ceviri/{f}.str';t=open(p,encoding='utf8',newline='').read();sat=t.replace('\r\n','\n');assert t==sat;y=['// v2-abd1: kaynak/abd1/metin.py uretti\n']
    for x in S:
        d=f'{x[0]}\n"{x[i]}"\nEND\n';r=re.compile(r'(?m)^'+re.escape(x[0])+r'\n(?:.*\n)*?END\n')
        if r.search(t):t=r.sub(lambda m:d,t,count=1)
        else:y.append(d)
    open(p,'w',encoding='utf8',newline='').write(t);open(f'{K}/ceviri/abd1-{f}.str','w',encoding='utf8',newline='').write('\n'.join(y))
print(len(S),'etiket')
