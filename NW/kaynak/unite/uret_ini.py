#!/usr/bin/env python3
"""NW/unite altindaki INI ve metinlerin ureticisi: python uret_ini.py <NW/unite>. Lisans: GPL-3.0-or-later."""
import sys,os
K=sys.argv[1]
def yaz(p,s):
    s=s.strip('\n')+'\n'; s.encode('ascii'); open(os.path.join(K,p),'w',newline='').write(s)

# ---------------------------------------------------------------- silahlar (OVERWRITE: yalniz yeni ad)
yaz('ortak/ini-ek/WeaponReforged.ini','''
; Unite: F-16, AH-1 Cobra, AH-64 Apache silahlari. Yazilmayan alan motor varsayilanidir (Weapon.cpp WeaponTemplate).
; Lazer Fuzeleri, mermi nesnesindeki modulden gelir (RaptorJetMissile): WeaponBonus satiri bu yuzden burada.
; Roket kovani silahi ComancheRocketPodWeapon kalir: hedefleme cizimi onu adiyla tanir (CommandXlat.cpp:819).

; F-16: 4 x 85, menzil 290
Weapon NWF16MissileWeapon
  DamageType                 = JET_MISSILES
  DeathType                  = EXPLODED
  PrimaryDamage              = 85.0
  PrimaryDamageRadius        = 5.0
  ScatterRadiusVsInfantry    = 10.0
  RadiusDamageAffects        = ALLIES ENEMIES NEUTRALS NOT_SIMILAR
  AttackRange                = 290.0
  MinimumAttackRange         = 100.0
  AcceptableAimDelta         = 30
  AntiAirborneVehicle        = Yes
  ClipSize                   = 4
  DelayBetweenShots          = 150
  ClipReloadTime             = 8000
  AutoReloadsClip            = RETURN_TO_BASE
  ShowsAmmoPips              = Yes
  WeaponSpeed                = 1000
  ProjectileObject           = RaptorJetMissile
  ProjectileExhaust          = MissileExhaust
  VeterancyProjectileExhaust = HEROIC HeroicMissileExhaust
  ProjectileDetonationFX     = WeaponFX_JetMissileDetonation
  FireSound                  = RaptorJetMissileWeapon
  WeaponBonus                = PLAYER_UPGRADE DAMAGE 125%
End

'''+'\n'.join(f'''; {ad}: top {top}, fuze {klip} x {fuze}
Weapon NW{ad}CannonWeapon
  DamageType           = COMANCHE_VULCAN
  PrimaryDamage        = {top}.0
  AttackRange          = 200.0
  AntiAirborneInfantry = Yes
  DelayBetweenShots    = 100
  FireFX               = WeaponFX_Comanche20mmCannonFire
  VeterancyFireFX      = HEROIC WeaponFX_HeroicComanche20mmCannonFire
  FireSound            = ComancheWeaponMachineGun
End

Weapon NW{ad}MissileWeapon
  DamageType                 = JET_MISSILES
  DeathType                  = EXPLODED
  PrimaryDamage              = {fuze}.0
  PrimaryDamageRadius        = 5.0
  SecondaryDamage            = {yan}.0
  SecondaryDamageRadius      = 25.0
  ScatterRadiusVsInfantry    = 20.0
  AttackRange                = 200.0
  ClipSize                   = {klip}
  DelayBetweenShots          = {ara}
  ClipReloadTime             = {dol}
  AutoReloadWhenIdle         = {dol+100}
  ShowsAmmoPips              = Yes
  WeaponSpeed                = 99999
  ProjectileObject           = ComancheAntiTankMissile
  ProjectileExhaust          = MissileExhaust
  VeterancyProjectileExhaust = HEROIC HeroicComancheMissileExhaust
  ProjectileDetonationFX     = WeaponFX_ComancheAntiTankMissileDetonation
  FireSound                  = ComancheMissileWeapon
End
''' for ad,top,fuze,yan,klip,ara,dol in(('Cobra',5,45,27,4,500,15000),('Apache',7,60,36,8,500,20000))))

