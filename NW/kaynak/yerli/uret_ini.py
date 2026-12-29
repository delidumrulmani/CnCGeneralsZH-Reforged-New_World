#!/usr/bin/env python3
"""NW/yerli altindaki INI ve metinlerin ureticisi: python uret_ini.py <NW/yerli>. Lisans: GPL-3.0-or-later.
Bayraktar TB2, Bayraktar Kizilelma, T-155 Firtina, TR-300 Kasirga ve Hava Ussu. unite/ katmanindan sonra eklenir."""
import os,sys
K=sys.argv[1]
def yaz(p,s):
    p=os.path.join(K,p);os.makedirs(os.path.dirname(p),exist_ok=True);s=s.strip('\n')+'\n';s.encode('ascii');open(p,'w',newline='').write(s)
# ==== degerler (tek yer) ==========================================================================
# P = esit para basina guc puani (denge/olc.py); sicrama hasari ve menzil ustunlugu P'ye girmez.
TB2=dict(kr=900,sure=16,can=100,hasar=40,klip=4,dol=12000,menzil=220,hiz=80)
KIZ=dict(kr=1400,sure=22,can=155,hasar=100,klip=4,dol=8000,menzil=300,hiz=170)
FIR=dict(kr=1200,sure=16,can=260,hasar=60,yan=25,klip=3,ara=2000,dol=8000,menzil=330,enaz=75)
KAS=dict(kr=1300,sure=20,can=180,hasar=80,yan=40,klip=4,ara=1000,dol=16000,menzil=375,enaz=150)
# ==================================================================================================
yaz('ini-ek/ScienceReforged.ini','''
; Yerli: iki general bilimi. 3. rutbe, 1'er puan; yalniz Turkiye'nin kumesinde dugmesi var.
; Adlar gelistirme merkezinin SCIENCE_NW* adlarindan ayridir.

Science SCIENCE_TurkiyeKizilelma
  PrerequisiteSciences     = SCIENCE_AMERICA SCIENCE_Rank3
  SciencePurchasePointCost = 1
  IsGrantable              = Yes
  DisplayName              = SCIENCE:TurkiyeKizilelma
  Description              = CONTROLBAR:ToolTipScienceTurkiyeKizilelma
End

Science SCIENCE_TurkiyeKasirga
  PrerequisiteSciences     = SCIENCE_AMERICA SCIENCE_Rank3
  SciencePurchasePointCost = 1
  IsGrantable              = Yes
  DisplayName              = SCIENCE:TurkiyeKasirga
  Description              = CONTROLBAR:ToolTipScienceTurkiyeKasirga
End
''')
def jetsilah(ad,d,mermi,ses,hava,enaz,aralik,akilli):return f'''Weapon {ad}
  DamageType                 = JET_MISSILES
  DeathType                  = EXPLODED
  PrimaryDamage              = {d['hasar']}.0
  PrimaryDamageRadius        = 5.0
  ScatterRadiusVsInfantry    = 10.0
  RadiusDamageAffects        = ALLIES ENEMIES NEUTRALS NOT_SIMILAR
  AttackRange                = {d['menzil']}.0
  MinimumAttackRange         = {enaz}.0
  AcceptableAimDelta         = 30
  AntiAirborneVehicle        = {hava}
  ClipSize                   = {d['klip']}
  DelayBetweenShots          = {aralik}
  ClipReloadTime             = {d['dol']}
  AutoReloadsClip            = RETURN_TO_BASE
  ShowsAmmoPips              = Yes
  WeaponSpeed                = 1000
  ProjectileObject           = {mermi}
  ProjectileExhaust          = MissileExhaust
  VeterancyProjectileExhaust = HEROIC HeroicMissileExhaust
  ProjectileDetonationFX     = WeaponFX_JetMissileDetonation
  ProjectileCollidesWith     = STRUCTURES
  FireSound                  = {ses}
End
'''
yaz('ini-ek/WeaponReforged.ini','''
; Yerli: dort birimin silahlari. Yazilmayan alan motor varsayilanidir. Mermi nesnelerindeki gelistirme modulleri
; ABD ve GLA yukseltmesi ister, Turkiye'de calismaz.

; TB2: 4 kucuk guduumlu muhimmat, yalniz yere; hava ussunde dolar
'''.replace('guduumlu','gudumlu')+jetsilah('NWTB2MissileWeapon',TB2,'StealthJetMissile','StealthJetMissileWeapon','No',40,600,125)+'''
; Kizilelma: 4 fuze, yere ve havaya
'''+jetsilah('NWKizilelmaMissileWeapon',KIZ,'RaptorJetMissile','RaptorJetMissileWeapon','Yes',100,150,120)+f'''
; Firtina: 3 mermilik atis, sonra dolum. Kavisli ucus: engelin ustunden asar
Weapon NWFirtinaGun
  DamageType              = EXPLOSION
  DeathType               = EXPLODED
  PrimaryDamage           = {FIR['hasar']}.0
  PrimaryDamageRadius     = 12.0
  SecondaryDamage         = {FIR['yan']}.0
  SecondaryDamageRadius   = 28.0
  ScatterRadius           = 10.0
  ScatterRadiusVsInfantry = 20.0
  RadiusDamageAffects     = ALLIES ENEMIES NEUTRALS NOT_SIMILAR
  AttackRange             = {FIR['menzil']}.0
  MinimumAttackRange      = {FIR['enaz']}.0
  MinTargetPitch          = -90
  MaxTargetPitch          = 79
  WeaponSpeed             = 250
  MinWeaponSpeed          = 75
  ScaleWeaponSpeed        = Yes
  WeaponRecoil            = 5
  ProjectileObject        = NukeCannonShell
  ProjectileCollidesWith  = STRUCTURES WALLS
  ProjectileDetonationFX  = FX_FireBaseHowitzerExplosion
  ProjectileDetonationOCL = OCL_ReforgedShellGroundCheck
  FireFX                  = WeaponFX_GenericTankGunNoTracer
  VeterancyFireFX         = HEROIC WeaponFX_HeroicGenericTankGunNoTracer
  FireSound               = StrategyCenter_ArtilleryRound
  ClipSize                = {FIR['klip']}
  DelayBetweenShots       = {FIR['ara']}
  ClipReloadTime          = {FIR['dol']}
  AutoReloadWhenIdle      = {FIR['dol']+100}
  ShowsAmmoPips           = Yes
  BallisticRange          = {FIR['menzil']}
End

; Kasirga: 4 gudumsuz roket, alana dagilir; roketi balistik fuzedir, nokta savunma lazeri dusurebilir
Weapon NWKasirgaRocketWeapon
  DamageType                 = EXPLOSION
  DeathType                  = EXPLODED
  PrimaryDamage              = {KAS['hasar']}.0
  PrimaryDamageRadius        = 25.0
  SecondaryDamage            = {KAS['yan']}.0
  SecondaryDamageRadius      = 45.0
  ScatterRadius              = 30.0
  ScatterRadiusVsInfantry    = 35.0
  RadiusDamageAffects        = ALLIES ENEMIES NEUTRALS NOT_SIMILAR
  AttackRange                = {KAS['menzil']}.0
  MinimumAttackRange         = {KAS['enaz']}.0
  PreAttackDelay             = 500
  PreAttackType              = PER_CLIP
  ProjectileObject           = NWKasirgaRocket
  ProjectileExhaust          = TomahawkMissileExhaust
  VeterancyProjectileExhaust = HEROIC HeroicTomahawkMissileExhaust
  ProjectileDetonationFX     = WeaponFX_BombTruckDefaultBombDetonation
  ProjectileCollidesWith     = STRUCTURES
  FireFX                     = FX_TomahawkIgnition
  FireSound                  = TomahawkWeapon
  ClipSize                   = {KAS['klip']}
  DelayBetweenShots          = {KAS['ara']}
  ClipReloadTime             = {KAS['dol']}
  AutoReloadWhenIdle         = {KAS['dol']+100}
  ShowsAmmoPips              = Yes
End
''')
# ---------------------------------------------------------------- enkaz
moloz=lambda a,n,g:f'''  CreateDebris
    ModelNames           = {' '.join(f'GXMammoth_D{i:02d}' for i in range(a,a+4))}
    Count                = {n}
    Mass                 = 5.0
    Disposition          = SEND_IT_FLYING
    DispositionIntensity = {g}
  End
'''
hulk=lambda ad,g:f'''  CreateObject
    ObjectNames          = {ad}
    Count                = 1
    Disposition          = SEND_IT_FLYING
    DispositionIntensity = {g}
  End
'''
yaz('ini-ek/ObjectCreationListReforged.ini','; Yerli: enkaz listeleri; kendi enkaz modelimiz ve genel moloz.\n'+''.join(f'\nObjectCreationList OCL_NW{m}Wreck\n{hulk(f"NW{m}Hulk",0.3)}End\n' for m in('TB2','Kizilelma'))
+''.join(f'\nObjectCreationList OCL_NW{m}Wreck\n{hulk(f"NW{m}Hulk",0.1)}{moloz(1,3,2.5)}{moloz(5,4,2.3)}End\n\nObjectCreationList OCL_NW{m}Crushed\n{hulk(f"NW{m}Hulk",0.1)}End\n' for m in('Firtina','Kasirga')))
# ---------------------------------------------------------------- nesneler
sil=lambda e:''.join(f'  RemoveModule {t}\n' for t in e.split())
def govde(tag,can,ek=True):return f'''  ReplaceModule {tag}
    Body = ActiveBody {tag}_Yerli
      MaxHealth     = {can}.0
      InitialHealth = {can}.0
'''+(f'''      SubdualDamageCap        = {can*2}
      SubdualDamageHealRate   = 500
      SubdualDamageHealAmount = 50
''' if ek else '')+'    End\n  End\n'
def on(m,ad,d,pre):return f'''  SelectPortrait      = NW{m}_L
  ButtonImage         = NW{m}_B
  DisplayName         = OBJECT:{ad}
  Side                = Turkiye
  CommandSet          = {ad}CommandSet
  BuildCost           = {d['kr']}
  BuildTime           = {d['sure']}.0
  UpgradeCameo1       = None
  UpgradeCameo2       = None
  UpgradeCameo3       = None
  UpgradeCameo4       = None
  Prerequisites
'''+''.join(f'    {a} = {b}\n' for a,b in pre)+'  End\n'
def jetolum(tag,m,yeni):return f'''  ReplaceModule {tag}
    Behavior = JetSlowDeathBehavior {yeni}
      DestructionDelay               = 99999999
      FallHowFast                    = {'80.0' if m=='TB2' else '110.0'}%
      RollRate                       = {'0.1' if m=='TB2' else '0.2'}
      RollRateDelta                  = 100%
      PitchRate                      = 0.0
      FXInitialDeath                 = FX_RaptorDeathInitial
      DelaySecondaryFromInitialDeath = 500
      FXSecondary                    = FX_JetDeathSecondary
      FXHitGround                    = FX_JetDeathHitGround
      OCLHitGround                   = OCL_NWF16HitGround
      DelayFinalBlowUpFromHitGround  = 200
      FXFinalBlowUp                  = FX_JetDeathFinalBlowUp
      OCLFinalBlowUp                 = OCL_NW{m}Wreck
      FXOnGroundDeath                = FX_JetOnGroundDeath
      OCLOnGroundDeath               = OCL_NW{m}Wreck
    End
  End
'''
SES='''  VoiceSelect         = SentryDroneVoiceSelect
  VoiceMove           = SentryDroneVoiceMove
  VoiceAttack         = SentryDroneVoiceMove
  VoiceAttackAir      = SentryDroneVoiceMove
  VoiceGuard          = SentryDroneVoiceMove
'''
SESU='''  UnitSpecificSounds
    VoiceCreate   = NoSound
    Afterburner   = %s
    VoiceLowFuel  = NoSound
    VoiceGarrison = NoSound
  End
'''
an='''        Animation     = {0}.{0}
        AnimationMode = LOOP
'''
sm='''        ParticleSysBone = Smoke01 JetSmoke
        ParticleSysBone = Engine01 JetEngineDamagedSmoke
'''
iz='''        ParticleSysBone = Wingtip01 JetContrail
        ParticleSysBone = Wingtip02 JetContrail
'''
ky='''        ShowSubObject   = BurnerFX01
        ParticleSysBone = Engine01 JetLenzflare
'''
dur=lambda k,m,ek:f'      ConditionState = {k}\n        Model           = {m}\n{ek}      End\n'
def loko(ad,h,hs,mn,don,dons,iv,ivs,dn):return f'''
Locomotor {ad}
  Surfaces                     = AIR
  Appearance                   = WINGS
  Speed                        = {h}
  SpeedDamaged                 = {hs}
  MinSpeed                     = {mn}
  Acceleration                 = {iv}
  AccelerationDamaged          = {ivs}
  Braking                      = 10
  TurnRate                     = {don}
  TurnRateDamaged              = {dons}
  MinTurnSpeed                 = {dn}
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
def parca(ad,kay,model):return f'''
ObjectReskin {ad} {kay}
End

