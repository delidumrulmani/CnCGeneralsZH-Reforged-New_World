# etiket: (Ingilizce, Turkce). Birim adi iki dilde ayni; bina, yetenek, yukseltme Turkce. '&' kisayol, iki dilde ayni sayida.
METIN={}
def bir(kisa,ad,tus,en,tr,obj=None):
    METIN['OBJECT:'+(obj or kisa)]=(ad,ad);METIN['CONTROLBAR:Construct'+kisa]=(tus,tus);METIN['CONTROLBAR:ToolTipConstruct'+kisa]=(en,tr)
G=' \\n \\n '
bir('TurkiyeM60T','M60T','&M60T','Light and fast main tank. As cheap, quick and tough as a Scorpion, with the range of an Abrams'+G+'Strong vs: tanks, vehicles \\n Weak vs: aircraft, missile infantry','Ucuz ve hızlı ana tank. Fiyatı, hızı ve canı Scorpion kadar, menzili Abrams kadar'+G+'Güçlü: tanklar, araçlar \\n Zayıf: hava birimleri, füzeli piyade')
bir('TurkiyeKirpi','Kirpi','&Kirpi','Mine-resistant carrier for 5 infantry, who can fire from inside'+G+'Strong vs: infantry \\n Weak vs: tanks','Mayına dayanıklı araç. 5 piyade taşır; içindekiler ateş edebilir'+G+'Güçlü: piyade \\n Zayıf: tanklar')
bir('TurkiyeKorkut','Korkut','K&orkut','Rapid-fire anti-air gun on tracks'+G+'Strong vs: aircraft, infantry \\n Weak vs: tanks','Paletli, hızlı atışlı uçaksavar topu'+G+'Güçlü: hava birimleri, piyade \\n Zayıf: tanklar')
bir('TurkiyeKaplan','Kaplan STA','Ka&plan STA','Fires long-range anti-tank missiles'+G+'Strong vs: tanks, vehicles \\n Weak vs: infantry, aircraft','Uzun menzilli tanksavar füzesi atar'+G+'Güçlü: tanklar, araçlar \\n Zayıf: piyade, hava birimleri')
bir('TurkiyeInfantryKaraok','Karaok Gunner','&Karaok Gunner','Shoulder-fired missile against vehicles and aircraft. Laser guidance needs a clear line and hits faster'+G+'Strong vs: vehicles, aircraft \\n Weak vs: infantry','Omuzdan atılan füzeyle araçlara ve hava birimlerine vurur. Lazer güdümüyle daha sık atar'+G+'Güçlü: araçlar, hava birimleri \\n Zayıf: piyade')
bir('TurkiyeInfantryCommando','Maroon Beret','&Maroon Beret','Hero. Stays hidden until he fires, climbs cliffs, plants explosives and kills with a knife. Only one at a time'+G+'Requires the Defense Industry Facility'+G+'Strong vs: infantry, structures \\n Weak vs: vehicles, stealth detectors','Kahraman. Ateş edene kadar gizlidir; uçurum tırmanır, patlayıcı kurar, bıçakla sessizce öldürür. Aynı anda yalnız bir tane'+G+'Savunma Sanayi Tesisi gerektirir'+G+'Güçlü: piyade, binalar \\n Zayıf: araçlar, gizli birim seziciler')
bir('TurkiyeVehicleCobra','Cobra II','&Cobra II','Fast recon vehicle. Sees far, detects stealth units and carries a machine gun'+G+'Strong vs: infantry, stealth units \\n Weak vs: tanks','Hızlı keşif aracı. Uzağı görür, gizli birimleri fark eder, makineli tüfek taşır'+G+'Güçlü: piyade, gizli birimler \\n Zayıf: tanklar')
bir('TurkiyeVehicleAmbulance','Field Ambulance','Fiel&d Ambulance','Heals infantry and repairs vehicles nearby, clears toxins and radiation. Carries 3 infantry, unarmed','Yakınındaki piyadeyi iyileştirir, araçları onarır, zehir ve radyasyonu temizler. 3 piyade taşır, silahsızdır')
bir('TurkiyeVehicleAtak','T129 ATAK','T129 &ATAK','Attack helicopter with a 20 mm cannon and four anti-tank missiles'+G+'Strong vs: vehicles, infantry \\n Weak vs: anti-air defenses, fighters','20 mm toplu, dört tanksavar füzeli taarruz helikopteri'+G+'Güçlü: araçlar, piyade \\n Zayıf: uçaksavar savunmaları, savaş uçakları')
METIN['OBJECT:TurkiyeTayfunBase']=('Tayfun Missile Base','Tayfun Füze Üssü')
METIN['CONTROLBAR:ConstructTurkiyeTayfunBase']=('&Tayfun Missile Base','&Tayfun Füze Üssü')
METIN['CONTROLBAR:ToolTipConstructTurkiyeTayfunBase']=('Superweapon. Sends out three mobile Tayfun launchers one after another; lost launchers are replaced. The countdown is visible to everyone. If the base is destroyed, the launchers are lost too'+G+'Requires the Defense Industry Facility','Süper silah. Üç hareketli Tayfun fırlatıcısını sırayla çıkarır, kaybedilenin yerine yenisini gönderir. Geri sayımı herkes görür. Üs yıkılırsa fırlatıcılar da yok olur'+G+'Savunma Sanayi Tesisi gerektirir')
METIN['OBJECT:TurkiyeVehicleTayfun']=('Tayfun Launcher','Tayfun Launcher')
METIN['OBJECT:NWTayfunMissile']=('Tayfun','Tayfun')
METIN['OBJECT:NWAkinciJet']=('Bayraktar Akıncı','Bayraktar Akıncı')
METIN['CONTROLBAR:TurkiyeSelectTayfun']=('&Select Launchers','Fırlatıcıları &Seç')
METIN['CONTROLBAR:ToolTipTurkiyeSelectTayfun']=('Selects every Tayfun launcher on the map, ready for a joint salvo','Haritadaki bütün Tayfun fırlatıcılarını seçer; ortak salvo için hazır olur')
METIN['CONTROLBAR:TurkiyeTayfun']=('&Tayfun Salvo','&Tayfun Salvosu')
METIN['CONTROLBAR:ToolTipTurkiyeTayfun']=('Every selected launcher fires one ballistic missile at the target together. The missiles cannot be shot down. They share one countdown: a launcher left out waits for the next salvo','Seçili fırlatıcıların her biri hedefe aynı anda bir balistik füze atar. Füzeler havada durdurulamaz. Geri sayım ortaktır: seçilmeyen fırlatıcı sonraki salvoyu bekler')
METIN['GUI:SuperweaponTurkiyeTayfun']=('Tayfun','Tayfun')
METIN['GUI:SuperweaponTurkiyeTayfun_Short']=('Tayfun','Tayfun')
def yuk(k,en,tr,ten,ttr):METIN['UPGRADE:Turkiye'+k]=(en.replace('&',''),tr.replace('&',''));METIN['CONTROLBAR:UpgradeTurkiye'+k]=(en,tr);METIN['CONTROLBAR:ToolTipUpgradeTurkiye'+k]=(ten,ttr)
# kademeli: ad (en, tr), kazanc, bedel; {a} kazanc yuzdesi, {b} bedel yuzdesi
KM={'ReactiveArmor':('&Reactive Armor','&Reaktif Zırh','M60T, T-155 Fırtına and Kaplan STA have {a} percent more health','they are {b} percent slower','M60T, T-155 Fırtına ve Kaplan STA canı yüzde {a} artar','hızları yüzde {b} düşer'),
'SmartMunitions':('&Smart Munitions','Akı&llı Mühimmat','Bayraktar TB2, Bayraktar Kızılelma and T129 ATAK do {a} percent more damage','they cost {b} percent more','Bayraktar TB2, Bayraktar Kızılelma ve T129 ATAK hasarı yüzde {a} artar','fiyatları yüzde {b} artar'),
'AirburstAmmo':('&Airburst Ammunition','&Parçacıklı Mühimmat','Korkut does {a} percent more damage','it is {b} percent slower','Korkut hasarı yüzde {a} artar','hızı yüzde {b} düşer'),
'GuidedShell':('&Guided Shell','Güdümlü &Top Mermisi','T-155 Fırtına does {a} percent more damage','it takes {b} percent longer to build','T-155 Fırtına hasarı yüzde {a} artar','üretim süresi yüzde {b} uzar'),
'MineHull':('&Mine-Resistant Hull','Mayın Korumalı Gö&vde','Kirpi, Cobra II and Field Ambulance have {a} percent more health','they cost {b} percent more','Kirpi, Cobra II ve Field Ambulance canı yüzde {a} artar','fiyatları yüzde {b} artar'),
'AdvancedTargeting':('Advanced &Targeting','&Gelişmiş Hedefleme','Kaplan STA shoots {a} percent farther','it fires {b} percent slower','Kaplan STA menzili yüzde {a} artar','atış hızı yüzde {b} düşer'),
'DomesticProduction':('&Domestic Production','&Yerli Üretim','Infantry, vehicles and aircraft cost {a} percent less','they take {b} percent longer to build','Piyade, araç ve hava aracı fiyatları yüzde {a} düşer','üretim süreleri yüzde {b} uzar')}
KZ=lambda k,b,tr:(f'Kazanç: {k} \\n Bedel: {b}' if tr else f'Gain: {k} \\n Cost: {b}')
for k_,(e_,t_,ek,eb,tk,tb) in KM.items():
    for n_ in(1,2,3):
        f_=lambda q:q.format(a=ART[n_-1],b=EKS[n_-1]);yuk(k_+str(n_),f'{e_} {n_}',f'{t_} {n_}',KZ(f_(ek),f_(eb),0),KZ(f_(tk),f_(tb),1))
