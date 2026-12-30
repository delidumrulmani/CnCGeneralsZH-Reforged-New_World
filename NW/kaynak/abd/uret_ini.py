#!/usr/bin/env python3
"""NW/unite/taarruz katmani: komur ve dogal gaz santralleri, tamir dronu ile dort pervaneli silahli dron, bombardiman ussu (B-1, B-52), SR-72.
   python3 uret_ini.py <bu katman olmadan kurulu Run> <EA INI koku> <cikti NW/unite> [--modelsiz]      Lisans: GPL-3.0-or-later
   Dron tasiyan araclar ve komut kumeleri kurulu halden okunur; sayilar asagidaki tabloda."""
import os,sys
sys.dont_write_bytecode=True;_B=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(_B,'..','..','..','test'))
import db
RUN,EA,CIK=sys.argv[1:4];MODEL='--modelsiz' not in sys.argv
D=db.yukle(RUN,EA);O,TB=D.objs,D.t
assert 'NWQuadDrone' not in O,'taban Run bu katmani icermemeli'
K={}
def yaz(d,s):K[d]=K.get(d,'')+s.strip('\n')+'\n\n'
T,C,W,U,L='TalentsReforged.ini','CommandSetReforged.ini','WeaponReforged.ini','UpgradeReforged.ini','ObjectCreationListReforged.ini'
for d in(T,C,W,U,L):yaz(d,'; Unite/taarruz: ABD santralleri, dronlar, bombardiman ussu, SR-72. kaynak/abd/uret_ini.py uretti; elle duzenlemeyin.')
def alan(**k):return ''.join(f'  {a:<20}= {b}\n' for a,b in k.items())
def nesne(o,s):return f'\nObject {o}\n{s}End\n'
def reskin(o,k):return f'\nObjectReskin {o} {k}\nEnd\n'
def ic(sat):return ''.join(f'      {x}\n' for x in sat)
def ekle(m,etk,*sat,**k):return f'  AddModule\n    Behavior = {m} {etk}\n'+ic([*sat,*(f'{a:<16} = {b}' for a,b in k.items())])+'    End\n  End\n'
def degis(eski,m,yeni,sat,tur='Behavior'):return f'  ReplaceModule {eski}\n    {tur} = {m} {yeni}\n'+ic(sat)+'    End\n  End\n'
def ciz(eski,sat):return f'  ReplaceModule {eski}\n    Draw = W3DModelDraw ModuleTag_01_Taarruz\n'+ic(sat)+'    End\n  End\n'
def kaldir(*t):return ''.join(f'  RemoveModule {x}\n' for x in t)
def can(etk,yuk,n):return ekle('MaxHealthUpgrade',etk,TriggeredBy=yuk,AddMaxHealth=f'{n}.0',ChangeType='PRESERVE_RATIO')
def silah(ad,*a):return f'\nWeapon {ad}\n'+''.join(f'  {k:<24}= {v}\n' for k,v in a)+'End\n'
def degisAI(eski,m,yeni,sat,loko):      # Locomotor dolu kumeye yazilmaz (AIUpdate.cpp parseLocomotorSet); yeni AI modulu bos baslar, satirlar blogun ICINDE verilir
    return f'  ReplaceModule {eski}\n    Behavior = {m} {yeni}\n'+ic(sat)+'    End\n'+''.join(f'    Locomotor = {a} {b}\n' for a,b in loko.items())+'  End\n'
def kume(ad,h):return f'\nCommandSet {ad}\n'+''.join(f'  {i:<2} = {h[i]}\n' for i in sorted(h))+'End\n'
def dugme(ad,komut,**k):return f'\nCommandButton {ad}\n  Command          = {komut}\n'+''.join(f'  {a:<16} = {b}\n' for a,b in k.items())+'End\n'
def yamadugme(ad,**k):return f'\nCommandButton {ad}\n'+''.join(f'  {a:<13} = {b}\n' for a,b in k.items())+'End\n'
def on(*n):return '  Prerequisites\n'+''.join(f'    Object = {x}\n' for x in n)+'  End\n'
M=lambda bizim,ea:bizim if MODEL else ea
def deger(o,a):return O[o].f[a][0]
yuv=lambda x:int(x+.5)

# ==== santraller ==================================================================================
# Cikis: komur = bugunku x 0,85; dogal gaz = bugunku. Yukseltme: +%25. Hepsi tam sayi (motor alani Int), en az 1.
SAN={}
for p in('','AirF_','Lazr_','SupW_'):
    o=p+'AmericaPowerPlant';e=int(deger(o,'EnergyProduction'));c=e if p=='SupW_' else yuv(e*.85);SAN[p]=(o,c,max(1,yuv(c*.25)),int(deger(o,'BuildCost')))
