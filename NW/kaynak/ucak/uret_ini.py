#!/usr/bin/env python3
"""NW/unite/ucak ve NW/unite/motor katmanlari. Lisans: GPL-3.0-or-later.
   python3 uret_ini.py <cikti NW/unite> [--modelsiz]
   ucak : SR-71 (4. yildiz), F-22, F-16 yakit tanklari, ates mazgallari, Ucak Generali (Burton, M551, afterburner), gizli bombardiman ucaklari
   motor: yalniz motor RADAR_STEALTH taniyorsa kurulur (paket.ps1): radara gorunmezlik ve ek yaniltma fisegi"""
import os,sys
CIK=sys.argv[1];MODEL='--modelsiz' not in sys.argv
K={'ucak':{},'motor':{}}
def yaz(d,s,k='ucak'):K[k][d]=K[k].get(d,'')+s.strip('\n')+'\n\n'
T,C,W,U,O='TalentsReforged.ini','CommandSetReforged.ini','WeaponReforged.ini','UpgradeReforged.ini','ObjectCreationListReforged.ini'
def alan(**k):return ''.join(f'  {a:<20}= {b}\n' for a,b in k.items())
def nesne(o,s):return f'\nObject {o}\n{s}End\n'
def ekle(ic,etk,**k):return f'  AddModule\n    Behavior = {ic} {etk}\n'+''.join(f'      {a:<16} = {b}\n' for a,b in k.items())+'    End\n  End\n'
def degis(eski,ic,yeni,sat,tur='Behavior'):return f'  ReplaceModule {eski}\n    {tur} = {ic} {yeni}\n'+''.join(f'      {x}\n' for x in sat)+'    End\n  End\n'
def kaldir(*t):return ''.join(f'  RemoveModule {x}\n' for x in t)
def can(etk,yuk,n):return ekle('MaxHealthUpgrade',etk,TriggeredBy=yuk,AddMaxHealth=f'{n}.0',ChangeType='PRESERVE_RATIO')
def silah(ad,*a):return f'\nWeapon {ad}\n'+''.join(f'  {k:<24}= {v}\n' for k,v in a)+'End\n'
def yukselt(ad,etk,sure,bedel,resim,tur=None):return f'\nUpgrade {ad}\n  DisplayName = UPGRADE:{etk}\n'+(f'  Type        = {tur}\n' if tur else '')+f'  BuildTime   = {sure}.0\n  BuildCost   = {bedel}\n'+(f'  ButtonImage = {resim}\n' if resim else '')+'End\n'
def ydugme(ad,yuk,etk,resim):return f'''
CommandButton {ad}
  Command          = PLAYER_UPGRADE
  Upgrade          = {yuk}
  TextLabel        = CONTROLBAR:Upgrade{etk}
  ButtonImage      = {resim}
  ButtonBorderType = UPGRADE
  DescriptLabel    = CONTROLBAR:ToolTipUpgrade{etk}
End
'''
def kume(ad,h):return f'\nCommandSet {ad}\n'+''.join(f'  {i:<2} = {h[i]}\n' for i in sorted(h))+'End\n'
def loko(ad,hiz,hasarli,min_,donus,ivme,ivmeh,mind):return f'''
Locomotor {ad}
  Surfaces                     = AIR
  Appearance                   = WINGS
  Speed                        = {hiz}
  SpeedDamaged                 = {hasarli}
  MinSpeed                     = {min_}
  Acceleration                 = {ivme}
  AccelerationDamaged          = {ivmeh}
  Braking                      = 10
  TurnRate                     = {donus}
  TurnRateDamaged              = 90
  MinTurnSpeed                 = {mind}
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
for d in(T,C,W,U,O):yaz(d,'; Unite/ucak: ABD havasi ve Ucak Generali. kaynak/ucak/uret_ini.py uretti; elle duzenlemeyin.')
for d in(T,C,U):yaz(d,'; Unite/motor: yalniz RADAR_STEALTH taniyan motorda kurulur (nw-radar.patch). kaynak/ucak/uret_ini.py uretti; elle duzenlemeyin.','motor')
M=lambda bizim,ea:bizim if MODEL else ea
SIMGE=lambda n,ea:f'NWSimge{n}' if MODEL else ea

# ==== SR-71 =======================================================================================
def cizim_jet(m,d,gizli,yan,motor=2,enkaz=None):
    uc=''.join(f'        ParticleSysBone  = Wingtip0{i} JetContrail\n' for i in(1,2));par=lambda t:''.join(f'        ParticleSysBone  = Engine0{i} {t}\n' for i in range(1,motor+1))
    hs='        ParticleSysBone  = Smoke01 JetSmoke\n        ParticleSysBone  = Engine01 JetEngineDamagedSmoke\n';ac=f'        ShowSubObject    = {yan}\n'
    blok=lambda k,s:f'      ConditionState = {k}\n{s}      End\n';dm=f'        Model            = {d}\n';em=f'        Model            = {enkaz or d}\n'+('        HideSubObject    = None\n        ShowSubObject    = None\n' if enkaz else '')
    return ['OkToChangeModelColor = Yes']+(f'''DefaultConditionState
        Model            = {m}
        HideSubObject    = {gizli}
        WeaponLaunchBone = PRIMARY WeaponA
      End