yuk('Countermeasures','&Countermeasures','&Karşı Tedbir',KZ('Bayraktar TB2, Bayraktar Kızılelma and T129 ATAK release flares that draw off about a third of the missiles','they cost 9 percent more',0),KZ('Bayraktar TB2, Bayraktar Kızılelma ve T129 ATAK ısı fişeği atar, füzelerin üçte birine yakını şaşar','fiyatları yüzde 9 artar',1))
yuk('MilitaryAcademy','Military Academ&y','&Harp Okulu Eğitimi',KZ('combat units gain experience 30 percent faster','they take 9 percent longer to build',0),KZ('Muharip birimler yüzde 30 daha hızlı deneyim kazanır','üretim süreleri yüzde 9 uzar',1))
def guc(k,en,tr,ten,ttr,ates=None):
    METIN['SCIENCE:Turkiye'+k]=(en,tr);METIN['CONTROLBAR:ToolTipScienceTurkiye'+k]=(ten,ttr)
    if ates:METIN['CONTROLBAR:Turkiye'+k]=ates;METIN['CONTROLBAR:NoHotKeyTurkiye'+k]=(en,tr);METIN['CONTROLBAR:ToolTipFireTurkiye'+k]=(ten.split(' \\n')[0],ttr.split(' \\n')[0])