YUK='Upgrade_NWConverters';HP=80
yaz(U,f'''; Daha Iyi Donusturuculer: santral basina +%25 enerji, bedeli %10 can. Kontrol Cubuklari Turkiye ve Boss icin durur.
Upgrade {YUK}
  DisplayName = UPGRADE:NWConverters
  Type        = OBJECT
  BuildTime   = 20.0
  BuildCost   = 150
  ButtonImage = {M('NWSimgeDonusturucu','SSControlRods')}
End''')
def santral_ciz(m,duman):
    d,e=m+'_D',m+'_E';dm=''.join(f'        ParticleSysBone = Duman0{i+1} {x}\n' for i,x in enumerate(duman))
    hs=''.join(f'        ParticleSysBone = {a} {b}\n' for a,b in(('Smoke01','SmolderingSmoke'),('Smoke02','SmolderingSmoke'),('Fire01','SmolderingFireLarge')))
    ha=''.join(f'        ParticleSysBone = {a} {b}\n' for a,b in(('Smoke01','SmokeFactionLarge'),('Smoke02','SmolderingSmoke'),('Fire01','SmolderingFireLarge'),('Fire02','SmolderingFireLarge'),('Spark01','LiveWireSparks')))
    kiv='        ParticleSysBone = Spark01 LiveWireSparks\n';dur=lambda k,x,s:f'      ConditionState = {k}\n        Model           = {x}\n{s}      End\n'
    ins=lambda k,x:f'      ConditionState = AWAITING_CONSTRUCTION PARTIALLY_CONSTRUCTED ACTIVELY_BEING_CONSTRUCTED{k}\n        Model = {x}\n        Flags = ADJUST_HEIGHT_BY_CONSTRUCTION_PERCENT\n      End\n'
    return ['OkToChangeModelColor = Yes']+(dur('NONE',m,dm)+dur('DAMAGED',d,dm+hs)+dur('REALLYDAMAGED RUBBLE',e,ha)+dur('POWER_PLANT_UPGRADED',m,dm+kiv)+dur('DAMAGED POWER_PLANT_UPGRADED',d,dm+hs+kiv)+dur('REALLYDAMAGED RUBBLE POWER_PLANT_UPGRADED',e,ha)
     +ins('',m)+ins(' DAMAGED',d)+ins(' REALLYDAMAGED',e)+'      ConditionState = AWAITING_CONSTRUCTION\n        Model = NONE\n      End\n'+''.join(f'      AliasConditionState = {x}\n' for x in('AWAITING_CONSTRUCTION DAMAGED','AWAITING_CONSTRUCTION REALLYDAMAGED','SOLD','SOLD DAMAGED','SOLD REALLYDAMAGED','SOLD POWER_PLANT_UPGRADED','SOLD DAMAGED POWER_PLANT_UPGRADED','SOLD REALLYDAMAGED POWER_PLANT_UPGRADED'))).strip().split('\n')
s='; ---- Santraller: komur (ABD, Ucak, Lazer), dogal gaz (Super Silah). Fiyat ve on kosul degismez ----'
for p,(o,c,b,kr) in SAN.items():
    gaz=p=='SupW_';m='NWGaz' if gaz else 'NWKomur';assert int(float(dict((x[0],x[1]) for x in O[o].mod['ModuleTag_06'][1])['MaxHealth']))==HP*10
    s+=nesne(o,(alan(SelectPortrait=m+'_L',ButtonImage=m+'_B') if MODEL else '')+alan(DisplayName='OBJECT:'+m,EnergyProduction=c,EnergyBonus=b,UpgradeCameo1=YUK)
     +(ciz('ModuleTag_01',santral_ciz(m,('ChimneySmokeSmall',) if gaz else ('ChimneySmoke','ChimneySmoke')))+kaldir('ModuleTag_05','ModuleTag_Fracture') if MODEL else '')
     +degis('ModuleTag_07','PowerPlantUpgrade','ModuleTag_07_Taarruz',['TriggeredBy = '+YUK])+can('ModuleTag_DonusturucuCan_Taarruz',YUK,-HP))
yaz(T,s)
yaz(C,dugme('Command_UpgradeNWConverters','OBJECT_UPGRADE',Upgrade=YUK,TextLabel='CONTROLBAR:UpgradeNWConverters',ButtonImage=M('NWSimgeDonusturucu','SSControlRods'),ButtonBorderType='UPGRADE',DescriptLabel='CONTROLBAR:ToolTipUpgradeNWConverters')
 +''.join(kume(p+'AmericaPowerPlantCommandSet',{1:'Command_UpgradeNWConverters',14:'Command_Sell'}) for p in SAN)
 +''.join(yamadugme(p+'Command_ConstructAmericaPowerPlant',TextLabel='CONTROLBAR:Construct'+('NWGaz' if p=='SupW_' else 'NWKomur'),**({'ButtonImage':('NWGaz_B' if p=='SupW_' else 'NWKomur_B')} if MODEL else {}),
   DescriptLabel='CONTROLBAR:ToolTipConstruct'+{'SupW_':'NWGaz','Lazr_':'NWKomurLazer'}.get(p,'NWKomur')) for p in SAN))