Object {ad}
  ReplaceModule ModuleTag_01
    Draw = W3DModelDraw ModuleTag_01_Yerli
      DefaultConditionState
        Model = {model}
      End
    End
  End
End
'''
def olum(tag,yeni,ek):return f'''  ReplaceModule {tag}
    Behavior = SlowDeathBehavior {yeni}
      DeathTypes               = ALL -CRUSHED -SPLATTED
{ek}    End
  End
'''
ezil=lambda tag,m:f'''  ReplaceModule {tag}
    Behavior = CreateObjectDie {tag}_Yerli
      DeathTypes   = NONE +CRUSHED +SPLATTED
      CreationList = OCL_NW{m}Crushed
    End
  End
'''
silah=lambda s:f'''  WeaponSet
    Conditions = None
    Weapon     = PRIMARY {s}
  End
'''
kutu=lambda a,b,c,k='Yes':f'''  Geometry            = BOX
  GeometryIsSmall     = {k}
  GeometryMajorRadius = {a}
  GeometryMinorRadius = {b}
  GeometryHeight      = {c}
'''
SGD='ModuleTag_01_Yerli'
yaz('ini-ek/TalentsReforged.ini','''
; Yerli: Hava Ussu, Bayraktar TB2, Bayraktar Kizilelma, T-155 Firtina, TR-300 Kasirga. Yontem Turkiye katmaniyla ayni:
; ObjectReskin kaynagi modulleriyle kopyalar, ardindan ayni adli Object blogu yalniz farki yazar.
; Kaynaklar ayridir (Stealth Fighter, Raptor, Inferno, Tomahawk): ayni kaynaktan iki kopyayi motor ayni birim sayar
; (ThingTemplate::isEquivalentTo). ABD betikleri bu adlari istedikce bilgisayar oyuncu Turkiye'ninkini uretir.
; DRONE turu verilmedi: bilgisayar oyuncu o turdeki ucagi yonetmez (AIPlayer::steerAircraft).
'''+loko('NWTB2Locomotor',TB2['hiz'],60,40,110,80,60,30,55)+loko('NWKizilelmaLocomotor',KIZ['hiz'],118,60,140,95,120,30,140)+'''
Locomotor NWKasirgaLocomotor
  Surfaces                       = GROUND
  Appearance                     = FOUR_WHEELS
  Speed                          = 35
  SpeedDamaged                   = 22
  TurnRate                       = 75
  TurnRateDamaged                = 60
  Acceleration                   = 200
  AccelerationDamaged            = 150
  Braking                        = 50
  MinTurnSpeed                   = 12
  TurnPivotOffset                = -0.4
  ZAxisBehavior                  = NO_Z_MOTIVE_FORCE
  AccelerationPitchLimit         = 4
  DecelerationPitchLimit         = 4
  PitchStiffness                 = 0.1
  RollStiffness                  = 0.05
  PitchDamping                   = 0.7
  RollDamping                    = 0.5
  ForwardAccelerationPitchFactor = 0.1
  LateralAccelerationRollFactor  = 0.1
  HasSuspension                  = Yes
  CanMoveBackwards               = Yes
  MaximumWheelExtension          = -0.5
  MaximumWheelCompression        = 0.5
  FrontWheelTurnAngle            = 25
  GroupMovementPriority          = MOVES_BACK