'''+blok('JETEXHAUST',uc)+blok('JETEXHAUST JETAFTERBURNER',ac+uc+par('JetLenzflare'))+blok('REALLYDAMAGED',dm+hs)+blok('REALLYDAMAGED JETEXHAUST',dm+hs+uc)
     +blok('REALLYDAMAGED JETEXHAUST JETAFTERBURNER',dm+ac+hs+par('JetLenzflare')+uc)+blok('RUBBLE',em)+blok('RUBBLE JETEXHAUST JETAFTERBURNER',em+par('JetExhaust')+uc)).rstrip('\n').split('\n')
def ciz(eski,sat):return f'  ReplaceModule {eski}\n    Draw = W3DModelDraw ModuleTag_01_Unite\n      {sat[0]}\n      '+'\n'.join(sat[1:])+'\n    End\n  End\n'
def sr71(o,on,ad):
    s=(alan(SelectPortrait='NWSr71_L',ButtonImage='NWSr71_B') if MODEL else '')+alan(DisplayName='OBJECT:'+ad)+(alan(Geometry='BOX',GeometryIsSmall='Yes',GeometryMajorRadius='21.0',GeometryMinorRadius='9.0',GeometryHeight='6.0') if MODEL else '')
    s+='  Prerequisites\n'+''.join(f'    Object = {x}\n' for x in on)+'    Science = SCIENCE_Rank4\n  End\n'
    if MODEL:
        s+=ciz('ModuleTag_01',cizim_jet('NWSr71','NWSr71_D','BurnerFX01 BurnerFX02','BurnerFX01 BurnerFX02'))+degis('ModuleTag_03_Crash','JetSlowDeathBehavior','ModuleTag_03_Unite',['DestructionDelay               = 99999999','FallHowFast                    = 110.0%','RollRate                       = 0.2','RollRateDelta                  = 100%','PitchRate                      = 0.0',
         'FXInitialDeath                 = FX_AuroraDeathInitial','DelaySecondaryFromInitialDeath = 500','FXSecondary                    = FX_JetDeathSecondary','FXHitGround                    = FX_JetDeathHitGround','OCLHitGround                   = OCL_NWF16HitGround','DelayFinalBlowUpFromHitGround  = 200',
         'FXFinalBlowUp                  = FX_JetDeathFinalBlowUp','OCLFinalBlowUp                 = OCL_NWSr71Wreck','FXOnGroundDeath                = FX_JetOnGroundDeath','OCLOnGroundDeath               = OCL_NWSr71Wreck'])+kaldir('ModuleTag_TrainingParts','ModuleTag_CountermeasureParts')
    return nesne(o,s)
yaz(T,'''; ---- SR-71 Blackbird: Aurora yerinde degisir (nesne adi kalir: betikler, sonik patlama ve Turnuva Kurallari adi kullanir).
; SCIENCE_Rank4 yildizla kendiliginden gelir (Rank.ini SciencesGranted): puan harcanmaz, satin alma ekranina girmez.'''
 +''.join(sr71(p+'AmericaJetAurora',(p+'AmericaAirfield',p+'AmericaStrategyCenter'),'NWSr72' if p=='SupW_' else 'NWSr71') for p in('','AirF_','Lazr_','SupW_'))+sr71('Boss_JetAurora',('Boss_Airfield',),'NWSr71'))
yaz(C,''.join(f'\nCommandButton {b}\n  TextLabel     = CONTROLBAR:Construct{e}\n'+('  ButtonImage   = NWSr71_B\n' if MODEL else '')+f'  DescriptLabel = CONTROLBAR:ToolTipConstruct{e}\nEnd\n' for b,e in(('Command_ConstructAmericaJetAurora','NWSr71'),
 ('AirF_Command_ConstructAmericaJetAurora','NWSr71'),('Lazr_Command_ConstructAmericaJetAurora','NWSr71'),('SupW_Command_ConstructAmericaJetAurora','NWSr72'),('Boss_Command_ConstructAmericaJetAurora','NWSr71'))))
if MODEL:
    yaz(T,'''
ObjectReskin NWSr71Hulk AmericaJetAuroraHulk
End

Object NWSr71Hulk
  ReplaceModule ModuleTag_01_Reforged
    Draw = W3DModelDraw ModuleTag_01_Unite
      DefaultConditionState
        Model         = NWSr71_D
        HideSubObject = BurnerFX01 BurnerFX02 LANDINGGEAR
      End
    End
  End
  RemoveModule ModuleTag_CountermeasureParts
End''')
    yaz(O,'''
ObjectCreationList OCL_NWSr71Wreck
  CreateObject
    ObjectNames          = NWSr71Hulk
    Count                = 1
    Disposition          = SEND_IT_FLYING
    DispositionIntensity = 0.3
  End
End''')

# ==== F-22: Ucak Generali =========================================================================
yaz(T,'''; ---- Ucak Generali: King Raptor -> F-22 Raptor. Oyunun kendi F-22 modeli (AVRaptor); ad ve sesler F-22. Lazer savunmasi kalkti: fiyat 2000 (kullanici karari) ----'''
+nesne('AirF_AmericaJetRaptor',alan(SelectPortrait='SACRaptor_L',ButtonImage='SACRaptor',DisplayName='OBJECT:NWF22',BuildCost=2000,VoiceSelect='RaptorVoiceSelect')+'''  UnitSpecificSounds
    VoiceCreate  = RaptorVoiceCreate
    SoundEject   = PilotSoundEject
    VoiceEject   = PilotVoiceEject
    Afterburner  = RaptorAfterburner
    VoiceLowFuel = RaptorVoiceLowFuel
    VoiceGarrison = RaptorVoiceMove
  End
'''+ciz('ModuleTag_01',cizim_jet('AVRaptor','AVRaptor_D','BurnerFX01 BurnerFX02','BurnerFX01 BurnerFX02',enkaz='AVRaptor_D1B'))))
yaz(C,'''
CommandButton AirF_Command_ConstructAmericaJetRaptor
  TextLabel     = CONTROLBAR:ConstructNWF22
  ButtonImage   = SACRaptor
  DescriptLabel = CONTROLBAR:ToolTipConstructNWF22
