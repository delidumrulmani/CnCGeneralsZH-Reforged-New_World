#!/usr/bin/env python3
"""NW/unite/cin2 katmani: Hibrit Motorlar, Tungsten mermi, Makineli Tufek Kulesi, Helix, H-6 ve Genis Havalimani, Yesil Enerji, nukleer reaktor,
   Coklu Nukleer Basliklar, serpintili bombardiman, Katmanli Zirh, Otomatik Doldurucu, Nisanci, Ozel Kuvvetler, Kevlar Zirh, personel tasiyicilar.
   python3 -B uret_ini.py <bu katman olmadan kurulu Run> <EA INI koku> <cikti NW/unite>      Lisans: GPL-3.0-or-later
   UnitModifier / ModifierGroup / RequiresUpgrade / NextLevelButton alanlari v2 motorunu ister. Eski yukseltme adlari (NuclearTanks, UraniumShells,
   AutoLoader) bilerek durur: bilgisayar oyuncunun betikleri onlari adiyla arar."""
import os,sys
sys.dont_write_bytecode=True;_B=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(_B,'..','..','..','test'))
import db
RUN,EA,CIK=sys.argv[1:4];D=db.yukle(RUN,EA);O,TB=D.objs,D.t
assert 'NWH6' not in O,'taban Run bu katmani icermemeli'
K={}
def yaz(d,s):K[d]=K.get(d,'')+s.strip('\n')+'\n\n'
T,C,W,U,L='TalentsReforged.ini','CommandSetReforged.ini','WeaponReforged.ini','UpgradeReforged.ini','ObjectCreationListReforged.ini'
for d in(T,C,W,U,L):yaz(d,'; Unite/cin2: Cin taraflarinin ikinci katmani. kaynak/cin2/uret_ini.py uretti; elle duzenlemeyin.')
def alan(**k):return ''.join(f'  {a:<20}= {b}\n' for a,b in k.items())
def nesne(o,s):return f'\nObject {o}\n{s}End\n'
def reskin(o,k):return f'\nObjectReskin {o} {k}\nEnd\n'
def ic(sat):return ''.join(f'      {x}\n' for x in sat)
def ekle(m,etk,*sat,tur='Behavior'):return f'  AddModule\n    {tur} = {m} {etk}\n'+ic(sat)+'    End\n  End\n'
def degis(eski,m,yeni,sat,tur='Behavior'):return f'  ReplaceModule {eski}\n    {tur} = {m} {yeni}\n'+ic(sat)+'    End\n  End\n'
def degisAI(eski,m,yeni,sat,loko):      # yeni AI modulu bos baslar: Locomotor satirlari blogun ICINDE verilir (AIUpdate.cpp parseLocomotorSet)
    return f'  ReplaceModule {eski}\n    Behavior = {m} {yeni}\n'+ic(sat)+'    End\n'+''.join(f'    Locomotor = {a} {b}\n' for a,b in loko.items())+'  End\n'
def kaldir(*t):return ''.join(f'  RemoveModule {x}\n' for x in t)
def silah(ad,*a):return f'\nWeapon {ad}\n'+''.join(f'  {k:<24}= {v}\n' for k,v in a)+'End\n'
def silahseti(kosul,*sat):return f'  WeaponSet\n    Conditions        = {kosul}\n'+''.join(f'    {a:<17} = {b}\n' for a,b in sat)+'  End\n'
def zirhseti(kosul,z):return f'  ArmorSet\n    Conditions = {kosul}\n    Armor      = {z}\n    DamageFX   = InfantryDamageFX\n  End\n'
def kumeyaz(ad,h):return f'\nCommandSet {ad}\n'+''.join(f'  {i:<2} = {h[i]}\n' for i in sorted(h))+'End\n'
def dugme(ad,komut,**k):return f'\nCommandButton {ad}\n  Command          = {komut}\n'+''.join(f'  {a:<16} = {b}\n' for a,b in k.items())+'End\n'
def yamadugme(ad,**k):return f'\nCommandButton {ad}\n'+''.join(f'  {a:<13} = {b}\n' for a,b in k.items())+'End\n'
def on(*n):return '  Prerequisites\n'+''.join(f'    Object = {x}\n' for x in n)+'  End\n'
def ydugme(ad,yuk,etk,resim,tur='PLAYER_UPGRADE',**k):return dugme(ad,tur,Upgrade=yuk,**k,TextLabel='CONTROLBAR:Upgrade'+etk,ButtonImage=resim,ButtonBorderType='UPGRADE',DescriptLabel='CONTROLBAR:ToolTipUpgrade'+etk)
def yukselt(ad,etk,sure,bedel,resim,*mod,tur='PLAYER',ses=None,grup=None,duzey=None,on_=None):
    s=f'\nUpgrade {ad}\n  DisplayName     = UPGRADE:{etk}\n  Type            = {tur}\n  BuildTime       = {sure}.0\n  BuildCost       = {bedel}\n  ButtonImage     = {resim}\n'
    if ses:s+=f'  ResearchSound   = {ses}\n'
    if grup:s+=f'  ModifierGroup   = {grup}\n  ModifierLevel   = {duzey}\n'
    if on_:s+=f'  RequiresUpgrade = {on_}\n'
    return s+''.join(f'  UnitModifier    = Targets:{",".join(h)} {x}\n' for h,x in mod)+'End\n'