End

; ==== Hava Ussu: Amerika'nin havaalaninin kopyasi (model gecici olarak EA'nin), 4 park yeri, 2 pist ====

ObjectReskin TurkiyeAirfield AmericaAirfield
End

Object TurkiyeAirfield
  DisplayName = OBJECT:TurkiyeAirfield
  Side        = Turkiye
  CommandSet  = TurkiyeAirfieldCommandSet
  Prerequisites
    Object = TurkiyeWarFactory
  End
  ; yukseltme gostergeleri kalir: bina ele gecirilince yeni sahibininkileri gosterir (BalanceReforged.ini)
End

; ==== Bayraktar TB2: yavas, zayif, havada uzun kalir; genis gorus, gizli birimi yakindan gorur ====

ObjectReskin TurkiyeJetTB2 AmericaJetStealthFighter
End

Object TurkiyeJetTB2
'''+on('TB2','TurkiyeJetTB2',TB2,[('Object','TurkiyeAirfield')])+'''  VisionRange         = 250.0
  ShroudClearingRange = 550
  RadarPriority       = UNIT
'''+SES+'  SoundAmbient        = NoSound\n  SoundStealthOn      = NoSound\n  SoundStealthOff     = NoSound\n'+SESU%'NoSound'+kutu('9.0','10.0','8.0')+silah('NWTB2MissileWeapon')+f'''  ReplaceModule ModuleTag_01
    Draw = W3DModelDraw {SGD}
      OkToChangeModelColor               = Yes
      ProjectileBoneFeedbackEnabledSlots = PRIMARY
      LandingGearSubObject               = LANDINGGEAR
      LandingGearUpHeight                = 12.0
      DefaultConditionState
        Model            = NWTB2
{an.format('NWTB2')}        WeaponLaunchBone = PRIMARY WeaponA
      End
{dur('REALLYDAMAGED','NWTB2_D',an.format('NWTB2_D')+sm)}{dur('RUBBLE','NWTB2_D',an.format('NWTB2_D')+'        ParticleSysBone = Engine01 JetExhaust'+chr(10))}    End
  End
