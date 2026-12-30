#!/usr/bin/env python3
"""NW/unite/ceviri metinleri, taarruz katmani (ortak.str Ingilizce, turkce.str Turkce): python3 metin.py <NW/unite>. Lisans: GPL-3.0-or-later.
   Var olan etiket yerinde degisir, yeni etiket sona eklenir; yeniden calistirmak sonucu degistirmez. kaynak/ucak/metin.py'den SONRA calisir."""
import re,sys
K=sys.argv[1];N=' \\n \\n '
S=[
# ---- santraller
('OBJECT:NWKomur','Coal Power Plant','Kömür Santrali'),('OBJECT:NWGaz','Natural Gas Power Plant','Doğal Gaz Santrali'),
('CONTROLBAR:ConstructNWKomur','Coal Power Pla&nt','Kömür Santral&i'),('CONTROLBAR:ConstructNWGaz','Natural Gas Power Pla&nt','Doğal Gaz Santral&i'),
('CONTROLBAR:ToolTipConstructNWKomur','Provides power to USA bases'+N+'Power provided: 4','ABD üslerine enerji sağlar'+N+'Sağlanan Enerji: 4'),
('CONTROLBAR:ToolTipConstructNWKomurLazer','Provides power to USA bases'+N+'Power provided: 7','ABD üslerine enerji sağlar'+N+'Sağlanan Enerji: 7'),
('CONTROLBAR:ToolTipConstructNWGaz','Provides power to USA bases'+N+'Power provided: 5','ABD üslerine enerji sağlar'+N+'Sağlanan Enerji: 5'),
('UPGRADE:NWConverters','Better Converters','Daha İyi Dönüştürücüler'),('CONTROLBAR:UpgradeNWConverters','Better C&onverters','Daha İyi Dön&üştürücüler'),
('CONTROLBAR:ToolTipUpgradeNWConverters','This plant provides about 25 percent more power: 4 to 5, 5 to 6, 7 to 9 \\n Cost: the plant loses 10 percent of its health','Bu santral yaklaşık yüzde 25 fazla enerji sağlar: 4 yerine 5, 5 yerine 6, 7 yerine 9 \\n Bedeli: santralin canı yüzde 10 azalır'),
('SCRIPT:TrainingPower',"You have freed a USA Power Plant. Power plants supply power to American and Chinese bases. Your power bar shows how much power your base has. If your base runs low on power, base defenses may shut down and your radar goes offline",'Bir ABD Kömür Santralini kurtardınız. Santraller, Amerikan ve Çin kuvvetlerinin üslerine enerji sağlamak için kullanılır. Enerji çubuğunuz üssünüzün ne kadar enerjisi olduğunu gösterir. Üssünüzün enerjisi azalırsa üs savunmaları devre dışı kalabilir ve radarınız kapanır'),
('HELP:AdvancedRods-01','TIP: \\n The Natural Gas Power Plant provides more power than the Coal Power Plant','İPUCU: \\n Doğal Gaz Santrali, Kömür Santralinden daha fazla enerji sağlar'),
('ACADEMY:RanOutOfPower','The GLA needs no power, but China and the USA eat it like candy. A general who wants a strong base must spend money on plenty of power to keep the war machine turning. Build Coal or Natural Gas Power Plants, or Nuclear Reactors. Low power can mean low performance',"GLA'nın enerjiye ihtiyacı yoktur ama Çin ve ABD enerjiyi çerez gibi tüketir. Bir üssü güçlü tutmak isteyen general, savaş makinesini döndürecek bol enerjiye para harcamalıdır. Kömür ya da Doğal Gaz Santrali, Çin'de Nükleer Reaktör inşa edin. Düşük enerji düşük başarı demek olabilir"),
('GUI:BioFeatures_Pos3','SR-72 hypersonic bomber \\n EMP Patriot System \\n Natural Gas Power Plants \\n Cheaper Particle Cannons \\n More expensive vehicles \\n No tanks','SR-72 hipersonik bombardıman uçağı \\n EMP Patriot Sistemi \\n Doğal Gaz Santralleri \\n Parçacık Topları daha ucuz \\n Araçlar daha pahalı \\n Tank yok'),
('GUI:BioFeatures_Pos5','Laser Tank \\n Laser Defense Turret \\n Cheaper Avengers \\n More productive Coal Power Plants \\n No Tomahawk Missile Launcher',"Lazer Tankı \\n Lazer Savunma Kulesi \\n Avenger'lar daha ucuz \\n Daha verimli Kömür Santralleri \\n Tomahawk Füze Rampası yok"),
# ---- dronlar
('OBJECT:BattleDrone','Repair Drone','Repair Drone'),('UPGRADE:BattleDrone','Repair Drone','Tamir Dronu'),('CONTROLBAR:ConstructAmericaVehicleBattleDrone','Repair Dr&one','Tam&ir Dronu'),
('CONTROLBAR:ToolTipUSABuildBattleDrone','Stays with its vehicle and repairs it. Unarmed \\n A vehicle carries one drone at a time','Bağlı olduğu aracın yanından ayrılmaz ve onu tamir eder. Silahı yoktur \\n Bir araç aynı anda tek dron taşır'),
('OBJECT:NWQuadDrone','Quad Gun Drone','Quad Gun Drone'),('UPGRADE:NWQuadDrone','Quad Gun Drone','Silahlı Dron'),('CONTROLBAR:ConstructNWQuadDrone','&Quad Gun Drone','Silahlı D&ron'),
('CONTROLBAR:ToolTipConstructNWQuadDrone','Four-rotor drone with a small machine gun; flies ahead to the target its vehicle attacks. Does not repair \\n A vehicle carries one drone at a time'+N+'Strong vs: infantry \\n Weak vs: tanks, missile infantry','Küçük makineli tüfekli, dört pervaneli dron; aracın saldırdığı hedefin üstüne gider. Tamir etmez \\n Bir araç aynı anda tek dron taşır'+N+'Güçlü: piyade \\n Zayıf: tanklar, füzeli piyade'),
('SCRIPT:TrainingAbilities','Some units have special abilities. Select a unit to see which ones it has. Left click an ability to use it. The USA Abrams tank, for example, can build a Repair Drone. Repair Drones are small robot helpers that repair Abrams tanks damaged by enemy fire','Bazı birliklerin özel yetenekleri vardır. Bir birliğin hangi özel güçlere sahip olduğunu görmek için onu seçin. Gücü etkinleştirmek için üzerine sol tıklayın. ABD Abrams tankı örneğinde her tank bir Tamir Dronu üretebilir. Tamir Dronları, düşman ateşiyle hasar gören Abrams tanklarını tamir eden küçük robot yardımcılardır'),
# ---- bombardiman ussu
('OBJECT:NWBomberAirfield','Bomber Airfield','Bombardıman Üssü'),('CONTROLBAR:ConstructNWBomberAirfield','&Bomber Airfield','&Bombardıman Üssü'),
('CONTROLBAR:ToolTipConstructNWBomberAirfield','One wide runway and two large hangars. Builds the B-1 Lancer and the B-52 \\n Requires the Strategy Center'+N+'Power used: 2','Tek geniş pist ve iki büyük hangar. B-1 Lancer ve B-52 üretir \\n Strateji Merkezi gerektirir'+N+'Harcanan Enerji: 2'),
('OBJECT:NWB1','B-1 Lancer','B-1 Lancer'),('OBJECT:NWB52','B-52 Stratofortress','B-52 Stratofortress'),('CONTROLBAR:ConstructNWB1','B-1 &Lancer','B-1 &Lancer'),('CONTROLBAR:ConstructNWB52','B-&52 Stratofortress','B-&52 Stratofortress'),
('CONTROLBAR:ToolTipConstructNWB1','Fast carpet bomber. Drops 12 bombs in a line in one pass, then returns to rearm \\n The only upgrade it takes is Countermeasures'+N+'Strong vs: structures, vehicles \\n Weak vs: fighters, anti-air units','Hızlı bombardıman uçağı. Tek geçişte hat boyunca 12 bomba bırakır, sonra ikmale döner \\n Yalnız Karşı Tedbirler yükseltmesini alır'+N+'Güçlü: binalar, araçlar \\n Zayıf: avcı uçakları, uçaksavar birlikleri'),
('CONTROLBAR:ToolTipConstructNWB52','Slow, sturdy carpet bomber. Drops 24 bombs in a wide line in one pass, then returns to rearm \\n The only upgrade it takes is Countermeasures'+N+'Strong vs: structures, vehicles \\n Weak vs: fighters, anti-air units','Yavaş ve sağlam bombardıman uçağı. Tek geçişte geniş bir hatta 24 bomba bırakır, sonra ikmale döner \\n Yalnız Karşı Tedbirler yükseltmesini alır'+N+'Güçlü: binalar, araçlar \\n Zayıf: avcı uçakları, uçaksavar birlikleri'),
('CONTROLBAR:NWCarpetBomb','&Carpet Bombing','&Halı Bombardımanı'),
('CONTROLBAR:ToolTipNWCarpetBomb','Drops every bomb along the flight path, centered on the chosen point \\n Friendly units under the line are hit too','Bütün bombaları, seçilen nokta ortada kalacak biçimde uçuş hattı boyunca bırakır \\n Hattın altındaki dost birlikler de zarar görür'),
# ---- SR-72
('OBJECT:NWSr72','SR-72','SR-72'),('OBJECT:SupW_Aurora','SR-72','SR-72'),('CONTROLBAR:ConstructNWSr72','S&R-72','S&R-72'),('CONTROLBAR:ConstructAmericaJetFuelAirAurora','S&R-72','S&R-72'),
('CONTROLBAR:ToolTipSuperweaponTalent7A','SR-72s gain 25 percent more health and leave the Airfield as veterans.',"SR-72'lerin canı yüzde 25 artar ve Hava Üssünden tecrübeli çıkarlar."),('SCIENCE:SuperweaponTalent7AShort','SR-72 +25% HP, Veteran','SR-72 yüzde 25 can, tecrübeli'),
('HELP:AuroraAlpha-01','TIP: \\n The SR-72 carries a small \\n but devastating Fuel-Air Bomb','İPUCU: \\n SR-72 küçük ama yıkıcı \\n bir Yakıt-Hava Bombası taşır'),
]
I=("Unlocks at the 4th general's star, spends no points. Requires the Strategy Center \\n Drops a small Fuel-Air Bomb. 15 percent faster than the SR-71. Cannot be hit during its hypersonic attack; slows down after it"+N+'Strong vs: structures \\n Weak vs: fighters, anti-air units',
 "4. general yıldızında açılır, puan harcatmaz. Strateji Merkezi gerektirir \\n Küçük bir Yakıt-Hava Bombası atar. SR-71'den yüzde 15 hızlıdır. Hipersonik saldırı sırasında vurulamaz, saldırıdan sonra yavaşlar"+N+'Güçlü: binalar \\n Zayıf: avcı uçakları, uçaksavar birlikleri')
