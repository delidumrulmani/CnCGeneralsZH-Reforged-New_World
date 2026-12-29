"""Var olan gelistirmelerin bedel tablosu (istek.md "Butun oyun"). Adi istek.md'de gecen gelistirmeler HARIC'tedir; onlar oteki katmanlarin isi.
   K: kademeli (1500/2000/3000, arti 5/10/15, eksi 3/6/9). T: tek (3. kademe: 3000, eksi 9). N: nesneye takilan (ucreti birim basinadir, degismez; eksi 9).
   Cin'de arastirma +%25: 1875/2500/3750. sil: kademelenen eski etkinin modulleri (yerini UnitModifier alir)."""
K, T, N = 'K', 'T', 'N'
# anahtar: (tur, Turkce ad, Ingilizce ad, Turkce etki, Ingilizce etki, arti alani, eksi alanlari, silinecek modul turleri)
TABLO = {
 'Upgrade_AmericaCompositeArmor': (K, 'Kompozit Zırh', 'Composite Armor', 'Tankların canı artar', 'More tank health', 'Health', ['Speed'], ['MaxHealthUpgrade']),
 'Upgrade_AmericaDroneArmor': (K, 'Dron Zırhı', 'Drone Armor', 'Dronların canı artar', 'More drone health', 'Health', ['Speed'], ['MaxHealthUpgrade']),
 'Upgrade_ChinaAircraftArmor': (K, 'MiG Zırhı', 'MiG Armor', 'MiG canı artar', 'More MiG health', 'Health', ['Speed'], ['MaxHealthUpgrade']),
 'Upgrade_TurkiyeMineHull': (K, 'Mayına Dayanıklı Gövde', 'Mine-Resistant Hull', 'Kirpi, Cobra II ve Field Ambulance canı artar', 'More Kirpi, Cobra II and Field Ambulance health', 'Health', ['Speed'], ['MaxHealthUpgrade']),
 'Upgrade_TurkiyeReactiveArmor': (K, 'Reaktif Zırh', 'Reactive Armor', 'M60T, T-155 Fırtına ve Kaplan STA canı artar', 'More M60T, T-155 Firtina and Kaplan STA health', 'Health', ['Speed'], ['MaxHealthUpgrade']),
 'Upgrade_GLAFortifiedStructure': (K, 'Güçlendirilmiş Yapı', 'Fortified Structure', 'Binaların canı artar', 'More building health', 'Health', ['Cost'], ['ArmorUpgrade']),
 'Upgrade_ChinaChainGuns': (K, 'Zincirli Toplar', 'Chain Guns', 'Gatling silahlarının hasarı artar', 'More Gattling damage', 'Damage', ['Cost'], ['WeaponBonusUpgrade']),
 'Upgrade_GLAAPBullets': (K, 'Zırh Delici Mermiler', 'AP Bullets', 'Mermili silahların hasarı artar', 'More bullet damage', 'Damage', ['Cost'], ['WeaponBonusUpgrade']),
 'Upgrade_GLAAPRockets': (K, 'Zırh Delici Roketler', 'AP Rockets', 'Roketli silahların hasarı artar', 'More rocket damage', 'Damage', ['Cost'], ['WeaponBonusUpgrade']),
 'Upgrade_AmericaLaserMissiles': (K, 'Lazer Güdümlü Füzeler', 'Laser Missiles', 'Uçak füzelerinin hasarı artar', 'More jet missile damage', 'Damage', ['Cost'], ['WeaponBonusUpgrade']),
 'Upgrade_TurkiyeSmartMunitions': (K, 'Akıllı Mühimmat', 'Smart Munitions', 'Uçak füzelerinin hasarı artar', 'More aircraft missile damage', 'Damage', ['Cost'], ['WeaponBonusUpgrade']),
 'Upgrade_TurkiyeAirburstAmmo': (K, 'Paralanan Mühimmat', 'Airburst Ammo', 'Korkut hasarı artar', 'More Korkut damage', 'Damage', ['Cost'], ['WeaponBonusUpgrade']),
 'Upgrade_TurkiyeGuidedShell': (K, 'Güdümlü Mermi', 'Guided Shell', 'T-155 Fırtına hasarı artar', 'More T-155 Firtina damage', 'Damage', ['Cost'], ['WeaponBonusUpgrade']),
 'Upgrade_TurkiyeAdvancedTargeting': (K, 'Gelişmiş Hedefleme', 'Advanced Targeting', 'Kaplan STA menzili artar', 'More Kaplan STA range', 'Range', ['RateOfFire'], ['WeaponBonusUpgrade']),
 'Upgrade_GLAWorkerShoes': (K, 'İşçi Ayakkabısı', 'Worker Shoes', 'Worker hızı artar', 'Faster Workers', 'Speed', ['Cost'], ['LocomotorSetUpgrade']),
 'Upgrade_GLABuggyAmmo': (T, 'Cip Cephanesi', 'Buggy Ammo', 'Rocket Buggy yüzde 30 fazla roket taşır', 'Rocket Buggy carries 30 percent more rockets', ('Clip', 30), ['Speed'], ['WeaponSetUpgrade']),
 'Upgrade_AmericaAdvancedTraining': (T, 'Gelişmiş Eğitim', 'Advanced Training', 'Birlikler yüzde 30 daha hızlı deneyim kazanır', 'Units gain experience 30 percent faster', None, ['BuildTime'], 'XP'),
 'Upgrade_TurkiyeMilitaryAcademy': (T, 'Harp Akademisi', 'Military Academy', 'Birlikler yüzde 30 daha hızlı deneyim kazanır', 'Units gain experience 30 percent faster', None, ['BuildTime'], 'XP'),
 'Upgrade_InfantryCaptureBuilding': (T, 'Bina Ele Geçir', 'Capture Building', 'Temel piyade bina ele geçirebilir', 'Basic infantry can capture buildings', None, ['Cost'], []),
 'Upgrade_AmericaBunkerBusters': (T, 'Sığınak Deliciler', 'Bunker Busters', 'Stealth Fighter mevzilenmiş askerleri vurur', 'Stealth Fighter hits garrisoned infantry', None, ['Cost'], []),
 'Upgrade_AmericaChemicalSuits': (T, 'Kimyasal Koruyucular', 'Chemical Suits', 'Piyade zehir ve radyasyona dayanır', 'Infantry resists toxins and radiation', None, ['Speed'], []),
 'Upgrade_AmericaCountermeasures': (T, 'Karşı Tedbirler', 'Countermeasures', 'Uçaklar füzeleri yanıltan fişek atar', 'Aircraft launch missile decoys', None, ['Cost'], []),
 'Upgrade_AmericaMOAB': (T, 'MOAB', 'MOAB', 'Yakıt bombası MOAB olur', 'Fuel air bomb becomes the MOAB', None, ['Speed'], []),
 'Upgrade_AmericaRangerFlashBangGrenade': (T, 'Şok Bombaları', 'Flash-Bang Grenades', 'Ranger şok bombası atabilir', 'Rangers can throw flash-bangs', None, ['Cost'], []),
 'Upgrade_AmericaSentryDroneGun': (T, 'Nöbetçi Dron Silahı', 'Sentry Drone Gun', 'Sentry Drone makineli tüfek kazanır', 'Sentry Drone gains a machine gun', None, ['Speed'], []),
 'Upgrade_AmericaSupplyLines': (T, 'İkmal Hatları', 'Supply Lines', 'Chinook sefer başına yüzde 10 fazla kaynak getirir', 'Chinooks bring 10 percent more supplies', None, ['Cost'], []),
 'Upgrade_AmericaTOWMissile': (T, 'TOW Füzesi', 'TOW Missile', 'Humvee kara ve hava hedeflerine füze atar', 'Humvees gain a missile against ground and air', None, ['Speed'], []),
 'AirF_Upgrade_StealthComanche': (T, 'Comanche Gizliliği', 'Stealth Comanche', 'Comanche gizlenir', 'Comanche gains stealth', None, ['Speed'], []),
 'Upgrade_NWCinEleGecir': (T, 'Bina Ele Geçir', 'Capture Building', 'Temel piyade bina ele geçirebilir', 'Basic infantry can capture buildings', None, [], []),
 'Upgrade_ChinaBlackNapalm': (T, 'Siyah Napalm', 'Black Napalm', 'Alev silahlarının hasarı yüzde 25 artar', 'Flame weapons deal 25 percent more damage', None, ['Cost'], []),
 'Upgrade_ChinaNeutronShells': (T, 'Nötron Mermileri', 'Neutron Shells', 'Nuke Cannon araç içindeki askeri öldüren mermi atabilir', 'Nuke Cannon can fire crew-killing shells', None, ['RateOfFire'], []),
 'Upgrade_ChinaSatelliteHackOne': (T, 'Uydu Hackleme I', 'Satellite Hack I', 'Düşman komuta merkezlerinin görüşünü açar', 'Reveals enemy Command Centers', None, ['Health'], []),
 'Upgrade_ChinaSatelliteHackTwo': (T, 'Uydu Hackleme II', 'Satellite Hack II', 'Düşman görüşünü aralıklarla açar', 'Periodically reveals the enemy', None, ['Health'], []),
 'Upgrade_ChinaSubliminalMessaging': (T, 'Bilinçaltı Mesajlar', 'Subliminal Messaging', 'Hoparlörler güçlenir', 'Stronger speaker towers', None, ['Health'], []),
 'Upgrade_Nationalism': (T, 'Milliyetçilik', 'Nationalism', 'Kalabalık birlikler yüzde 25 daha hızlı ateş eder', 'Hordes fire 25 percent faster', None, ['BuildTime'], []),
 'Upgrade_Fanaticism': (T, 'Fanatizm', 'Fanaticism', 'Kalabalık birlikler yüzde 25 daha hızlı ateş eder', 'Hordes fire 25 percent faster', None, ['BuildTime'], []),
 'Upgrade_GLAArmTheMob': (T, 'Kalabalığı Silahlandır', 'Arm the Mob', 'Angry Mob AK-47 kullanır; hasar artışı en çok yüzde 30', 'Angry Mob uses AK-47s; damage gain capped at 30 percent', None, ['Cost'], []),
 'Upgrade_GLAJunkRepair': (T, 'Hurda Onarımı', 'Junk Repair', 'Araçlar kendini tamir eder', 'Vehicles repair themselves', None, ['Speed'], []),
 'Upgrade_GLARadarVanScan': (T, 'Radar Taraması', 'Radar Scan', 'Radar Van haritada bölge tarar', 'Radar Van can scan an area', None, ['Speed'], []),
 'Upgrade_GLAScorpionRocket': (T, 'Scorpion Roketi', 'Scorpion Rocket', 'Scorpion roket atar; güç artışı en çok yüzde 30', 'Scorpion gains a rocket; gain capped at 30 percent', None, ['Speed'], []),
 'Upgrade_GLAAnthraxBeta': (T, 'Şarbon Beta', 'Anthrax Beta', 'Zehir hasarı yüzde 25 artar', 'Toxins deal 25 percent more damage', None, ['Cost'], []),
 'Chem_Upgrade_GLAAnthraxGamma': (T, 'Şarbon Gama', 'Anthrax Gamma', 'Zehir hasarı artar, en çok yüzde 30', 'Toxins deal more damage, capped at 30 percent', None, ['Cost'], []),
 'Upgrade_GLACamouflage': (T, 'Kamuflaj', 'Camouflage', 'Rebel ateş etmezken gizlenir', 'Rebels are stealthed while not firing', None, ['Speed'], []),
 'Upgrade_GLAInfantryRebelBoobyTrapAttack': (T, 'Bubi Tuzağı', 'Booby Traps', 'Rebel binalara tuzak kurar', 'Rebels can booby-trap buildings', None, ['Cost'], []),
 'Upgrade_GLAToxinShells': (T, 'Zehirli Mermiler', 'Toxin Shells', 'Scorpion ve Marauder mermisi zehir bırakır', 'Scorpion and Marauder shells leave toxin', None, ['RateOfFire'], []),
 'Demo_Upgrade_SuicideBomb': (T, 'İntihar Yıkımı', 'Demolitions', 'Birlikler kendini patlatabilir', 'Units can blow themselves up', None, ['BuildTime'], []),
 'Upgrade_TurkiyeInfantryRifle': (T, 'Millî Piyade Tüfeği', 'National Infantry Rifle', 'Rifleman tüfeği güçlenir, en çok yüzde 30', 'Better Rifleman rifle, capped at 30 percent', None, ['Cost'], []),
 'Upgrade_TurkiyeCountermeasures': (T, 'Karşı Tedbirler', 'Countermeasures', 'Uçaklar füzeleri yanıltan fişek atar', 'Aircraft launch missile decoys', None, ['Cost'], []),
 'Upgrade_TurkiyeDomesticProduction': (T, 'Yerli Üretim', 'Domestic Production', 'Piyade ve araç fiyatı yüzde 10 düşer', 'Infantry and vehicles cost 10 percent less', None, ['BuildTime'], []),
 # ---- nesneye takilanlar: ucret her birim/bina icin ayrica odenir
 'Upgrade_AmericaScoutDrone': (N, 'Gözcü Dron', 'Scout Drone', 'Araca gözcü dron takar', 'Adds a scout drone', None, ['Speed'], []),
 'Upgrade_AmericaHellfireDrone': (N, 'Hellfire Dron', 'Hellfire Drone', 'Araca füzeli dron takar', 'Adds a missile drone', None, ['Speed'], []),
 'Upgrade_ChinaOverlordGattlingCannon': (N, 'Gatling Kulesi', 'Gattling Cannon', 'Tanka Gatling kulesi takar', 'Adds a Gattling turret', None, ['Speed'], []),
 'Upgrade_ChinaOverlordBattleBunker': (N, 'Muharebe Sığınağı', 'Battle Bunker', 'Tanka asker sığınağı takar', 'Adds an infantry bunker', None, ['Speed'], []),
 'Upgrade_ChinaOverlordPropagandaTower': (N, 'Propaganda Kulesi', 'Propaganda Tower', 'Tanka hoparlör takar', 'Adds a speaker tower', None, ['Speed'], []),
 'Upgrade_ChinaHelixGattlingCannon': (N, 'Gatling Kulesi', 'Gattling Cannon', "Helix'e Gatling takar", 'Adds a Gattling gun', None, ['Speed'], []),
 'Upgrade_ChinaHelixBattleBunker': (N, 'Muharebe Sığınağı', 'Battle Bunker', "Helix'e asker sığınağı takar", 'Adds an infantry bunker', None, ['Speed'], []),
 'Upgrade_Infa_ChinaHelixBattleBunker': (N, 'Muharebe Sığınağı', 'Battle Bunker', "Helix'e asker sığınağı takar", 'Adds an infantry bunker', None, ['Speed'], []),
 'Upgrade_ChinaHelixPropagandaTower': (N, 'Propaganda Kulesi', 'Propaganda Tower', "Helix'e hoparlör takar", 'Adds a speaker tower', None, ['Speed'], []),
 'Upgrade_HelixNapalmBomb': (N, 'Napalm Bombası', 'Napalm Bomb', "Helix'e napalm bombası takar", 'Adds a napalm bomb', None, ['Speed'], []),
 'Nuke_Upgrade_HelixNukeBomb': (N, 'Nükleer Bomba', 'Nuke Bomb', "Helix'e nükleer bomba takar", 'Adds a nuclear bomb', None, ['Speed'], []),
 'Upgrade_GLABombTruckBioBomb': (N, 'Biyolojik Bomba', 'Bio Bomb', 'Bomb Truck zehir yayar', 'Bomb Truck spreads toxin', None, ['Speed'], []),
 'Upgrade_GLABombTruckHighExplosiveBomb': (N, 'Güçlü Patlayıcı', 'High Explosive', 'Bomb Truck patlaması güçlenir', 'Stronger Bomb Truck blast', None, ['Speed'], []),
 'Upgrade_ChinaMines': (N, 'Mayınlar', 'Mines', 'Binanın çevresine mayın döşer', 'Surrounds the building with mines', None, ['Health'], []),
 'Upgrade_ChinaEMPMines': (N, 'EMP Mayınları', 'EMP Mines', 'Mayınlar araçları durdurur', 'Mines disable vehicles', None, ['Health'], []),
 'Upgrade_ChinaRadar': (N, 'Radar', 'Radar', 'Radarı açar', 'Enables the radar', None, ['Health'], []),
 'Upgrade_GLACamoNetting': (N, 'Kamuflaj Ağı', 'Camo Netting', 'Yapı gizlenir', 'Hides the structure', None, ['Health'], []),
 'Upgrade_AmericaAdvancedControlRods': (N, 'Gelişmiş Kontrol Çubukları', 'Control Rods', 'Santral daha çok enerji verir', 'More power output', None, ['Health'], []),
}
# istek.md'de acikca gecenler (oteki ajanlar) ve gelistirme olmayanlar
HARIC = {x: 'istek.md: öteki katman' for x in """Upgrade_NWFirePorts Upgrade_NWRadarCoating Upgrade_NWConverters Upgrade_NWFuelTanks Upgrade_ComancheRocketPods Upgrade_NWMoreFlares Upgrade_NWAfterburner Upgrade_AmericaBattleDrone Upgrade_NWQuadDrone
Upgrade_NWIkinciSilah Upgrade_ChinaNuclearTanks Upgrade_ChinaUraniumShells Tank_Upgrade_ChinaTankAutoLoader Upgrade_ChinaIsotopeStability Upgrade_ChinaTacticalNukeMig Upgrade_NWHoparlor""".split()}
HARIC.update({x: 'geliştirme değil (komut sayfası ya da sahte binayı gerçeğe çevirme)' for x in """Upgrade_GLAWorkerFakeCommandSet Upgrade_GLAWorkerRealCommandSet Upgrade_BecomeRealGLAArmsDealer Upgrade_BecomeRealGLABarracks
Upgrade_BecomeRealGLABlackMarket Upgrade_BecomeRealGLACommandCenter Upgrade_BecomeRealGLASupplyStash""".split()})
KADEME, EKSI, FIYAT = (5, 10, 15), (3, 6, 9), (1500, 2000, 3000)
ISTISNA = {'Upgrade_InfantryCaptureBuilding': (1500, 3), 'Upgrade_NWCinEleGecir': (1500, 3)}      # kullanici karari: kademesiz 3000 kuralindan muaf; (bedel, eksi). Cin'de +%25
EN_COK = 30
cin = lambda u: 'China' in u or u in ('Upgrade_Nationalism', 'Upgrade_Fanaticism', 'Upgrade_NWCinEleGecir')
# bir gelistirme birime degil baska bir seye uygulaniyorsa hedefi elle
ELLE = {'Upgrade_ChinaSubliminalMessaging': ['*ChinaPropagandaCenter', '*ChinaSpeakerTower'],
 'Upgrade_AmericaMOAB': ['AmericaJetB3', 'AirF_AmericaJetB3', 'Lazr_AmericaJetB3', 'SupW_AmericaJetB3'],
 'Upgrade_ChinaSatelliteHackOne': ['*ChinaInternetCenter'], 'Upgrade_ChinaSatelliteHackTwo': ['*ChinaInternetCenter'], 'Upgrade_AmericaSupplyLines': ['*AmericaVehicleChinook'],
 'Upgrade_Nationalism': ['*ChinaInfantryRedguard', '*ChinaInfantryTankHunter', '*ChinaTankBattleMaster'], 'Upgrade_Fanaticism': ['Infa_ChinaInfantryMiniGunner', 'Infa_ChinaInfantryTankHunter'],
 'Upgrade_AmericaBunkerBusters': ['*AmericaJetStealthFighter'], 'Upgrade_TurkiyeDomesticProduction': ['@Turkiye INFANTRY', '@Turkiye VEHICLE']}
# olculen etkisi (saniyedeki hasar) %30'u asanlara eklenen kisma; olcum: olcum/tavan.py -> tavan.txt. Elle: model goremiyor
TAVAN_ELLE = {'Upgrade_GLAScorpionRocket': 1.76}      # duello olcumu P x1,76 (DENGE-ONERI 1.4)
# oteki katmanin dezavantajini yazip arastirma bedelini denge'ye biraktiklari
YALNIZ_BEDEL = {'Upgrade_ComancheRocketPods': 3000}