# ==== dronlar =====================================================================================
yaz(W,'; Dort pervaneli silahli dron: 12 hasar/sn (eski Savas Dronu 10), menzil 120. Zirhliya karsi Hellfire Dronu durur'
 +silah('NWQuadDroneGun',('PrimaryDamage','4.0'),('PrimaryDamageRadius','0.0'),('AttackRange','120.0'),('DamageType','SMALL_ARMS'),('DeathType','NORMAL'),('WeaponSpeed','999999.0'),('ProjectileObject','NONE'),('FireFX','WeaponFX_TechnicalGunFire'),('FireSound','BattleDroneWeapon'),
 ('RadiusDamageAffects','ENEMIES NEUTRALS'),('DelayBetweenShots','333'),('ClipSize','0'),('ClipReloadTime','0'),('WeaponBonus','PLAYER_UPGRADE DAMAGE 125%')))
QY='Upgrade_NWQuadDrone'
yaz(U,f'''; Dort pervaneli silahli dron: araca takilir. Tamir dronu silahini yitirdigi icin 300 -> 200
Upgrade {QY}
  DisplayName   = UPGRADE:NWQuadDrone
  Type          = OBJECT
  BuildTime     = 5.0
  BuildCost     = 300
  ButtonImage   = {M('NWQuad_B','SABattleDrone')}
  ResearchSound = BattleDroneVoiceCreate
End

Upgrade Upgrade_AmericaBattleDrone
  BuildCost = 200
End''')
yaz(L,'''ObjectCreationList OCL_NWQuadDrone
  CreateObject
    Offset                = X:0 Y:0 Z:10
    ObjectNames           = NWQuadDrone
    IgnorePrimaryObstacle = Yes
    Disposition           = LIKE_EXISTING
    Count                 = 1
    RequiresLivePlayer    = Yes
  End
End''')
quad=['OkToChangeModelColor = Yes','DefaultConditionState','  Model             = NWQuad','  Animation         = NWQuad.NWQuad','  AnimationMode     = LOOP','  HideSubObject     = DRNARMR01','  Turret            = Turret01','  TurretPitch       = TurretEL01','  WeaponMuzzleFlash = PRIMARY TurretFX','  WeaponFireFXBone  = PRIMARY Muzzle','  WeaponLaunchBone  = PRIMARY Muzzle','End',
 'ConditionState = REALLYDAMAGED','  Model             = NWQuad_D','  Animation         = NWQuad_D.NWQuad_D','  AnimationMode     = LOOP','End']
yaz(T,'; ---- Dort pervaneli silahli dron: tamir etmez. Savas Dronundan, o silahini yitirmeden once turetilir ----'+reskin('NWQuadDrone','AmericaVehicleBattleDrone')
 +nesne('NWQuadDrone',(alan(SelectPortrait='NWQuad_L',ButtonImage='NWQuad_B') if MODEL else '')+alan(DisplayName='OBJECT:NWQuadDrone')+'  WeaponSet\n    Conditions = None\n    Weapon     = PRIMARY NWQuadDroneGun\n  End\n'
 +(ciz('ModuleTag_01',quad)+kaldir('ModuleTag_02') if MODEL else '')+degis('ModuleTag_07','SlavedUpdate','ModuleTag_07_Taarruz',['GuardMaxRange          = 35','GuardWanderRange       = 35','AttackRange            = 75','AttackWanderRange      = 10','ScoutRange             = 75','ScoutWanderRange       = 10','StayOnSameLayerAsMaster = Yes'])
 +degis('ModuleTag_12','UpgradeDie','ModuleTag_12_Taarruz',['DeathTypes      = ALL','UpgradeToRemove = '+QY+' ModuleTag_NWQuad_Taarruz'])))
s='; ---- Savas Dronu -> tamir dronu: silahi yok, aracin yaninda kalir (AttackRange 0), her zarari onarir ----'
for p in('','AirF_','Lazr_','SupW_'):
    o=p+'AmericaVehicleBattleDrone';e=next(t for t,(m,_) in O[o].mod.items() if m=='SlavedUpdate');h=[' = '.join((x[0],' '.join(x[1:]))) for x in O[o].mod[e][1]]
    assert any(x.startswith('AttackRange') for x in h)
    h=['AttackRange = 0' if x.startswith('AttackRange') else 'AttackWanderRange = 0' if x.startswith('AttackWander') else x for x in h]
    s+=nesne(o,alan(KindOf='-CAN_ATTACK')+'  WeaponSet\n    Conditions = None\n    Weapon     = PRIMARY NONE\n  End\n'+degis(e,'SlavedUpdate',e+'_Taarruz',h))