def deger(o,a):return O[o].f[a][0]
def f(o,a):return float(deger(o,a))
yuk5=lambda x:-int(-round(x,4)//5)*5                # 5'in katina yukari
sat=lambda ic_:[t[0] if len(t)==1 else f'{t[0]} = {" ".join(t[1:])}' for t in ic_]
def ai(o):                                          # AI modulunun etiketi, turu, satirlari
    t=next(t for t,(m,_) in O[o].mod.items() if m.endswith('AIUpdate') or m=='AIUpdateInterface');m,i=O[o].mod[t];return t,m,[' = '.join((x[0],' '.join(x[1:]))) if len(x)>1 else x[0] for x in i]
def lokolar(o):return {a:b[0] for a,b in O[o].loco.items()}
def loko(yeni,eski,carp=None,**sabit):              # var olan devinim ayarindan kopya; hiz alanlari carpilir ya da sabitlenir
    s=f'\nLocomotor {yeni}\n'
    for x in TB['Locomotor'][eski]:
        v=' '.join(x[1:])
        if x[0] in sabit:v=sabit[x[0]]
        elif carp and x[0] in('Speed','SpeedDamaged','MinTurnSpeed'):v=f'{float(v)*carp:g}'
        s+=f'  {x[0]:<30} = {v}\n'
    return s+'End\n'
KUME={}
def kume(ad,taban=None):
    if ad not in KUME:KUME[ad]={int(x[0]):x[1] for x in TB['CommandSet'][taban or ad] if len(x)>1}
    return KUME[ad]
def koy(ad,yuva,d,yerine=None):
    h=kume(ad);assert h.get(yuva)==yerine,(ad,yuva,h.get(yuva),yerine);h[yuva]=d
CIN=('','Tank_','Nuke_','Infa_');SIDE={'':'China','Tank_':'ChinaTankGeneral','Nuke_':'ChinaNukeGeneral','Infa_':'ChinaInfantryGeneral'}
IKI=lambda ad:(ad,ad+'Upgrade')                     # mayinli ve EMP mayinli kume

# ==== Hibrit Motorlar, Tungsten Baslikli Mermiler =================================================
TANK=[p+t for p,t in(('','ChinaTankBattleMaster'),('','ChinaTankOverlord'),('Tank_','ChinaTankBattleMaster'),('Tank_','ChinaTankEmperor'))]
DOZER=['ChinaVehicleDozer','Tank_ChinaVehicleDozer']
yaz(U,'; Hibrit Motorlar: tanklar +%30 (eskisi +%40/+%50; ilke: olumlu etki en cok %30), dozer +%30. Bedeli: fiyat ve uretim suresi +%10. Radyasyon yok.'
 +yukselt('Upgrade_ChinaNuclearTanks','NWHibrit',60,3750,'NWSimgeHibrit',(TANK,'Cost:10% BuildTime:10%'),(DOZER,'Speed:30% Cost:10% BuildTime:10%'),ses='BattleMasterTankVoiceUpgradeNuclear')
 +'\n; Tungsten Baslikli Mermiler: hasar +%25 (mermi nesnesinin WeaponBonusUpgrade modulu, degismedi). Bedeli: fiyat ve uretim suresi +%10.'
 +yukselt('Upgrade_ChinaUraniumShells','NWTungsten',60,3750,'NWSimgeTungsten',(TANK,'Cost:10% BuildTime:10%'),ses='BattleMasterTankVoiceUpgradeDepleted'))
yaz(T,'''; ---- Hibrit Motorlar: +%30 hiz (25 -> 32.5, 20 -> 26); tank olunce radyasyon birakmaz ----
Locomotor NuclearBattleMasterLocomotor
  Speed        = 32.5
  SpeedDamaged = 32.5
End

Locomotor NuclearOverlordLocomotor
  Speed        = 26
  SpeedDamaged = 26
End'''+''.join(nesne(o,kaldir(*[t for t,(m,i) in O[o].mod.items() if m=='FireWeaponWhenDeadBehavior' and ['DeathWeapon','NuclearTankDeathWeapon'] in i])) for o in TANK))
for p in('','Tank_'):
    s=yamadugme(p+'Command_UpgradeChinaNuclearTanks',TextLabel='CONTROLBAR:UpgradeNWHibrit',ButtonImage='NWSimgeHibrit',DescriptLabel='CONTROLBAR:ToolTipUpgradeNWHibrit')
    yaz(C,s+yamadugme(p+'Command_UpgradeChinaUraniumShells',TextLabel='CONTROLBAR:UpgradeNWTungsten',ButtonImage='NWSimgeTungsten',DescriptLabel='CONTROLBAR:ToolTipUpgradeNWTungsten'))

# ==== Makineli Tufek Kulesi =======================================================================
MG=['ChinaTankBattleMaster','Tank_ChinaTankBattleMaster','Nuke_ChinaTankBattleMaster','Infa_ChinaTankType86'];MGY='Upgrade_NWMakineli'
r=[(x[0],' '.join(x[1:])) for x in TB['Weapon']['RangerAdvancedCombatRifle'] if x[0]!='WeaponBonus']
r=[(a,'2.5' if a=='PrimaryDamage' else 'SNIPER' if a=='DamageType' else b) for a,b in r]
yaz(W,'''; Makineli Tufek Kulesi: Ranger tufeginin menzili, atis hizi ve piyadeye hasari. Hasar turu SNIPER: butun piyade zirhlari iki kat alir (2.5 x 2 = 5, Ranger'inki),
; arac ve bina zirhlari hic almaz. Boylece ana top dolarken bile tank makineliyi araca cevirmez (WeaponSet::chooseBestWeaponForTarget sifir hasarli silahi eler).'''+silah('NWMakineliKule',*r))
yaz(U,yukselt(MGY,'NWMakineli',60,3000,'NWSimgeMakineli',(MG,'Cost:10% BuildTime:10%'),ses='GattlingTankVoiceUpgrade'))
s='; ---- Makineli Tufek Kulesi: yukseltmeyle ikinci silah; yalniz piyadeye. Alev izi icin goruntusuz ek cizim (NWMgAlev) ----'
for o in MG:
    g=next(x[2] for x in O[o].ws[0] if x[0]=='Weapon');t,m,i=ai(o);i=[x.replace('ControlledWeaponSlots = PRIMARY','ControlledWeaponSlots = PRIMARY SECONDARY') for x in i];assert any('PRIMARY SECONDARY' in x for x in i)
    bos=next((c for c in range(1,6) if O[o].g(f'UpgradeCameo{c}') in(None,'None','Upgrade_ChinaIsotopeStability')),None);assert bos,o
    s+=nesne(o,f'  UpgradeCameo{bos} = {MGY}\n'+silahseti('None',('Weapon','PRIMARY '+g))
     +silahseti('PLAYER_UPGRADE',('Weapon','PRIMARY '+g),('AutoChooseSources','PRIMARY FROM_PLAYER FROM_SCRIPT FROM_AI'),('Weapon','SECONDARY NWMakineliKule'),('AutoChooseSources','SECONDARY FROM_PLAYER FROM_SCRIPT FROM_AI'),('PreferredAgainst','SECONDARY INFANTRY'))
     +degisAI(t,m,t+'_Cin2',i,lokolar(o))+kaldir(*[t for t,(m,_) in O[o].mod.items() if m=='WeaponSetUpgrade'])+ekle('WeaponSetUpgrade','ModuleTag_Makineli_Cin2','TriggeredBy = '+MGY)
     +ekle('W3DModelDraw','ModuleTag_MakineliAlev_Cin2','DefaultConditionState','  Model             = NWMgAlev','  WeaponFireFXBone  = SECONDARY Muzzle','  WeaponMuzzleFlash = SECONDARY TurretFX','End',tur='Draw'))
yaz(T,s)
yaz(C,ydugme('NW_Command_UpgradeMakineli',MGY,'NWMakineli','NWSimgeMakineli',Options='IGNORES_UNDERPOWERED'))
for p in CIN:
    for k in IKI(p+'ChinaPropagandaCenterCommandSet'):koy(k,4,'NW_Command_UpgradeMakineli')

# ==== Otomatik Doldurucu, Katmanli Zirh: Cin Tank =================================================
# EA: 30 hasar/sn -> 40 (+%33,3). Yarisi: +%16,7. Silah degismez, atis hizi artar; boylece Makineli Kulesi ayni silah kumesini kullanabilir.
AL='Tank_Upgrade_ChinaTankAutoLoader'
yaz(U,'; Otomatik Doldurucu: +%33 hasar/sn yarisina indi (+%17). Bedeli: hiz -%15, fiyat +%15.'
 +yukselt(AL,'NWDoldurucu',60,3750,'SSAutoloader',(['Tank_ChinaTankBattleMaster'],'RateOfFire:16.67% Speed:-15% Cost:15%'),ses='BattleMasterTankVoiceUpgradeAutoLoader'))
yaz(C,yamadugme('Tank_Command_UpgradeChinaAutoLoader',TextLabel='CONTROLBAR:UpgradeNWDoldurucu',DescriptLabel='CONTROLBAR:ToolTipUpgradeNWDoldurucu'))
KZ=['Tank_ChinaTank'+x for x in('BattleMaster','Emperor','Gattling','Dragon','ECM')]+['Tank_ChinaVehicleSupplyTruck','Tank_ChinaVehicleDozer']
s='; Katmanli Zirh: degerler TOPLAM yazilir, ust kademe alttakinin yerine gecer (ModifierGroup).';b=''
for n,(kr,sr,c,m) in enumerate(((1500,40,10,5),(2000,60,15,10),(3000,80,25,15)),1):
    s+=yukselt(f'Upgrade_TankKatmanliZirh_L{n}',f'NWKatmanli{n}',sr,kr,f'NWSimgeKatmanli{n}',(KZ,f'Health:{c}% Cost:{m}% BuildTime:{m}%'),grup='TankKatmanliZirh',duzey=n,on_=f'Upgrade_TankKatmanliZirh_L{n-1}' if n>1 else None)
for n in(3,2,1):b+=ydugme(f'Tank_Command_UpgradeNWKatmanli{n}',f'Upgrade_TankKatmanliZirh_L{n}',f'NWKatmanli{n}',f'NWSimgeKatmanli{n}',**({'NextLevelButton':f'Tank_Command_UpgradeNWKatmanli{n+1}'} if n<3 else {}))
yaz(U,s);yaz(C,b)
for k in IKI('Tank_ChinaWarFactoryCommandSet'):koy(k,9,'Tank_Command_UpgradeNWKatmanli1')

# ==== personel tasiyicilar: Tank ve Nukleer =======================================================
TK=1400;TC=240
def tasiyici(o,fiyat,can,hiz,lk):
    x=O[o];bt=next(t for t,(m,_) in x.mod.items() if m=='ActiveBody');tt=next(t for t,(m,_) in x.mod.items() if m=='TransportContain');at,am,ai_=ai(o)
    tc=[' = '.join((a[0],' '.join(a[1:]))) for a in x.mod[tt][1]];tc=['Slots = 4' if a.startswith('Slots') else a.rsplit(' ',1)[0]+' 4' if a.startswith('InitialPayload') else a for a in tc]
    return nesne(o,alan(BuildCost=fiyat)+degis(bt,'ActiveBody',bt+'_Cin2',[f'MaxHealth               = {can}.0',f'InitialHealth           = {can}.0',f'SubdualDamageCap        = {can*2}','SubdualDamageHealRate   = 500','SubdualDamageHealAmount = 50'],'Body')
     +degis(tt,'TransportContain',tt+'_Cin2',tc)+degisAI(at,am,at+'_Cin2',ai_,{**lokolar(o),'SET_NORMAL':lk}))
yaz(C,yamadugme('Nuke_Command_ConstructChinaVehicleTroopCrawler',DescriptLabel='CONTROLBAR:ToolTipConstructNWNukeCrawler'))
yaz(T,'; ---- Personel tasiyici (ozgun: 8 asker, 1400 kredi, 240 can, hiz 40). Tank: 4 asker, +%25 can, +%10 fiyat, -%10 hiz. Nukleer: 4 asker, -%10 fiyat, +%10 hiz ----'
 +loko('NWTankCrawlerLocomotor','TroopCrawlerLocomotor',.9)+loko('NWNukeCrawlerLocomotor','TroopCrawlerLocomotor',1.1)
 +tasiyici('Tank_ChinaVehicleTroopCrawler',yuk5(TK*1.1),round(TC*1.25),.9,'NWTankCrawlerLocomotor')+tasiyici('Nuke_ChinaVehicleTroopCrawler',yuk5(TK*.9),TC,1.1,'NWNukeCrawlerLocomotor'))

# ==== Helix: Ka-27/Ka-32 burunlu kendi modelimiz ve Helix Zirhi ====================================
s='; ---- Helix: yeni govde (yuvarlak burun, genis cam, cene radomu). Silah, can, hiz, tasima ayni. Kule, Gatling ve siginak eki CHASSISBONE kemigine oturur ----'
for p in CIN:
    o=p+'ChinaVehicleHelix'
    s+=nesne(o,alan(SelectPortrait='NWHelix_L',ButtonImage='NWHelix_B')+degis('ModuleTag_01','W3DOverlordAircraftDraw','ModuleTag_01_Cin2',['ParticlesAttachedToAnimatedBones = Yes','OkToChangeModelColor = Yes','DefaultConditionState','  Model             = NWHelix','  Animation         = NWHelix.NWHelix','  AnimationMode     = LOOP','  WeaponFireFXBone  = PRIMARY Muzzle03','  WeaponMuzzleFlash = PRIMARY TurretFX03','  HideSubObject     = BombWing','End',
     'ConditionState = REALLYDAMAGED','  Model             = NWHelix_D','  Animation         = NWHelix_D.NWHelix_D','  AnimationMode     = LOOP','End','ConditionState = RUBBLE','  Model             = NWHelix_D','  Animation         = NWHelix_D.NWHelix_D','  AnimationMode     = LOOP','End'],'Draw')+kaldir('ModuleTag_BlackNapalmParts'))
yaz(T,s);HZ='Upgrade_NWHelixZirhi'
yaz(U,yukselt(HZ,'NWHelixZirhi',40,1500,'NWSimgeHelixZirhi',([p+'ChinaVehicleHelix' for p in CIN],'Health:15% Speed:-15% Cost:15%')))
yaz(C,ydugme('NW_Command_UpgradeHelixZirhi',HZ,'NWHelixZirhi','NWSimgeHelixZirhi')+''.join(yamadugme(p+'Command_ConstructChinaVehicleHelix',ButtonImage='NWHelix_B') for p in CIN))
for p in CIN:
    assert p+'Command_ConstructChinaVehicleHelix' in TB['CommandButton'],p
    for k in IKI(p+'ChinaAirfieldCommandSet'):koy(k,4,'NW_Command_UpgradeHelixZirhi')

# ==== H-6 ve Genis Havalimani =====================================================================
B=dict((x[0],x[1]) for x in TB['Weapon']['ChinaCarpetBombWeapon']);assert (B['PrimaryDamage'],B['PrimaryDamageRadius'])==('300.0','75.0')
def bombasil(ad,ocl):return silah(ad,('PrimaryDamage','0.1'),('PrimaryDamageRadius','0.0'),('AttackRange','90.0'),('AcceptableAimDelta','45'),('DamageType','EXPLOSION'),('DeathType','EXPLODED'),('WeaponSpeed','99999'),('ProjectileObject','NONE'),('FireOCL',ocl),('RadiusDamageAffects','ENEMIES NEUTRALS'),
 ('AntiAirborneVehicle','No'),('AntiAirborneInfantry','No'),('AntiGround','Yes'),('ClipSize','10'),('DelayBetweenShots','300'),('ClipReloadTime','20000'),('AutoReloadsClip','RETURN_TO_BASE'),('ShowsAmmoPips','Yes'))
# Donus 85, nisan konisi 45: Fortress ile ayni (kaynak/abd); 50 / 15 iken bombalarin yarisi hedefin uzagina dusuyordu (test/bombasim.py).
yaz(W,'; H-6: Cin hali bombardimani gucunun aynisi (10 bomba, 300 ms arayla; hasar 300, yaricap 75). Hasari FireOCL\'nin biraktigi bombalar verir.'+bombasil('NWH6BombRun','OCL_NWH6Bomb')+bombasil('NWH6NukeBombRun','OCL_NWH6NukeBomb'))
def bomba(ocl,n):return f'\nObjectCreationList {ocl}\n  CreateObject\n    Offset                = X:0 Y:0 Z:-8\n    ObjectNames           = {n}\n    IgnorePrimaryObstacle = Yes\n    Disposition           = LIKE_EXISTING\n    Count                 = 1\n  End\nEnd\n'
yaz(L,bomba('OCL_NWH6Bomb','NWH6Bomb')+bomba('OCL_NWH6NukeBomb','NWH6NukeBomb')+'''
ObjectCreationList OCL_NWH6Wreck
  CreateObject
    ObjectNames          = NWH6Hulk
    Count                = 1
    Disposition          = SEND_IT_FLYING
    DispositionIntensity = 0.3
  End
End
''')
yaz(T,'; ---- H-6 bombalari: general gucunun bombasi, guc sayacina bagli degil ----'+''.join(reskin(a,b)+nesne(a,kaldir('ModuleTag_07')) for a,b in(('NWH6Bomb','ChinaCarpetBomb'),('NWH6NukeBomb','Nuke_ChinaCarpetBomb'))))
uc='  ParticleSysBone  = Wingtip01 JetContrail\n  ParticleSysBone  = Wingtip02 JetContrail\n';hs='  ParticleSysBone  = Smoke01 JetSmoke\n  ParticleSysBone  = Smoke02 JetSmoke\n';dm='  Model            = NWH6_D\n';par='  ParticleSysBone  = Engine01 JetExhaust\n  ParticleSysBone  = Engine02 JetExhaust\n'
cz=lambda k,s:f'ConditionState = {k}\n{s}End\n'
H6=('OkToChangeModelColor = Yes\nLandingGearSubObject = LANDINGGEAR\nLandingGearUpHeight  = 12.0\nDefaultConditionState\n  Model            = NWH6\n  WeaponLaunchBone = PRIMARY WeaponA\nEnd\n'+cz('JETEXHAUST',uc)+cz('JETEXHAUST JETAFTERBURNER',uc)+cz('REALLYDAMAGED',dm+hs)+cz('REALLYDAMAGED JETEXHAUST',dm+hs+uc)
    +cz('REALLYDAMAGED JETEXHAUST JETAFTERBURNER',dm+hs+uc)+cz('RUBBLE',dm)+cz('RUBBLE JETEXHAUST JETAFTERBURNER',dm+par+uc)).strip().split('\n')
OLUM=['DestructionDelay               = 99999999','FallHowFast                    = 60.0%','RollRate                       = 0.08','RollRateDelta                  = 100%','PitchRate                      = 0.0','FXInitialDeath                 = FX_JetBigDeathInitial','DelaySecondaryFromInitialDeath = 900','FXSecondary                    = FX_BigPlaneDeath',
 'FXHitGround                    = FX_JetDeathHitGround','DelayFinalBlowUpFromHitGround  = 200','FXFinalBlowUp                  = FX_JetDeathFinalBlowUp','OCLFinalBlowUp                 = OCL_NWH6Wreck','FXOnGroundDeath                = FX_JetOnGroundDeath','OCLOnGroundDeath               = OCL_NWH6Wreck']
yaz(T,reskin('NWH6Hulk','ChinaJetMIGHulk')+nesne('NWH6Hulk',degis('ModuleTag_01','W3DModelDraw','ModuleTag_01_Cin2',['DefaultConditionState','  Model         = NWH6_D','  HideSubObject = LANDINGGEAR','End'],'Draw')+kaldir('ModuleTag_AircraftArmorParts')))
JB='Boss_JetMIG'           # Cin oyuncusunun kendi MiG'i olmasin: ayni kaynaktan reskin motorda ayni birim sayilir, 4 siniri MiG'leri de sayardi
CAN=round(O['ChinaJetMIG'].can()*3);FO='Upgrade_NWSerpinti'
def h6(p):
    o=p+'NWH6';nuk=p=='Nuke_';gun=lambda a:(('Weapon','PRIMARY '+a),)
    at,am,ai_=ai(JB)
    return reskin(o,JB)+nesne(o,alan(SelectPortrait='NWH6_L',ButtonImage='NWH6_B',UpgradeCameo1=FO if nuk else 'NONE',UpgradeCameo2='NONE',DisplayName='OBJECT:NWH6',Side=SIDE[p],BuildCost=4000,BuildTime='45.0',MaxSimultaneousOfType=4,CommandSet='NWH6CommandSet',Geometry='BOX',GeometryIsSmall='Yes',GeometryMajorRadius='27.0',GeometryMinorRadius='24.0',GeometryHeight='9.0',SoundAmbient='B52AmbientLoop')
     +on(p+'NWGenisUs')+silahseti('None',*gun('NWH6BombRun'))+silahseti('PLAYER_UPGRADE',*gun('NWH6NukeBombRun' if nuk else 'NWH6BombRun'))+degis('ModuleTag_01','W3DModelDraw','ModuleTag_01_Cin2',H6,'Draw')
     +degis('ModuleTag_02','ActiveBody','ModuleTag_02_Cin2',[f'MaxHealth     = {CAN}.0',f'InitialHealth = {CAN}.0'],'Body')+degis('ModuleTag_03','JetSlowDeathBehavior','ModuleTag_03_Cin2',OLUM)
     +degisAI(at,am,at+'_Cin2',['OutOfAmmoDamagePerSecond = 10%','TakeoffDistForMaxLift    = 0%','TakeoffPause             = 800','MinHeight                = 5','ReturnToBaseIdleTime     = 10000'],{**lokolar(JB),'SET_NORMAL':'NWH6Locomotor'})
     +kaldir('ModuleTag_04','ModuleTag_10')+(ekle('WeaponSetUpgrade','ModuleTag_Serpinti_Cin2','TriggeredBy = '+FO) if nuk else ''))
yaz(T,f'''; ---- H-6: 4000 kredi, can {CAN} (MiG x 3), oyuncu basina en cok 4, yukseltme almaz ----
Locomotor NWH6Locomotor
  Surfaces                     = AIR
  Appearance                   = WINGS
  Speed                        = 105
  SpeedDamaged                 = 75
  MinSpeed                     = 60
  Acceleration                 = 60
  AccelerationDamaged          = 30
  Braking                      = 10
  TurnRate                     = 85
  TurnRateDamaged              = 68
  MinTurnSpeed                 = 80
  Lift                         = 120
  LiftDamaged                  = 80
  PreferredHeight              = 100
  ZAxisBehavior                = SURFACE_RELATIVE_HEIGHT
  CirclingRadius               = 140
  AirborneTargetingHeight      = 30
  AllowAirborneMotiveForce     = Yes
  Apply2DFrictionWhenAirborne  = Yes
  LocomotorWorksWhenDead       = Yes
  PitchInDirectionOfZVelFactor = 1.0
  LateralVelocityRollFactor    = 0.1
  PitchStiffness               = 0.5
  PitchDamping                 = 0.9
  RollStiffness                = 0.2
  RollDamping                  = 0.9
End
'''+''.join(h6(p) for p in CIN))
def bina_ciz(m,duman=(),guc=False,ates=2):          # saglam, hasarli, yikik ve insaat halleri
    d,e=m+'_D',m+'_E';ps=lambda *q:''.join(f'        ParticleSysBone = {a} {b}\n' for a,b in q);bu=ps(*duman)
    hs=bu+ps(('Smoke01','SmolderingSmoke'),('Smoke02','SmolderingSmoke'),('Fire01','SmolderingFire'));ha=ps(('Smoke01','SmokeFactionLarge'),('Smoke02','SmolderingSmoke'),('Fire01','SmolderingFireLarge'),('Fire02','SmolderingFire'),('Spark01','SparksLarge'));kv=ps(('Spark01','LiveWireSparks'))
    dur=lambda k,x,s:f'      ConditionState = {k}\n        Model           = {x}\n{s}      End\n';an=f'        Animation       = {m}.{m}\n        AnimationMode   = LOOP\n' if guc else '';ad=f'        Animation       = {d}.{d}\n        AnimationMode   = LOOP\n' if guc else ''
    ins=lambda k,x:f'      ConditionState = AWAITING_CONSTRUCTION PARTIALLY_CONSTRUCTED ACTIVELY_BEING_CONSTRUCTED{k}\n        Model = {x}\n        Flags = ADJUST_HEIGHT_BY_CONSTRUCTION_PERCENT\n      End\n'
    s=dur('NONE',m,an+bu)+dur('DAMAGED',d,ad+hs)+dur('REALLYDAMAGED RUBBLE',e,ha);al=['AWAITING_CONSTRUCTION DAMAGED','AWAITING_CONSTRUCTION REALLYDAMAGED','SOLD','SOLD DAMAGED','SOLD REALLYDAMAGED']
    if guc:s+=dur('POWER_PLANT_UPGRADED',m,an+bu+kv)+dur('DAMAGED POWER_PLANT_UPGRADED',d,ad+hs+kv)+dur('REALLYDAMAGED RUBBLE POWER_PLANT_UPGRADED',e,ha);al+=['SOLD POWER_PLANT_UPGRADED','SOLD DAMAGED POWER_PLANT_UPGRADED','SOLD REALLYDAMAGED POWER_PLANT_UPGRADED']
    return ('OkToChangeModelColor = Yes\n'+s+ins('',m)+ins(' DAMAGED',d)+ins(' REALLYDAMAGED',e)+'      ConditionState = AWAITING_CONSTRUCTION\n        Model = NONE\n      End\n'+''.join(f'      AliasConditionState = {x}\n' for x in al)).strip().split('\n')
def hoparlor(cam,m):return f'  UpgradeCameo{cam} = Upgrade_NWHoparlor\n'+ekle('W3DModelDraw','ModuleTag_HoparlorCiz_Unite','OkToChangeModelColor = Yes','DefaultConditionState','  Model = NONE','End','ConditionState = RIDER8',f'  Model = {m}','End','ConditionState = RIDER8 SOLD','  Model = NONE','End',tur='Draw')\
 +ekle('ModelConditionUpgrade','ModuleTag_HoparlorGor_Unite','TriggeredBy   = Upgrade_NWHoparlor','ConditionFlag = RIDER8')+ekle('ObjectCreationUpgrade','ModuleTag_HoparlorYayin_Unite','TriggeredBy   = Upgrade_NWHoparlor','UpgradeObject = OCL_NWHoparlorYayin')
def us(p):
    o=p+'NWGenisUs';HB='Tank_ChinaAirfield' if p=='' else 'ChinaAirfield'     # tarafin kendi Hava Ussu degil: yoksa MiG ve Helix icin onun yerine sayilirdi
    ks=('Infa_' if p=='Infa_' else '')+'NWGenisUsCommandSet';x=O[HB]
    return reskin(o,HB)+nesne(o,alan(SelectPortrait='NWGenisUs_L',ButtonImage='NWGenisUs_B',DisplayName='OBJECT:NWGenisUs',Side=SIDE[p],BuildCost=deger(p+'ChinaAirfield','BuildCost'),CommandSet=ks,GeometryMajorRadius='112.0',GeometryMinorRadius='78.0',GeometryHeight='27.0')+on(p+'ChinaPropagandaCenter')
     +degis('ModuleTag_01','W3DModelDraw','ModuleTag_01_Cin2',bina_ciz('NWGenisUs'),'Draw')+kaldir('ModuleTag_02','ModuleTag_03','ModuleTag_04','ModuleTag_05','ModuleTag_06','ModuleTag_07','ModuleTag_08','ModuleTag_Fracture','ModuleTag_UpgradeProp_ACAR')
     +degis('ModuleTag_10','ParkingPlaceBehavior','ModuleTag_10_Cin2',['HealAmountPerSecond = 10','NumRows             = 2','NumCols             = 1','HasRunways          = Yes','ApproachHeight      = 50'])
     +degis('ModuleTag_11','ProductionUpdate','ModuleTag_11_Cin2',['NumDoorAnimations            = 2','DoorOpeningTime              = 2000','DoorWaitOpenTime             = 3000','DoorCloseTime                = 2000','ConstructionCompleteDuration = 1000'])
     +degis('ModuleTag_25','CommandSetUpgrade','ModuleTag_25_Cin2',[f'CommandSet  = {ks}Upgrade','TriggeredBy = Upgrade_ChinaMines'])+(hoparlor(1,'NWHopGH') if p=='Infa_' else ''))
yaz(T,'; ---- Genis Havalimani: tek genis pist (iki kat), iki buyuk hangar; NumCols = pist, NumRows = pist basina park. Yalniz H-6 uretir ----'+''.join(us(p) for p in CIN))
s=dugme('NW_Command_HaliBombardimani','FIRE_WEAPON',WeaponSlot='PRIMARY',Options='OK_FOR_MULTI_SELECT NEED_TARGET_POS',TextLabel='CONTROLBAR:NWHaliBombardimani',ButtonImage='SNCBomber',ButtonBorderType='ACTION',DescriptLabel='CONTROLBAR:ToolTipNWHaliBombardimani',RadiusCursorType='CARPETBOMB',InvalidCursorName='GenericInvalid')
for p in CIN:
    s+=dugme(p+'Command_ConstructNWH6','UNIT_BUILD',Object=p+'NWH6',TextLabel='CONTROLBAR:ConstructNWH6',ButtonImage='NWH6_B',ButtonBorderType='BUILD',DescriptLabel='CONTROLBAR:ToolTipConstructNWH6')
    s+=dugme(p+'Command_ConstructNWGenisUs','DOZER_CONSTRUCT',Object=p+'NWGenisUs',TextLabel='CONTROLBAR:ConstructNWGenisUs',ButtonImage='NWGenisUs_B',ButtonBorderType='BUILD',DescriptLabel='CONTROLBAR:ToolTipConstructNWGenisUs')
    koy(p+'ChinaDozerCommandSet',13,p+'Command_ConstructNWGenisUs')
yaz(C,s)
KUME['NWH6CommandSet']={1:'NW_Command_HaliBombardimani',11:'Command_AttackMove',13:'Command_Guard',14:'Command_Stop'}
# dort taraf ayni kumeyi kullanamaz: H-6 dugmesi tarafin kendi nesnesini uretir
for p in CIN:
    for y,m in(('','Command_UpgradeChinaMines'),('Upgrade','Command_UpgradeEMPMines')):KUME[p+'NWGenisUsCommandSet'+y]={1:p+'Command_ConstructNWH6',12:m,13:'Command_SetRallyPoint',14:'Command_Sell',**({11:'NW_Command_Hoparlor'} if p=='Infa_' else {})}
for d in(T,):K[d]=K[d].replace('CommandSet          = NWGenisUsCommandSet','CommandSet          = @KUME@').replace('CommandSet  = NWGenisUsCommandSetUpgrade','CommandSet  = @KUME@Upgrade')
b=K[T].split('\nObject ')
for i,x in enumerate(b):
    n=x.split('\n')[0]
    if n.endswith('NWGenisUs'):b[i]=x.replace('@KUME@',n[:-len('NWGenisUs')]+'NWGenisUsCommandSet')
K[T]='\nObject '.join(b);assert '@KUME@' not in K[T]

# ==== Yesil Enerji: Nukleer general disinda ========================================================
yaz(W,'; Yesil Enerji yikilinca: Nukleer Reaktorun patlamasi kadar hasar (400/50), radyasyon yok.'+silah('NWYesilOlum',*[(x[0],'FX_StructureMediumDeath' if x[0]=='FireFX' else ' '.join(x[1:])) for x in TB['Weapon']['ChinaPowerPlantDeathWeapon'] if x[0]!='FireOCL']))
s='; ---- Yesil Enerji: ruzgar gulu + gunes paneli + jeotermal. Fiyat, enerji ve asiri yukleme Nukleer Reaktorle ayni ----'
for p in('','Tank_','Infa_'):
    o=p+'ChinaPowerPlant';assert (deger(o,'EnergyProduction'),deger(o,'EnergyBonus'))==('10','5')
    s+=nesne(o,alan(SelectPortrait='NWYesil_L',ButtonImage='NWYesil_B',DisplayName='OBJECT:NWYesil')+degis('ModuleTag_01','W3DModelDraw','ModuleTag_01_Cin2',bina_ciz('NWYesil',(('Buhar01','SteamVent'),('Buhar02','SteamVent')),True),'Draw')+kaldir('ModuleTag_02','ModuleTag_03','ModuleTag_04','ModuleTag_Fracture')
     +degis('ModuleTag_09','FireWeaponWhenDeadBehavior','ModuleTag_09_Cin2',['DeathWeapon  = NWYesilOlum','StartsActive = Yes']))
yaz(T,s)
yaz(C,''.join(yamadugme(p+'Command_ConstructChinaPowerPlant',TextLabel='CONTROLBAR:ConstructNWYesil',ButtonImage='NWYesil_B',DescriptLabel='CONTROLBAR:ToolTipConstructNWYesil') for p in('','Tank_','Infa_'))
 +yamadugme('Command_Overcharge',TextLabel='CONTROLBAR:NWBatarya',ButtonImage='NWSimgeBatarya',DescriptLabel='CONTROLBAR:ToolTipNWBatarya'))

# ==== Nukleer general: reaktor, basliklar, serpinti ================================================
NR='Nuke_ChinaPowerPlant';NG='NWNukeGelismisReaktor';RY='Upgrade_NWGelismisReaktor';assert deger(NR,'EnergyProduction')=='18'
yaz(U,'; Reaktor basina: ReplaceObjectUpgrade binayi eski Gelismis Nukleer Reaktorle degistirir.'+yukselt(RY,'NWGelismisReaktor',15,500,'SNAdvReactor',tur='OBJECT'))
yaz(T,'; ---- Nukleer general: standart Nukleer Reaktor (1000 kredi, 10 enerji); 500 krediyle Gelismis Nukleer Reaktor (18 enerji, asiri yuklemede +9) ----'
 +reskin(NG,NR)+nesne(NG,alan(BuildCost=1500))      # once kopya: 18/9 degerlerini tasir; reskin oldugu icin on kosullarda reaktor sayilir
 +nesne(NR,alan(SelectPortrait='SNReactor_L',ButtonImage='SNReactor',DisplayName='OBJECT:NuclearReactor',BuildCost=deger('ChinaPowerPlant','BuildCost'),EnergyProduction=10,EnergyBonus=5,CommandSet='NWNukeReaktorCommandSet')
  +degis('ModuleTag_25','CommandSetUpgrade','ModuleTag_25_Cin2',['CommandSet  = NWNukeReaktorCommandSetUpgrade','TriggeredBy = Upgrade_ChinaMines'])+ekle('ReplaceObjectUpgrade','ModuleTag_Reaktor_Cin2','TriggeredBy   = '+RY,'ReplaceObject = '+NG)))
yaz(C,ydugme('NW_Command_UpgradeGelismisReaktor',RY,'NWGelismisReaktor','SNAdvReactor','OBJECT_UPGRADE',Options='OK_FOR_MULTI_SELECT')
 +yamadugme('Nuke_Command_ConstructChinaPowerPlant',TextLabel='CONTROLBAR:ConstructChinaPowerPlant',ButtonImage='SNReactor',DescriptLabel='CONTROLBAR:ToolTipConstructNWReaktor'))
for y in('','Upgrade'):kume('NWNukeReaktorCommandSet'+y,'ChinaPowerPlantCommandSet'+y);koy('NWNukeReaktorCommandSet'+y,2,'NW_Command_UpgradeGelismisReaktor')
MB='Upgrade_NWCokluBaslik'
yaz(U,'; Coklu Nukleer Basliklar: 15000 kullanicinin yazdigi bedel. Hasar ve yaricap +%30 patlama modulunde (NeutronMissile). Ek bedel: silo fiyati +%9.'
 +yukselt(MB,'NWCokluBaslik',60,15000,'NWSimgeCokluBaslik',(['Nuke_ChinaNuclearMissileLauncher'],'Cost:9%'))+yukselt(FO,'NWSerpinti',60,3750,'NWSimgeSerpinti',(['Nuke_NWH6'],'Cost:9% BuildTime:9%')))
mt,(mm,mi)=next((t,v) for t,v in O['NeutronMissile'].mod.items() if v[0]=='NeutronMissileSlowDeathBehavior');temel=[' = '.join((x[0],' '.join(x[1:]))) for x in mi];ST='STATUS_RIDER8'
def buyut(x):
    a=x[0];v=' '.join(x[1:]);k=a.startswith('Blast') and a.endswith(('InnerRadius','OuterRadius','MaxDamage','MinDamage')) or a=='ScorchMarkSize'
    return f'{a} = {round(float(v)*1.3,1):g}' if k else f'{a} = {v}'
yaz(T,f'''; ---- Coklu Nukleer Basliklar: fuzeye yukseltmeyle {ST} biti verilir; iki patlama modulunden biri bitsizken, oteki bitliyken calisir (DieMuxData) ----
; Yan patlamalar goruntudur (hasar ortadaki modulde): FX_Nuke parlamasinin beyaz cekirdegi ~125 birim yaricapli, bu yuzden 230 birim yana ve 1.5 / 3 saniye sonraya konur.
; Fuze butun taraflarda ortaktir; yukseltmeyi yalniz Nukleer general alabildigi icin otekiler degismez.'''
 +nesne('NeutronMissile',degis(mt,mm,mt+'_Cin2',temel+['ExemptStatus = '+ST])+ekle(mm,'ModuleTag_CokluBaslik_Cin2',*[buyut(x) for x in mi],'OCL = INITIAL OCL_NWYanPatlama','RequiredStatus = '+ST)+ekle('StatusBitsUpgrade','ModuleTag_CokluBit_Cin2','TriggeredBy = '+MB,'StatusToSet = '+ST))
 +''.join(reskin(a,'NWCinEleGecirVeren')+nesne(a,kaldir('ModuleTag_Ver_Unite')+degis('ModuleTag_Omur_Unite','LifetimeUpdate','ModuleTag_Omur_Cin2',[f'MinLifetime = {ms}',f'MaxLifetime = {ms}'])+ekle('FXListDie','ModuleTag_Patla_Cin2','DeathTypes = ALL','DeathFX    = FX_Nuke')) for a,ms in(('NWYanPatlama1',1500),('NWYanPatlama2',3000))))
yaz(L,'\nObjectCreationList OCL_NWYanPatlama\n'+''.join(f'  CreateObject\n    Offset      = X:{x} Y:{y} Z:0\n    ObjectNames = {n}\n    Count       = 1\n    Disposition = ON_GROUND_ALIGNED\n  End\n' for n,x,y in(('NWYanPatlama1',200,115),('NWYanPatlama2',-200,115)))+'End\n')
yaz(C,ydugme('Nuke_Command_UpgradeNWCokluBaslik',MB,'NWCokluBaslik','NWSimgeCokluBaslik',Options='IGNORES_UNDERPOWERED')+ydugme('Nuke_Command_UpgradeNWSerpinti',FO,'NWSerpinti','NWSimgeSerpinti',Options='IGNORES_UNDERPOWERED'))
for k in IKI('Nuke_ChinaPropagandaCenterCommandSet'):koy(k,2,'Nuke_Command_UpgradeNWCokluBaslik','Nuke_Command_UpgradeChinaIsotopeStability')
for k in IKI('Nuke_ChinaNuclearMissileCommandSet'):koy(k,11,'Nuke_Command_UpgradeNWSerpinti','Command_UpgradeChinaTacticalNukeMig')
yaz(T,'; ---- Kalkan yukseltmelerin birim simgeleri ----'+''.join(nesne(o,''.join(f'  {a} = NONE\n' for a,b in O[o].f.items() if a.startswith('UpgradeCameo') and b[0]==u)) for o,u in(('Nuke_ChinaTankOverlord','Upgrade_ChinaIsotopeStability'),('Nuke_ChinaJetMIG','Upgrade_ChinaTacticalNukeMig')) if any(a.startswith('UpgradeCameo') and b[0]==u for a,b in O[o].f.items())))

# ==== Cin Piyade: Nisanci, Ozel Kuvvetler, Kevlar Zirh ============================================
PF='AmericaInfantryPathfinder';NS='Infa_NWNisanci';OK='Infa_NWOzelKuvvet';RG='ChinaInfantryRedguard';MN='Infa_ChinaInfantryMiniGunner'
ses={a:' '.join(b) for a,b in O[RG].f.items() if a.startswith('Voice')};eskises=[a for a in O[PF].f if a.startswith('Voice')]
USTSES={'VoiceSelect','VoiceMove','VoiceAttack','VoiceGuard','VoiceFear','VoiceAttackAir','VoiceGroupSelect','VoiceMeetEnemy','VoiceSelectElite','VoiceDefect','VoiceTaskComplete','VoiceTaskUnable'}   # nesne alani olanlar; otekiler UnitSpecificSounds blogundadir
sesi=lambda a:ses.get(a,ses['VoiceSelect' if a=='VoiceCreate' else 'VoiceMove'])
rif=TB['Weapon']['USAPathfinderSniperRifle'];g=lambda w,a:float(next(x[1] for x in TB['Weapon'][w] if x[0]==a))
yaz(W,'; Nisanci: Pathfinder tufegi, menzil -%15'+silah('NWNisanciTufek',*[(x[0],f'{float(x[1])*.85:g}' if x[0]=='AttackRange' else ' '.join(x[1:])) for x in rif if x[0]!='WeaponBonus'])
 +'\n; Ozel Kuvvetler: Mini Gunner silahinin her asamada hasari +%15 (ucaga ates edemez)'+silah('NWOzelKuvvetTufek',*[(x[0],f'{float(x[1])*1.15:g}' if x[0]=='PrimaryDamage' else 'RedGuardWeapon' if x[0]=='FireSound' else ' '.join(x[1:])) for x in TB['Weapon']['Infa_MiniGunnerGun']]))
def olumfx(o,fx,yeni):                              # olum seslerini Cin askerininkiyle degistirir
    s=''
    for t,(m,i) in O[o].mod.items():
        if m=='SlowDeathBehavior' and any(fx in x for x in i):s+=degis(t,m,t+'_Cin2',[' = '.join((x[0],' '.join(yeni if y==fx else y for y in x[1:]))) for x in i])
    return s
at,am,ai_=ai(PF);cik=[t for t,(m,i) in O[PF].mod.items() if any(x[0]=='TriggeredBy' for x in i) or m=='AutoFindHealingUpdate']
yaz(T,'; ---- Nisanci: Pathfinder\'in Cin karsiligi. Dururken gizli, gizlileri sezer; menzil -%15, hiz -%10, fiyat -%10 ----'+loko('NWNisanciLocomotor',O[PF].loco['SET_NORMAL'][0],.9)
 +reskin(NS,PF)+nesne(NS,alan(DisplayName='OBJECT:NWNisanci',Side=SIDE['Infa_'],BuildCost=yuk5(f(PF,'BuildCost')*.9),CommandSet='NWNisanciCommandSet',UpgradeCameo1='Upgrade_NWKevlar',UpgradeCameo2='NONE',**{a:sesi(a) for a in eskises if a in USTSES})+'  UnitSpecificSounds\n'+''.join(f'    {a:<18} = {sesi(a)}\n' for a in eskises if a not in USTSES)+'  End\n'
  +on('Infa_ChinaBarracks','Infa_ChinaPropagandaCenter')+silahseti('None',('Weapon','PRIMARY NWNisanciTufek'))+zirhseti('None','InfGen_HumanArmor')+zirhseti('PLAYER_UPGRADE','InfGen_HumanArmor')
  +degisAI(at,am,at+'_Cin2',ai_,{**lokolar(PF),'SET_NORMAL':'NWNisanciLocomotor'})+kaldir(*cik)+olumfx(PF,'FX_PathfinderDie','FX_RedGuardDie')))
at,am,ai_=ai(RG);can=round(O[MN].can()*1.3)
yaz(T,f'; ---- Ozel Kuvvetler: Mini Gunner\'dan +%30 can ({can}), +%10 hiz, +%15 hasar, +%30 fiyat. Goruntu Red Guard; bu general Red Guard uretmez ----'+loko('NWOzelKuvvetLocomotor',O[MN].loco['SET_NORMAL'][0],1.1)
 +reskin(OK,RG)+nesne(OK,alan(DisplayName='OBJECT:NWOzelKuvvet',Side=SIDE['Infa_'],BuildCost=yuk5(f(MN,'BuildCost')*1.3),BuildTime='12.0',CommandSet='NWOzelKuvvetCommandSet',UpgradeCameo1='Upgrade_Fanaticism',UpgradeCameo2='Upgrade_InfantryCaptureBuilding',UpgradeCameo3='Upgrade_NWKevlar')
  +on('Infa_ChinaBarracks','Infa_ChinaPropagandaCenter')+silahseti('None',('Weapon','PRIMARY NWOzelKuvvetTufek'),('Weapon','SECONDARY RangerFlashBangGrenadeWeapon'),('AutoChooseSources','PRIMARY FROM_SCRIPT FROM_AI DEFAULT_SWITCH_WEAPON'),('AutoChooseSources','SECONDARY FROM_SCRIPT FROM_AI'))
  +zirhseti('None','InfGen_HumanArmor')+degis('ModuleTag_02_Reforged','ActiveBody','ModuleTag_02_Cin2',[f'MaxHealth     = {can}.0',f'InitialHealth = {can}.0'],'Body')
  +degis('ModuleTag_03','VeterancyGainCreate','ModuleTag_03_Cin2',['StartingLevel   = ELITE','ScienceRequired = Infa_SCIENCE_RedGuardTraining'])+degisAI(at,am,at+'_Cin2',ai_,{'SET_NORMAL':'NWOzelKuvvetLocomotor'})
  +kaldir('ModuleTag_NationalismParts')+ekle('VeterancyGainCreate','ModuleTag_Kidem_Cin2','StartingLevel = VETERAN')+ekle('LockWeaponCreate','ModuleTag_Kilit_Cin2','SlotToLock = PRIMARY')))
yaz(U,yukselt('Upgrade_NWKevlar','NWKevlar',60,3750,'NWSimgeKevlar',([n for n,x in O.items() if n.startswith('Infa_ChinaInfantry')]+[NS,OK],'Health:25% Speed:-10% Cost:10%')))
yaz(C,ydugme('Infa_Command_UpgradeNWKevlar','Upgrade_NWKevlar','NWKevlar','NWSimgeKevlar')
 +dugme('Infa_Command_ConstructNWNisanci','UNIT_BUILD',Object=NS,TextLabel='CONTROLBAR:ConstructNWNisanci',ButtonImage='SAPathfinder1',ButtonBorderType='BUILD',DescriptLabel='CONTROLBAR:ToolTipConstructNWNisanci')
 +dugme('Infa_Command_ConstructNWOzelKuvvet','UNIT_BUILD',Object=OK,TextLabel='CONTROLBAR:ConstructNWOzelKuvvet',ButtonImage='SNRedGuard',ButtonBorderType='BUILD',DescriptLabel='CONTROLBAR:ToolTipConstructNWOzelKuvvet')
 +dugme('NW_Command_OzelKuvvetTufek','SWITCH_WEAPON',WeaponSlot='PRIMARY',Options='CHECK_LIKE OK_FOR_MULTI_SELECT',TextLabel='CONTROLBAR:NWOzelTufek',ButtonImage='SSMachineGun',ButtonBorderType='ACTION',DescriptLabel='CONTROLBAR:ToolTipNWOzelTufek')
 +dugme('NW_Command_OzelKuvvetFlashbang','SWITCH_WEAPON',WeaponSlot='SECONDARY',Options='CHECK_LIKE OK_FOR_MULTI_SELECT',TextLabel='CONTROLBAR:NWFlashbang',ButtonImage='SSFlashbang',ButtonBorderType='ACTION',DescriptLabel='CONTROLBAR:ToolTipNWFlashbang'))
KUME['NWNisanciCommandSet']={11:'Command_AttackMove',13:'Command_Guard',14:'Command_Stop'}
KUME['NWOzelKuvvetCommandSet']={1:'Command_ChinaInfantryRedGuardCaptureBuilding',2:'NW_Command_OzelKuvvetTufek',4:'NW_Command_OzelKuvvetFlashbang',11:'Command_AttackMove',13:'Command_Guard',14:'Command_Stop'}
for k in IKI('Infa_ChinaPropagandaCenterCommandSet'):koy(k,2,'Infa_Command_UpgradeNWKevlar')
for k in IKI('Infa_ChinaBarracksCommandSet'):koy(k,5,'Infa_Command_ConstructNWNisanci');koy(k,6,'Infa_Command_ConstructNWOzelKuvvet')

# ==== kumeler, goruntuler, dosyalar ===============================================================
yaz(C,'; ---- kumeler: dugmelerden sonra (ControlBar.cpp parseCommandButton) ----'+''.join(kumeyaz(k,h) for k,h in KUME.items()))
s='; Unite/cin2: dugme ve portre resimleri (kendi modellerimizin goruntusu) ile simgeler (kendi cizimimiz).\n'
img=lambda ad,dk,c:f'\nMappedImage {ad}\n  Texture = {dk}\n  TextureWidth = 256\n  TextureHeight = 256\n  Coords = {c}\n  Status = NONE\nEnd\n'
for m in('NWHelix','NWH6','NWGenisUs','NWYesil'):s+=img(m+'_L',m+'Resim.tga','Left:0 Top:0 Right:200 Bottom:160')+img(m+'_B',m+'Resim.tga','Left:0 Top:162 Right:100 Bottom:242')
for i,n in enumerate(('Hibrit','Tungsten','Makineli','HelixZirhi','Batarya','Katmanli1','Katmanli2','Katmanli3','CokluBaslik','Serpinti','Kevlar')):
    k,j=divmod(i,6);x,y=j%2*102,j//2*82;s+=img('NWSimge'+n,f'NWCin2Simge{k+1}.tga',f'Left:{x} Top:{y} Right:{x+100} Bottom:{y+80}')
open(f'{CIK}/ini/MappedImages/HandCreated/NWCin2Gorsel.ini','w',newline='\n').write(s)
y=f'{CIK}/cin2/ini-ek';os.makedirs(y,exist_ok=True)
for d,s in K.items():s.encode('ascii');open(f'{y}/{d}','w',newline='\n').write(s.rstrip()+'\n')
print({d:len(s) for d,s in K.items()},len(KUME),'kume')
