#!/usr/bin/env python3
"""NW/unite/ceviri metinleri (ortak.str Ingilizce, turkce.str Turkce): python3 metin.py <NW/unite>. Lisans: GPL-3.0-or-later.
   Var olan etiket yerinde degisir, yeni etiket sona eklenir; yeniden calistirmak sonucu degistirmez."""
import re,sys
K=sys.argv[1]
N=' \\n \\n '
S=[
# ---- Abrams
('OBJECT:Crusader','Abrams','Abrams'),('CONTROLBAR:ConstructAmericaTankCrusader','Ab&rams','Ab&rams'),
('CONTROLBAR:ToolTipUSATalent7A','Abrams tanks take a fifth more damage before they die, 420 to 516, and Paladins 320 to 384.',"Abrams'ların canı beşte bir artar, 420'den 516'ya. Paladin'lerinki 320'den 384'e."),
('SCIENCE:USATalent7AShort','Abrams, Paladins tougher','Abrams, Paladin sağlam'),
('SCRIPT:TrainingUnits','Your new War Factory can build vehicles such as the Abrams tank. Left click the Abrams button to order one. Left click it several times to build more than one','Yeni Savaş Fabrikanızda Abrams tankı gibi araçlar üretilebilir. Üretim emri vermek için bir Abrams tankına sol tıklayın. Birden fazla tank üretmek için birkaç kez sol tıklayabilirsiniz'),
('SCRIPT:TrainingAbilities','Some units have special abilities. Select a unit to see which ones it has. Left click an ability to use it. The USA Abrams tank, for example, can build a Battle Drone. Battle Drones are small robot helpers that engage the enemy on their own and repair Abrams tanks damaged by enemy fire','Bazı birliklerin özel yetenekleri vardır. Bir birliğin hangi özel güçlere sahip olduğunu görmek için onu seçin. Gücü etkinleştirmek için üzerine sol tıklayın. ABD Abrams tankı örneğinde her tank bir Savaş Dronu üretebilir. Savaş Dronları, düşmanla kendiliğinden çatışan ve düşman ateşiyle hasar gören Abrams tanklarını tamir eden küçük robot yardımcılardır'),
# ---- SR-71
('OBJECT:NWSr71','SR-71 Blackbird','SR-71 Blackbird'),('OBJECT:NWSr71Alpha','SR-71 Blackbird Alpha','SR-71 Blackbird Alpha'),('OBJECT:Aurora','SR-71 Blackbird','SR-71 Blackbird'),('OBJECT:AirF_Aurora','SR-71 Blackbird','SR-71 Blackbird'),('OBJECT:SupW_Aurora','SR-71 Blackbird Alpha','SR-71 Blackbird Alpha'),
('CONTROLBAR:ConstructNWSr71','SR-71 &Blackbird','SR-71 &Blackbird'),('CONTROLBAR:ConstructNWSr71Alpha','SR-71 &Blackbird Alpha','SR-71 &Blackbird Alpha'),
('CONTROLBAR:ToolTipConstructNWSr71',"Unlocks at the 4th general's star, spends no points. Requires the Strategy Center \\n Cannot be hit during its supersonic attack; slows by half after it"+N+'Strong vs: structures \\n Weak vs: fighters, anti-air units','4. general yıldızında açılır, puan harcatmaz. Strateji Merkezi gerektirir \\n Süpersonik saldırı sırasında vurulamaz, saldırıdan sonra hızı yarıya düşer'+N+'Güçlü: binalar \\n Zayıf: avcı uçakları, uçaksavar birlikleri'),
('CONTROLBAR:ToolTipConstructNWSr71Alpha',"Unlocks at the 4th general's star, spends no points. Requires the Strategy Center \\n Drops a small Fuel-Air Bomb. Cannot be hit during its supersonic attack; slows by half after it"+N+'Strong vs: structures \\n Weak vs: fighters, anti-air units','4. general yıldızında açılır, puan harcatmaz. Strateji Merkezi gerektirir \\n Küçük bir Yakıt-Hava Bombası atar. Süpersonik saldırı sırasında vurulamaz, saldırıdan sonra hızı yarıya düşer'+N+'Güçlü: binalar \\n Zayıf: avcı uçakları, uçaksavar birlikleri'),
('HELP:AuroraAlpha-01','TIP: \\n The SR-71 Blackbird Alpha carries a small \\n but devastating Fuel-Air Bomb','İPUCU: \\n SR-71 Blackbird Alpha küçük ama yıkıcı \\n bir Yakıt-Hava Bombası taşır'),
('CONTROLBAR:ToolTipSuperweaponTalent7A','SR-71 Blackbird Alphas take a quarter more damage before they go down, 80 to 100.',"SR-71 Blackbird Alpha'ların canı dörtte bir artar, 80'den 100'e."),
('SCIENCE:SuperweaponTalent7AShort','SR-71 Alphas tougher','SR-71 Alpha daha sağlam'),
*[(e,'SR-71 &Blackbird','SR-71 &Blackbird') for e in('CONTROLBAR:ConstructAmericaJetAurora',)],
# ---- F-22
('OBJECT:NWF22','F-22 Raptor','F-22 Raptor'),('OBJECT:KingRaptor','F-22 Raptor','F-22 Raptor'),('CONTROLBAR:ConstructNWF22','F-22 Ra&ptor','F-22 Ra&ptor'),('CONTROLBAR:ConstructAmericaJetKingRaptor','F-22 Ra&ptor','F-22 Ra&ptor'),
('CONTROLBAR:ToolTipConstructNWF22','Fires six missiles at ground and air targets. Detects stealth units'+N+'Strong vs: aircraft, tanks, light vehicles \\n Weak vs: missile infantry, anti-air defenses','Kara ve hava hedeflerine altı füze atar. Gizli birlikleri tespit eder'+N+'Güçlü: hava araçları, tanklar, hafif araçlar \\n Zayıf: füzeli piyade, uçaksavar savunmaları'),
('HELP:KingRaptor-01','TIP: \\n The F-22 Raptor carries extra missiles and has heavier armor','İPUCU: \\n F-22 Raptor fazladan füze taşır ve daha fazla zırha sahiptir'),
('SCIENCE:AirForceTalent7B','F-22 Raptor Armour','F-22 Raptor Zırhı'),('CONTROLBAR:ToolTipAirForceTalent7B','F-22 Raptors gain 20 percent more health and Blackbirds 30 percent.',"F-22 Raptor'ların canı yüzde 20, Blackbird'lerinki yüzde 30 artar."),
('CONTROLBAR:ToolTipAirForceTalent10A','F-22 Raptors and Comanches leave the Airfield as Elite units.',"F-22 Raptor ve Comanche'lar Hava Üssünden Elit olarak çıkar."),('SCIENCE:AirForceTalent7BShort','F-22 Raptor +20%, Blackbird +30% HP',"F-22 Raptor yüzde 20, Blackbird yüzde 30 can"),('SCIENCE:AirForceTalent10AShort','F-22s start veteran','F-22 Raptor ve Comanche Elit doğar'),
('CONTROLBAR:AirF_ToolTipUSABuildStealthFighter','Stealthed while moving'+N+'Strong vs: enemy base defenses \\n Weak vs: enemy fighters','Hareket hâlindeyken gizlidir'+N+'Güçlü: düşman üs savunmaları \\n Zayıf: düşman avcı uçakları'),
('GUI:BioFeatures_Pos0','F-22 Raptors \\n Combat Chinooks \\n Laser-guided Tomahawk strikes \\n M551 Sheridan light tank \\n Stealth Comanche upgrade \\n Cheaper aircraft \\n Spectre Gunship at a lower rank \\n Starts with the Stealth Fighter',"F-22 Raptor'lar \\n Muharebe Chinook'ları \\n Lazer işaretli Tomahawk atışı \\n M551 Sheridan hafif tankı \\n Hayalet Comanche geliştirmesi \\n Ucuzlatılmış hava araçları \\n Daha düşük rütbede Spectre Savaş Uçağı \\n Hayalet Avcı ile başlar"),
('GUI:BioFeatures_Pos3','SR-71 Blackbird Alpha \\n EMP Patriot System \\n Advanced Control Rods \\n Cheaper Particle Cannons \\n More expensive vehicles \\n No tanks','SR-71 Blackbird Alpha \\n EMP Patriot Sistemi \\n Gelişmiş Çubuklar \\n Parçacık Topları daha ucuz \\n Araçlar daha pahalı \\n Tank yok'),
# ---- F-16 yakit tanklari
('UPGRADE:NWFuelTanks','New Fuel Tanks','Yeni Yakıt Tankları'),('CONTROLBAR:UpgradeNWFuelTanks','New F&uel Tanks','Yeni &Yakıt Tankları'),
('CONTROLBAR:ToolTipUpgradeNWFuelTanks','F-16s carry a quarter more missiles, 4 to 5 \\n Cost: F-16s fly 5 percent slower',"F-16'lar dörtte bir daha fazla füze taşır, 4 yerine 5 \\n Bedeli: F-16'lar yüzde 5 yavaşlar"),
# ---- Ucak Generali yukseltmeleri
('UPGRADE:NWAfterburner','Afterburner Engines','Afterburner Motorlar'),('CONTROLBAR:UpgradeNWAfterburner','&Afterburner Engines','Afterburner &Motorlar'),
('CONTROLBAR:ToolTipUpgradeNWAfterburner','F-22, Stealth Fighter and SR-71 fly 10 percent faster \\n Cost: they lose 10 percent of their health','F-22, Hayalet Avcı ve SR-71 yüzde 10 hızlanır \\n Bedeli: bu uçakların canı yüzde 10 azalır'),
('UPGRADE:NWRadarCoating','Radar-Absorbent Coating','Radara Görünmezlik Kaplaması'),('CONTROLBAR:UpgradeNWRadarCoating','Radar-Absorbent Coati&ng','Radara Görü&nmezlik Kaplaması'),
('CONTROLBAR:ToolTipUpgradeNWRadarCoating','F-22 Raptors do not show on enemy radar. They can still be seen and shot \\n Cost: F-22 Raptors lose 10 percent of their health',"F-22 Raptor'lar düşman radarında görünmez. Gözle görülür ve vurulabilirler \\n Bedeli: F-22 Raptor'ların canı yüzde 10 azalır"),
('UPGRADE:NWMoreFlares','More Decoy Flares','Daha Fazla Hedef Yanıltma Fişeği'),('CONTROLBAR:UpgradeNWMoreFlares','More Decoy Flare&s','Daha Fa&zla Hedef Yanıltma Fişeği'),
('CONTROLBAR:ToolTipUpgradeNWMoreFlares','Aircraft carry about 30 percent more decoy flares. Works with Countermeasures; aircraft in the air get them when they rearm \\n Cost: aircraft cost 3 percent more','Uçaklar yaklaşık yüzde 30 daha fazla hedef yanıltma fişeği taşır. Karşı Tedbirler ile işler; havadaki uçaklar ikmalde alır \\n Bedeli: hava araçları yüzde 3 pahalanır'),
('CONTROLBAR:ToolTipConstructNWComancheRadar','Fires missiles and a cannon. Rearms in the air \\n Does not show on enemy radar until Rocket Pods are fitted'+N+'Strong vs: tanks, light vehicles, infantry \\n Weak vs: missile infantry, anti-air defenses','Füze ve top ateşler. Havada yeniden silahlanır \\n Roket Kovanları takılana kadar düşman radarında görünmez'+N+'Güçlü: tanklar, hafif araçlar, piyade \\n Zayıf: füzeli piyade, uçaksavar savunmaları'),
('CONTROLBAR:ToolTipUpgradeNWRocketPodsRadar','Comanches can fire a rocket barrage \\n Cost: Comanches show on enemy radar again',"Comanche'ler roket yağdırır \\n Bedeli: Comanche'ler düşman radarında yeniden görünür"),
('OBJECT:NWSheridan','M551 Sheridan','M551 Sheridan'),('CONTROLBAR:ConstructNWSheridan','M551 Sherida&n','M551 Sherida&n'),
('CONTROLBAR:ToolTipConstructNWSheridan','Fast light tank. Tougher than the Humvee, lighter than the Abrams'+N+'Strong vs: light vehicles, structures \\n Weak vs: aircraft, tanks, missile infantry',"Hızlı, hafif tank. Humvee'den sağlam, Abrams'tan hafif"+N+'Güçlü: hafif araçlar, binalar \\n Zayıf: hava araçları, tanklar, füzeli piyade'),
('CONTROLBAR:NWLaserDesignate','&Laser Designate','&Lazerle İşaretle'),
('CONTROLBAR:ToolTipNWLaserDesignate','Paint an enemy structure with a laser for 5.5 seconds; a Tomahawk missile then comes in from off the map and hits the marked spot \\n Burton is visible while the laser is on. Ready again after 20 seconds','Düşman binasını 5,5 saniye lazerle işaretleyin; ardından harita dışından gelen bir Tomahawk füzesi işaretli noktayı vurur \\n Lazer açıkken Burton görünür. 20 saniye sonra yeniden hazır olur'),
# ---- Ates Mazgallari
('UPGRADE:NWFirePorts','Fire Ports','Ateş Mazgalları (Fire Ports)'),('CONTROLBAR:UpgradeNWFirePorts','Fire P&orts','Ateş Ma&zgalları (Fire Ports)'),
('CONTROLBAR:ToolTipUpgradeNWFirePorts','Infantry inside a Humvee can fire out of it \\n Cost: Humvees lose 10 percent of their health',"Humvee'nin içindeki piyade dışarı ateş edebilir \\n Bedeli: Humvee'lerin canı yüzde 10 azalır"),
('CONTROLBAR:ToolTipUSABuildHumvee','Transport. Infantry inside can fire out after the Fire Ports upgrade'+N+'Strong vs: infantry \\n Weak vs: tanks','Nakliye aracı. İçindeki piyade, Ateş Mazgalları yükseltmesinden sonra dışarı ateş edebilir'+N+'Güçlü: piyade \\n Zayıf: tanklar'),
]
for e,h in(('CONTROLBAR:ToolTipUSABuildAurora','NWSr71'),('CONTROLBAR:AirF_ToolTipUSABuildAurora','NWSr71'),('CONTROLBAR:ToolTipUSABuildHyersonicAurora','NWSr71'),('CONTROLBAR:ToolTipUSABuildFuelAirAurora','NWSr71Alpha'),('CONTROLBAR:ConstructAmericaJetFuelAirAurora','=')):
    S.append((e,)+(next(x[1:] for x in S if x[0]=='CONTROLBAR:ToolTipConstruct'+h) if h!='=' else ('SR-71 &Blackbird Alpha','SR-71 &Blackbird Alpha')))