yaz(T,s)
s='; ---- Dron takan araclar: dorduncu secenek. Ayni anda tek dron (ConflictsWith dorde cikti) ----';DR={'Upgrade_AmericaBattleDrone','Upgrade_AmericaScoutDrone','Upgrade_AmericaHellfireDrone'};ARAC=[];KM={}
for o,x in O.items():
    m=[(t,dict((a[0],a[1:]) for a in i)) for t,(k,i) in x.mod.items() if k=='ObjectCreationUpgrade']
    m=[(t,a) for t,a in m if a['TriggeredBy'][0] in DR]
    if 'VEHICLE' not in x.kind or not m or 'CINE' in o:continue
    assert {a['TriggeredBy'][0] for _,a in m}==DR,o
    ARAC.append(o);KM[x.f['CommandSet'][0]]=1
    s+=nesne(o,''.join(degis(t,'ObjectCreationUpgrade',t+'_Taarruz',['UpgradeObject = '+a['UpgradeObject'][0],'TriggeredBy   = '+a['TriggeredBy'][0],'ConflictsWith = '+' '.join(a['ConflictsWith']+[QY])]) for t,a in m)
     +ekle('ObjectCreationUpgrade','ModuleTag_NWQuad_Taarruz','UpgradeObject = OCL_NWQuadDrone','TriggeredBy   = '+QY,'ConflictsWith = '+' '.join(sorted(DR))))
yaz(T,s)
s=dugme('Command_ConstructNWQuadDrone','OBJECT_UPGRADE',Upgrade=QY,Options='OK_FOR_MULTI_SELECT NOT_QUEUEABLE',TextLabel='CONTROLBAR:ConstructNWQuadDrone',ButtonImage=M('NWQuad_B','SABattleDrone'),ButtonBorderType='BUILD',DescriptLabel='CONTROLBAR:ToolTipConstructNWQuadDrone')
for k in KM:
    h={int(x[0]):x[1] for x in TB['CommandSet'][k]};assert 12 not in h,k;h[12]='Command_ConstructNWQuadDrone';s+=kume(k,h)
yaz(C,'; 12. yuva butun dronlu arac kumelerinde bostu: karisik secimde de ayni yerde durur'+s)

# ==== bombardiman ussu ve bombardiman ucaklari ====================================================
BED=5600      # eski Raptor bedeli x 4; son bedeli v2-abd1 yazar
#        ad      can hiz hasarli donus ivme mermi aralik(ms) yan  menzil ikmal(sn) kutu           insa
BU={'NWB1':  (280,190,130,150,110,12,100,(0,),   85,15,(27.0,22.0,8.0),40),
    'NWB52': (400,110, 75,85, 60,12,200,(-13,13),90,20,(28.0,31.0,9.0),45)}
# Donus ve nisan konisi: hizin gerektirdigi cember (hiz/donus) menzilden buyukse ucak hedefi koniye sokamadan ustunden geciyor, dondukten sonra
# rafin geri kalanini uzaga birakiyordu. Olcum: test/bombasim.py. Lancer = Ucak Generalinin genel gucu (12 x 300, yaricap 50).
KONI=45
def basligi(m):return 'NWStickBombWarhead'+('L' if m=='NWB1' else '')
yaz(W,'''; Hali bombardimani: ucak hedefe ANGAJE olunca butun rafini tek geciste birakir (motor: RETURN_TO_BASE rafi bir kosuda biter, AIStates.cpp isJetFinishingClip).
; Hasari silah degil FireOCL'nin biraktigi bombalar verir; silahin 0.1'i yalniz hedef secilebilsin diyedir.'''
 +''.join(silah('NWStickBombWarhead'+ek,('PrimaryDamage',hs),('PrimaryDamageRadius','50.0'),('AttackRange','100.0'),('DamageType','EXPLOSION'),('DeathType','EXPLODED'),('WeaponSpeed','99999.0'),('ProjectileObject','NONE'),('RadiusDamageAffects','ALLIES ENEMIES NEUTRALS NOT_SIMILAR'),
 ('DelayBetweenShots','0'),('ClipSize','1'),('ClipReloadTime','0'),('AutoReloadsClip','No')) for ek,hs in(('','200.0'),('L','300.0')))
 +''.join(silah(m+'BombRun',('PrimaryDamage','0.1'),('PrimaryDamageRadius','0.0'),('AttackRange',f'{v[8]}.0'),('AcceptableAimDelta',KONI),('DamageType','EXPLOSION'),('DeathType','EXPLODED'),('WeaponSpeed','99999'),('ProjectileObject','NONE'),('FireOCL','OCL_'+m+'Bomb'),('RadiusDamageAffects','ENEMIES NEUTRALS'),
 ('AntiAirborneVehicle','No'),('AntiAirborneInfantry','No'),('AntiGround','Yes'),('ClipSize',v[5]),('DelayBetweenShots',v[6]),('ClipReloadTime',v[9]*1000),('AutoReloadsClip','RETURN_TO_BASE'),('ShowsAmmoPips','Yes')) for m,v in BU.items()))
