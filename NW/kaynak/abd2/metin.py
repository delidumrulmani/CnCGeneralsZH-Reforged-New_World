#!/usr/bin/env python3
"""NW/unite/ceviri metinleri, abd2 katmani: python3 metin.py <NW/unite>. Lisans: GPL-3.0-or-later.
   Baska katmanin dosyasinda duran etiket orada degisir; digerleri abd2-ortak.str (Ingilizce) ve abd2-turkce.str dosyalarina yazilir.
   Parantezli model kodlari (M1128 vb.) ve LRRC'nin acilimi oyuncu metnine girmez (kullanici karari)."""
import re,sys,os
K=sys.argv[1];N=' \\n \\n '
S=[
# ---- Seyir Fuzesi Salvosu
('OBJECT:NWCruiseSalvo','Cruise Missiles Salvo','Seyir Füzesi Salvosu'),('OBJECT:ParticleCannon','Cruise Missiles Salvo','Seyir Füzesi Salvosu'),
('CONTROLBAR:ConstructNWCruiseSalvo','Cruise &Missiles Salvo','Seyir &Füzesi Salvosu'),('CONTROLBAR:ConstructAmericaParticleCannonUplink','Cruise &Missiles Salvo','Seyir &Füzesi Salvosu'),
('CONTROLBAR:ToolTipConstructNWCruiseSalvo','Eight cruise missiles fly in from the edge of the map and spread over the target. They cannot be intercepted \\n In return: the blast lands where you aimed, it cannot be steered'+N+'Power used: 10 \\n Recharge: 4:00','Harita kenarından gelen sekiz seyir füzesi hedefin çevresine dağılarak düşer. Füzeler engellenemez \\n Bedeli: atıştan sonra hedef değiştirilemez'+N+'Harcanan Enerji: 10 \\n Geri Sayım: 4:00'),
('CONTROLBAR:NWCruiseSalvo','Cruise &Missiles Salvo','Seyir &Füzesi Salvosu'),('CONTROLBAR:NWCruiseSalvoShortcut','Cruise Missiles Salvo','Seyir Füzesi Salvosu'),('CONTROLBAR:FireParticleUplinkCannon','Cruise &Missiles Salvo','Seyir &Füzesi Salvosu'),('CONTROLBAR:FireParticleUplinkCannonShortcut','Cruise Missiles Salvo','Seyir Füzesi Salvosu'),
('CONTROLBAR:ToolTipNWCruiseSalvo','Launches eight cruise missiles at the chosen area. The first hits the center, the others land around it \\n Friendly units in the area are hit too','Seçilen bölgeye sekiz seyir füzesi yollar. İlki tam ortaya, ötekiler çevresine düşer \\n Bölgedeki dost birlikler de zarar görür'),
('GUI:SuperweaponParticleUplinkCannon','Cruise Missiles Salvo','Seyir Füzesi Salvosu'),('GUI:SupW_SuperweaponParticleUplinkCannon','Cruise Missiles Salvo','Seyir Füzesi Salvosu'),
('GUI:SuperweaponParticleUplinkCannon_Short','Cruise','Seyir F.'),('GUI:SupW_SuperweaponParticleUplinkCannon_Short','Cruise','Seyir F.'),('GUI:Lazr_SuperweaponParticleUplinkCannon_Short','Cruise','Seyir F.'),
('CONTROLBAR:ToolTipSuperweaponTalent10B','Base defenses repair faster, and SR-72s and Humvees repair themselves out of combat.',"Üs savunmaları daha hızlı onarılır; SR-72 ve Humvee'ler çatışma dışında kendini tamir eder."),
('CONTROLBAR:ToolTipSuperweaponTalent10A','Cruise Missiles Salvos cost 15 percent less to build.','Seyir Füzesi Salvosu yüzde 15 daha ucuza inşa edilir.'),
# ---- Lazer Generali
('OBJECT:NWRailTank','Railgun Tank','Railgun Tank'),('OBJECT:Lazr_Tank','Railgun Tank','Railgun Tank'),('CONTROLBAR:ConstructNWRailTank','&Railgun Tank','&Railgun Tank'),('CONTROLBAR:Lazr_ConstructAmericaTankCrusader','&Railgun Tank','&Railgun Tank'),
('CONTROLBAR:ToolTipConstructNWRailTank','Main battle tank with a railgun. Its shot hits at once, without a shell in flight \\n In return: it draws 1 power and stops when your base runs low'+N+'Strong vs: vehicles, structures \\n Weak vs: aircraft, missile infantry','Railgun taşıyan ana muharebe tankı. Atışı anında isabet eder \\n Bedeli: 1 enerji harcar, üssün enerjisi yetmezse durur'+N+'Güçlü: araçlar, binalar \\n Zayıf: hava araçları, füzeli piyade'),
('OBJECT:NWRailDefense','Railgun Defense','Railgun Savunma Kulesi'),('OBJECT:Lazr_PatriotBattery','Railgun Defense','Railgun Savunma Kulesi'),('CONTROLBAR:ConstructNWRailDefense','Railgun &Defense','Railgun &Savunma Kulesi'),('CONTROLBAR:Lazr_ConstructAmericaPatriotBattery','Railgun &Defense','Railgun &Savunma Kulesi'),
('CONTROLBAR:ToolTipConstructNWRailDefense','Base defense with a fast railgun. Fires at ground and air targets; nearby towers help each other \\n In return: it shuts down when power runs low'+N+'Strong vs: vehicles, infantry, aircraft \\n Weak vs: artillery'+N+'Power used: 5','Hızlı atış yapan railgun kulesi. Kara ve hava hedeflerini vurur, yakındaki kuleler birbirine yardım eder \\n Bedeli: enerji yetmezse kapanır'+N+'Güçlü: araçlar, piyade, hava araçları \\n Zayıf: topçular'+N+'Harcanan Enerji: 5'),
('OBJECT:NWRailgun','LRRC','LRRC'),('CONTROLBAR:ConstructNWLrrc','&LRRC','&LRRC'),
('CONTROLBAR:ToolTipConstructNWLrrc','Long-range artillery with a railgun. Lobs single heavy shells far over obstacles, beyond the reach of tanks \\n In return: it cannot fire at close targets and does not shoot down missiles \\n Requires the Strategy Center'+N+'Strong vs: structures, base defenses \\n Weak vs: aircraft, units that get close','Uzun menzilli railgun topçusu. Tek tek attığı ağır mermiler engellerin üstünden aşıp tankların erişemediği uzaklığa düşer \\n Bedeli: dibindeki hedefe ateş edemez, füze düşüremez \\n Strateji Merkezi gerektirir'+N+'Güçlü: binalar, üs savunmaları \\n Zayıf: hava araçları, yanına sokulan birlikler'),
('HELP:LaserTank-01','TIP: \\n Build extra Power Plants when you use Railgun Tanks \\n Without power they can neither move nor fire','İPUCU: \\n Railgun Tank kullanırken ek Enerji Santralleri kurun \\n Enerji düşükken hareket edemez ve ateş edemezler'),
('HELP:LaserDefenseTurret-01','TIP: \\n Railgun Defenses are strong but need extra power','İPUCU: \\n Railgun Savunma Kuleleri güçlüdür ama ek enerji gerektirir'),
('CONTROLBAR:ToolTipLaserTalent7A','Railgun Tanks take a fifth more damage before they die, 480 to 576.',"Railgun Tank'ların canı beşte bir artar, 480'den 576'ya."),('SCIENCE:LaserTalent7A','Railgun Tank Armour','Railgun Tank Zırhı'),('SCIENCE:LaserTalent7AShort','Railgun Tanks tougher',"Railgun Tank'lar sağlam"),
('CONTROLBAR:ToolTipLaserTalent8A','Railgun Defenses stand 1300 instead of 1000.','Railgun Savunma Kuleleri 1000 yerine 1300 can taşır.'),('SCIENCE:LaserTalent8AShort','Railgun Defenses tougher','Railgun Kuleleri sağlam'),
('CONTROLBAR:ToolTipLaserTalent8B','Railgun Tanks move 15 percent faster and repair themselves out of combat.',"Railgun Tank'lar yüzde 15 daha hızlı gider ve çatışma dışında kendi kendini tamir eder."),('SCIENCE:LaserTalent8B','Railgun Tank Engines','Railgun Tank Motoru'),('SCIENCE:LaserTalent8BShort','Railgun Tanks +15% speed + self-repair',"Railgun Tank yüzde 15 hız + kendi tamir"),
('CONTROLBAR:ToolTipLaserTalent10A','Railgun Tanks leave the War Factory as Elite units.',"Railgun Tank'lar Savaş Fabrikasından Elit olarak çıkar."),('SCIENCE:LaserTalent10AShort','Railgun Tanks built as Elite','Railgun Tank Elit doğar'),
('CONTROLBAR:ToolTipLaserTalent10B','Railgun Defenses and Fire Bases cost 30 percent less, 700 instead of 1000, for as long as you have a Command Center, a Barracks, a War Factory or a Dozer left.','Railgun Savunma Kuleleri ve Ateş Üsleri yüzde 30 ucuza çıkar, 1000 yerine 700. Bir Komuta Merkezi, Kışla, Savaş Fabrikası ya da Dozer ayakta kaldıkça sürer.'),
('GUI:BioFeatures_Pos5','Railgun Tank \\n Railgun Defense \\n LRRC artillery \\n Cheaper Avengers \\n More productive Coal Power Plants \\n No Tomahawk Missile Launcher',"Railgun Tank \\n Railgun Savunma Kulesi \\n LRRC topçusu \\n Avenger'lar daha ucuz \\n Daha verimli Kömür Santralleri \\n Tomahawk Füze Rampası yok"),
# ---- Super Silah Generali
('OBJECT:NWStryker','Stryker','Stryker'),('CONTROLBAR:ConstructNWStryker','Str&yker','Str&yker'),
('CONTROLBAR:ToolTipConstructNWStryker','Fast wheeled light tank. Tougher than the Humvee \\n In return: lighter armor and a weaker gun than the Abrams'+N+'Strong vs: light vehicles, structures \\n Weak vs: aircraft, tanks, missile infantry',"Hızlı, tekerlekli hafif tank. Humvee'den sağlam \\n Bedeli: zırhı ve topu Abrams'tan zayıf"+N+'Güçlü: hafif araçlar, binalar \\n Zayıf: hava araçları, tanklar, füzeli piyade'),
('OBJECT:NWSentinel','Sentinel','Sentinel'),('CONTROLBAR:ConstructNWSentinel','Sent&inel','Sent&inel'),
('CONTROLBAR:ToolTipConstructNWSentinel','Ground drone that fires rockets at vehicles and aircraft. Hidden while it stands still, detects stealth units \\n In return: 15 percent dearer than the Sentry Drone; unarmed until the Sentry Drone Gun upgrade'+N+'Strong vs: tanks, aircraft \\n Weak vs: infantry','Araçlara ve uçaklara roket atan kara dronu. Dururken gizlidir, gizli birlikleri tespit eder \\n Bedeli: Sentry Drone\'dan yüzde 15 pahalı; Sentry Drone silah yükseltmesi alınana kadar silahsızdır'+N+'Güçlü: tanklar, hava araçları \\n Zayıf: piyade'),
('OBJECT:NWSpecialForces','Special Forces','Özel Kuvvetler'),('CONTROLBAR:ConstructNWSpecialForces','Special &Forces','Özel &Kuvvetler'),
('CONTROLBAR:ToolTipConstructNWSpecialForces','Elite infantry: tougher, faster and harder hitting than the Ranger. Carries Flash-Bang Grenades from the start \\n In return: 30 percent dearer than the Ranger \\n Requires the Strategy Center'+N+'Strong vs: infantry, garrisons \\n Weak vs: tanks',"Seçkin piyade: Ranger'dan sağlam, hızlı ve etkili. Sersemletici bombaları baştan hazırdır \\n Bedeli: Ranger'dan yüzde 30 pahalı \\n Strateji Merkezi gerektirir"+N+'Güçlü: piyade, garnizonlar \\n Zayıf: tanklar'),
('CONTROLBAR:ToolTipConstructNWSr72',"Unlocks at the 4th general's star, spends no points. Requires the Strategy Center \\n 15 percent faster than the Blackbird, with a 15 percent stronger bomb. Cannot be hit during its hypersonic attack \\n In return: it slows down after the attack"+N+'Strong vs: structures \\n Weak vs: fighters, anti-air units',"4. general yıldızında açılır, puan harcatmaz. Strateji Merkezi gerektirir \\n Blackbird'den yüzde 15 hızlı, bombası yüzde 15 güçlü. Hipersonik saldırı sırasında vurulamaz \\n Bedeli: saldırıdan sonra yavaşlar"+N+'Güçlü: binalar \\n Zayıf: avcı uçakları, uçaksavar birlikleri'),
('CONTROLBAR:ToolTipUSABuildFuelAirAurora','=CONTROLBAR:ToolTipConstructNWSr72',''),
('HELP:AuroraAlpha-01','TIP: \\n The SR-72 drops a bomb 15 percent \\n stronger than the Blackbird','İPUCU: \\n SR-72 bombası, Blackbird bombasından \\n yüzde 15 daha güçlüdür'),
('CONTROLBAR:ToolTipConstructNWGaz','Provides power to USA bases. Not affected by low fuel \\n In return: like every power plant, losing it shuts down base defenses'+N+'Power provided: 5','ABD üslerine enerji sağlar. Kömür Santralinden daha çok enerji verir \\n Bedeli: yıkılırsa üs savunmaları enerjisiz kalabilir'+N+'Sağlanan Enerji: 5'),
('GUI:BioFeatures_Pos3','SR-72 hypersonic bomber \\n Stryker light tank \\n Sentinel rocket drone \\n Special Forces \\n EMP Patriot System \\n Natural Gas Power Plants \\n Cheaper Cruise Missiles Salvo \\n More expensive vehicles','SR-72 hipersonik bombardıman uçağı \\n Stryker hafif tankı \\n Sentinel roketli dronu \\n Özel Kuvvetler \\n EMP Patriot Sistemi \\n Doğal Gaz Santralleri \\n Seyir Füzesi Salvosu daha ucuz \\n Araçlar daha pahalı'),
]
S=[x if x[0]!='CONTROLBAR:ToolTipConstructNWGaz' else (x[0],'Provides power to USA bases, more than a Coal Power Plant \\n In return: if it is lost, base defenses can be left without power'+N+'Power provided: 5',x[2]) for x in S]
D={x[0]:x for x in S};S=[(x[0],)+D[x[1][1:]][1:] if x[1].startswith('=') else x for x in S]
# EA'nin kendi cumleleri: yalniz ad degisir. Turkcesi ve Ingilizcesi kurulu metinden okunur (argv: Patch.str Generals.str)
DEGIS=[('TOOLTIP:ProRules','No Particle Cannon or SCUD Storm, except the Superweapon General\'s one cannon','No Cruise Missiles Salvo or SCUD Storm, except the Superweapon General\'s one salvo','Süper Silah Generalinin tek topu dışında Parçacık Topu ya da SCUD Fırtınası yok','Süper Silah Generalinin tek salvosu dışında Seyir Füzesi Salvosu ya da SCUD Fırtınası yok'),
 *[(e,None,None,'Parçacık Topu','Seyir Füzesi Salvosu') for e in('TOOLTIP:BattleHonorApocalypse','TOOLTIP:BattleHonorApocalypseDisabled','TOOLTIP:LimitSuperweapons','MAP:MD-CHI05_PartCannon_Detected')],('MAP:MD-CHI05_Hint01',None,None,'Parçacık Toplarını','Seyir Füzesi Salvolarını')]