# ---------------------------------------------------------------- enkaz listeleri
moloz=lambda m,n,g:f'''  CreateDebris
    ModelNames           = {m}
    Count                = {n}
    Mass                 = 5.0
    Disposition          = SEND_IT_FLYING
    DispositionIntensity = {g}
  End
'''
A='GXMammoth_D01 GXMammoth_D02 GXMammoth_D03 GXMammoth_D04'; B='GXMammoth_D05 GXMammoth_D06 GXMammoth_D07 GXMammoth_D08'; C='GXMammoth_D09 GXMammoth_D10 GXMammoth_D11 GXMammoth_D12'
hulk=lambda ad,g:f'''  CreateObject
    ObjectNames          = {ad}
    Count                = 1
    Disposition          = SEND_IT_FLYING
    DispositionIntensity = {g}
  End
'''
yaz('ortak/ini-ek/ObjectCreationListReforged.ini',f'''
; Unite: enkaz listeleri. Oyunun listeleri Raptor, Comanche ve Crusader parcasi atar; bunlar yalniz genel moloz atar.

ObjectCreationList OCL_NWF16HitGround
{moloz(C,3,1.0)}  CreateObject
    ObjectNames = Reforged_JetCrashImpact
    Disposition = ON_GROUND_ALIGNED
  End
  CreateObject
    ObjectNames = Reforged_JetCrashFire
    Disposition = ON_GROUND_ALIGNED
  End
End

ObjectCreationList OCL_NWF16Wreck
{hulk('NWF16Hulk',0.3)}End

ObjectCreationList OCL_NWHelicopterHitGround
{moloz(C,4,1.5)}End

ObjectCreationList OCL_NWTankWreck
{hulk('NWTankHulk',0.1)}{moloz(A,3,2.5)}{moloz(B,4,2.3)}End

ObjectCreationList OCL_NWTankCrushed
{hulk('NWTankHulk',0.1)}End
''')