guc('TankEgitimi','Tank Training','Tank Eğitimi','M60T tanks are built as veterans','M60T tankları kıdemli olarak üretilir')
guc('TopcuEgitimi','Artillery Training','Topçu Eğitimi','T-155 Fırtına and TR-300 Kasırga are built as veterans','T-155 Fırtına ve TR-300 Kasırga kıdemli olarak üretilir')
guc('TopcuAtesi','Artillery Strike','Topçu Ateşi','Off-map batteries shell the target area'+G+'Level 1: 12 shells \\n Level 2: 24 shells \\n Level 3: 36 shells','Harita dışındaki bataryalar hedef bölgeyi döver'+G+'Seviye 1: 12 mermi \\n Seviye 2: 24 mermi \\n Seviye 3: 36 mermi',('&Artillery Strike', 'To&pçu Ateşi'))
guc('HavaIndirme','Airborne Drop','Hava İndirme','Riflemen parachute onto the chosen spot'+G+'Level 1: 5 \\n Level 2: 10 \\n Level 3: 15','Rifleman birlikleri seçilen noktaya paraşütle iner'+G+'Seviye 1: 5 \\n Seviye 2: 10 \\n Seviye 3: 15',('Airborne &Drop', '&Hava İndirme'))
guc('ElektronikHarp','Electronic Warfare Pulse','Elektronik Harp Darbesi','Shuts down vehicles and structures in a wide area for a while; aircraft crash','Geniş bir alandaki araçları ve binaları bir süre durdurur; hava araçları düşer',('&Electronic Warfare Pulse', 'E&lektronik Harp Darbesi'))
guc('Akinci','Akıncı Strike','Akıncı Taarruzu','A Bayraktar Akıncı drops a line of 14 bombs on the target','Bir Bayraktar Akıncı hedefe 14 bomba bırakır',('A&kıncı Strike', 'A&kıncı Taarruzu'))
def kart(k,en,tr,ten,ttr,ken,ktr):METIN['SCIENCE:TurkiyeKart'+k]=(en,tr);METIN['CONTROLBAR:ToolTipScienceTurkiyeKart'+k]=(ten,ttr);METIN[f'SCIENCE:TurkiyeKart{k}Short']=(ken,ktr)
kart('6A','Serial Production','Seri Üretim','Vehicles and aircraft cost 15 percent less.','Araçların ve hava araçlarının maliyeti yüzde 15 düşer.','Vehicles cheaper','Araçlar ucuzlar')
kart('6B','Combat Experience','Muharebe Tecrübesi','Combat units gain experience half again as fast.','Muharip birimler yarı yarıya daha hızlı deneyim kazanır.','Faster experience','Hızlı deneyim')
kart('7A','Heavy Tank Armor','Ağır Tank Zırhı','M60T tanks take a fifth more damage before they die, 455 to 546.',"M60T tankları beşte bir daha fazla hasar kaldırır, 455'ten 546'ya.",'M60T tougher','M60T dayanıklı')
kart('7B','Escort Armor','Refakat Zırhı','Korkut and Kaplan STA take a quarter more damage, 300 to 375 and 240 to 300.',"Korkut ve Kaplan STA dörtte bir daha fazla hasar kaldırır, 300'den 375'e ve 240'tan 300'e.",'Korkut, Kaplan tougher','Korkut, Kaplan dayanıklı')
kart('8A','Hardened Emplacements','Sertleştirilmiş Mevziler','The Anti-Tank Emplacement and the Low-Altitude Tower take a quarter more damage, 1000 to 1250.',"Tank Avcısı Mevzii ve Alçak İrtifa Kulesi dörtte bir daha fazla hasar kaldırır, 1000'den 1250'ye.",'Defenses tougher','Savunmalar dayanıklı')
kart('8B','Air Protection','Hava Koruması','T129 ATAK and Bayraktar TB2 take a fifth more damage, 210 to 252 and 100 to 120.',"T129 ATAK ve Bayraktar TB2 beşte bir daha fazla hasar kaldırır, 210'dan 252'ye ve 100'den 120'ye.",'ATAK, TB2 tougher','ATAK, TB2 dayanıklı')
kart('9A','Body Armor','Çelik Yelek','Riflemen and Karaok Gunners take a quarter more damage, 180 to 225 and 100 to 125.',"Rifleman ve Karaok Gunner dörtte bir daha fazla hasar kaldırır, 180'den 225'e ve 100'den 125'e.",'Infantry tougher','Piyade dayanıklı')
kart('9B','Artillery Armor','Topçu Zırhı','T-155 Fırtına and TR-300 Kasırga take a quarter more damage, 260 to 325 and 180 to 225.',"T-155 Fırtına ve TR-300 Kasırga dörtte bir daha fazla hasar kaldırır, 260'tan 325'e ve 180'den 225'e.",'Artillery tougher','Topçu dayanıklı')
kart('10A','Elite Tank Crews','Seçkin Tank Mürettebatı','M60T tanks are built as elites.','M60T tankları seçkin olarak üretilir.','M60T built elite','M60T seçkin çıkar')
kart('10B','Field Repair','Saha Onarımı','Vehicles repair themselves when nothing has hit them for 5 seconds.','Araçlar 5 saniye hasar almazsa kendini onarır.','Vehicles self-repair','Araçlar kendini onarır')