yaz(L,''.join(f'\nObjectCreationList OCL_{m}Bomb\n'+''.join(f'  CreateObject\n    Offset                = X:0 Y:{y} Z:-8\n    ObjectNames           = NWStickBomb{"L" if m=="NWB1" else ""}\n    IgnorePrimaryObstacle = Yes\n    Disposition           = LIKE_EXISTING\n    Count                 = 1\n  End\n' for y in v[7])+'End\n' for m,v in BU.items()))
def loko(ad,hiz,hasarli,min_,donus,ivme,donmin):return f'''
Locomotor {ad}
  Surfaces                     = AIR
  Appearance                   = WINGS
  Speed                        = {hiz}
  SpeedDamaged                 = {hasarli}
  MinSpeed                     = {min_}
  Acceleration                 = {ivme}
  AccelerationDamaged          = {ivme//2}
  Braking                      = 10
  TurnRate                     = {donus}
  TurnRateDamaged              = {donus*4//5}
  MinTurnSpeed                 = {donmin}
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
'''
def jet_ciz(m,motor,yan):
    d=m+'_D';uc=''.join(f'  ParticleSysBone  = Wingtip0{i} JetContrail\n' for i in(1,2));par=lambda t:''.join(f'  ParticleSysBone  = Engine0{i} {t}\n' for i in range(1,motor+1));hs='  ParticleSysBone  = Smoke01 JetSmoke\n  ParticleSysBone  = Smoke02 JetSmoke\n'
    al=' '.join(f'BurnerFX0{i}' for i in range(1,yan+1));gz=f'  HideSubObject    = {al}\n' if yan else '';ac=f'  ShowSubObject    = {al}\n'+par('JetLenzflare') if yan else ''
    b=lambda k,s:f'ConditionState = {k}\n{s}End\n';dm=f'  Model            = {d}\n'
    return ('OkToChangeModelColor = Yes\nLandingGearSubObject = LANDINGGEAR\nLandingGearUpHeight  = 12.0\nDefaultConditionState\n'+f'  Model            = {m}\n{gz}  WeaponLaunchBone = PRIMARY WeaponA\nEnd\n'+b('JETEXHAUST',uc)+b('JETEXHAUST JETAFTERBURNER',ac+uc)+b('REALLYDAMAGED',dm+hs)+b('REALLYDAMAGED JETEXHAUST',dm+hs+uc)+b('REALLYDAMAGED JETEXHAUST JETAFTERBURNER',dm+ac+hs+uc)
     +b('RUBBLE',dm)+b('RUBBLE JETEXHAUST JETAFTERBURNER',dm+par('JetExhaust')+uc)).strip().split('\n')
def olum(m,buyuk):return ['DestructionDelay               = 99999999','FallHowFast                    = '+('60.0%' if buyuk else '110.0%'),'RollRate                       = '+('0.08' if buyuk else '0.2'),'RollRateDelta                  = 100%','PitchRate                      = 0.0',
 'FXInitialDeath                 = '+('FX_JetBigDeathInitial' if buyuk else 'FX_AuroraDeathInitial'),'DelaySecondaryFromInitialDeath = '+('900' if buyuk else '500'),'FXSecondary                    = '+('FX_BigPlaneDeath' if buyuk else 'FX_JetDeathSecondary'),'FXHitGround                    = FX_JetDeathHitGround','OCLHitGround                   = OCL_NWF16HitGround',
 'DelayFinalBlowUpFromHitGround  = 200','FXFinalBlowUp                  = FX_JetDeathFinalBlowUp',f'OCLFinalBlowUp                 = OCL_{m}Wreck','FXOnGroundDeath                = FX_JetOnGroundDeath',f'OCLOnGroundDeath               = OCL_{m}Wreck']
def enkaz(m,yan):
    yaz(T,reskin(m+'Hulk','NWSr71Hulk')+nesne(m+'Hulk','  ReplaceModule ModuleTag_01_Unite\n    Draw = W3DModelDraw ModuleTag_01_Taarruz\n'+ic(['DefaultConditionState',f'  Model         = {m}_D','  HideSubObject = '+' '.join([f'BurnerFX0{i}' for i in range(1,yan+1)]+['LANDINGGEAR']),'End'])+'    End\n  End\n'))
    yaz(L,f'ObjectCreationList OCL_{m}Wreck\n  CreateObject\n    ObjectNames          = {m}Hulk\n    Count                = 1\n    Disposition          = SEND_IT_FLYING\n    DispositionIntensity = 0.3\n  End\nEnd')