# ---------------------------------------------------------------- nesneler
def f16(o,talent):
    return f'''
Object {o}
  SelectPortrait      = NWF16_L
  ButtonImage         = NWF16_B
  DisplayName         = OBJECT:NWF16
  BuildCost           = 1200
  BuildTime           = 18.0
  Geometry            = BOX
  GeometryIsSmall     = Yes
  GeometryMajorRadius = 17.0
  GeometryMinorRadius = 8.0
  GeometryHeight      = 7.0
  WeaponSet
    Conditions = None
    Weapon     = PRIMARY NWF16MissileWeapon
  End
  ReplaceModule ModuleTag_01
    Draw = W3DModelDraw ModuleTag_01_Unite
      OkToChangeModelColor               = Yes
      ProjectileBoneFeedbackEnabledSlots = PRIMARY
      LandingGearSubObject               = LANDINGGEAR
      LandingGearUpHeight                = 12.0
      DefaultConditionState
        Model            = NWF16
        HideSubObject    = BurnerFX01 WeaponA05 TANKUP01
        WeaponLaunchBone = PRIMARY WeaponA
      End
      ConditionState = JETEXHAUST
        ParticleSysBone = Wingtip01 JetContrail
        ParticleSysBone = Wingtip02 JetContrail
      End
      ConditionState = JETEXHAUST JETAFTERBURNER
        ShowSubObject   = BurnerFX01
        ParticleSysBone = Wingtip01 JetContrail
        ParticleSysBone = Wingtip02 JetContrail
        ParticleSysBone = Engine01 JetLenzflare
      End
      ConditionState = REALLYDAMAGED
        Model           = NWF16_D
        ParticleSysBone = Smoke01 JetSmoke
        ParticleSysBone = Engine01 JetEngineDamagedSmoke
      End
      ConditionState = REALLYDAMAGED JETEXHAUST
        Model           = NWF16_D
        ParticleSysBone = Smoke01 JetSmoke
        ParticleSysBone = Engine01 JetEngineDamagedSmoke
        ParticleSysBone = Wingtip01 JetContrail
      End
      ConditionState = REALLYDAMAGED JETEXHAUST JETAFTERBURNER
        Model           = NWF16_D
        ShowSubObject   = BurnerFX01
        ParticleSysBone = Smoke01 JetSmoke
        ParticleSysBone = Engine01 JetEngineDamagedSmoke
        ParticleSysBone = Engine01 JetLenzflare
        ParticleSysBone = Wingtip01 JetContrail
      End
      ConditionState = RUBBLE
        Model = NWF16_D
      End
      ConditionState = RUBBLE JETEXHAUST JETAFTERBURNER
        Model           = NWF16_D
        ParticleSysBone = Engine01 JetExhaust
        ParticleSysBone = Wingtip01 JetContrail
      End
    End
  End
  ReplaceModule ModuleTag_02
    Body = ActiveBody ModuleTag_02_Unite
      MaxHealth     = 145.0
      InitialHealth = 145.0
    End
  End
  ReplaceModule ModuleTag_05
    Behavior = JetSlowDeathBehavior ModuleTag_05_Unite
      DestructionDelay              = 99999999
      FallHowFast                   = 110.0%
      RollRate                      = 0.2
      RollRateDelta                 = 100%
      PitchRate                     = 0.0
      FXInitialDeath                = FX_RaptorDeathInitial
      DelaySecondaryFromInitialDeath = 500
      FXSecondary                   = FX_JetDeathSecondary
      FXHitGround                   = FX_JetDeathHitGround
      OCLHitGround                  = OCL_NWF16HitGround
      DelayFinalBlowUpFromHitGround = 200
      FXFinalBlowUp                 = FX_JetDeathFinalBlowUp
      OCLFinalBlowUp                = OCL_NWF16Wreck
      FXOnGroundDeath               = FX_JetOnGroundDeath
      OCLOnGroundDeath              = OCL_NWF16Wreck
    End
  End
  ReplaceModule ModuleTag_09
    Behavior = JetAIUpdate ModuleTag_09_Unite
      OutOfAmmoDamagePerSecond = 10%
      TakeoffDistForMaxLift    = 0%
      TakeoffPause             = 500
      MinHeight                = 5
      ParkingOffset            = 3
      ReturnToBaseIdleTime     = 10000
    End
    Locomotor = SET_NORMAL NWF16Locomotor
    Locomotor = SET_TAXIING BasicJetTaxiLocomotor
  End
  RemoveModule ModuleTag_TrainingParts
  RemoveModule ModuleTag_CountermeasureParts
  RemoveModule ModuleTag_LaserMissileParts
'''+(can('ModuleTag_USATalent8B','Upgrade_USATalent8B',29) if talent else '')+'End\n'
def can(tag,up,n): return f'''  ReplaceModule {tag}
    Behavior = MaxHealthUpgrade {tag}_Unite
      TriggeredBy  = {up}
      AddMaxHealth = {n}.0
      ChangeType   = ADD_CURRENT_HEALTH_TOO
    End
  End
'''
def silah(m,up): 
    s=f'''    Conditions        = {'PLAYER_UPGRADE' if up else 'None'}
    Weapon            = PRIMARY NW{m}CannonWeapon
    PreferredAgainst  = PRIMARY INFANTRY
    AutoChooseSources = PRIMARY FROM_PLAYER FROM_SCRIPT FROM_AI
    Weapon            = SECONDARY NW{m}MissileWeapon
    PreferredAgainst  = SECONDARY VEHICLE STRUCTURE
    AutoChooseSources = SECONDARY FROM_PLAYER FROM_SCRIPT FROM_AI
'''
    s+='''    Weapon            = TERTIARY ComancheRocketPodWeapon
    AutoChooseSources = TERTIARY NONE
''' if up else '    Weapon            = TERTIARY NONE\n'
    return '  WeaponSet\n'+s+'  End\n'