End''')
yaz(T,'; ---- Ucak Generali: ucaklarin nokta savunma lazerleri kalkti (Avenger ve droneler ayri konudur) ----'+''.join(nesne(o,kaldir(*t)) for o,t in(('AirF_AmericaJetRaptor',('ModuleTag_22','ModuleTag_Laser_One')),
 *((x,('ModuleTag_Laser_One',)) for x in('AirF_AmericaJetAurora','AirF_AmericaJetStealthFighter','AirF_AmericaVehicleChinook','AFG_AmericaVehicleChinook','AirF_AmericaJetB3')))))

# ==== F-16: Yeni Yakit Tanklari ===================================================================
F16=('AmericaJetRaptor','Lazr_AmericaJetRaptor','SupW_AmericaJetRaptor')
yaz(U,yukselt('Upgrade_NWFuelTanks','NWFuelTanks',30,1000,SIMGE('Yakit','SSPlaneLaserMissiles')))
yaz(W,'; F-16, Yeni Yakit Tanklari: 4 -> 5 fuze (+%25); hasar ve menzil ayni'+silah('NWF16MissileWeaponTank',('DamageType','JET_MISSILES'),('DeathType','EXPLODED'),('PrimaryDamage','85.0'),('PrimaryDamageRadius','5.0'),('ScatterRadiusVsInfantry','10.0'),('RadiusDamageAffects','ALLIES ENEMIES NEUTRALS NOT_SIMILAR'),
 ('AttackRange','290.0'),('MinimumAttackRange','100.0'),('AcceptableAimDelta','30'),('AntiAirborneVehicle','Yes'),('ClipSize','5'),('DelayBetweenShots','150'),('ClipReloadTime','8000'),('AutoReloadsClip','RETURN_TO_BASE'),('ShowsAmmoPips','Yes'),('WeaponSpeed','1000'),
 ('ProjectileObject','RaptorJetMissile'),('ProjectileExhaust','MissileExhaust'),('VeterancyProjectileExhaust','HEROIC HeroicMissileExhaust'),('ProjectileDetonationFX','WeaponFX_JetMissileDetonation'),('FireSound','RaptorJetMissileWeapon'),('WeaponBonus','PLAYER_UPGRADE DAMAGE 125%')))
yaz(T,'; ---- F-16: Yeni Yakit Tanklari. +%25 fuze, bedeli %5 hiz (165 -> 157) ----'+loko('NWF16TankLocomotor',157,109,60,120,115,30,140)+''.join(nesne(o,alan(UpgradeCameo4='Upgrade_NWFuelTanks')+'''  WeaponSet
    Conditions = PLAYER_UPGRADE
    Weapon     = PRIMARY NWF16MissileWeaponTank
  End
  Locomotor = SET_NORMAL_UPGRADED NWF16TankLocomotor