yaz(T,'; ---- Bomba: genel gucteki CarpetBomb (300/50) kalibinda, Fortress 200/50, Lancer 300/50; guc sayacina bagli degil ----'+''.join(reskin('NWStickBomb'+ek,'CarpetBomb')+nesne('NWStickBomb'+ek,degis('ModuleTag_05','FireWeaponWhenDeadBehavior','ModuleTag_05_Taarruz',['DeathWeapon  = NWStickBombWarhead'+ek,'StartsActive = Yes'])+kaldir('ModuleTag_07')) for ek in('','L')))
kemik={'NWB1':(4,4),'NWB52':(4,0),'NWSr72':(2,2)};KY={'NWB1':'Lazr_AmericaJetAurora','NWB52':'AmericaJetAurora'}   # ayni kaynaktan iki reskin motorda ayni birim sayilir; Ucak Generalinin kendi SR-71'i de olmasin
EAB={'NWB1':'AVB3bmbr','NWB52':'AVB52'}
s='; ---- B-1 Lancer (hizli, 12 bomba) ve B-52 (yavas, 24 bomba): yalniz Karsi Tedbirler uygulanir; egitim, yetenek ve oteki ucak yukseltmeleri bagli degil ----\n; CAN_CAST_REFLECTIONS (yalniz goruntu) bilerek yok: Daha Fazla Fisek yukseltmesinin %3 bedeli ona gore ayrilir'
for m,v in BU.items():
    s+=loko(m+'Locomotor',v[1],v[2],60,v[3],v[4],v[1]*3//4)
    o='AirF_'+m;ky=KY[m];s+=reskin(o,ky)+nesne(o,(alan(SelectPortrait=m+'_L',ButtonImage=m+'_B') if MODEL else '')+alan(DisplayName='OBJECT:'+m,Side='AmericaAirForceGeneral',BuildCost=BED,BuildTime=f'{v[11]}.0',CommandSet='NWBomberCommandSet',KindOf='-CAN_CAST_REFLECTIONS',UpgradeCameo1='Upgrade_AmericaCountermeasures',UpgradeCameo2='NONE',
      Geometry='BOX',GeometryIsSmall='Yes',GeometryMajorRadius=v[10][0],GeometryMinorRadius=v[10][1],GeometryHeight=v[10][2],SoundAmbient='B52AmbientLoop' if m=='NWB52' else 'B3BomberAmbientLoop')+on('AirF_NWBomberAirfield')
     +f'  WeaponSet\n    Conditions = None\n    Weapon     = PRIMARY {m}BombRun\n  End\n'+(ciz('ModuleTag_01_Unite',jet_ciz(m,*kemik[m])) if MODEL else ciz('ModuleTag_01_Unite',['DefaultConditionState','  Model = '+EAB[m],'End']))
     +degis('ModuleTag_02','ActiveBody','ModuleTag_02_Taarruz',[f'MaxHealth     = {v[0]}.0',f'InitialHealth = {v[0]}.0'],'Body')+degis('ModuleTag_03_Unite','JetSlowDeathBehavior','ModuleTag_03_Taarruz',olum(m if MODEL else 'NWSr71',True))
     +degisAI('ModuleTag_07','JetAIUpdate','ModuleTag_07_Taarruz',['OutOfAmmoDamagePerSecond = 10%','TakeoffDistForMaxLift    = 0%','TakeoffPause             = 800','MinHeight                = 5','ReturnToBaseIdleTime     = 10000'],{**{a:b[0] for a,b in O[ky].loco.items()},'SET_NORMAL':m+'Locomotor'})
     +degis('ModuleTag_10','CountermeasuresBehavior','ModuleTag_10_Taarruz',['TriggeredBy           = Upgrade_AmericaCountermeasures','FlareTemplateName     = CountermeasureFlare','FlareBoneBaseName     = Flare','VolleySize            = 4','VolleyArcAngle        = 90.0','VolleyVelocityFactor  = 2.0','DelayBetweenVolleys   = 1000','NumberOfVolleys       = 5','ReloadTime            = 0','EvasionRate           = 30%','ReactionLaunchLatency = 0','MissileDecoyDelay     = 200'])
     +kaldir('ModuleTag_06',*[t for t in O[ky].mod if 'Talent' in t]))
yaz(T,s)
def us_ciz(m):
    d,e=m+'_D',m+'_E';dur=lambda k,x,s='':f'      ConditionState = {k}\n        Model           = {x}\n{s}      End\n';ps=lambda *q:''.join(f'        ParticleSysBone = {a} {b}\n' for a,b in q)
    ins=lambda k,x:f'      ConditionState = AWAITING_CONSTRUCTION PARTIALLY_CONSTRUCTED ACTIVELY_BEING_CONSTRUCTED{k}\n        Model = {x}\n        Flags = ADJUST_HEIGHT_BY_CONSTRUCTION_PERCENT\n      End\n'
    return ['OkToChangeModelColor = Yes']+(dur('NONE',m)+dur('DAMAGED',d,ps(('Smoke01','SmolderingSmoke'),('Smoke02','SmolderingSmoke'),('Fire01','SmolderingFire')))+dur('REALLYDAMAGED RUBBLE',e,ps(('Smoke01','SmokeFactionLarge'),('Smoke02','SmokeFactionLarge'),('Fire01','FireFactionLarge'),('Fire02','SmolderingFire'),('Spark01','SparksLarge')))
     +ins('',m)+ins(' DAMAGED',d)+ins(' REALLYDAMAGED',e)+'      ConditionState = AWAITING_CONSTRUCTION\n        Model = NONE\n      End\n'+''.join(f'      AliasConditionState = {x}\n' for x in('AWAITING_CONSTRUCTION DAMAGED','AWAITING_CONSTRUCTION REALLYDAMAGED','SOLD','SOLD DAMAGED','SOLD REALLYDAMAGED'))).strip().split('\n')
HU='AmericaAirfield'   # AirF_ olani degil: oteki, on kosullarda Hava Ussunun yerine sayilirdi
yaz(T,'; ---- Bombardiman Ussu: Hava Ussu mantigi, tek genis pist ve iki buyuk hangar (NumCols = pist, NumRows = pist basina park) ----'+reskin('AirF_NWBomberAirfield',HU)
 +nesne('AirF_NWBomberAirfield',(alan(SelectPortrait='NWBombUs_L',ButtonImage='NWBombUs_B') if MODEL else '')+alan(DisplayName='OBJECT:NWBomberAirfield',Side='AmericaAirForceGeneral',BuildCost=1500,BuildTime='40.0',EnergyProduction=-2,CommandSet='NWBomberAirfieldCommandSet')
 +(alan(GeometryMajorRadius='112.0',GeometryMinorRadius='78.0',GeometryHeight='27.0') if MODEL else '')+on('AirF_AmericaStrategyCenter')
 +(ciz('ModuleTag_01',us_ciz('NWBombUs'))+kaldir('ModuleTag_02','ModuleTag_03','ModuleTag_04','ModuleTag_05','ModuleTag_06','ModuleTag_Fracture') if MODEL else '')
 +degis('ModuleTag_11','ParkingPlaceBehavior','ModuleTag_11_Taarruz',['HealAmountPerSecond = 10','NumRows             = 2','NumCols             = 1','HasRunways          = Yes','ApproachHeight      = 50'])
 +degis('ModuleTag_12','ProductionUpdate','ModuleTag_12_Taarruz',['NumDoorAnimations            = 2','DoorOpeningTime              = 2000','DoorWaitOpenTime             = 3000','DoorCloseTime                = 2000','ConstructionCompleteDuration = 1000'])
 +kaldir(*[t for t,(m,_) in O[HU].mod.items() if m=='SubObjectsUpgrade' and (MODEL or not t.endswith('CMSR'))])))
for m in BU if MODEL else ():enkaz(m,kemik[m][1])
dz={int(x[0]):x[1] for x in TB['CommandSet']['AirF_AmericaDozerCommandSet']};assert 12 not in dz;dz[12]='AirF_Command_ConstructNWBomberAirfield'
yaz(C,'; 10. yuva Gelistirme Merkezi icindir (-Bilim)'+dugme('AirF_Command_ConstructNWBomberAirfield','DOZER_CONSTRUCT',Object='AirF_NWBomberAirfield',TextLabel='CONTROLBAR:ConstructNWBomberAirfield',ButtonImage=M('NWBombUs_B','SAACommand'),ButtonBorderType='BUILD',DescriptLabel='CONTROLBAR:ToolTipConstructNWBomberAirfield')
 +''.join(dugme('AirF_Command_Construct'+m,'UNIT_BUILD',Object='AirF_'+m,TextLabel='CONTROLBAR:Construct'+m,ButtonImage=M(m+'_B','SAAurora'),ButtonBorderType='BUILD',DescriptLabel='CONTROLBAR:ToolTipConstruct'+m) for m in BU)
 +dugme('Command_NWCarpetBomb','FIRE_WEAPON',WeaponSlot='PRIMARY',Options='OK_FOR_MULTI_SELECT NEED_TARGET_POS',TextLabel='CONTROLBAR:NWCarpetBomb',ButtonImage=M('NWSimgeHali','SSCarpetBomb'),ButtonBorderType='ACTION',DescriptLabel='CONTROLBAR:ToolTipNWCarpetBomb',RadiusCursorType='CARPETBOMB',InvalidCursorName='GenericInvalid')
 +kume('AirF_AmericaDozerCommandSet',dz)
 +kume('NWBomberAirfieldCommandSet',{1:'AirF_Command_ConstructNWB1',2:'AirF_Command_ConstructNWB52',9:'Command_UpgradeAmericaCountermeasures',13:'Command_SetRallyPoint',14:'Command_Sell'})
 +kume('NWBomberCommandSet',{1:'Command_NWCarpetBomb',11:'Command_AttackMove',13:'Command_Guard',14:'Command_Stop'}))

# ==== SR-72: Super Silah ==========================================================================
s='; ---- SR-72: Super Silah generalinde SR-71 Alpha yerine. Hiz ve ivme SR-71 x 1,15; bomba, bedel, on kosul ve 4. yildiz ayni ----'
KA={'SET_NORMAL':'','SET_SUPERSONIC':'Supersonic','SET_SLUGGISH':'Sluggish'};lk={a:b[0] for a,b in O['SupW_AmericaJetAurora'].loco.items()}
for st,ad in KA.items():
    a=O['SupW_AmericaJetAurora'].loco[st][0];sat=TB['Locomotor'][a];y=[]
    for x in sat:
        x=[z for z in x if z!='=']
        if x[0] in('Speed','SpeedDamaged','Acceleration','AccelerationDamaged'):x=[x[0],f'{round(float(x[1])*1.15*2)/2:g}']
        y.append(f'  {x[0]:<28} = {" ".join(x[1:])}\n')
    s+=f'\nLocomotor NWSr72{ad}Locomotor\n'+''.join(y)+'End\n';lk[st]=f'NWSr72{ad}Locomotor'
s+=nesne('SupW_AmericaJetAurora',(alan(SelectPortrait='NWSr72_L',ButtonImage='NWSr72_B') if MODEL else '')+alan(DisplayName='OBJECT:NWSr72')
 +degisAI('ModuleTag_07','JetAIUpdate','ModuleTag_07_Taarruz',[' '.join([x[0],'=']+x[1:]) for x in O['SupW_AmericaJetAurora'].mod['ModuleTag_07'][1]],lk)
 +(ciz('ModuleTag_01_Unite',jet_ciz('NWSr72',*kemik['NWSr72']))+degis('ModuleTag_03_Unite','JetSlowDeathBehavior','ModuleTag_03_Taarruz',olum('NWSr72',False)) if MODEL else ''))
yaz(T,s)
if MODEL:enkaz('NWSr72',2)
yaz(C,yamadugme('SupW_Command_ConstructAmericaJetAurora',TextLabel='CONTROLBAR:ConstructNWSr72',**({'ButtonImage':'NWSr72_B'} if MODEL else {}),DescriptLabel='CONTROLBAR:ToolTipConstructNWSr72'))

# ==== goruntuler, dosyalar ========================================================================
g=f'{CIK}/ini/MappedImages/HandCreated/NWTaarruzGorsel.ini'
if MODEL:
    s='; Unite/taarruz: dugme ve portre resimleri (kendi modellerimizin goruntusu) ile iki simge (kendi cizimimiz).\n'
    img=lambda ad,dk,c:f'\nMappedImage {ad}\n  Texture = {dk}\n  TextureWidth = 256\n  TextureHeight = 256\n  Coords = {c}\n  Status = NONE\nEnd\n'
    for m in('NWKomur','NWGaz','NWQuad','NWBombUs','NWB1','NWB52','NWSr72'):s+=img(m+'_L',m+'Resim.tga','Left:0 Top:0 Right:200 Bottom:160')+img(m+'_B',m+'Resim.tga','Left:0 Top:162 Right:100 Bottom:242')
    for i,n in enumerate(('Donusturucu','Hali')):s+=img('NWSimge'+n,'NWTaarruzSimge.tga',f'Left:{i*102} Top:0 Right:{i*102+100} Bottom:80')
    open(g,'w',newline='\n').write(s)
elif os.path.exists(g):os.remove(g)
y=f'{CIK}/taarruz/ini-ek';os.makedirs(y,exist_ok=True)
for d in os.listdir(y):os.remove(f'{y}/{d}')
yaz(T,'; ---- Fire Base: 1 enerji tuketir (bes ABD tarafi) ----\n'+''.join(f'Object {p}AmericaFireBase\n  EnergyProduction    = -1\nEnd\n' for p in ('','AirF_','Lazr_','SupW_')))
for d,s in K.items():s.encode('ascii');open(f'{y}/{d}','w',newline='\n').write(s.rstrip()+'\n')
print({p or 'ABD':v[1:] for p,v in SAN.items()});print(len(ARAC),'dronlu arac',len(KM),'komut kumesi')