'''+govde('ModuleTag_02',TB2['can'],False)+jetolum('ModuleTag_03_Crash','TB2','ModuleTag_03_Yerli')+'''  ReplaceModule ModuleTag_06
    Behavior = JetAIUpdate ModuleTag_06_Yerli
      OutOfAmmoDamagePerSecond = 5%
      TakeoffDistForMaxLift    = 0%
      TakeoffPause             = 500
      MinHeight                = 5
      ReturnToBaseIdleTime     = 60000
    End
    Locomotor = SET_NORMAL NWTB2Locomotor
    Locomotor = SET_TAXIING BasicJetTaxiLocomotor
  End
  AddModule
    Behavior = StealthDetectorUpdate ModuleTag_NWKamera
      DetectionRate  = 900
      DetectionRange = 150
    End
  End
  ; pilot yok; gizlenme ve ABD yukseltmeleri
'''+sil('ModuleTag_04 ModuleTag_08 ModuleTag_09 ModuleTag_Armor01 ModuleTag_10 ModuleTag_TrainingParts ModuleTag_CountermeasureParts ModuleTag_LaserMissileParts ModuleTag_BunkerBusterParts ModuleTag_AmericaTalent6B')+'''End

; ==== Bayraktar Kizilelma: insansiz savas ucagi; hizli, havaya da vurur ====

ObjectReskin TurkiyeJetKizilelma AmericaJetRaptor
End

Object TurkiyeJetKizilelma
'''+on('Kizilelma','TurkiyeJetKizilelma',KIZ,[('Object','TurkiyeAirfield'),('Object','TurkiyeDefenseIndustry'),('Science','SCIENCE_TurkiyeKizilelma')])+SES+SESU%'RaptorAfterburner'+kutu('17.5','8.0','8.0')+silah('NWKizilelmaMissileWeapon')+f'''  ReplaceModule ModuleTag_01_Unite
    Draw = W3DModelDraw {SGD}
      OkToChangeModelColor = Yes
      LandingGearSubObject = LANDINGGEAR
      LandingGearUpHeight  = 12.0
      DefaultConditionState
        Model            = NWKizilelma
        HideSubObject    = BurnerFX01
        WeaponLaunchBone = PRIMARY WeaponA
      End
{dur('JETEXHAUST','NWKizilelma',iz)}{dur('JETEXHAUST JETAFTERBURNER','NWKizilelma',ky+iz)}{dur('REALLYDAMAGED','NWKizilelma_D',sm)}{dur('REALLYDAMAGED JETEXHAUST','NWKizilelma_D',sm+iz.split(chr(10))[0]+chr(10))}{dur('REALLYDAMAGED JETEXHAUST JETAFTERBURNER','NWKizilelma_D',ky+sm+iz.split(chr(10))[0]+chr(10))}{dur('RUBBLE','NWKizilelma_D','')}{dur('RUBBLE JETEXHAUST JETAFTERBURNER','NWKizilelma_D','        ParticleSysBone = Engine01 JetExhaust'+chr(10)+iz.split(chr(10))[0]+chr(10))}    End
  End