'''+ekle('WeaponSetUpgrade','ModuleTag_YakitSilah_Unite',TriggeredBy='Upgrade_NWFuelTanks')+ekle('LocomotorSetUpgrade','ModuleTag_YakitHiz_Unite',TriggeredBy='Upgrade_NWFuelTanks')
 +(ekle('SubObjectsUpgrade','ModuleTag_YakitParca_Unite',TriggeredBy='Upgrade_NWFuelTanks',ShowSubObjects='TANKUP01') if MODEL else '')) for o in F16))
yaz(C,ydugme('Command_UpgradeNWFuelTanks','Upgrade_NWFuelTanks','NWFuelTanks',SIMGE('Yakit','SSPlaneLaserMissiles'))
 +''.join(kume(p+'AmericaAirfieldCommandSet',{1:p+'Command_ConstructAmericaJetRaptor',2:p+'Command_ConstructAmericaVehicleComanche',3:p+'Command_ConstructAmericaJetAurora',4:p+'Command_ConstructAmericaJetStealthFighter',7:'Command_UpgradeComancheRocketPods',8:'Command_UpgradeAmericaLaserMissiles',
  9:'Command_UpgradeAmericaCountermeasures',10:'Command_UpgradeAmericaBunkerBusters',11:'Command_UpgradeNWFuelTanks',13:'Command_SetRallyPoint',14:'Command_Sell'}) for p in('','Lazr_','SupW_')))

# ==== Afterburner Motorlar ========================================================================
yaz(U,yukselt('Upgrade_NWAfterburner','NWAfterburner',40,1500,SIMGE('Motor','SSPlaneLaserMissiles')))
yaz(T,'; ---- Ucak Generali: Afterburner Motorlar. Jetler +%10 hiz, bedeli %10 can. SR-71\'in taarruz (supersonik) hizi degismez ----'
+loko('NWF22AfterburnerLocomotor','192.5',132,60,120,132,33,150)+loko('NWStealthAfterburnerLocomotor','192.5',132,60,180,165,33,150)+loko('NWSr71AfterburnerLocomotor',198,132,60,180,198,132,120)
+''.join(nesne(o,alan(**{'UpgradeCameo'+c:'Upgrade_NWAfterburner'})+f'  Locomotor = SET_NORMAL_UPGRADED {l}\n'+ekle('LocomotorSetUpgrade','ModuleTag_Afterburner_Unite',TriggeredBy='Upgrade_NWAfterburner')+can('ModuleTag_AfterburnerCan_Unite','Upgrade_NWAfterburner',-n)) for o,l,n,c in
 (('AirF_AmericaJetRaptor','NWF22AfterburnerLocomotor',24,'4'),('AirF_AmericaJetStealthFighter','NWStealthAfterburnerLocomotor',18,'5'),('AirF_AmericaJetAurora','NWSr71AfterburnerLocomotor',12,'3'))))
AF={1:'AirF_Command_ConstructAmericaJetRaptor',2:'AirF_Command_ConstructAmericaVehicleComanche',3:'AirF_Command_ConstructAmericaJetAurora',4:'AirF_Command_ConstructAmericaJetStealthFighter',5:'AirF_Command_UpgradeNWAfterburner',7:'Command_UpgradeComancheRocketPods',8:'AirF_Command_UpgradeAmericaLaserMissiles',
 9:'Command_UpgradeAmericaCountermeasures',10:'Command_UpgradeAmericaBunkerBusters',11:'AirF_Command_UpgradeStealthComanche',13:'Command_SetRallyPoint',14:'Command_Sell'}
yaz(C,ydugme('AirF_Command_UpgradeNWAfterburner','Upgrade_NWAfterburner','NWAfterburner',SIMGE('Motor','SSPlaneLaserMissiles'))+kume('AirF_AmericaAirfieldCommandSet',AF))

# ==== Ates Mazgallari =============================================================================
yaz(U,yukselt('Upgrade_NWFirePorts','NWFirePorts',30,800,SIMGE('Mazgal','SSTowMissiles')))
yaz(T,'; ---- Humvee: yolcular ancak Ates Mazgallari (Fire Ports) ile disari ates eder; bedeli %10 can (240 -> 216) ----'+''.join(nesne(o,degis(t,'TransportContain','ModuleTag_05_Unite',['PassengersAllowedToFire = No','Slots                   = 5','DamagePercentToUnits    = 100%','AllowInsideKindOf       = INFANTRY','ExitDelay               = 250',
 'NumberOfExitPaths       = 3','GoAggressiveOnExit      = Yes'])+ekle('PassengersFireUpgrade','ModuleTag_Mazgal_Unite',TriggeredBy='Upgrade_NWFirePorts')+can('ModuleTag_MazgalCan_Unite','Upgrade_NWFirePorts',-24)) for o,t in(('AmericaVehicleHumvee','ModuleTag_05'),('AirF_AmericaVehicleHumvee','ModuleTag_05'),('Lazr_AmericaVehicleHumvee','ModuleTag_05_Fix'),('SupW_AmericaVehicleHumvee','ModuleTag_05'))))
WF=lambda p,x:{**{i:p+'Command_ConstructAmerica'+b for i,b in((2,'VehicleTomahawk'),(3,'VehicleHumvee'),(4,'VehicleMedic'),(6,'VehicleSentryDrone'),(7,'VehicleAvenger'),(8,'VehicleMicrowave'))},9:'Command_UpgradeAmericaSentryDroneGun',10:'Command_UpgradeNWFirePorts',11:'Command_UpgradeAmericaTOWMissile',13:'Command_SetRallyPoint',14:'Command_Sell',**x}
# dugme, onu anan kumeden ONCE tanimlanir: yoksa yuva bos kalir (ControlBar.cpp parseCommandButton)
yaz(C,f'''
CommandButton AirF_Command_ConstructAmericaTankSheridan
  Command          = UNIT_BUILD
  Object           = AirF_AmericaTankSheridan
  TextLabel        = CONTROLBAR:ConstructNWSheridan
  ButtonImage      = {M('NWSheridan_B','SACLeopard')}
  ButtonBorderType = BUILD
  DescriptLabel    = CONTROLBAR:ToolTipConstructNWSheridan