S+=[(e,)+I for e in('CONTROLBAR:ToolTipConstructNWSr72','CONTROLBAR:ToolTipUSABuildFuelAirAurora')]
SIL=('OBJECT:NWSr71Alpha','CONTROLBAR:ConstructNWSr71Alpha','CONTROLBAR:ToolTipConstructNWSr71Alpha')   # SR-71 Alpha kalkti
for f,i in(('ortak.str',1),('turkce.str',2)):
    p=f'{K}/ceviri/{f}';t=open(p,encoding='utf8').read();y=[];blok=lambda e:re.compile(r'(?m)^'+re.escape(e)+r'\n(?:.*\n)*?END\n\n?')
    for e in SIL:t=blok(e).sub('',t)
    for x in S:
        assert x[1].count('&')==x[2].count('&')<=1 and x[1].count('\\n')==x[2].count('\\n') and '%' not in x[1]+x[2],x[0]
        d=f'{x[0]}\n"{x[i]}"\nEND\n\n';r=blok(x[0])
        if r.search(t):t=r.sub(lambda m:d,t,count=1)
        else:y.append(d)
    open(p,'w',encoding='utf8',newline='').write((t.rstrip('\n')+'\n\n'+''.join(y)).rstrip('\n')+'\n')
print(len(S),'etiket')