'''+govde('ModuleTag_02_Unite',KIZ['can'],False)+jetolum('ModuleTag_05_Unite','Kizilelma','ModuleTag_05_Yerli')+'''  ReplaceModule ModuleTag_09_Unite
    Behavior = JetAIUpdate ModuleTag_09_Yerli
      OutOfAmmoDamagePerSecond = 10%
      TakeoffDistForMaxLift    = 0%
      TakeoffPause             = 500
      MinHeight                = 5
      ParkingOffset            = 3
      ReturnToBaseIdleTime     = 15000
    End
    Locomotor = SET_NORMAL NWKizilelmaLocomotor
    Locomotor = SET_TAXIING BasicJetTaxiLocomotor
  End
  ; pilot yok; ABD yukseltmeleri ve yetenekleri
'''+sil('ModuleTag_04 ModuleTag_06 ModuleTag_Armor01 ModuleTag_10 ModuleTag_AmericaTalent6B ModuleTag_USATalent8B_Unite')+'''End

; ==== T-155 Firtina: paletli, zirhli obus; dururken ve yururken ates eder, otomatik hedef aramaz ====

ObjectReskin TurkiyeVehicleFirtina ChinaVehicleInfernoCannon
End

Object TurkiyeVehicleFirtina
'''+on('Firtina','TurkiyeVehicleFirtina',FIR,[('Object','TurkiyeWarFactory'),('Object','TurkiyeDefenseIndustry')])+f'''  VisionRange         = 180
  ShroudClearingRange = {FIR['menzil']}
  VoiceSelect           = PaladinTankVoiceSelect
  VoiceMove             = PaladinTankVoiceMove
  VoiceGuard            = PaladinTankVoiceMove
  VoiceAttack           = PaladinTankVoiceAttack
  SoundMoveStart        = PaladinTankMoveStart
  SoundMoveStartDamaged = PaladinTankMoveStart
  UnitSpecificSounds
    VoiceCreate     = PaladinTankVoiceCreate
    TurretMoveStart = NoSound
    TurretMoveLoop  = TurretMoveLoop
    VoiceCrush      = PaladinTankVoiceCrush
    VoiceEnter      = PaladinTankVoiceMove
  End
'''+kutu('15.0','8.1','14.0')+silah('NWFirtinaGun')+f'''  ReplaceModule ModuleTag_01
    Draw = W3DTankDraw {SGD}
      OkToChangeModelColor = Yes
      DefaultConditionState
        Model             = NWFirtina
        Turret            = Turret
        TurretPitch       = TurretEL
        WeaponFireFXBone  = PRIMARY TurretMS
        WeaponRecoilBone  = PRIMARY Barrel
        WeaponMuzzleFlash = PRIMARY TurretFX
        WeaponLaunchBone  = PRIMARY TurretMS
      End
      ConditionState = REALLYDAMAGED
        Model = NWFirtina_D
      End
      ConditionState = RUBBLE
        Model = NWFirtina_D
      End
      TrackMarks              = EXTnkTrack.tga
      TreadAnimationRate      = 2.0
      TreadDriveSpeedFraction = 0.3
      TreadPivotSpeedFraction = 0.6
    End
  End
'''+govde('ModuleTag_02',FIR['can'])+'''  ReplaceModule ModuleTag_04
    Behavior = AIUpdateInterface ModuleTag_04_Yerli
      Turret
        TurretTurnRate        = 70
        TurretPitchRate       = 60
        AllowsPitch           = Yes
        FirePitch             = 40
        ControlledWeaponSlots = PRIMARY
      End
      AutoAcquireEnemiesWhenIdle = No NotWhileAttacking
    End
    Locomotor = SET_NORMAL InfernoLocomotor
  End
'''+ezil('ModuleTag_07','Firtina')+olum('ModuleTag_08','ModuleTag_08_Yerli','''      ProbabilityModifier      = 40
      DestructionDelay         = 2000
      DestructionDelayVariance = 300
      FX                       = INITIAL FX_CrusaderCatchFire
      OCL                      = INITIAL OCL_ReforgedTankWreckFire
      OCL                      = FINAL OCL_NWFirtinaWreck
      FX                       = FINAL FX_GenericTankDeathExplosion
''')+'''  AddModule
    Behavior = SlowDeathBehavior ModuleTag_NWPatlama
      DeathTypes               = ALL -CRUSHED -SPLATTED
      ProbabilityModifier      = 60
      DestructionDelay         = 100
      DestructionDelayVariance = 50
      OCL                      = MIDPOINT OCL_NWFirtinaWreck
      FX                       = FINAL FX_GenericTankDeathExplosion
      OCL                      = FINAL OCL_ReforgedTankWreckFire
    End
  End
  ; Cin yukseltmeleri ve yetenekleri
'''+sil('ModuleTag_03 ModuleTag_11 ModuleTag_BlackNapalmParts ModuleTag_ChinaTalent8B ModuleTag_ChinaTalent8B_Speed')+'''End

; ==== TR-300 Kasirga: 6x6 roketatar; 4 roket, uzun dolum, yakina atamaz ====

ObjectReskin NWKasirgaRocket SCUDMissile
End

Object NWKasirgaRocket
  DisplayName = OBJECT:NWKasirgaRocket
  ReplaceModule ModuleTag_01
    Draw = W3DModelDraw ModuleTag_01_Yerli
      OkToChangeModelColor = Yes
      DefaultConditionState
        Model = NWRoket
      End
      ConditionState = JAMMED
        ParticleSysBone = None SparksMedium
      End
    End
  End
  RemoveModule ModuleTag_08
End

ObjectReskin TurkiyeVehicleKasirga AmericaVehicleTomahawk
End