def oku(p):return {m[1]:m[2].strip()[1:-1] for m in re.finditer(r'(?m)^([A-Za-z0-9]+:\S+)\n((?:.*\n)*?)END',open(p,encoding='utf-8-sig').read().replace('\r',''))}
EK={1:{},2:{}}
if len(sys.argv)>3:
    P_,G_=oku(sys.argv[2]),oku(sys.argv[3])
    for e,a,b,c,d in DEGIS:
        if a and b not in P_[e]:assert a in P_[e],e;EK[1][e]=P_[e].replace(a,b)
        if d in G_[e]:continue                       # yeniden kosumda ad zaten degismis
        assert c in G_[e],e;EK[2][e]=G_[e].replace(c,d)
    # oyunun kendi Cin gorevindeki anlatim: ayni bina, yeni ad (Ingilizcesi oyuncunun kendi arsivinde, dokunulmaz)
    for e,v in G_.items():
        if 'Parçacık Top' in v and e not in EK[2] and e not in D:
            for x,y in(('Parçacık Topunu','Seyir Füzesi Salvosunu'),('Parçacık Topuna','Seyir Füzesi Salvosuna'),('Parçacık Topu','Seyir Füzesi Salvosu')):v=v.replace(x,y)
            EK[2][e]=v
KOD=re.compile(r'M1128|M551|YF-|\(F|Long Range|SR-71')
for f,y,i in(('ortak.str','abd2-ortak.str',1),('turkce.str','abd2-turkce.str',2)):
    p=f'{K}/ceviri/{f}';t=open(p,encoding='utf8').read();yeni=[]
    for x in S:
        assert x[1].count('&')==x[2].count('&'),x[0];assert not KOD.search(x[i]),x
        d=f'{x[0]}\n"{x[i]}"\nEND\n';r=re.compile(r'(?m)^'+re.escape(x[0])+r'\n(?:.*\n)*?END\n')
        if r.search(t):t=r.sub(lambda m:d,t,count=1)
        else:yeni.append(d)
    for e in('CONTROLBAR:ConstructNWRailgun','CONTROLBAR:ToolTipConstructNWRailgun'):t=re.sub(r'(?m)^'+e+r'\n(?:.*\n)*?END\n\n?','',t)   # Railgun Carrier -> LRRC
    for e,v in EK[i].items():
        r=re.compile(r'(?m)^'+re.escape(e)+r'\n(?:.*\n)*?END\n');d=f'{e}\n"{v}"\nEND\n'
        if r.search(t):t=r.sub(lambda m:d,t,count=1)
        else:yeni.append(d)
    open(p,'w',encoding='utf8',newline='').write(t)
    for q in sorted(os.listdir(K+'/ceviri')):                  # etiketi baska bir v2 katmani tasiyorsa orada degisir (ayni etiket iki dosyada olamaz)
        if q.endswith('-'+f) and q!=y and not q.startswith('cin-'):
            u=open(f'{K}/ceviri/{q}',encoding='utf8').read();kalan=[]
            for d in yeni:
                r=re.compile(r'(?m)^'+re.escape(d.split('\n')[0])+r'\n(?:.*\n)*?END\n?')
                if r.search(u):u=r.sub(lambda m:d,u,count=1)
                else:kalan.append(d)
            yeni=kalan;open(f'{K}/ceviri/{q}','w',encoding='utf8',newline='').write(u)
    open(f'{K}/ceviri/{y}','w',encoding='utf8',newline='').write('\n'.join(yeni))
print(len(S),'etiket')