End''')
yaz(C,ydugme('Command_UpgradeNWFirePorts','Upgrade_NWFirePorts','NWFirePorts',SIMGE('Mazgal','SSTowMissiles'))
+kume('AmericaWarFactoryCommandSet',WF('',{1:'Command_ConstructAmericaTankCrusader',5:'Command_ConstructAmericaVehiclePaladin'}))+kume('Lazr_AmericaWarFactoryCommandSet',WF('Lazr_',{1:'Lazr_Command_ConstructAmericaTankCrusader',2:'Lazr_Command_ConstructAmericaVehicleRailgun'}))
+kume('SupW_AmericaWarFactoryCommandSet',WF('SupW_',{}))+kume('AirF_AmericaWarFactoryCommandSet',WF('AirF_',{1:'AirF_Command_ConstructAmericaTankSheridan'})))

# ==== M551 Sheridan ===============================================================================
yaz(W,'; M551 Sheridan: ~23 hasar/sn (Abrams 30)'+silah('NWSheridanGun',('PrimaryDamage','50.0'),('PrimaryDamageRadius','5.0'),('ScatterRadiusVsInfantry','10.0'),('AttackRange','150.0'),('MinTargetPitch','-15'),('MaxTargetPitch','15'),('DamageType','ARMOR_PIERCING'),('DeathType','NORMAL'),('WeaponSpeed','300'),('WeaponRecoil','5'),
 ('ProjectileObject','GenericTankShell'),('FireFX','WeaponFX_GenericTankGunNoTracer'),('VeterancyFireFX','HEROIC WeaponFX_HeroicGenericTankGunNoTracer'),('ProjectileDetonationFX','WeaponFX_GenericTankShellDetonation'),('FireSound','CrusaderTankWeapon'),('RadiusDamageAffects','ALLIES ENEMIES NEUTRALS'),
 ('DelayBetweenShots','2200'),('ClipSize','0'),('ClipReloadTime','0'),('ProjectileCollidesWith','STRUCTURES WALLS')))
def olum(m,eskiler,ezilme):
    s=''
    for t,ol,ge,sap,fx in zip(eskiler,(20,20,60),(200,6000,100),(100,1000,50),('FX_GenericTankDeathEffect','FX_CrusaderCatchFire',None)):
        s+=degis(t,'SlowDeathBehavior',t+'_Unite',['DeathTypes               = ALL -CRUSHED -SPLATTED',f'ProbabilityModifier      = {ol}',f'DestructionDelay         = {ge}',f'DestructionDelayVariance = {sap}']+([f'FX                       = INITIAL {fx}'] if fx else [])
         +['OCL                      = INITIAL OCL_ReforgedTankWreckFire',f'OCL                      = FINAL OCL_{m}Wreck','FX                       = FINAL FX_GenericTankDeathExplosion'])
    return s+degis(ezilme,'CreateObjectDie',ezilme+'_Unite',['DeathTypes   = NONE +CRUSHED +SPLATTED',f'CreationList = OCL_{m}Crushed'])
yaz(T,'''; ---- Ucak Generali: M551 Sheridan. Humvee (240) < 340 < Abrams (Reforged v6: 420); zirh turu tank zirhi, hizi 40 ----
ObjectReskin AirF_AmericaTankSheridan AmericaTankCrusader
End
'''+nesne('AirF_AmericaTankSheridan',(alan(SelectPortrait='NWSheridan_L',ButtonImage='NWSheridan_B',Geometry='BOX',GeometryIsSmall='Yes',GeometryMajorRadius='14.5',GeometryMinorRadius='6.9',GeometryHeight='11.0') if MODEL else '')
+alan(DisplayName='OBJECT:NWSheridan',Side='AmericaAirForceGeneral',BuildCost=650,BuildTime='9.0')+'''  Prerequisites
    Object = AirF_AmericaWarFactory
  End
  WeaponSet
    Conditions = None
    Weapon     = PRIMARY NWSheridanGun
  End
'''+'''  ReplaceModule ModuleTag_03_Reforged
    Behavior = AIUpdateInterface ModuleTag_03_Unite
      Turret
        TurretTurnRate        = 180
        TurretPitchRate       = 120
        AllowsPitch           = Yes
        AimFromMuzzle         = Yes
        MinPhysicalPitch      = -15
        ControlledWeaponSlots = PRIMARY
      End
      AutoAcquireEnemiesWhenIdle = Yes
    End
    Locomotor = SET_NORMAL ScorpionLocomotor
  End
'''+degis('ModuleTag_02_Reforged','ActiveBody','ModuleTag_02_Unite',['MaxHealth               = 340.0','InitialHealth           = 340.0','SubdualDamageCap        = 680','SubdualDamageHealRate   = 500','SubdualDamageHealAmount = 50'],'Body')
+degis('ModuleTag_18','MaxHealthUpgrade','ModuleTag_18_Unite',['TriggeredBy  = Upgrade_AmericaCompositeArmor','AddMaxHealth = 68.0','ChangeType   = ADD_CURRENT_HEALTH_TOO'])
+('''  ReplaceModule ModuleTag_01_Reforged
    Draw = W3DTankDraw ModuleTag_01_Unite
      OkToChangeModelColor = Yes
      DefaultConditionState
        Model             = NWSheridan
        Turret            = Turret
        TurretPitch       = TurretEL
        WeaponFireFXBone  = PRIMARY TurretMS
        WeaponRecoilBone  = PRIMARY Barrel
        WeaponMuzzleFlash = PRIMARY TurretFX
        WeaponLaunchBone  = PRIMARY TurretMS
      End
      ConditionState = REALLYDAMAGED
        Model = NWSheridan_D
      End
      ConditionState = RUBBLE
        Model = NWSheridan_D
      End
      TrackMarks              = EXTnkTrack.tga
      TreadAnimationRate      = 2.0
      TreadDriveSpeedFraction = 0.3
      TreadPivotSpeedFraction = 0.6
    End
  End
'''+olum('NWSheridan',('ModuleTag_10_Reforged','ModuleTag_11_Reforged','ModuleTag_ReforgedTankBlast'),'ModuleTag_15') if MODEL else '')
+kaldir('ModuleTag_09','ModuleTag_USATalent7A','ModuleTag_USATalent10B',*(('ModuleTag_ArmorPlates','ModuleTag_TrainingParts') if MODEL else ()))))
if MODEL:
    yaz(T,'''
ObjectReskin NWSheridanHulk DeadCrusaderHulk
End

Object NWSheridanHulk
  ReplaceModule ModuleTag_01
    Draw = W3DModelDraw ModuleTag_01_Unite
      DefaultConditionState
        Model = NWSheridan_E
      End
    End
  End