# menude gecen adlar: iki dilde de oyunun (Reforged) kendi cumlesi, yalniz ad degisir
E_=('CONTROLBAR:AirF_TooltipUSAUpgradeLaserMissiles','F-22 Raptor and Stealth Fighter missiles do 12% more damage','F-22 Raptor ve Hayalet Avcı füzeleri yüzde 12 daha fazla hasar verir');S.append(E_)
DEGIS=(('TOOLTIP:ProRules','No Aurora,','No SR-71 Blackbird,','Aurora yok','SR-71 Blackbird yok'),('TOOLTIP:LegacySound','no Aurora sonic boom','no SR-71 sonic boom',"Aurora'nın ses patlaması","SR-71'in ses patlaması"))
KAY=sys.argv[2:]   # [Patch.str Generals.str]: verilirse DEGIS cumleleri buradan turetilir
def oku(p):
    return {m[1]:m[2].strip()[1:-1] for m in re.finditer(r'(?m)^([A-Za-z]+:\S+)\n((?:.*\n)*?)END',open(p,encoding='utf-8-sig').read().replace('\r',''))}
if KAY:
    P,G=oku(KAY[0]),oku(KAY[1])
    for e,a,b,c,d in DEGIS:
        if a in P[e]:assert c in G[e];S.append((e,P[e].replace(a,b),G[e].replace(c,d)))
for f,i in(('ortak.str',1),('turkce.str',2)):
    p=f'{K}/ceviri/{f}';t=open(p,encoding='utf8').read();y=[]
    for x in S:
        assert x[1].count('&')==x[2].count('&') and x[1].count('\\n')==x[2].count('\\n'),x[0]
        d=f'{x[0]}\n"{x[i]}"\nEND\n';r=re.compile(r'(?m)^'+re.escape(x[0])+r'\n(?:.*\n)*?END\n')
        if r.search(t):t=r.sub(lambda m:d,t,count=1)
        else:y.append(d)
    if y:t=t.rstrip('\n')+'\n\n'+'\n'.join(y)
    open(p,'w',encoding='utf8',newline='').write(t)
print(len(S),'etiket')