Object TurkiyeVehicleKasirga
'''+on('Kasirga','TurkiyeVehicleKasirga',KAS,[('Object','TurkiyeWarFactory'),('Object','TurkiyeDefenseIndustry'),('Science','SCIENCE_TurkiyeKasirga')])+f'''  VisionRange         = 180
  ShroudClearingRange = {KAS['menzil']}
  UnitSpecificSounds
    VoiceCreate          = TomahawkVoiceCreate
    TurretMoveStart      = NoSound
    TurretMoveLoop       = TurretMoveLoopLoud
    SoundEject           = PilotSoundEject
    VoiceEject           = PilotVoiceEject
    VoiceCrush           = TomahawkVoiceCrush
    VoiceEnter           = TomahawkVoiceMove
    VoiceBombard         = TomahawkVoiceAttack
    TruckLandingSound    = NoSound
    TruckPowerslideSound = NoSound
  End
'''+kutu('17.7','5.5','12.5')+silah('NWKasirgaRocketWeapon')+f'''  RemoveModule ModuleTag_01
  AddModule
    Draw = W3DTruckDraw ModuleTag_NWKasirgaDraw
      OkToChangeModelColor               = Yes
      ProjectileBoneFeedbackEnabledSlots = PRIMARY
      DefaultConditionState
        Model            = NWKasirga
        Turret           = Turret
        TurretPitch      = TurretEL
        WeaponLaunchBone = PRIMARY WeaponA
      End
      ConditionState = REALLYDAMAGED
        Model = NWKasirga_D
      End
      ConditionState = RUBBLE
        Model = NWKasirga_D
      End
      TrackMarks                 = EXTireTrack.tga
      Dust                       = RocketBuggyDust
      DirtSpray                  = RocketBuggyDirtSpray
      PowerslideSpray            = RocketBuggyDirtPowerSlide
      LeftFrontTireBone          = Tire01
      RightFrontTireBone         = Tire02
      MidLeftRearTireBone        = Tire03
      MidRightRearTireBone       = Tire04
      LeftRearTireBone           = Tire05
      RightRearTireBone          = Tire06
      TireRotationMultiplier     = 0.444   ; 1 / tekerlek yaricapi (2,25)
      PowerslideRotationAddition = 0
    End
  End
'''+govde('ModuleTag_02',KAS['can'])+'''  ReplaceModule ModuleTag_03
    Behavior = AIUpdateInterface ModuleTag_03_Yerli
      Turret
        TurretTurnRate        = 45
        TurretPitchRate       = 40
        AllowsPitch           = Yes
        FirePitch             = 45
        ControlledWeaponSlots = PRIMARY
      End
      AutoAcquireEnemiesWhenIdle = No NotWhileAttacking
    End
    Locomotor = SET_NORMAL NWKasirgaLocomotor
  End
'''+olum('ModuleTag_05','ModuleTag_05_Yerli','''      DestructionDelay         = 500
      DestructionDelayVariance = 100
      FX                       = INITIAL FX_GenericTankDeathEffect
      OCL                      = INITIAL OCL_ReforgedTankWreckFire
      OCL                      = MIDPOINT OCL_NWKasirgaWreck
      FX                       = FINAL FX_AmericaVehicleTomahawkDeathExplosion
''')+ezil('ModuleTag_12','Kasirga')+'  ; ABD dronlari, egitimi ve yetenekleri\n'+sil('ModuleTag_06 ModuleTag_07 ModuleTag_15 ModuleTag_08 ModuleTag_09 ModuleTag_TrainingParts ModuleTag_AmericaTalent6B ModuleTag_USATalent10B')+'''End

; ==== Enkaz ====
'''+parca('NWTB2Hulk','AmericaJetRaptorHulk','NWTB2_E')+parca('NWKizilelmaHulk','AmericaJetRaptorHulk','NWKizilelma_E')+parca('NWFirtinaHulk','DeadCrusaderHulk','NWFirtina_E')+parca('NWKasirgaHulk','AmericaVehicleTomahawkHulk','NWKasirga_E'))
# ---------------------------------------------------------------- dugmeler ve kumeler
B=[('TurkiyeJetTB2','TB2'),('TurkiyeJetKizilelma','Kizilelma'),('TurkiyeVehicleFirtina','Firtina'),('TurkiyeVehicleKasirga','Kasirga')]
kume=lambda ad,h:f'\nCommandSet {ad}\n'+''.join(f'  {i:<2} = {c}\n' for i,c in h)+'End\n'
yaz('ini-ek/CommandSetReforged.ini','''
; Yerli: dugmeler ve komut kumeleri. Yeniden yazilan kume butunuyle degisir; gelistirme merkezinin (-Bilim)
; yazdigi Kisla, Savunma Sanayi ve Ar-Ge kumelerine dokunulmaz.

CommandButton Command_ConstructTurkiyeAirfield
  Command          = DOZER_CONSTRUCT
  Object           = TurkiyeAirfield
  TextLabel        = CONTROLBAR:ConstructTurkiyeAirfield
  ButtonImage      = SAACommand
  ButtonBorderType = BUILD
  DescriptLabel    = CONTROLBAR:ToolTipConstructTurkiyeAirfield
End
'''+''.join(f'''
CommandButton Command_Construct{o}
  Command          = UNIT_BUILD
  Object           = {o}
  TextLabel        = CONTROLBAR:Construct{o}
  ButtonImage      = NW{m}_B
  ButtonBorderType = BUILD
  DescriptLabel    = CONTROLBAR:ToolTipConstruct{o}