End''')
    tek='  CreateObject\n    ObjectNames          = NWSheridanHulk\n    Count                = 1\n    Disposition          = SEND_IT_FLYING\n    DispositionIntensity = 0.1\n  End\n'
    mol=lambda a,n,g:f'  CreateDebris\n    ModelNames           = {" ".join(f"GXMammoth_D{i:02d}" for i in range(a,a+4))}\n    Count                = {n}\n    Mass                 = 5.0\n    Disposition          = SEND_IT_FLYING\n    DispositionIntensity = {g}\n  End\n'
    yaz(O,f'ObjectCreationList OCL_NWSheridanWreck\n{tek}{mol(1,2,2.5)}{mol(5,3,2.3)}End\n\nObjectCreationList OCL_NWSheridanCrushed\n{tek}End')

# ==== Burton: lazer isareti ve Tomahawk ============================================================
# 12 isin atisi (0,5 sn arayla, 5,5 sn; bomba kurma suresi 5,5 sn) ayni noktaya duserse HistoricBonusWeapon bir kez calisir:
# gorunmez mermi hedefte isaret nesnesi birakir -> OCLUpdate harita kenarindan gorunmez tasiyici cagirir -> Tomahawk.
yaz(W,'; Ucak Generali Burton: lazer isareti -> Tomahawk. Hasar C4 ile denk (BurtonC4ChargeWeapon 2000/25, 150/75)'
+silah('NWTomahawkWarhead',('PrimaryDamage','2000.0'),('PrimaryDamageRadius','25.0'),('SecondaryDamage','150.0'),('SecondaryDamageRadius','75.0'),('AttackRange','500.0'),('DamageType','EXPLOSION'),('DeathType','EXPLODED'),('ProjectileObject','TomahawkMissile'),('ProjectileExhaust','TomahawkMissileExhaust'),
 ('ProjectileDetonationFX','WeaponFX_BombTruckDefaultBombDetonation'),('RadiusDamageAffects','SELF ALLIES ENEMIES NEUTRALS'),('DelayBetweenShots','0'),('ClipSize','1'),('ClipReloadTime','0'),('AutoReloadsClip','No'),('ProjectileCollidesWith','STRUCTURES'))
+silah('NWTomahawkCall',('PrimaryDamage','0.1'),('PrimaryDamageRadius','0.0'),('AttackRange','400.0'),('DamageType','EXPLOSION'),('DeathType','NORMAL'),('WeaponSpeed','900'),('ProjectileObject','NWLaserMarkShell'),('ProjectileDetonationOCL','OCL_NWLaserMark'),('RadiusDamageAffects','ENEMIES'),('DelayBetweenShots','0'),
 ('ClipSize','1'),('ClipReloadTime','0'),('AutoReloadsClip','No'),('ProjectileCollidesWith','NONE'))
+silah('NWBurtonLaserDesignator',('PrimaryDamage','0.1'),('PrimaryDamageRadius','0.0'),('AttackRange','225.0'),('DamageType','EXPLOSION'),('DeathType','NORMAL'),('WeaponSpeed','99999'),('LaserName','NWBurtonLaserBeam'),('LaserBoneName','Muzzle'),('RadiusDamageAffects','ENEMIES NEUTRALS'),('DelayBetweenShots','500'),
 ('ClipSize','12'),('ClipReloadTime','20000'),('AutoReloadsClip','Yes'),('AutoReloadWhenIdle','2000'),('HistoricBonusTime','7000'),('HistoricBonusRadius','5.0'),('HistoricBonusCount','12'),('HistoricBonusWeapon','NWTomahawkCall')))
yaz(O,'''
ObjectCreationList OCL_NWLaserMark
  CreateObject
    ObjectNames = NWLaserMark
    Count       = 1
    Disposition = ON_GROUND_ALIGNED
  End
End

ObjectCreationList OCL_NWTomahawkStrike
  DeliverPayload
    Transport                     = NWTomahawkCarrier
    FormationSize                 = 1
    StartAtPreferredHeight        = Yes
    StartAtMaxSpeed               = Yes
    MaxAttempts                   = 1
    DropDelay                     = 0
    DeliveryDistance              = 450
    VisibleItemsDroppedPerInterval = 1
    VisibleNumBones               = 1
    VisiblePayloadTemplateName    = TomahawkMissile
    VisiblePayloadWeaponTemplate  = NWTomahawkWarhead
    InheritTransportVelocity      = Yes
    DeliveryDecalRadius           = 40
    DeliveryDecal
      Texture                   = SCCA10Strike_USA
      Style                     = SHADOW_ALPHA_DECAL
      OpacityMin                = 25%
      OpacityMax                = 50%
      OpacityThrobTime          = 500
      Color                     = R:255 G:40 B:20 A:255
      OnlyVisibleToOwningPlayer = Yes
    End
  End
End''')
BOS='''    Draw = W3DModelDraw ModuleTag_01_Unite
      DefaultConditionState
        Model = NONE
      End
    End
  End
'''
yaz(T,'''; ---- Ucak Generali: Burton bomba takmaz; binayi lazerle isaretler, hedefe Tomahawk gelir ----
ObjectReskin NWBurtonLaserBeam Lazr_PaladinLaserBeam
End

Object NWBurtonLaserBeam
  ReplaceModule ModuleTag_01
    Draw = W3DLaserDraw ModuleTag_01_Unite
      Texture             = EXLaser.tga
      NumBeams            = 2
      InnerBeamWidth      = 0.4
      InnerColor          = R:255 G:220 B:220 A:230
      OuterBeamWidth      = 1.4
      OuterColor          = R:255 G:0 B:0 A:140
      Tile                = No
      ScrollRate          = 0
      Segments            = 1
      SegmentOverlapRatio = 0
    End
  End
  ReplaceModule ModuleTag_02
    ClientUpdate = LaserUpdate ModuleTag_02_Unite
      MuzzleParticleSystem = GenericLaserFlare
      TargetParticleSystem = GenericLaserFlare
    End
  End
  ReplaceModule ModuleTag_03
    Behavior = LifetimeUpdate ModuleTag_03_Unite
      MinLifetime = 520
      MaxLifetime = 520
    End
  End
End

ObjectReskin NWLaserMarkShell GenericTankShell
End

Object NWLaserMarkShell
  ReplaceModule ModuleTag_01_Reforged
'''+BOS+'''End