def heli(o,m,kr,sure,hp,en,talent,hiz):
    an=lambda x:f'''        Model         = {x}
        Animation     = {x}.{x}
        AnimationMode = LOOP
'''
    pod='''        ShowSubObject    = MissileUpgrade
        WeaponFireFXBone = TERTIARY WeaponB
        WeaponLaunchBone = TERTIARY WeaponB
'''
    ai='' if not hiz else f'''  ReplaceModule ModuleTag_06_Reforged
    Behavior = JetAIUpdate ModuleTag_06_Unite
      MinHeight                     = 5
      NeedsRunway                   = No
      KeepsParkingSpaceWhenAirborne = No
      AutoAcquireEnemiesWhenIdle    = Yes
      Turret
        TurretTurnRate        = 120
        TurretPitchRate       = 0
        TurretYawLimit        = 120
        ControlledWeaponSlots = PRIMARY
      End
      AltTurret
        TurretTurnRate        = 0
        TurretPitchRate       = 0
        ControlledWeaponSlots = SECONDARY
      End
    End
    Locomotor = SET_NORMAL {hiz}
    Locomotor = SET_TAXIING BasicHelicopterTaxiLocomotor
  End
'''
    return f'''
Object {o}
  SelectPortrait      = NW{m}_L
  ButtonImage         = NW{m}_B
  DisplayName         = OBJECT:NW{m}
  BuildCost           = {kr}
  BuildTime           = {sure}.0
  Geometry            = BOX
  GeometryIsSmall     = No
  GeometryMajorRadius = 20.0
  GeometryMinorRadius = {en}
  GeometryHeight      = 16.0
{silah(m,0)}{silah(m,1)}  ReplaceModule ModuleTag_01
    Draw = W3DModelDraw ModuleTag_01_Unite
      OkToChangeModelColor = Yes
'''+('      ProjectileBoneFeedbackEnabledSlots = SECONDARY\n' if m=='Cobra' else '')+f'''      DefaultConditionState
{an('NW'+m)}        Turret            = Turret
        HideSubObject     = MissileUpgrade
        WeaponFireFXBone  = PRIMARY Muzzle
        WeaponMuzzleFlash = PRIMARY TurretFX
        WeaponFireFXBone  = SECONDARY WeaponA
        WeaponLaunchBone  = SECONDARY WeaponA
      End
      ConditionState = REALLYDAMAGED
{an(f'NW{m}_D')}      End
      ConditionState = WEAPONSET_PLAYER_UPGRADE
{an('NW'+m)}{pod}      End
      ConditionState = WEAPONSET_PLAYER_UPGRADE REALLYDAMAGED
{an(f'NW{m}_D')}{pod}      End
      ConditionState = RUBBLE
{an(f'NW{m}_D')}      End
      ConditionState = RUBBLE SPECIAL_DAMAGED
{an(f'NW{m}_D')}        HideSubObject = Propeller01
      End
    End
  End
  ReplaceModule ModuleTag_04
    Body = ActiveBody ModuleTag_04_Unite
      MaxHealth     = {hp}.0
      InitialHealth = {hp}.0
    End
  End
{ai}  ReplaceModule ModuleTag_08
    Behavior = HelicopterSlowDeathBehavior ModuleTag_08_Unite
      DestructionDelay               = 99999999
      SpiralOrbitTurnRate            = 140.0
      SpiralOrbitForwardSpeed        = 350.0
      SpiralOrbitForwardSpeedDamping = .9999
      MaxBraking                     = 190
      MinSelfSpin                    = 100
      MaxSelfSpin                    = 300
      SelfSpinUpdateDelay            = 100
      SelfSpinUpdateAmount           = 10
      FallHowFast                    = 12.0%
      SoundDeathLoop                 = ComancheDamagedLoop
      AttachParticle                 = SootySmokeTrail
      AttachParticleBone             = Propeller02
      BladeBoneName                  = Propeller01
      BladeObjectName                = NW{m}Blades
      MinBladeFlyOffDelay            = 1500
      MaxBladeFlyOffDelay            = 1500
      FXBlade                        = FX_HelicopterBladeExplosion
      OCLBlade                       = OCL_HelicopterBladeExplosion
      OCLEjectPilot                  = OCL_EjectPilotViaParachute
      FXHitGround                    = FX_HelicopterHitGround
      OCLHitGround                   = OCL_NWHelicopterHitGround
      DelayFromGroundToFinalDeath    = 1500
      FXFinalBlowUp                  = FX_GroundedHelicopterBlowUp
      OCLFinalBlowUp                 = OCL_GroundedHelicopterBlowUp
      FinalRubbleObject              = NW{m}RubbleHull
    End
  End
  RemoveModule ModuleTag_TrainingParts
  RemoveModule ModuleTag_CountermeasureParts
'''+(can('ModuleTag_USATalent8B','Upgrade_USATalent8B',40) if talent else '')+'End\n'
def parca(ad,kay,model,anim,gizle,etiket=None):
    return f'''
ObjectReskin {ad} {kay}
End

Object {ad}
'''+(f'  DisplayName = {etiket}\n' if etiket else '')+f'''  ReplaceModule ModuleTag_01
    Draw = W3DModelDraw ModuleTag_01_Unite
      DefaultConditionState
        Model         = {model}
'''+(f'        Animation     = {model}.{model}\n        AnimationMode = LOOP\n' if anim else '')+(f'        HideSubObject = {gizle}\n' if gizle else '')+'''      End
    End
  End
End
'''
def fiyat(o,k): return f'\nObject {o}\n  BuildCost = {k}\nEnd\n'
yaz('ortak/ini-ek/TalentsReforged.ini','''
; Unite: hareket takimlari ve enkaz nesneleri. ObjectReskin kaynagi modulleriyle kopyalar, ardindan ayni adli
; Object blogu yalniz farki yazar (yalniz INI_LOAD_MULTIFILE dosyalarinda gecerli).

Locomotor NWF16Locomotor
  Surfaces                     = AIR
  Appearance                   = WINGS
  Speed                        = 165
  SpeedDamaged                 = 115
  MinSpeed                     = 60
  Acceleration                 = 115
  AccelerationDamaged          = 30
  Braking                      = 10
  TurnRate                     = 120
  TurnRateDamaged              = 90
  MinTurnSpeed                 = 140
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

Locomotor NWApacheLocomotor
  Surfaces                    = AIR
  Appearance                  = HOVER
  Speed                       = 95
  Acceleration                = 50
  Braking                     = 200
  TurnRate                    = 150
  MinTurnSpeed                = 0
  Lift                        = 110
  LiftDamaged                 = 75
  PreferredHeight             = 100
  ZAxisBehavior               = SURFACE_RELATIVE_HEIGHT
  AirborneTargetingHeight     = 30
  AllowAirborneMotiveForce    = Yes
  Apply2DFrictionWhenAirborne = Yes
  LocomotorWorksWhenDead      = Yes
  ForwardVelocityPitchFactor  = -0.05
  LateralVelocityRollFactor   = 0.1
  PitchStiffness              = 0.5
  PitchDamping                = 0.9
  RollStiffness               = 0.1
  RollDamping                 = 0.9
End
'''+parca('NWF16Hulk','AmericaJetRaptorHulk','NWF16_D',0,'BurnerFX01 LANDINGGEAR')
+parca('NWTankHulk','DeadCrusaderHulk','NWTank_D',0,'TurretFX01')
+''.join(parca(f'NW{m}Blades','ComancheBlades',f'NW{m}_P',1,None,f'OBJECT:NW{m}')+parca(f'NW{m}RubbleHull','ComancheRubbleHull',f'NW{m}_D',0,'Propeller01 TurretFX01',f'OBJECT:NW{m}') for m in('Cobra','Apache')))
yaz('abd/ini-ek/TalentsReforged.ini','''
; Unite: ABD havasi ve fiyatlar.
; F-16 (ABD, Lazer, Super Silah), Cobra (Lazer) ve Apache (Super Silah) var olan nesneyi yerinde degistirir: dugmeler,
; bilgisayar oyuncunun ekipleri, yetenek kartlari ve gorevler adi kullanmayi surdurur.
; ABD Cobra'si ayri nesnedir: AmericaVehicleComanche haritalarda (Kosova 6) oldugu gibi kalir. ObjectReskin oldugu icin
; motor ikisini denk sayar (ThingTemplate::isEquivalentTo) ve fabrika dugmesindekini uretir (ProductionUpdate::queueCreateUnit).
; Adinda "Comanche" gecmesi gerekir: namlu isi titresimi adla baglidir (AircraftEffects.cpp:360).
; Egitim, karsi tedbir ve lazer fuzesi parcalari yeni modellerde yok; o gosterim modulleri cikarildi, etkileri surer.
'''+f16('AmericaJetRaptor',1)+f16('Lazr_AmericaJetRaptor',0)+f16('SupW_AmericaJetRaptor',0)
+'\nObjectReskin AmericaVehicleComancheCobra AmericaVehicleComanche\nEnd\n'
+heli('AmericaVehicleComancheCobra','Cobra',1250,17,200,3.0,1,None)+heli('Lazr_AmericaVehicleComanche','Cobra',1250,17,200,3.0,0,None)
+heli('SupW_AmericaVehicleComanche','Apache',1900,25,300,4.5,0,'NWApacheLocomotor')
+'\n; ---- Fiyatlar ----\n'+''.join(fiyat(o,k) for o,k in(('AirF_AmericaJetRaptor',1500),('AmericaTankAvenger',1200),('AirF_AmericaTankAvenger',1200),('SupW_AmericaTankAvenger',1200),('Lazr_AmericaTankAvenger',1500),('Nuke_ChinaTankOverlord',2000),('Tank_ChinaTankEmperor',1900),('Chem_GLAInfantryRebel',300))))
dug=lambda ad,o,m:f'''
CommandButton {ad}
'''+(f'  Object        = {o}\n' if o else '')+f'''  TextLabel     = CONTROLBAR:ConstructNW{m}
  ButtonImage   = NW{m}_B
  DescriptLabel = CONTROLBAR:ToolTipConstructNW{m}
End
'''
yaz('abd/ini-ek/CommandSetReforged.ini','''
; Unite: dugmeler yerinde degisir (INI_LOAD_MULTIFILE); komut kumeleri ayni kalir, boylece kume yazan harita ve
; katmanlar da yeni birimi gosterir.
'''+dug('Command_ConstructAmericaJetRaptor',0,'F16')+dug('Lazr_Command_ConstructAmericaJetRaptor',0,'F16')+dug('SupW_Command_ConstructAmericaJetRaptor',0,'F16')
+dug('Command_ConstructAmericaVehicleComanche','AmericaVehicleComancheCobra','Cobra')+dug('Lazr_Command_ConstructAmericaVehicleComanche',0,'Cobra')+dug('SupW_Command_ConstructAmericaVehicleComanche',0,'Apache')
+'''
CommandButton Command_UpgradeComancheRocketPods
  DescriptLabel = CONTROLBAR:ToolTipUpgradeNWRocketPods
End

CommandButton Command_UpgradeAmericaLaserMissiles
  DescriptLabel = CONTROLBAR:ToolTipUpgradeNWLaserMissiles
End
''')
yaz('abd/ini-ek/UpgradeReforged.ini','''
; Unite: roket kovani artik uc helikopterde; adindan Comanche cikti.

Upgrade Upgrade_ComancheRocketPods
  DisplayName = UPGRADE:NWRocketPods
End
''')
# ---------------------------------------------------------------- Turkiye
yaz('turkiye/ini-ek/CommandSetReforged.ini','''
; Unite: Turkiye ana tanki. Kume yeniden yazilinca butunuyle degisir.

CommandButton Command_ConstructTurkiyeTankMBT
  Command          = UNIT_BUILD
  Object           = TurkiyeTankMBT
  TextLabel        = CONTROLBAR:ConstructTurkiyeTankMBT
  ButtonImage      = NWTank_B
  ButtonBorderType = BUILD
  DescriptLabel    = CONTROLBAR:ToolTipConstructTurkiyeTankMBT
End

CommandSet TurkiyeWarFactoryCommandSet
  1  = Command_ConstructTurkiyeVehicleMRAP
  2  = Command_ConstructTurkiyeVehicleTankDestroyer
  3  = Command_ConstructTurkiyeVehicleAirDefense
  4  = Command_ConstructTurkiyeTankMBT
  13 = Command_SetRallyPoint
  14 = Command_Sell
End
''')
def olum(tag,yeni,ek): return f'''  ReplaceModule {tag}
    Behavior = SlowDeathBehavior {yeni}
      DeathTypes               = ALL -CRUSHED -SPLATTED
{ek}    End
  End
'''
yaz('turkiye/ini-ek/TalentsReforged.ini','''
; Unite: Turkiye ana tanki ve Tank Destroyer duzeltmesi.
; Tank, Crusader'in kopyasidir: ABD betiklerini kullanan bilgisayar oyuncu Crusader isteyince bu tanki uretir.
; Topu CrusaderTankGun (60 hasar, 2 sn'de bir, menzil 150), hizi 30.

ObjectReskin TurkiyeTankMBT AmericaTankCrusader
End

Object TurkiyeTankMBT
  SelectPortrait      = NWTank_L
  ButtonImage         = NWTank_B
  DisplayName         = OBJECT:TurkiyeTankMBT
  Side                = Turkiye
  CommandSet          = TurkiyeVehicleCombatCommandSet
  BuildCost           = 950
  BuildTime           = 11.0
  UpgradeCameo1       = None
  UpgradeCameo2       = None
  UpgradeCameo3       = None
  UpgradeCameo4       = None
  UpgradeCameo5       = None
  Geometry            = BOX
  GeometryIsSmall     = Yes
  GeometryMajorRadius = 15.5
  GeometryMinorRadius = 8.6
  GeometryHeight      = 11.0
  Prerequisites
    Object = TurkiyeWarFactory
    Object = TurkiyeDefenseIndustry
  End
  ReplaceModule ModuleTag_01_Reforged
    Draw = W3DTankDraw ModuleTag_01_Unite
      OkToChangeModelColor = Yes
      DefaultConditionState
        Model             = NWTank
        Turret            = Turret
        WeaponFireFXBone  = PRIMARY TurretMS
        WeaponRecoilBone  = PRIMARY Barrel
        WeaponMuzzleFlash = PRIMARY TurretFX
        WeaponLaunchBone  = PRIMARY TurretMS
      End
      ConditionState = REALLYDAMAGED
        Model = NWTank_D
      End
      ConditionState = RUBBLE
        Model = NWTank_D
      End
      TrackMarks              = EXTnkTrack.tga
      TreadAnimationRate      = 2.0
      TreadDriveSpeedFraction = 0.3
      TreadPivotSpeedFraction = 0.6
    End
  End
  ReplaceModule ModuleTag_02_Reforged
    Body = ActiveBody ModuleTag_02_Unite
      MaxHealth               = 500.0
      InitialHealth           = 500.0
      SubdualDamageCap        = 1000
      SubdualDamageHealRate   = 500
      SubdualDamageHealAmount = 50
    End
  End
'''+olum('ModuleTag_10_Reforged','ModuleTag_10_Unite','''      ProbabilityModifier      = 20
      DestructionDelay         = 200
      DestructionDelayVariance = 100
      FX                       = INITIAL FX_GenericTankDeathEffect
      OCL                      = INITIAL OCL_ReforgedTankWreckFire
      OCL                      = MIDPOINT OCL_NWTankWreck
      FX                       = FINAL FX_GenericTankDeathExplosion
''')+olum('ModuleTag_11_Reforged','ModuleTag_11_Unite','''      ProbabilityModifier      = 20
      DestructionDelay         = 6000
      DestructionDelayVariance = 1000
      FX                       = INITIAL FX_CrusaderCatchFire
      OCL                      = INITIAL OCL_ReforgedTankWreckFire
      OCL                      = FINAL OCL_NWTankWreck
      FX                       = FINAL FX_GenericTankDeathExplosion
''')+olum('ModuleTag_ReforgedTankBlast','ModuleTag_NWTankBlast','''      ProbabilityModifier      = 60
      DestructionDelay         = 100
      DestructionDelayVariance = 50
      OCL                      = MIDPOINT OCL_NWTankWreck
      FX                       = FINAL FX_GenericTankDeathExplosion
      OCL                      = FINAL OCL_ReforgedTankWreckFire
''')+'''  ReplaceModule ModuleTag_15
    Behavior = CreateObjectDie ModuleTag_15_Unite
      DeathTypes   = NONE +CRUSHED +SPLATTED
      CreationList = OCL_NWTankCrushed
    End
  End
  ; ABD dronlari, egitimi, zirhi ve yetenekleri
'''+''.join(f'  RemoveModule {t}\n' for t in 'ModuleTag_05 ModuleTag_06 ModuleTag_07 ModuleTag_08 ModuleTag_09 ModuleTag_18 ModuleTag_20 ModuleTag_ArmorPlates ModuleTag_TrainingParts ModuleTag_AmericaTalent6B ModuleTag_USATalent7A ModuleTag_USATalent10B'.split())+'''End

; Tank Destroyer: can 120 -> 240, hasar 45 -> 70. Salvo 3 -> 2: onaylanan olcum 2 x 70 idi (~32 hasar/sn).
Weapon TurkiyeTankDestroyerMissileWeapon
  PrimaryDamage = 70.0
  ClipSize      = 2
End

Object TurkiyeVehicleTankDestroyer
  ReplaceModule ModuleTag_02
    Body = ActiveBody ModuleTag_02_Unite
      MaxHealth               = 240.0
      InitialHealth           = 240.0
      SubdualDamageCap        = 480
      SubdualDamageHealRate   = 500
      SubdualDamageHealAmount = 50
    End
  End
End
''')
yaz('turkiye/ini-ek/AIDataReforged.ini','''
; Unite: bilgisayar Turkiye'nin us listesi (oncekinin yerine gecer). Savunma Sanayi Tesisi, tankin onkosulu oldugu icin
; Zirhli Arac Tesisi'nden hemen sonra kurulur; yikilirsa 2 kez yenilenir. Yerler degismedi.

AIData
  SkirmishBuildList Turkiye
'''+''.join(f'''    Structure Turkiye{b}
      Location           = X:{x}.00 Y:{y}.00
      Rebuilds           = {r}
      Angle              = {a}.00
      InitiallyBuilt     = No
      AutomaticallyBuild = Yes
    End
''' for b,x,y,r,a in [('CommandCenter', 500, 500, 0, -135), ('PowerPlant', 680, 560, 2, -45), ('Barracks', 320, 620, 2, -45), ('WarFactory', 560, 720, 2, 45), ('DefenseIndustry', 800, 650, 2, -45), ('PowerPlant', 680, 430, 2, -45), ('ResearchCenter', 420, 310, 1, -45), ('LowAltitudeTower', 560, 380, 1, -45), ('AntiTankEmplacement', 440, 640, 1, -45)])+'  End\nEnd\n')
# ---------------------------------------------------------------- metin (UTF-8)
S=[('OBJECT:NWF16','F-16','F-16'),('OBJECT:NWCobra','AH-1 Cobra','AH-1 Cobra'),('OBJECT:NWApache','AH-64 Apache','AH-64 Apache'),
('CONTROLBAR:ConstructNWF16','&F-16','&F-16'),('CONTROLBAR:ConstructNWCobra','AH-1 &Cobra','AH-1 &Cobra'),('CONTROLBAR:ConstructNWApache','AH-64 Apa&che','AH-64 Apa&che'),
('CONTROLBAR:ToolTipConstructNWF16','Attacks ground and air targets with missiles \\n \\n Strong vs: aircraft, tanks, light vehicles \\n Weak vs: missile infantry, anti-air defenses','Kara ve hava hedeflerine füze atar \\n \\n Güçlü: hava araçları, tanklar, hafif araçlar \\n Zayıf: füzeli piyade, uçaksavar savunmaları'),
('CONTROLBAR:ToolTipConstructNWCobra','Fires missiles and a cannon. Rearms in the air \\n \\n Strong vs: tanks, light vehicles, infantry \\n Weak vs: missile infantry, anti-air defenses','Füze ve top ateşler. Havada yeniden silahlanır \\n \\n Güçlü: tanklar, hafif araçlar, piyade \\n Zayıf: füzeli piyade, uçaksavar savunmaları'),
('CONTROLBAR:ToolTipConstructNWApache','Heavy, slow attack helicopter with eight missiles. Rearms in the air \\n \\n Strong vs: tanks, structures, infantry \\n Weak vs: aircraft, anti-air defenses','Sekiz füzeli, ağır ve yavaş taarruz helikopteri. Havada yeniden silahlanır \\n \\n Güçlü: tanklar, binalar, piyade \\n Zayıf: savaş uçakları, uçaksavar savunmaları'),
('UPGRADE:NWRocketPods','Rocket Pods','Roket Kovanları'),
('CONTROLBAR:ToolTipUpgradeNWRocketPods','Attack helicopters can fire a rocket barrage','Taarruz helikopterleri roket yağdırır'),
('CONTROLBAR:ToolTipUpgradeNWLaserMissiles','F-16 and Stealth Fighter missiles do 25% more damage','F-16 ve Hayalet Avcı füzeleri yüzde 25 daha fazla hasar verir'),
('CONTROLBAR:ToolTipUSATalent8B','Cobras take a fifth more damage before they go down, 200 to 240, and F-16s 145 to 174.',"Cobra'ların canı beşte bir artar, 200'den 240'a. F-16'larınki 145'ten 174'e."),
('SCIENCE:USATalent8BShort','Cobras, F-16s tougher','Cobra, F-16 sağlam'),
('OBJECT:TurkiyeTankMBT','Main Battle Tank','Main Battle Tank'),('CONTROLBAR:ConstructTurkiyeTankMBT','Main &Battle Tank','Main &Battle Tank'),
('CONTROLBAR:ToolTipConstructTurkiyeTankMBT','Requires the Defense Industry Facility \\n \\n Strong vs: vehicles, structures \\n Weak vs: aircraft, missile infantry','Savunma Sanayi Tesisi gerektirir \\n \\n Güçlü: araçlar, binalar \\n Zayıf: hava araçları, füzeli piyade')]
for f,i,b in(('ortak.str',1,'// Unite: Ingilizce -> Data\\Patch.str'),('turkce.str',2,'// Unite: Turkce -> Data\\Turkish\\Generals.str')):
    open(os.path.join(K,'ceviri',f),'w',encoding='utf8',newline='').write((b+'\n\n'+'\n'.join(f'{x[0]}\n"{x[i]}"\nEND\n' for x in S)))
