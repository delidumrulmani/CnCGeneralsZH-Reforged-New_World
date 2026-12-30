#!/usr/bin/env python3
"""NW/unite/v2-abd1 katmani: ABD (butun taraflar) ve Ucak Generali, 2. tur istekleri. UnitModifier taniyan motor ister.
   python3 uret_ini.py <bu katman olmadan kurulu Run> <EA INI koku> <cikti NW/unite>      Lisans: GPL-3.0-or-later
   Komut kumeleri kurulu halden okunur, yalniz anilan yuvalar degisir: baska katmanlardan sonra yeniden kosulabilir."""
import os,sys
sys.dont_write_bytecode=True;_B=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(_B,'..','..','..','test'))
import db
RUN,EA,CIK=sys.argv[1:4]
D=db.yukle(RUN,EA);O,TB=D.objs,D.t
assert 'AirF_AmericaJetHornet' not in O,'taban Run bu katmani icermemeli'
K={}
def yaz(d,s):K[d]=K.get(d,'')+s.strip('\n')+'\n\n'
T,C,W,U,L,P='TalentsReforged.ini','CommandSetReforged.ini','WeaponReforged.ini','UpgradeReforged.ini','ObjectCreationListReforged.ini','PlayerTemplateReforged.ini'
for d in(T,C,W,U,L,P):yaz(d,'; Unite/v2-abd1: ABD ve Ucak Generali, 2. tur. kaynak/abd1/uret_ini.py uretti; elle duzenlemeyin.')
def alan(**k):return ''.join(f'  {a:<20}= {b}\n' for a,b in k.items())
def nesne(o,s):assert o in O or o in YENI,o;return f'\nObject {o}\n{s}End\n'
YENI=set()
def reskin(o,k):YENI.add(o);return f'\nObjectReskin {o} {k}\nEnd\n'
def ic(sat):return ''.join(f'      {x}\n' for x in sat)
def ekle(m,etk,*sat,tur='Behavior',**k):return f'  AddModule\n    {tur} = {m} {etk}\n'+ic([*sat,*(f'{a:<16} = {b}' for a,b in k.items())])+'    End\n  End\n'
def degis(eski,m,yeni,sat,tur='Behavior'):return f'  ReplaceModule {eski}\n    {tur} = {m} {yeni}\n'+ic(sat)+'    End\n  End\n'
def degisAI(eski,m,yeni,sat,loko):return f'  ReplaceModule {eski}\n    Behavior = {m} {yeni}\n'+ic(sat)+'    End\n'+''.join(f'    Locomotor = {a} {b}\n' for a,b in loko.items())+'  End\n'
def ciz(eski,sat,m='W3DModelDraw'):return f'  ReplaceModule {eski}\n    Draw = {m} ModuleTag_01_Abd1\n'+ic(sat)+'    End\n  End\n'
def kaldir(*t):return ''.join(f'  RemoveModule {x}\n' for x in t)
def govde(eski,n,yer=False):return degis(eski,'ActiveBody','ModuleTag_02_Abd1',[f'MaxHealth               = {n}.0',f'InitialHealth           = {n}.0']+([f'SubdualDamageCap        = {2*n}','SubdualDamageHealRate   = 500','SubdualDamageHealAmount = 50'] if yer else []),'Body')
def canek(eski,yeni,yuk,n):return degis(eski,'MaxHealthUpgrade',yeni,['TriggeredBy  = '+yuk,f'AddMaxHealth = {n}.0','ChangeType   = ADD_CURRENT_HEALTH_TOO'])
def silah(ad,*a):return f'\nWeapon {ad}\n'+''.join(f'  {k:<24}= {v}\n' for k,v in a)+'End\n'
def takim_silah(*w):return ''.join(f'  WeaponSet\n    Conditions = {k}\n    Weapon     = PRIMARY {a}\n  End\n' for k,a in w)
def on(*n):return '  Prerequisites\n'+''.join(f'    {a} = {b}\n' for a,b in n)+'  End\n'
def kume(ad,**y):
    h={int(x[0]):x[1] for x in TB['CommandSet'].get(ad,[])}
    for k,v in y.items():
        k=int(k[1:])
        if v is None:h.pop(k,None)
        else:h[k]=v
    TB['CommandSet'][ad]=[[str(i),h[i]] for i in sorted(h)];return f'\nCommandSet {ad}\n'+''.join(f'  {i:<2} = {h[i]}\n' for i in sorted(h))+'End\n'