ObjectReskin NWLaserMark TimedC4Charge
End
'''+nesne('NWLaserMark',alan(KindOf='-MINE -PROJECTILE +IMMOBILE +UNATTACKABLE',VisionRange='0.0',ShroudClearingRange=0)+kaldir('ModuleTag_03','ModuleTag_05','ModuleTag_06')+degis('ModuleTag_04','LifetimeUpdate','ModuleTag_04_Unite',['MinLifetime = 1500','MaxLifetime = 1500'])
+ekle('OCLUpdate','ModuleTag_Cagri_Unite',OCL='OCL_NWTomahawkStrike',MinDelay=1000,MaxDelay=1000,CreateAtEdge='Yes')+ekle('DestroyDie','ModuleTag_Olum_Unite',DeathTypes='ALL'))+'''
ObjectReskin NWTomahawkCarrier AmericaJetA10Thunderbolt
End
'''+nesne('NWTomahawkCarrier',alan(KindOf='-SCORE -CAN_CAST_REFLECTIONS +UNATTACKABLE +NO_COLLIDE',RadarPriority='NOT_ON_RADAR',SoundAmbient='NoSound',VisionRange='0.0',ShroudClearingRange=0)+'  ReplaceModule ModuleTag_01\n'+BOS+kaldir('ModuleTag_06','ModuleTag_Armor01','ModuleTag_10','ModuleTag_CountermeasureParts'))
+nesne('AirF_AmericaInfantryColonelBurton',alan(CommandSet='AirF_AmericaInfantryColonelBurtonCommandSet')+'''  WeaponSet
    Conditions        = None
    Weapon            = PRIMARY ColonelBurtonSniperRifleWeapon
    AutoChooseSources = PRIMARY FROM_PLAYER FROM_SCRIPT FROM_AI
    Weapon            = SECONDARY ColonelBurtonKnifeWeapon
    AutoChooseSources = SECONDARY NONE
    Weapon            = TERTIARY NWBurtonLaserDesignator
    AutoChooseSources = TERTIARY NONE
  End
'''+degis('ModuleTag_07','StealthUpdate','ModuleTag_07_Unite',['StealthDelay                        = 2000','StealthForbiddenConditions          = FIRING_PRIMARY FIRING_TERTIARY','HintDetectableConditions            = IS_FIRING_WEAPON','FriendlyOpacityMin                  = 50.0%','FriendlyOpacityMax                  = 100.0%',
 'InnateStealth                       = Yes','OrderIdleEnemiesToAttackMeUponReveal = Yes','EnemyDetectionEvaEvent              = EnemyColonelBurtonDetected','OwnDetectionEvaEvent                = OwnColonelBurtonDetected'])+kaldir('ModuleTag_08','ModuleTag_09','ModuleTag_10','ModuleTag_11')))
yaz(C,f'''
CommandButton AirF_Command_NWLaserDesignate
  Command           = FIRE_WEAPON
  WeaponSlot        = TERTIARY
  MaxShotsToFire    = 12
  Options           = NEED_TARGET_ENEMY_OBJECT CONTEXTMODE_COMMAND
  TextLabel         = CONTROLBAR:NWLaserDesignate
  ButtonImage       = {SIMGE('Lazer','SSTimedDemo')}
  CursorName        = Target
  InvalidCursorName = GenericInvalid
  ButtonBorderType  = ACTION
  DescriptLabel     = CONTROLBAR:ToolTipNWLaserDesignate