End
''' for o,m in B)+''.join(f'''
CommandButton Command_PurchaseScienceTurkiye{m}
  Command          = PURCHASE_SCIENCE
  Science          = SCIENCE_Turkiye{m}
  Object           = {o}
  ButtonImage      = NW{m}_B
  ButtonBorderType = UPGRADE
End
''' for o,m in B if m in('Kizilelma','Kasirga'))
+kume('TurkiyeDozerCommandSet',[(1,'Command_ConstructTurkiyePowerPlant'),(2,'Command_ConstructTurkiyeResearchCenter'),(3,'Command_ConstructTurkiyeBarracks'),(4,'Command_ConstructTurkiyeDefenseIndustry'),(5,'Command_ConstructTurkiyeSupplyCenter'),(7,'Command_ConstructTurkiyeAntiTankEmplacement'),(8,'Command_ConstructTurkiyeCommandCenter'),(9,'Command_ConstructTurkiyeLowAltitudeTower'),(10,'Command_ConstructTurkiyeArmoredEmplacement'),(11,'Command_ConstructTurkiyeWarFactory'),(13,'Command_ConstructTurkiyeAirfield'),(14,'Command_DisarmMinesAtPosition')])
+kume('TurkiyeWarFactoryCommandSet',[(1,'Command_ConstructTurkiyeVehicleMRAP'),(2,'Command_ConstructTurkiyeVehicleTankDestroyer'),(3,'Command_ConstructTurkiyeVehicleAirDefense'),(4,'Command_ConstructTurkiyeTankMBT'),(5,'Command_ConstructTurkiyeVehicleFirtina'),(6,'Command_ConstructTurkiyeVehicleKasirga'),(13,'Command_SetRallyPoint'),(14,'Command_Sell')])
+kume('TurkiyeAirfieldCommandSet',[(1,'Command_ConstructTurkiyeJetTB2'),(2,'Command_ConstructTurkiyeJetKizilelma'),(13,'Command_SetRallyPoint'),(14,'Command_Sell')])
+kume('TurkiyeJetTB2CommandSet',[(11,'Command_AttackMove'),(13,'Command_Guard'),(14,'Command_Stop')])
+kume('TurkiyeJetKizilelmaCommandSet',[(10,'Command_GuardFlyingUnitsOnly'),(11,'Command_AttackMove'),(13,'Command_Guard'),(14,'Command_Stop')])
+''.join(kume(f'{o}CommandSet',[(11,'Command_AttackMove'),(13,'Command_Guard'),(14,'Command_Stop')]) for o,_ in B[2:])
+kume('SCIENCE_TURKIYE_CommandSetRank3',[(1,'Command_PurchaseScienceTurkiyeKizilelma'),(4,'Command_PurchaseScienceTurkiyeKasirga'),(10,'Command_PurchaseScienceEmergencyRepair1'),(11,'Command_PurchaseScienceEmergencyRepair2'),(12,'Command_PurchaseScienceEmergencyRepair3')]))
yaz('ini-ek/PlayerTemplateReforged.ini','''
; Yerli: bilgisayar Turkiye'nin gozde birimleri. Pistli ucak bu listede olmadikca bilgisayar onu fazla parasiyla
; uretmez (AIPlayer.cpp surplusUnit).

PlayerTemplate FactionTurkiye
  AIDoctrine = TurkiyeTankMBT TurkiyeJetTB2 TurkiyeJetKizilelma TurkiyeVehicleFirtina TurkiyeVehicleKasirga