def dugme(ad,komut,**k):return f'\nCommandButton {ad}\n  Command          = {komut}\n'+''.join(f'  {a:<16} = {b}\n' for a,b in k.items())+'End\n'
def yamadugme(ad,**k):return f'\nCommandButton {ad}\n'+''.join(f'  {a:<13} = {b}\n' for a,b in k.items())+'End\n'
def deger(o,a):return O[o].f[a][0]
def besli(x):return -int(-x//5)*5
TARAF=('','AirF_','Lazr_','SupW_')
def yuk(ad,bedel,sure,*mod,yeni=None,**k):
    for m in mod:
        for h in m.split()[0].split(':')[1].split(','):assert h in O or h in GELECEK,h
    return f'\nUpgrade {ad}\n'+(f'  DisplayName     = UPGRADE:{yeni}\n  Type            = PLAYER\n' if yeni else '')+f'  BuildTime       = {sure}.0\n  BuildCost       = {bedel}\n'+''.join(f'  {a:<15} = {b}\n' for a,b in k.items())+''.join(f'  UnitModifier    = {m}\n' for m in mod)+'End\n'
GELECEK={'AirF_AmericaJetHornet'}
hepsi=lambda ad:','.join(p+ad for p in TARAF)

# ==== gelistirmeler ===============================================================================
AVCI='AirF_AmericaJetRaptor,AirF_AmericaJetHornet,AirF_AmericaJetAurora,AirF_AmericaJetStealthFighter,AirF_AmericaVehicleComanche'
B2=('AmericaJetB52','AmericaJetB3','AirF_AmericaJetB3')            # general guclerini tasiyan ucaklar (OCL Transport)
yaz(U,'''; Kademesiz gelistirme 3. kademe sayilir: 3000 kredi, en az %9 bedel. Kademeli olan 1500/2000/3000 (degerler o kademedeki toplamdir).'''
+yuk('Upgrade_NWFirePorts',3000,40,f'Targets:{hepsi("AmericaVehicleHumvee")} Speed:-9% Cost:9%')
+yuk('Upgrade_NWFuelTanks',3000,40,'Targets:AmericaJetRaptor,Lazr_AmericaJetRaptor,AirF_AmericaJetHornet Clip:25% Speed:-9% Cost:9%')
+yuk('Upgrade_NWRadarCoating',3000,45,'Targets:AirF_AmericaJetRaptor,SupW_AmericaJetRaptor Speed:-9% Cost:9%',f'Targets:{",".join(B2)} Speed:-9%')
+yuk('Upgrade_NWMoreFlares',3000,40,f'Targets:{AVCI} Cost:9%')
+yuk('Upgrade_NWConverters',3000,45,f'Targets:{hepsi("AmericaPowerPlant")} Cost:9%',Type='PLAYER')
+yuk('Upgrade_ComancheRocketPods',int(next(x[1] for x in reversed(TB['Upgrade']['Upgrade_ComancheRocketPods']) if x[0]=='BuildCost')),40,'Targets:AirF_AmericaVehicleComanche Speed:-9%')
+''.join(yuk(f'Upgrade_AirFEngines_L{i}',b,s,f'Targets:{AVCI} Speed:{h}% Cost:{c}%',yeni=f'NWEngines{i}',ButtonImage=f'NWSimgeMotor{i}',ModifierGroup='AirFEngines',ModifierLevel=i,**({'RequiresUpgrade':f'Upgrade_AirFEngines_L{i-1}'} if i>1 else {})) for i,b,s,h,c in((1,1500,30,5,3),(2,2000,40,10,6),(3,3000,50,15,9)))
+'''
; Tamir dronu eski Savas Dronu fiyatina dondu; Avci onun %15 fazlasi
Upgrade Upgrade_AmericaBattleDrone
  BuildCost = 300
End

Upgrade Upgrade_NWQuadDrone
  BuildCost = 345
End''')
yaz(C,''.join(dugme(f'AirF_Command_UpgradeNWEngines{i}','PLAYER_UPGRADE',Upgrade=f'Upgrade_AirFEngines_L{i}',TextLabel=f'CONTROLBAR:UpgradeNWEngines{i}',ButtonImage=f'NWSimgeMotor{i}',ButtonBorderType='UPGRADE',DescriptLabel=f'CONTROLBAR:ToolTipUpgradeNWEngines{i}',**({'NextLevelButton':f'AirF_Command_UpgradeNWEngines{i+1}'} if i<3 else {})) for i in(3,2,1))
+dugme('Command_UpgradeNWRadarCoating','PLAYER_UPGRADE',Upgrade='Upgrade_NWRadarCoating',TextLabel='CONTROLBAR:UpgradeNWRadarCoating',ButtonImage='NWSimgeKaplama',ButtonBorderType='UPGRADE',DescriptLabel='CONTROLBAR:ToolTipUpgradeNWRadarCoating')
+dugme('AirF_Command_UpgradeNWRadarCoating','PLAYER_UPGRADE',Upgrade='Upgrade_NWRadarCoating',TextLabel='CONTROLBAR:UpgradeNWRadarCoating',ButtonImage='NWSimgeKaplama',ButtonBorderType='UPGRADE',DescriptLabel='CONTROLBAR:ToolTipUpgradeNWRadarCoatingRaptor')
+dugme('SupW_Command_UpgradeNWRadarCoating','PLAYER_UPGRADE',Upgrade='Upgrade_NWRadarCoating',TextLabel='CONTROLBAR:UpgradeNWRadarCoating',ButtonImage='NWSimgeKaplama',ButtonBorderType='UPGRADE',DescriptLabel='CONTROLBAR:ToolTipUpgradeNWRadarCoatingWidow')
+yamadugme('Command_UpgradeNWConverters',Command='PLAYER_UPGRADE'))
yaz(C,'; Radar Emici Kaplama dort tarafta da Strateji Merkezinin 4. yuvasinda'+''.join(kume(p+'AmericaStrategyCenterCommandSet',y4={'AirF_':'AirF_','SupW_':'SupW_'}.get(p,'')+'Command_UpgradeNWRadarCoating') for p in TARAF))

# ==== jetlerin ortak cizimi =======================================================================
def jet(m,motor,fuze=True):
    d=m+'_D';uc=''.join(f'  ParticleSysBone  = Wingtip0{i} JetContrail\n' for i in(1,2));par=lambda t:''.join(f'  ParticleSysBone  = Engine0{i} {t}\n' for i in range(1,motor+1));hs='  ParticleSysBone  = Smoke01 JetSmoke\n'+par('JetEngineDamagedSmoke')
    al=' '.join(f'BurnerFX0{i}' for i in range(1,motor+1));b=lambda k,s:f'ConditionState = {k}\n{s}End\n';dm=f'  Model            = {d}\n';ac=f'  ShowSubObject    = {al}\n'
    return ('OkToChangeModelColor = Yes\n'+('ProjectileBoneFeedbackEnabledSlots = PRIMARY\n' if fuze else '')+f'LandingGearSubObject = LANDINGGEAR\nLandingGearUpHeight  = 12.0\nDefaultConditionState\n  Model            = {m}\n  HideSubObject    = {al}'+(' WeaponA05 TANKUP01' if fuze else '')+'\n  WeaponLaunchBone = PRIMARY WeaponA\nEnd\n'
     +b('JETEXHAUST',uc)+b('JETEXHAUST JETAFTERBURNER',ac+uc+par('JetLenzflare'))+b('REALLYDAMAGED',dm+hs)+b('REALLYDAMAGED JETEXHAUST',dm+hs+uc)+b('REALLYDAMAGED JETEXHAUST JETAFTERBURNER',dm+ac+hs+uc)+b('RUBBLE',dm)+b('RUBBLE JETEXHAUST JETAFTERBURNER',dm+par('JetExhaust')+uc)).strip().split('\n')
def olum(m):return ['DestructionDelay               = 99999999','FallHowFast                    = 110.0%','RollRate                       = 0.2','RollRateDelta                  = 100%','PitchRate                      = 0.0','FXInitialDeath                 = FX_RaptorDeathInitial','DelaySecondaryFromInitialDeath = 500','FXSecondary                    = FX_JetDeathSecondary',
 'FXHitGround                    = FX_JetDeathHitGround','OCLHitGround                   = OCL_NWF16HitGround','DelayFinalBlowUpFromHitGround  = 200','FXFinalBlowUp                  = FX_JetDeathFinalBlowUp',f'OCLFinalBlowUp                 = OCL_{m}Wreck','FXOnGroundDeath                = FX_JetOnGroundDeath',f'OCLOnGroundDeath               = OCL_{m}Wreck']
def enkaz(m,tank=True):
    yaz(T,reskin(m+'Hulk','NWSr71Hulk')+nesne(m+'Hulk','  ReplaceModule ModuleTag_01_Unite\n    Draw = W3DModelDraw ModuleTag_01_Abd1\n'+ic(['DefaultConditionState',f'  Model         = {m}_D','  HideSubObject = BurnerFX01 BurnerFX02 LANDINGGEAR'+(' TANKUP01' if tank else ''),'End'])+'    End\n  End\n'))
    yaz(L,f'ObjectCreationList OCL_{m}Wreck\n  CreateObject\n    ObjectNames          = {m}Hulk\n    Count                = 1\n    Disposition          = SEND_IT_FLYING\n    DispositionIntensity = 0.3\n  End\nEnd')
def loko(ad,hiz,donus):return f'''
Locomotor {ad}
  Surfaces                     = AIR
  Appearance                   = WINGS
  Speed                        = {hiz}
  SpeedDamaged                 = {hiz*2//3}
  MinSpeed                     = 60
  Acceleration                 = 120
  AccelerationDamaged          = 30
  Braking                      = 10
  TurnRate                     = {donus}
  TurnRateDamaged              = 90
  MinTurnSpeed                 = {hiz*17//20}
  Lift                         = 120
  LiftDamaged                  = 80
  PreferredHeight              = 100
  ZAxisBehavior                = SURFACE_RELATIVE_HEIGHT
  CirclingRadius               = 100
  AirborneTargetingHeight      = 30
  AllowAirborneMotiveForce     = Yes
  Apply2DFrictionWhenAirborne  = Yes
  LocomotorWorksWhenDead       = Yes
  PitchInDirectionOfZVelFactor = 1.0
  LateralVelocityRollFactor    = 0.2
  PitchStiffness               = 0.5
  PitchDamping                 = 0.9
  RollStiffness                = 0.4
  RollDamping                  = 0.8
End
'''
def jetfuze(ad,hasar,menzil,bonus=125):return silah(ad,('DamageType','JET_MISSILES'),('DeathType','EXPLODED'),('PrimaryDamage',f'{hasar}.0'),('PrimaryDamageRadius','5.0'),('ScatterRadiusVsInfantry','10.0'),('RadiusDamageAffects','ALLIES ENEMIES NEUTRALS NOT_SIMILAR'),('AttackRange',f'{menzil}.0'),('MinimumAttackRange','100.0'),('AcceptableAimDelta','30'),
 ('AntiAirborneVehicle','Yes'),('ClipSize','4'),('DelayBetweenShots','150'),('ClipReloadTime','8000'),('AutoReloadsClip','RETURN_TO_BASE'),('ShowsAmmoPips','Yes'),('WeaponSpeed','1000'),('ProjectileObject','RaptorJetMissile'),('ProjectileExhaust','MissileExhaust'),('VeterancyProjectileExhaust','HEROIC HeroicMissileExhaust'),
 ('ProjectileDetonationFX','WeaponFX_JetMissileDetonation'),('FireSound','RaptorJetMissileWeapon'),('ProjectileCollidesWith','STRUCTURES'),('WeaponBonus',f'PLAYER_UPGRADE DAMAGE {bonus}%'))
JAI=['OutOfAmmoDamagePerSecond = 10%','TakeoffDistForMaxLift    = 0%','TakeoffPause             = 500','MinHeight                = 5','ParkingOffset            = 3','ReturnToBaseIdleTime     = 10000']
GIZ=['StealthDelay                        = 1500','StealthForbiddenConditions          = FIRING_PRIMARY','FriendlyOpacityMin                  = 50.0%','FriendlyOpacityMax                  = 100.0%','InnateStealth                       = No','OrderIdleEnemiesToAttackMeUponReveal = Yes']
gizle=ekle('StealthUpdate','ModuleTag_Gizli_Abd1',*GIZ)+ekle('StealthUpgrade','ModuleTag_GizliAc_Abd1',TriggeredBy='Upgrade_NWRadarCoating')

# ==== Viper, Tomcat, BlackWidow, Hornet, Raptor ====================================================
HP=int(O['AirF_AmericaJetRaptor'].can());RF=int(deger('AirF_AmericaJetRaptor','BuildCost'));RS={x[0]:x[1] for x in TB['Weapon']['AirF_RaptorJetMissileWeapon']}
YUK=float(RS['PrimaryDamage'])*int(RS['ClipSize']);HO=round(YUK*.7/4/5)*5;HH=round(HP*.7/5)*5;assert(HP,RF,YUK)==(240,2000,750.0)
yaz(W,f'; Tomcat: uzun menzil. BlackWidow: agir fuze. Hornet: Raptor ile ayni kalip, bir seferlik yuku ({4*HO}) ve cani ({HH}) %30 az, fiyati yarisi'+jetfuze('NWTomcatMissile',90,350)+jetfuze('NWBlackWidowMissile',100,320)+jetfuze('NWHornetMissile',HO,300,112))
yaz(T,'; ---- Viper: gelistirmenin etkisi artik UnitModifier ile; eski silah ve hiz modulleri kalkti ----'+nesne('AmericaJetRaptor',takim_silah(('PLAYER_UPGRADE','NWF16MissileWeapon'))+kaldir('ModuleTag_YakitSilah_Unite','ModuleTag_YakitHiz_Unite')))
def avci(o,m,ad,bedel,sure,can,w,hiz,donus,geo,fuze,ek,tal=True):
    enkaz(m,fuze)
    return loko(m+'Locomotor',hiz,donus)+nesne(o,alan(SelectPortrait=m+'_L',ButtonImage=m+'_B',DisplayName='OBJECT:'+ad,BuildCost=bedel,BuildTime=f'{sure}.0',GeometryMajorRadius=f'{geo[0]}.0',GeometryMinorRadius=f'{geo[1]}.0',GeometryHeight='7.0')+takim_silah(('None',w),('PLAYER_UPGRADE',w))+ciz('ModuleTag_01_Unite',jet(m,2,fuze))+govde('ModuleTag_02_Unite',can)
     +degis('ModuleTag_05_Unite','JetSlowDeathBehavior','ModuleTag_05_Abd1',olum(m))+degisAI('ModuleTag_09_Unite','JetAIUpdate','ModuleTag_09_Abd1',JAI,{'SET_NORMAL':m+'Locomotor','SET_TAXIING':'BasicJetTaxiLocomotor'})+(kaldir('ModuleTag_YakitSilah_Unite','ModuleTag_YakitHiz_Unite') if tal else '')+(canek('ModuleTag_USATalent8B_Unite','ModuleTag_USATalent8B_Abd1','Upgrade_USATalent8B',can//5) if tal and 'ModuleTag_USATalent8B_Unite' in O[o].mod else '')+ek)
yaz(T,'; ---- Lazer: Tomcat (degisken kanatli onleme ucagi; uzun menzilli fuze) ----'+avci('Lazr_AmericaJetRaptor','NWF14','NWTomcat',1400,20,160,'NWTomcatMissile',175,120,(19,9),True,''))
yaz(T,'; ---- Super Silah: BlackWidow (elmas kanat, V kuyruk; fuzeler govde icinde). Radar Emici Kaplama ile gizlenir ----'+avci('SupW_AmericaJetRaptor','NWYf','NWBlackWidow',1600,22,160,'NWBlackWidowMissile',175,120,(19,8),False,alan(UpgradeCameo4='Upgrade_NWRadarCoating')+kaldir('ModuleTag_YakitParca_Unite')+gizle))
FIS=lambda v,yay,n,g,ek:['TriggeredBy           = Upgrade_AmericaCountermeasures','FlareTemplateName     = CountermeasureFlare','FlareBoneBaseName     = Flare',f'VolleySize            = {v}',f'VolleyArcAngle        = {yay}.0','VolleyVelocityFactor  = 2.0','DelayBetweenVolleys   = 1000',f'NumberOfVolleys       = {n}','ReloadTime            = 0','EvasionRate           = 30%',f'ReactionLaunchLatency = {g}','MissileDecoyDelay     = 200','ExtraFlaresUpgrade    = Upgrade_NWMoreFlares',f'ExtraFlares           = {ek}']
yaz(T,'; ---- Ucak Generali: Hornet ----'+reskin('AirF_AmericaJetHornet','AmericaJetRaptor')+avci('AirF_AmericaJetHornet','NWF18','NWHornet',RF//2,14,HH,'NWHornetMissile',165,120,(18,9),True,alan(Side='AmericaAirForceGeneral',UpgradeCameo4='Upgrade_NWFuelTanks',UpgradeCameo5='Upgrade_NWMoreFlares')+on(('Object','AirF_AmericaAirfield'))
 +degis('ModuleTag_10','CountermeasuresBehavior','ModuleTag_10_Abd1',FIS(3,90,3,0,3))+ekle('AutoHealBehavior','ModuleTag_AirForceTalent10B_Abd1',TriggeredBy='Upgrade_AirForceTalent10B',HealingAmount=2,HealingDelay=1000)+kaldir('ModuleTag_USATalent8B_Unite'),tal=False))
yaz(T,'; ---- Ucak Generali: Raptor (kaplama artik tam gizlilik), Hayalet Avci ve Blackbird: eski Afterburner modulleri kalkti ----'
 +nesne('AirF_AmericaJetRaptor',alan(UpgradeCameo4='Upgrade_NWRadarCoating',UpgradeCameo5='Upgrade_NWMoreFlares')+kaldir('ModuleTag_Afterburner_Unite','ModuleTag_AfterburnerCan_Unite','ModuleTag_Radar_Unite','ModuleTag_RadarCan_Unite')+gizle)
 +nesne('AirF_AmericaJetStealthFighter',alan(UpgradeCameo5='Upgrade_NWMoreFlares')+kaldir('ModuleTag_Afterburner_Unite','ModuleTag_AfterburnerCan_Unite'))+nesne('AirF_AmericaJetAurora',alan(UpgradeCameo3='Upgrade_NWMoreFlares')+kaldir('ModuleTag_Afterburner_Unite','ModuleTag_AfterburnerCan_Unite'))
 +nesne('AirF_AmericaAirfield',kaldir('ModuleTag_FisekBedel_Unite')))
yaz(T,'; ---- General guclerinin bombardiman ucaklari: gizlilik artik Radar Emici Kaplama ile ----'+''.join(nesne(o,degis('ModuleTag_Gizli_Unite','StealthUpdate','ModuleTag_Gizli_Abd1',['StealthDelay               = 0','StealthForbiddenConditions = NONE','FriendlyOpacityMin         = 50.0%','FriendlyOpacityMax         = 100.0%','InnateStealth              = No'])
 +ekle('StealthUpgrade','ModuleTag_GizliAc_Abd1',TriggeredBy='Upgrade_NWRadarCoating')) for o in B2))
yaz(C,yamadugme('Command_ConstructAmericaJetRaptor',TextLabel='CONTROLBAR:ConstructNWF16')
 +yamadugme('Lazr_Command_ConstructAmericaJetRaptor',TextLabel='CONTROLBAR:ConstructNWTomcat',ButtonImage='NWF14_B',DescriptLabel='CONTROLBAR:ToolTipConstructNWTomcat')+yamadugme('SupW_Command_ConstructAmericaJetRaptor',TextLabel='CONTROLBAR:ConstructNWBlackWidow',ButtonImage='NWYf_B',DescriptLabel='CONTROLBAR:ToolTipConstructNWBlackWidow')
 +dugme('AirF_Command_ConstructAmericaJetHornet','UNIT_BUILD',Object='AirF_AmericaJetHornet',TextLabel='CONTROLBAR:ConstructNWHornet',ButtonImage='NWF18_B',ButtonBorderType='BUILD',DescriptLabel='CONTROLBAR:ToolTipConstructNWHornet')
 +kume('SupW_AmericaAirfieldCommandSet',y11=None)
 +kume('AirF_AmericaAirfieldCommandSet',y5='AirF_Command_ConstructAmericaJetHornet',y11='Command_UpgradeNWFuelTanks',y12='AirF_Command_UpgradeNWEngines1'))

# ==== Comanche: dogustan gizli; Roket Kovanlari gizliligi kaldirir ================================
yaz(T,'; ---- Comanche: StealthUpdate dogustan acik; Roket Kovanlari CAN_STEALTH ve RADAR_STEALTH durumlarini siler. Dis kovan: WEAPONSET_PLAYER_UPGRADE cizimi (MissileUpgrade) ----'
 +nesne('AirF_AmericaVehicleComanche',alan(UpgradeCameo5='Upgrade_NWMoreFlares')+degis('ModuleTag_22','StealthUpdate','ModuleTag_22_Abd1',[x.replace('No','Yes') if x.startswith('InnateStealth') else x for x in(' = '.join((a[0],' '.join(a[1:]))) for a in O['AirF_AmericaVehicleComanche'].mod['ModuleTag_22'][1])])+kaldir('ModuleTag_23')
 +degis('ModuleTag_RadarKapa_Unite','StatusBitsUpgrade','ModuleTag_RadarKapa_Abd1',['TriggeredBy   = Upgrade_ComancheRocketPods','StatusToClear = RADAR_STEALTH CAN_STEALTH'])
 +degis('ModuleTag_StealthComancheParts','SubObjectsUpgrade','ModuleTag_StealthComancheParts_Abd1',['TriggeredBy    = Upgrade_NWComancheRadar','ConflictsWith  = Upgrade_ComancheRocketPods','ShowSubObjects = STLTHCOM01'])
 +ekle('SubObjectsUpgrade','ModuleTag_KovanParca_Abd1',TriggeredBy='Upgrade_ComancheRocketPods',HideSubObjects='STLTHCOM01')))

# ==== Humvee, Sihhiye, Hercules ===================================================================
yaz(T,'; ---- Humvee: Ates Mazgallari can yerine hiz ve fiyat ister ----'+''.join(nesne(p+'AmericaVehicleHumvee',kaldir('ModuleTag_MazgalCan_Unite')) for p in TARAF)
 +'\n; ---- Sihhiye: yalniz askeri iyilestirir; zehir ve radyasyon temizligi durur ----'+''.join(nesne(p+'AmericaVehicleMedic',kaldir('ModuleTag_23')) for p in TARAF))
yaz(W,'''; Hercules'un vinci: silah yalniz "kendi yerine ates" emrini tasir. Konuslanmis arac 3 sn'de bir gorunmez onarim alani birakir (FireOCL)'''+silah('NWFieldRepair',('PrimaryDamage','0.1'),('PrimaryDamageRadius','0.0'),('AttackRange','100.0'),('AcceptableAimDelta','180'),('DamageType','EXPLOSION'),('DeathType','NORMAL'),('WeaponSpeed','99999'),('ProjectileObject','NONE'),
 ('FireOCL','OCL_NWFieldRepair'),('RadiusDamageAffects','ENEMIES'),('AntiGround','Yes'),('DelayBetweenShots','3000'),('ClipSize','0'),('ClipReloadTime','0')))
yaz(L,'ObjectCreationList OCL_NWFieldRepair\n  CreateObject\n    ObjectNames = NWFieldRepairZone\n    Count       = 1\n    Disposition = ON_GROUND_ALIGNED\n  End\nEnd')
yaz(T,'; ---- Onarim alani: 3 sn yasar, 100 menzilde kara araclarini saniyede yaklasik 5 onarir (Sihhiyenin eski hizi). Ust uste binmez (AutoHeal tek kaynak kurali) ----'+reskin('NWFieldRepairZone','NWLaserMark')
 +nesne('NWFieldRepairZone',kaldir('ModuleTag_Cagri_Unite')+degis('ModuleTag_04_Unite','LifetimeUpdate','ModuleTag_04_Abd1',['MinLifetime = 3000','MaxLifetime = 3000'])+ekle('AutoHealBehavior','ModuleTag_Onar_Abd1','HealingAmount     = 6','HealingDelay      = 1000','Radius            = 100.0','StartsActive      = Yes','KindOf            = VEHICLE','ForbiddenKindOf   = AIRCRAFT','UnitHealPulseParticleSystemName = BlueSparks')))
yaz(T,reskin('NWHerculesHulk','DeadCrusaderHulk')+nesne('NWHerculesHulk',ciz('ModuleTag_01',['DefaultConditionState','  Model = NWHercules_E','End'])))
tek='  CreateObject\n    ObjectNames          = NWHerculesHulk\n    Count                = 1\n    Disposition          = SEND_IT_FLYING\n    DispositionIntensity = 0.1\n  End\n'
mol=lambda a,n,g:f'  CreateDebris\n    ModelNames           = {" ".join(f"GXMammoth_D{i:02d}" for i in range(a,a+4))}\n    Count                = {n}\n    Mass                 = 5.0\n    Disposition          = SEND_IT_FLYING\n    DispositionIntensity = {g}\n  End\n'
yaz(L,f'ObjectCreationList OCL_NWHerculesWreck\n{tek}{mol(1,2,2.5)}{mol(5,3,2.3)}End\n\nObjectCreationList OCL_NWHerculesCrushed\n{tek}End')
def her_ciz():
    b=lambda k,m,s:f'ConditionState = {k}\n'+(f'  Model         = {m}\n' if m!='NWHercules' else '')+s+'End\n';a=lambda m,kip,ek='':f'  Animation     = {m}.{m}\n  AnimationMode = {kip}\n{ek}';s='OkToChangeModelColor = Yes\nDefaultConditionState\n  Model         = NWHercules\n'+a('NWHercules','MANUAL')+'End\n'
    for k,m in(('','NWHercules'),('REALLYDAMAGED ','NWHercules_D')):
        s+=(b('REALLYDAMAGED',m,a(m,'MANUAL')+'  ParticleSysBone = Smoke01 SmokeSmallContinuous01\n') if k else '')+b(k+'MOVING',m,a(m,'ONCE_BACKWARDS','  Flags         = START_FRAME_FIRST\n'))+b(k+'UNPACKING',m,a(m,'MANUAL'))+b(k+'PACKING',m,a(m,'MANUAL'))+b(k+'DEPLOYED',m,a(m,'ONCE','  Flags         = START_FRAME_LAST\n')+'  ParticleSysBone = Kaynak01 BlueSparks\n  ParticleSysBone = Kaynak02 BlueSparks\n')
        for x in('FIRING_A','BETWEEN_FIRING_SHOTS_A','RELOADING_A','MOVING'):s+=f'AliasConditionState = {k}DEPLOYED {x}\n'
    s+='ConditionState = RUBBLE\n  Model         = NWHercules_D\n'+a('NWHercules_D','MANUAL')+'End\n'
    return (s+'TrackMarks              = EXTnkTrack.tga\nTreadAnimationRate      = 2.0\nTreadDriveSpeedFraction = 0.3\nTreadPivotSpeedFraction = 0.6').split('\n')
SES={k:' '.join(v) for k,v in O['AmericaTankCrusader'].f.items() if k in('VoiceSelect','VoiceMove','VoiceGuard','VoiceAttack','SoundMoveStart','SoundMoveStartDamaged')}
s='; ---- Hercules: durup acilarak (DeployStyleAIUpdate, Nukleer Top ile ayni modul) cevresindeki kara araclarini onarir. Fiyat Sihhiye x1,15, can x1,25, gerisi Sihhiyeden ----';kc='';FY={}
for p in TARAF:
    k=p+'AmericaVehicleMedic';o=p+'AmericaVehicleHercules';b=besli(int(deger(k,'BuildCost'))*1.15);can=int(O[k].can()*1.25);assert can==300;FY[p]=b;cs=p+'NWHerculesCommandSet';lk=O[k].loco['SET_NORMAL'][0]
    s+=reskin(o,k)+nesne(o,alan(SelectPortrait='NWHercules_L',ButtonImage='NWHercules_B',DisplayName='OBJECT:NWHercules',BuildCost=b,CommandSet=cs,KindOf='+CAN_ATTACK',GeometryMajorRadius='15.6',GeometryMinorRadius='7.7',GeometryHeight='13.0',**SES)
     +'  UnitSpecificSounds\n    VoiceCreate = CrusaderTankVoiceCreate\n    VoiceEnter  = CrusaderTankVoiceMove\n    VoiceCrush  = CrusaderTankVoiceCrush\n  End\n  ArmorSet\n    Conditions = None\n    Armor      = TankArmor\n    DamageFX   = TankDamageFX\n  End\n  WeaponSet\n    Conditions        = None\n    Weapon            = PRIMARY NWFieldRepair\n    AutoChooseSources = PRIMARY NONE\n  End\n'
     +kaldir('ModuleTag_01','ModuleTag_03','ModuleTag_04','ModuleTag_05','ModuleTag_22','ModuleTag_TrainingParts')+ekle('W3DTankDraw','ModuleTag_01_Abd1',*her_ciz(),tur='Draw')
     +ekle('DeployStyleAIUpdate','ModuleTag_05_Abd1','AutoAcquireEnemiesWhenIdle   = No','PackTime                     = 2000','UnpackTime                   = 2000','TurretsFunctionOnlyWhenDeployed = No','TurretsMustCenterBeforePacking = No','ManualDeployAnimations       = Yes')+f'  Locomotor = SET_NORMAL {lk}\n'
     +govde('ModuleTag_02',can,True)+degis('ModuleTag_06','TransportContain','ModuleTag_06_Abd1',['Slots                = 3','DamagePercentToUnits = 10%','AllowInsideKindOf    = INFANTRY','AllowAlliesInside    = Yes','AllowNeutralInside   = No','AllowEnemiesInside   = No','ExitDelay            = 250','NumberOfExitPaths    = 3','GoAggressiveOnExit   = Yes'])
     +degis('ModuleTag_08','SlowDeathBehavior','ModuleTag_08_Abd1',['DeathTypes       = ALL -CRUSHED -SPLATTED','DestructionDelay = 200','OCL              = INITIAL OCL_ReforgedTankWreckFire','FX               = FINAL FX_GenericTankDeathExplosion','OCL              = FINAL OCL_NWHerculesWreck'])
     +degis('ModuleTag_14','CreateObjectDie','ModuleTag_14_Abd1',['DeathTypes   = NONE +CRUSHED +SPLATTED','CreationList = OCL_NWHerculesCrushed']))
    h={int(x[0]):x[1] for x in TB['CommandSet'][deger(k,'CommandSet')]};TB['CommandSet'][cs]=[[str(i),h[i]] for i in(1,2,3,4,5,6,8,12)];TB['CommandSet'][cs]
    kc+=dugme(p+'Command_ConstructAmericaVehicleHercules','UNIT_BUILD',Object=o,TextLabel='CONTROLBAR:ConstructNWHercules',ButtonImage='NWHercules_B',ButtonBorderType='BUILD',DescriptLabel='CONTROLBAR:ToolTipConstructNWHercules')
    kc+=kume(cs,y10='Command_NWFieldRepair',y14='Command_Stop')+kume(p+'AmericaWarFactoryCommandSet',y12=p+'Command_ConstructAmericaVehicleHercules')
yaz(T,s)
yaz(C,'; Hercules: savas fabrikasinin 12. yuvasi (dort tarafta da bostu)'+dugme('Command_NWFieldRepair','FIRE_WEAPON',WeaponSlot='PRIMARY',Options='OK_FOR_MULTI_SELECT',TextLabel='CONTROLBAR:NWFieldRepair',ButtonImage='NWSimgeTamir',ButtonBorderType='ACTION',DescriptLabel='CONTROLBAR:ToolTipNWFieldRepair')+kc)

# ==== Paladin, Avenger ============================================================================
PA={x[0]:x[1] for x in TB['Weapon']['PaladinTankGun']};IN={x[0]:x[1] for x in TB['Weapon']['InfernoCannonGun']};E0={'BuildCost':1100,'BuildTime':12,'can':500}
yaz(W,f"; Paladin: ozgun topun hasari ve atis hizi ({PA['PrimaryDamage']} / {PA['DelayBetweenShots']} ms), Inferno Cannon'un menzili ({IN['AttackRange']}) ve kavisli atisi"+silah('NWPaladinShell',('PrimaryDamage',PA['PrimaryDamage']),('PrimaryDamageRadius','10.0'),('ScatterRadiusVsInfantry','20.0'),('RadiusDamageAffects','ALLIES ENEMIES NEUTRALS NOT_SIMILAR'),('AttackRange',IN['AttackRange']+'.0'),('MinimumAttackRange',IN['MinimumAttackRange']),
 ('MinTargetPitch','-90'),('MaxTargetPitch','79'),('DamageType','EXPLOSION'),('DeathType','EXPLODED'),('WeaponSpeed','250'),('MinWeaponSpeed','75'),('ScaleWeaponSpeed','Yes'),('WeaponRecoil','5'),('ProjectileObject','NukeCannonShell'),('ProjectileCollidesWith','STRUCTURES WALLS'),('ProjectileDetonationFX','FX_FireBaseHowitzerExplosion'),('ProjectileDetonationOCL','OCL_ReforgedShellGroundCheck'),
 ('FireFX','WeaponFX_GenericTankGunNoTracer'),('VeterancyFireFX','HEROIC WeaponFX_HeroicGenericTankGunNoTracer'),('FireSound','StrategyCenter_ArtilleryRound'),('DelayBetweenShots',PA['DelayBetweenShots']),('ClipSize','0'),('ClipReloadTime','0'),('BallisticRange',IN['AttackRange'])))
yaz(T,'; ---- Paladin: topcu; fiyat, insa suresi, can ve zirh ekleri ozgun degerine dondu. Lazeri yok ----'+nesne('AmericaTankPaladin',alan(BuildCost=E0['BuildCost'],BuildTime='12.0')+takim_silah(('None','NWPaladinShell'))+degis('ModuleTag_02_Unite','ActiveBody','ModuleTag_02_Abd1',['MaxHealth               = 500.0','InitialHealth           = 500.0','SubdualDamageCap        = 1000','SubdualDamageHealRate   = 500','SubdualDamageHealAmount = 50'],'Body')
 +canek('ModuleTag_18_Unite','ModuleTag_18_Abd1','Upgrade_AmericaCompositeArmor',100)+canek('ModuleTag_USATalent7A_Unite','ModuleTag_USATalent7A_Abd1','Upgrade_USATalent7A',100)+degis('ModuleTag_USATalent10B_Unite','AutoHealBehavior','ModuleTag_USATalent10B_Abd1',['TriggeredBy       = Upgrade_USATalent10B','HealingAmount     = 5','HealingDelay      = 1000','StartHealingDelay = 5000'])))
yaz(W,'; Avenger: gelen fuzeleri de kucuk fuzeyle keser. Sayilar ozgun nokta savunma lazerlerinin; isin yerine fuzenin duman izi cizilir'+''.join(silah(f'NWAvengerIntercept{i}',('PrimaryDamage','100.0'),('PrimaryDamageRadius','0.0'),('AttackRange','100.0'),('DamageType','LASER'),('DeathType','EXPLODED'),('WeaponSpeed','999999.0'),('AcceptableAimDelta','180'),('AntiSmallMissile','Yes'),('AntiProjectile','Yes'),
 ('LaserName','NWAvengerMissileTrail'),('LaserBoneName',b),('FireFX','FX_StingerMissileIgnition'),('FireSound','StingerMissileWeapon'),('DelayBetweenShots','250'),('ClipSize','4'),('ClipReloadTime','3000'),('ProjectileDetonationFX','WeaponFX_StingerMissileDetonation')) for i,b in((1,'WeaponA03'),(2,'WeaponA04'))))
yaz(T,'; ---- Avenger: ozgun fiyat (2000); fuze kesme ozelligi geri geldi, lazersiz. Lazer generalininki ayri konudur ----'+reskin('NWAvengerMissileTrail','NWBurtonLaserBeam')+nesne('NWAvengerMissileTrail','  ReplaceModule ModuleTag_01_Unite\n    Draw = W3DLaserDraw ModuleTag_01_Abd1\n'+ic(['Texture             = EXLaser.tga','NumBeams            = 2','InnerBeamWidth      = 0.5','InnerColor          = R:255 G:236 B:200 A:170','OuterBeamWidth      = 1.8','OuterColor          = R:150 G:150 B:150 A:90','Tile                = No','ScrollRate          = 0','Segments            = 1','SegmentOverlapRatio = 0'])+'    End\n  End\n'
 +kaldir('ModuleTag_02_Unite')+ekle('LaserUpdate','ModuleTag_02_Abd1','TargetParticleSystem = BlueSparks02',tur='ClientUpdate')+degis('ModuleTag_03_Unite','LifetimeUpdate','ModuleTag_03_Abd1',['MinLifetime = 300','MaxLifetime = 300']))
 +''.join(nesne(p+'AmericaTankAvenger',alan(BuildCost=2000)+''.join(ekle('PointDefenseLaserUpdate',f'ModuleTag_Kes{i}_Abd1',f'WeaponTemplate              = NWAvengerIntercept{i}','PrimaryTargetTypes          = BALLISTIC_MISSILE SMALL_MISSILE',f'ScanRate                    = {(0,100)[i-1]}','ScanRange                   = 200.0','PredictTargetVelocityFactor = 1.0') for i in(1,2))) for p in('','AirF_','SupW_')))

# ==== Avci dronu, santral =========================================================================
yaz(T,'; ---- Avci: makineli tufegi eski Savas Dronununki ----'+nesne('NWQuadDrone',takim_silah(('None','BattleDroneMachineGun')))+'\n; ---- Santraller: Daha Iyi Donusturuculer artik oyuncu gelistirmesi (3000); bedeli can yerine santral fiyati ----'+''.join(nesne(p+'AmericaPowerPlant',kaldir('ModuleTag_DonusturucuCan_Taarruz')) for p in TARAF))

# ==== Burton: iki Tomahawk ========================================================================
BS={x[0]:' '.join(x[1:]) for x in TB['Weapon']['NWTomahawkWarhead']};BS['PrimaryDamage']='1000.0';BS['SecondaryDamage']='75.0'
yaz(W,'; Burton: iki Tomahawk, toplam hasar tek bomba (C4) kadar'+silah('NWTomahawkWarheadPair',*BS.items()))
oc=TB['ObjectCreationList']['OCL_NWTomahawkStrike'];sat=[]
for x in oc:
    k,v=x[0],' '.join(x[1:])
    if k=='FormationSize':v='2'
    if k=='VisiblePayloadWeaponTemplate':v='NWTomahawkWarheadPair'
    sat.append((k,v))
    if k=='FormationSize':sat+=[('FormationSpacing','30.0'),('WeaponConvergenceFactor','1.0')]
d=1;s='ObjectCreationList OCL_NWTomahawkPair\n'
for k,v in sat:
    if k=='End':d-=1
    s+='  '*d+(f'{k} = {v}' if v else k)+'\n'
    if k in('DeliverPayload','DeliveryDecal'):d+=1
assert d==1;yaz(L,s+'End')
yaz(T,'; ---- Burton: isaretlenen binaya harita disindan iki Tomahawk ----'+nesne('NWLaserMark',degis('ModuleTag_Cagri_Unite','OCLUpdate','ModuleTag_Cagri_Abd1',['OCL          = OCL_NWTomahawkPair','MinDelay     = 1000','MaxDelay     = 1000','CreateAtEdge = Yes'])).replace('Object NWLaserMark','Object NWLaserMark'))

# ==== Buyuk Havalimani, Lancer, Fortress ==========================================================
AH='AirF_AmericaAirfield'
yaz(T,'; ---- Buyuk Havalimani: fiyat, sure, enerji, can ve boy Ucak Generalinin havalimaniyla ayni ----'+nesne('AirF_NWBomberAirfield',alan(BuildCost=deger(AH,'BuildCost'),BuildTime=deger(AH,'BuildTime'),EnergyProduction=deger(AH,'EnergyProduction'),GeometryMajorRadius=deger(AH,'GeometryMajorRadius'),GeometryMinorRadius=deger(AH,'GeometryMinorRadius'))
 +degis('ModuleTag_10','StructureBody','ModuleTag_10_Abd1',['MaxHealth               = 2500.0','InitialHealth           = 2500.0','SubdualDamageCap        = 2700','SubdualDamageHealRate   = 500','SubdualDamageHealAmount = 100'],'Body')+ekle('MaxHealthUpgrade','ModuleTag_AirForceTalent8A_Abd1',TriggeredBy='Upgrade_AirForceTalent8A',AddMaxHealth='750.0',ChangeType='ADD_CURRENT_HEALTH_TOO')))
yaz(W,'''; Bombardiman ucaklarinin ikinci yuvasi hic atilmaz: bilgisayar oyuncu ucagin gucunu silahindan olcer (AIPlayer.cpp computeSetFramesToKill), bombayi OCL biraktigi icin asil silah 0.1 gorunurdu.
; AutoReloadsClip Yes: mermi bitti denetimi (JetAIUpdate isOutOfSpecialReloadAmmo) yalniz RETURN_TO_BASE yuvalarina bakar'''+''.join(silah(m+'Estimate',('PrimaryDamage',hs),('PrimaryDamageRadius','50.0'),('AttackRange','85.0'),('DamageType','EXPLOSION'),('DeathType','EXPLODED'),('WeaponSpeed','99999'),('ProjectileObject','NONE'),('RadiusDamageAffects','ENEMIES'),
 ('AntiGround','Yes'),('ClipSize',n),('DelayBetweenShots','150'),('ClipReloadTime','40000'),('AutoReloadsClip','Yes')) for m,n,hs in(('NWB1',12,'150.0'),('NWB52',24,'100.0'))))
yaz(T,'; ---- Lancer ve Fortress: Raptor x3 / x4 fiyat, x2 / x3 can; ikisinden toplam en fazla 4 (ortak anahtar) ----'+''.join(nesne('AirF_'+m,alan(BuildCost=RF*f,MaxSimultaneousOfType=4,MaxSimultaneousLinkKey='NWAirFBomber')+f'  WeaponSet\n    Conditions        = None\n    Weapon            = PRIMARY {m}BombRun\n    Weapon            = SECONDARY {m}Estimate\n    AutoChooseSources = SECONDARY NONE\n  End\n'
 +degis('ModuleTag_02_Taarruz','ActiveBody','ModuleTag_02_Abd1',[f'MaxHealth     = {HP*c}.0',f'InitialHealth = {HP*c}.0'],'Body')) for m,f,c in(('NWB1',3,2),('NWB52',4,3))))
yaz(P,'''; Bilgisayar oyuncunun imza birimleri: elle verilince motor bunlari one alir (AIPlayer.cpp ensureDoctrine)
PlayerTemplate FactionAmericaAirForceGeneral
  AIDoctrine = AirF_AmericaJetRaptor AirF_AmericaJetHornet AirF_AmericaJetStealthFighter AirF_AmericaVehicleComanche AirF_NWB1 AirF_NWB52
End''')

# ==== goruntuler, dosyalar ========================================================================
s='; Unite/v2-abd1: dugme ve portre resimleri (kendi modellerimizin goruntusu) ile simgeler (kendi cizimimiz).\n'
img=lambda ad,dk,c:f'\nMappedImage {ad}\n  Texture = {dk}\n  TextureWidth = 256\n  TextureHeight = 256\n  Coords = {c}\n  Status = NONE\nEnd\n'
for m in('NWF14','NWF18','NWYf','NWHercules'):s+=img(m+'_L',m+'Resim.tga','Left:0 Top:0 Right:200 Bottom:160')+img(m+'_B',m+'Resim.tga','Left:0 Top:162 Right:100 Bottom:242')
for i,n in enumerate(('Motor1','Motor2','Motor3','Tamir')):x,y=i%2*102,i//2*82;s+=img('NWSimge'+n,'NWAbd1Simge.tga',f'Left:{x} Top:{y} Right:{x+100} Bottom:{y+80}')
open(f'{CIK}/ini/MappedImages/HandCreated/NWAbd1Gorsel.ini','w',newline='\n').write(s)
y=f'{CIK}/v2-abd1/ini-ek';os.makedirs(y,exist_ok=True)
for d in os.listdir(y):os.remove(f'{y}/{d}')
for d,s in K.items():s.encode('ascii');open(f'{y}/{d}','w',newline='\n').write(s.rstrip()+'\n')
open(f'{CIK}/v2-abd1/yz-us.txt','w',newline='\n').write('# taraf  yapi  X  Y  aci   (paket.ps1: bilgisayar oyuncunun us listesinin sonuna eklenir)\nAmericaAirForceGeneral AirF_NWBomberAirfield 865 545 -45\n')
print('Hornet',RF//2,HH,4*HO,'| Hercules',FY,'| bombaci',RF*3,RF*4,HP*2,HP*3)