End
'''+kume('AirF_AmericaInfantryColonelBurtonCommandSet',{1:'Command_ColonelBurtonKnifeAttack',2:'AirF_Command_NWLaserDesignate',11:'Command_AttackMove',13:'Command_Guard',14:'Command_Stop'}))

# ==== gizli bombardiman ucaklari ==================================================================
yaz(T,'''; ---- General gucuyle gelen bombardiman ucaklari dogustan gizli; ancak sezici menzilinde vurulur ----
; AmericaJetB52: Yakit-Hava Bombasi, Halı Bombardimani, Brosur · AmericaJetB3: MOAB · AirF_AmericaJetB3: Ucak Generali halı bombardimani'''.replace('ı','i').replace('·','|')
+''.join(nesne(o,ekle('StealthUpdate','ModuleTag_Gizli_Unite',StealthDelay=0,StealthForbiddenConditions='NONE',FriendlyOpacityMin='50.0%',FriendlyOpacityMax='100.0%',InnateStealth='Yes')) for o in('AmericaJetB52','AmericaJetB3','AirF_AmericaJetB3')))

# ==== motor katmani ===============================================================================
yaz(U,'; Kaplama: radara gorunmez, bedeli %10 can. Fisek: +%30, bedeli ucak fiyatina %3. Comanche isareti ic kullanimdir.'+yukselt('Upgrade_NWRadarCoating','NWRadarCoating',40,1500,SIMGE('Kaplama','SSPlaneLaserMissiles'))+yukselt('Upgrade_NWMoreFlares','NWMoreFlares',30,800,SIMGE('Fisek','SAFlares'))
+yukselt('Upgrade_NWComancheRadar','NWRadarCoating',0,0,None,'OBJECT'),'motor')
yaz(T,'; ---- F-22: Radara Gorunmezlik Kaplamasi ----'+nesne('AirF_AmericaJetRaptor',alan(UpgradeCameo5='Upgrade_NWRadarCoating')+ekle('StatusBitsUpgrade','ModuleTag_Radar_Unite',TriggeredBy='Upgrade_NWRadarCoating',StatusToSet='RADAR_STEALTH')+can('ModuleTag_RadarCan_Unite','Upgrade_NWRadarCoating',-24))
+'''
; ---- Comanche: dogustan radara gorunmez; Roket Kovanlari alininca (dis kovan) gorunur. Gizlilik Gelistirmesi ayri konudur ----'''+nesne('AirF_AmericaVehicleComanche',ekle('GrantUpgradeCreate','ModuleTag_RadarVer_Unite',UpgradeToGrant='Upgrade_NWComancheRadar')
+ekle('StatusBitsUpgrade','ModuleTag_RadarAc_Unite',TriggeredBy='Upgrade_NWComancheRadar',ConflictsWith='Upgrade_ComancheRocketPods',StatusToSet='RADAR_STEALTH')+ekle('StatusBitsUpgrade','ModuleTag_RadarKapa_Unite',TriggeredBy='Upgrade_ComancheRocketPods',StatusToClear='RADAR_STEALTH')),'motor')
def fisek(o,t,v,yay,n,yen,kac,gec,ek):
    return nesne(o,degis(t,'CountermeasuresBehavior',t+'_Unite',['TriggeredBy           = Upgrade_AmericaCountermeasures','FlareTemplateName     = CountermeasureFlare','FlareBoneBaseName     = Flare',f'VolleySize            = {v}',f'VolleyArcAngle        = {yay}.0','VolleyVelocityFactor  = 2.0','DelayBetweenVolleys   = 1000',
     f'NumberOfVolleys       = {n}',f'ReloadTime            = {yen}',f'EvasionRate           = {kac}%',f'ReactionLaunchLatency = {gec}','MissileDecoyDelay     = 200','ExtraFlaresUpgrade    = Upgrade_NWMoreFlares',f'ExtraFlares           = {ek}']))
yaz(T,'; ---- Daha Fazla Hedef Yaniltma Fisegi: 20 -> 26 (+%30), 6 -> 8 (tam sayi; +%33) ----'+fisek('AirF_AmericaJetRaptor','ModuleTag_26',4,90,5,0,30,100,6)+fisek('AirF_AmericaJetB3','ModuleTag_12',4,90,5,0,30,100,6)+''.join(fisek(f'AirF_AmericaJetSpectreGunship{i}','ModuleTag_11',4,90,5,0,30,0,6) for i in(1,2,3))
+''.join(fisek(o,'ModuleTag_10',2,60,3,y,30,0,2) for o,y in(('AirF_AmericaJetAurora',0),('AirF_AmericaJetStealthFighter',0),('AirF_AmericaVehicleComanche',4000)))
+nesne('AirF_AmericaAirfield',ekle('CostModifierUpgrade','ModuleTag_FisekBedel_Unite',TriggeredBy='Upgrade_NWMoreFlares',EffectKindOf='AIRCRAFT CAN_CAST_REFLECTIONS',Percentage='3%')),'motor')
yaz(C,ydugme('AirF_Command_UpgradeNWRadarCoating','Upgrade_NWRadarCoating','NWRadarCoating',SIMGE('Kaplama','SSPlaneLaserMissiles'))+ydugme('AirF_Command_UpgradeNWMoreFlares','Upgrade_NWMoreFlares','NWMoreFlares',SIMGE('Fisek','SAFlares'))
+'''
CommandButton AirF_Command_ConstructAmericaVehicleComanche
  DescriptLabel = CONTROLBAR:ToolTipConstructNWComancheRadar
End

CommandButton AirF_Command_UpgradeComancheRocketPods
  Command          = PLAYER_UPGRADE
  Upgrade          = Upgrade_ComancheRocketPods
  TextLabel        = CONTROLBAR:UpgradeComancheRocketPods
  ButtonImage      = SSCommancheMissiles
  ButtonBorderType = UPGRADE
  DescriptLabel    = CONTROLBAR:ToolTipUpgradeNWRocketPodsRadar
End
'''+kume('AirF_AmericaAirfieldCommandSet',{**AF,6:'AirF_Command_UpgradeNWMoreFlares',7:'AirF_Command_UpgradeComancheRocketPods',12:'AirF_Command_UpgradeNWRadarCoating'}),'motor')

# ==== goruntuler ==================================================================================
g=f'{CIK}/ini/MappedImages/HandCreated/NWUcakGorsel.ini'
if MODEL:
    s='; Unite/ucak: dugme ve portre resimleri (kendi modellerimizin goruntusu) ile yukseltme simgeleri (kendi cizimimiz).\n'
    img=lambda ad,dk,c:f'\nMappedImage {ad}\n  Texture = {dk}\n  TextureWidth = 256\n  TextureHeight = 256\n  Coords = {c}\n  Status = NONE\nEnd\n'
    for m in('NWSr71','NWSheridan'):s+=img(m+'_L',m+'Resim.tga','Left:0 Top:0 Right:200 Bottom:160')+img(m+'_B',m+'Resim.tga','Left:0 Top:162 Right:100 Bottom:242')
    for i,n in enumerate(('Yakit','Motor','Mazgal','Lazer','Kaplama','Fisek')):x,y=i%2*102,i//2*82;s+=img('NWSimge'+n,'NWSimgeler.tga',f'Left:{x} Top:{y} Right:{x+100} Bottom:{y+80}')
    open(g,'w',newline='\n').write(s)
elif os.path.exists(g):os.remove(g)
for k in K:
    y=f'{CIK}/{k}/ini-ek';os.makedirs(y,exist_ok=True)
    for d in os.listdir(y):os.remove(f'{y}/{d}')
    for d,s in K[k].items():s.encode('ascii');open(f'{y}/{d}','w',newline='\n').write(s.rstrip()+'\n')
print({k:{d:len(s) for d,s in v.items()} for k,v in K.items()})