End
''')
L=[('CommandCenter',500,500,0,-135),('PowerPlant',680,560,2,-45),('Barracks',320,620,2,-45),('WarFactory',560,720,2,45),('DefenseIndustry',800,650,2,-45),('Airfield',590,250,1,-135),('PowerPlant',680,430,2,-45),('ResearchCenter',420,310,1,-45),('LowAltitudeTower',560,380,1,-45),('AntiTankEmplacement',440,640,1,-45)]
yaz('ini-ek/AIDataReforged.ini','''
; Yerli: bilgisayar Turkiye. Uzun menzilli silahlar saldiri ekiplerine katilir; bilim sirasi; us listesi (oncekinin yerine
; gecer, yalniz Hava Ussu eklendi: Savunma Sanayi Tesisi'nden hemen sonra). Hava Ussu'nun yeri komsularindan 31 birim aciktir.

AIData

  SideInfo Turkiye
    Artillery = TurkiyeVehicleFirtina TurkiyeVehicleFirtina TurkiyeVehicleKasirga
    SkillSet1
      Science = SCIENCE_SpyDrone
      Science = SCIENCE_TurkiyeKizilelma
      Science = SCIENCE_TurkiyeKasirga
      Science = SCIENCE_EmergencyRepair1
      Science = SCIENCE_EmergencyRepair2
      Science = SCIENCE_EmergencyRepair3
    End
  End

  SkirmishBuildList Turkiye
'''+''.join(f'''    Structure Turkiye{b}
      Location           = X:{x}.00 Y:{y}.00
      Rebuilds           = {r}
      Angle              = {a}.00
      InitiallyBuilt     = No
      AutomaticallyBuild = Yes
    End
''' for b,x,y,r,a in L)+'  End\nEnd\n')
yaz('ini/MappedImages/HandCreated/NWYerliGorsel.ini','; Yerli: dugme ve portre resimleri; yalniz kendi modellerimizin goruntusu. Oran 5:4.\n'+''.join(f'''
MappedImage NW{m}_{s}
  Texture       = NW{m}Resim.tga
  TextureWidth  = 256
  TextureHeight = 256
  Coords        = Left:0 Top:{t} Right:{r} Bottom:{b}
  Status        = NONE
End
''' for _,m in B for s,t,r,b in(('L',0,200,160),('B',162,100,242))))
# ---------------------------------------------------------------- metin (UTF-8): etiket, Ingilizce, Turkce
S=[('OBJECT:TurkiyeAirfield','Air Base','Hava Üssü'),('CONTROLBAR:ConstructTurkiyeAirfield','A&ir Base','Hava Ü&ssü'),
('CONTROLBAR:ToolTipConstructTurkiyeAirfield','Builds, rearms and repairs up to four unmanned aircraft \\n \\n Requires the War Factory','En çok dört insansız uçak üretir, silahlandırır ve onarır \\n \\n Zırhlı Araç Tesisi gerektirir'),
('OBJECT:TurkiyeJetTB2','Bayraktar TB2','Bayraktar TB2'),('CONTROLBAR:ConstructTurkiyeJetTB2','&Bayraktar TB2','&Bayraktar TB2'),
('CONTROLBAR:ToolTipConstructTurkiyeJetTB2','Slow unmanned aircraft with four guided munitions. Stays airborne for a long time, sees far and spots stealth units nearby \\n \\n Strong vs: light vehicles, artillery \\n Weak vs: aircraft, anti-air defenses','Dört güdümlü mühimmatlı, yavaş insansız uçak. Havada uzun kalır, uzağı görür, yakınındaki gizli birimleri fark eder \\n \\n Güçlü: hafif araçlar, topçu \\n Zayıf: savaş uçakları, uçaksavar savunmaları'),
('OBJECT:TurkiyeJetKizilelma','Bayraktar Kızılelma','Bayraktar Kızılelma'),('CONTROLBAR:ConstructTurkiyeJetKizilelma','Bayraktar &Kızılelma','Bayraktar &Kızılelma'),
('CONTROLBAR:ToolTipConstructTurkiyeJetKizilelma','Fast unmanned fighter. Attacks ground and air targets with four missiles \\n \\n Requires the Defense Industry Facility and the Kızılelma general\'s power \\n \\n Strong vs: aircraft, tanks \\n Weak vs: missile infantry, anti-air defenses','Hızlı insansız savaş uçağı. Kara ve hava hedeflerine dört füze atar \\n \\n Savunma Sanayi Tesisi ve Kızılelma general gücü gerektirir \\n \\n Güçlü: hava araçları, tanklar \\n Zayıf: füzeli piyade, uçaksavar savunmaları'),
('OBJECT:TurkiyeVehicleFirtina','T-155 Fırtına','T-155 Fırtına'),('CONTROLBAR:ConstructTurkiyeVehicleFirtina','T-155 &Fırtına','T-155 &Fırtına'),
('CONTROLBAR:ToolTipConstructTurkiyeVehicleFirtina','Armored howitzer that fires three rounds in a row, over obstacles. Outranges base defenses \\n \\n Requires the Defense Industry Facility \\n \\n Strong vs: structures, infantry \\n Weak vs: aircraft, tanks at close range','Engellerin üstünden art arda üç mermi atan zırhlı obüs. Üs savunmalarından uzağa vurur \\n \\n Savunma Sanayi Tesisi gerektirir \\n \\n Güçlü: binalar, piyade \\n Zayıf: hava araçları, yakındaki tanklar'),
('OBJECT:TurkiyeVehicleKasirga','TR-300 Kasırga','TR-300 Kasırga'),('OBJECT:NWKasirgaRocket','Rocket','Roket'),('CONTROLBAR:ConstructTurkiyeVehicleKasirga','TR-300 K&asırga','TR-300 K&asırga'),
('CONTROLBAR:ToolTipConstructTurkiyeVehicleKasirga','Rocket launcher with the longest reach in the army. Four rockets saturate an area, then it needs a long reload. Cannot hit nearby targets \\n \\n Requires the Defense Industry Facility and the Kasırga general\'s power \\n \\n Strong vs: structures, grouped units \\n Weak vs: aircraft, fast units','Ordunun en uzun menzilli silahı. Dört roketi bir alanı döver, ardından uzun süre dolum yapar. Yakındaki hedefi vuramaz \\n \\n Savunma Sanayi Tesisi ve Kasırga general gücü gerektirir \\n \\n Güçlü: binalar, toplu birlikler \\n Zayıf: hava araçları, hızlı birimler'),
('SCIENCE:TurkiyeKizilelma','Bayraktar Kızılelma','Bayraktar Kızılelma'),('CONTROLBAR:ToolTipScienceTurkiyeKizilelma','Lets the Air Base build the Kızılelma','Hava Üssü Kızılelma üretebilir'),
('SCIENCE:TurkiyeKasirga','TR-300 Kasırga','TR-300 Kasırga'),('CONTROLBAR:ToolTipScienceTurkiyeKasirga','Lets the War Factory build the Kasırga','Zırhlı Araç Tesisi Kasırga üretebilir')]
os.makedirs(os.path.join(K,'ceviri'),exist_ok=True)
for f,i,b in(('ortak.str',1,'// Yerli: Ingilizce -> Data\\Patch.str'),('turkce.str',2,'// Yerli: Turkce -> Data\\Turkish\\Generals.str')):
    open(os.path.join(K,'ceviri',f),'w',encoding='utf8',newline='').write(b+'\n\n'+'\n'.join(f'{x[0]}\n"{x[i]}"\nEND\n' for x in S))
