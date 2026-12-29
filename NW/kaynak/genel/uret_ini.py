#!/usr/bin/env python3
"""NW/unite/general katmani: general basina yeni ve degisen birimler. Lisans: GPL-3.0-or-later.
   python3 uret_ini.py <cikti NW/unite> [--modelsiz]     --modelsiz: oyunun modelleriyle (ara surum)
   BMP-1 (GLA Gizlilik), Type 86 (Cin Piyade), Troop Crawler (Cin Tank), Railgun Carrier (ABD Lazer),
   Paladin -> kundagi motorlu obus, Avenger -> Stinger fuzeli ucaksavar (ABD Lazer'inki lazerli kalir)."""
import os,sys
CIK=sys.argv[1];MODEL='--modelsiz' not in sys.argv
F={}
def yaz(d,s):F[d]=F.get(d,'')+s.strip('\n')+'\n\n'
def alan(**k):return ''.join(f'  {a:<20}= {b}\n' for a,b in k.items())
SES=lambda y,ad,**k:'  '+'\n  '.join(f'{a} = {b}' for a,b in k.items())+'\n'
def govde(eski,can,ek=''):
    return f'''  ReplaceModule {eski}
    Body = ActiveBody {eski}_Unite
      MaxHealth               = {can}.0
      InitialHealth           = {can}.0
      SubdualDamageCap        = {can*2}
      SubdualDamageHealRate   = 500
      SubdualDamageHealAmount = 50
    End
  End
'''
def canart(eski,yuk,n,yeni=None):
    s=f'''    Behavior = MaxHealthUpgrade {yeni or eski+"_Unite"}
      TriggeredBy  = {yuk}
      AddMaxHealth = {n}.0
      ChangeType   = ADD_CURRENT_HEALTH_TOO
    End
  End
'''
    return ('  AddModule\n' if yeni else f'  ReplaceModule {eski}\n')+s
def kaldir(*t):return ''.join(f'  RemoveModule {x}\n' for x in t)
def dugme(ad,nesne,etk,resim,aciklama):
    return f'''
CommandButton {ad}
  Command          = UNIT_BUILD
  Object           = {nesne}
  TextLabel        = CONTROLBAR:Construct{etk}
  ButtonImage      = {resim}
  ButtonBorderType = BUILD
  DescriptLabel    = CONTROLBAR:ToolTip{aciklama}
End
'''
def kume(ad,h):return f'\nCommandSet {ad}\n'+''.join(f'  {i:<2} = {h[i]}\n' for i in sorted(h))+'End\n'
def silah(ad,*a):return f'\nWeapon {ad}\n'+''.join(f'  {k:<24}= {v}\n' for k,v in a)+'End\n'
def kutu(m):
    r,r2,h=KUTU[m];return alan(Geometry='BOX',GeometryIsSmall='Yes',GeometryMajorRadius=r,GeometryMinorRadius=r2,GeometryHeight=h)
KUTU={'NWBmp':(14.5,6.4,9.0),'NWType86':(14.5,6.4,10.0),'NWRailgun':(16.0,7.4,11.5),'NWPaladin':(14.5,7.5,13.5),'NWAvenger':(11.5,5.2,12.0)}
def resim(m):return alan(SelectPortrait=m+'_L',ButtonImage=m+'_B') if MODEL else ''
def ciz(m,eski,ekle=False,yunus=None):
    """paletli: kule, namlu geri tepmesi, hasarli model"""
    return (f'  RemoveModule {eski}\n  AddModule\n' if ekle else f'  ReplaceModule {eski}\n')+f'''    Draw = W3DTankDraw ModuleTag_01_Unite
      OkToChangeModelColor = Yes
      DefaultConditionState
        Model             = {m}
        Turret            = Turret
'''+(f'        TurretPitch       = {yunus}\n' if yunus else '')+f'''        WeaponFireFXBone  = PRIMARY TurretMS
        WeaponRecoilBone  = PRIMARY Barrel
        WeaponMuzzleFlash = PRIMARY TurretFX
        WeaponLaunchBone  = PRIMARY TurretMS
      End
      ConditionState = REALLYDAMAGED
        Model = {m}_D
      End
      ConditionState = RUBBLE
        Model = {m}_D
      End
      TrackMarks              = EXTnkTrack.tga
      TreadAnimationRate      = 2.0
      TreadDriveSpeedFraction = 0.3
      TreadPivotSpeedFraction = 0.6
    End
  End
'''
def olum(m,eskiler,ezilme):
    """eskiler: uc SlowDeathBehavior etiketi (kule firlatma / yanma / patlama); hepsi kendi enkazimizi atar"""
    s=''
    for i,(t,ol,ge,sap,fx) in enumerate(zip(eskiler,(20,20,60)[-len(eskiler):] if len(eskiler)>2 else (50,50),(200,6000,100),(100,1000,50),('FX_GenericTankDeathEffect','FX_CrusaderCatchFire',None))):
        s+=f'''  ReplaceModule {t}
    Behavior = SlowDeathBehavior {t}_Unite
      DeathTypes               = ALL -CRUSHED -SPLATTED
      ProbabilityModifier      = {ol}
      DestructionDelay         = {ge}
      DestructionDelayVariance = {sap}
'''+(f'      FX                       = INITIAL {fx}\n' if fx else '')+f'''      OCL                      = INITIAL OCL_ReforgedTankWreckFire
      OCL                      = FINAL OCL_{m}Wreck
      FX                       = FINAL FX_GenericTankDeathExplosion
    End
  End
'''
    return s+f'''  ReplaceModule {ezilme}
    Behavior = CreateObjectDie {ezilme}_Unite
      DeathTypes   = NONE +CRUSHED +SPLATTED
      CreationList = OCL_{m}Crushed
    End
  End
'''
def olum_tek(m,t):
    return f'''  ReplaceModule {t}
    Behavior = SlowDeathBehavior {t}_Unite
      DeathTypes               = ALL -CRUSHED -SPLATTED
      DestructionDelay         = 500
      DestructionDelayVariance = 100
      FX                       = INITIAL FX_GenericTankDeathEffect
      OCL                      = MIDPOINT OCL_{m}Wreck
      FX                       = FINAL FX_GenericTankDeathExplosion
      OCL                      = FINAL OCL_ReforgedTankWreckFire
    End
  End
'''
def enkaz(m,kaynak='DeadCrusaderHulk'):
    yaz('TalentsReforged.ini',f'''
ObjectReskin {m}Hulk {kaynak}
End

Object {m}Hulk
  ReplaceModule ModuleTag_01
    Draw = W3DModelDraw ModuleTag_01_Unite
      DefaultConditionState
        Model = {m}_E
      End
    End
  End
End''')
    tek=f'''  CreateObject
    ObjectNames          = {m}Hulk
    Count                = 1
    Disposition          = SEND_IT_FLYING
    DispositionIntensity = 0.1
  End
'''
    mol=lambda a,n,g:f'''  CreateDebris
    ModelNames           = {" ".join(f"GXMammoth_D{i:02d}" for i in range(a,a+4))}
    Count                = {n}
    Mass                 = 5.0
    Disposition          = SEND_IT_FLYING
    DispositionIntensity = {g}
  End
'''
    yaz('ObjectCreationListReforged.ini',f'ObjectCreationList OCL_{m}Wreck\n{tek}{mol(1,2,2.5)}{mol(5,3,2.3)}End\n\nObjectCreationList OCL_{m}Crushed\n{tek}End')

# ==== basliklar ===================================================================================
yaz('WeaponReforged.ini','; Unite/general: yeni silahlar ayri adlidir; ortak silahlar degismedi. uret_ini.py uretti; elle duzenlemeyin.')
yaz('TalentsReforged.ini','''; Unite/general: general basina birimler. uret_ini.py uretti; elle duzenlemeyin.
; Kaynak secimi: ObjectReskin kopyasini motor kaynagiyla denk sayar (ThingTemplate::isEquivalentTo). BMP-1 = Scorpion ve
; Railgun Carrier = Tomahawk bilerek boyledir: o generallerde kaynagin dugmesi yoktur, bilgisayarin hazir ekipleri
; kaynagi isteyince fabrika dugmedeki yeni birimi uretir.''')
yaz('CommandSetReforged.ini','; Unite/general: dugmeler ve fabrika kumeleri. Kume yeniden yazilinca butunuyle degisir. uret_ini.py uretti.')
if MODEL:yaz('ObjectCreationListReforged.ini','; Unite/general: enkaz listeleri; kendi enkaz modelimiz ve genel moloz. uret_ini.py uretti.')

# ==== silahlar ====================================================================================
top=lambda ad,mermi,ses,fx,hfx,dm='90.0':silah(ad,('PrimaryDamage',dm),('PrimaryDamageRadius','5.0'),('ScatterRadiusVsInfantry','10.0'),('AttackRange','140.0'),('MinTargetPitch','-15'),('MaxTargetPitch','15'),
 ('DamageType','ARMOR_PIERCING'),('DeathType','NORMAL'),('WeaponSpeed','300'),('WeaponRecoil','5'),('ProjectileObject',mermi),('FireFX',fx),('VeterancyFireFX','HEROIC '+hfx),('ProjectileDetonationFX','WeaponFX_GenericTankShellDetonation'),
 ('FireSound',ses),('RadiusDamageAffects','ALLIES ENEMIES NEUTRALS'),('DelayBetweenShots','3000'),('ClipSize','0'),('ClipReloadTime','0'),('ProjectileCollidesWith','STRUCTURES WALLS'))
yaz('WeaponReforged.ini','; 73 mm alcak basincli top: agir mermi, yavas atis, tanklardan 10 kisa menzil'+top('NWBmpGun','ScorpionTankShell','ScorpionTankWeapon','WeaponFX_GenericTankGunNoTracerSmall','WeaponFX_HeroicGenericTankGunNoTracerSmall')
 +top('NWBmpGunPlusOne','ScorpionTankShell','ScorpionTankWeapon','WeaponFX_GenericTankGunNoTracerSmall','WeaponFX_HeroicGenericTankGunNoTracerSmall','112.5')   # hurda: Scorpion gibi +%25
 +top('NWType86Gun','GenericTankShell','BattlemasterTankWeapon','WeaponFX_GenericTankGunNoTracer','WeaponFX_HeroicGenericTankGunNoTracer'))
yaz('WeaponReforged.ini','; Railgun: gorunur mermisi yok, aninda vurur; iz NWRailgunLaserBeam. Dogrudan nisan (gorus hatti ister)'+silah('NWRailgunWeapon',('PrimaryDamage','350.0'),('PrimaryDamageRadius','0.0'),('AttackRange','340.0'),('MinimumAttackRange','60.0'),
 ('MinTargetPitch','-15'),('MaxTargetPitch','25'),('DamageType','ARMOR_PIERCING'),('DeathType','NORMAL'),('WeaponSpeed','99999'),('WeaponRecoil','8'),('LaserName','NWRailgunLaserBeam'),('LaserBoneName','TurretMS01'),
 ('FireFX','WeaponFX_GenericTankGunNoTracer'),('VeterancyFireFX','HEROIC WeaponFX_HeroicGenericTankGunNoTracer'),('ProjectileDetonationFX','WeaponFX_GenericTankShellDetonation'),('FireSound','OverlordTankWeapon'),
 ('RadiusDamageAffects','ALLIES ENEMIES NEUTRALS'),('PreAttackDelay','500'),('PreAttackType','PER_SHOT'),('DelayBetweenShots','7000'),('ClipSize','0'),('ClipReloadTime','0'),('ProjectileCollidesWith','STRUCTURES WALLS')))
yaz('WeaponReforged.ini','; Paladin: 155 mm obus. Kavisli ucus, surekli atis; Tomahawk\'tan (350) kisa menzil, dibine atamaz'+silah('NWPaladinHowitzer',('PrimaryDamage','60.0'),('PrimaryDamageRadius','10.0'),('SecondaryDamage','25.0'),('SecondaryDamageRadius','25.0'),
 ('ScatterRadius','10.0'),('ScatterRadiusVsInfantry','20.0'),('RadiusDamageAffects','ALLIES ENEMIES NEUTRALS NOT_SIMILAR'),('AttackRange','275.0'),('MinimumAttackRange','70.0'),('MinTargetPitch','-90'),('MaxTargetPitch','79'),
 ('DamageType','EXPLOSION'),('DeathType','EXPLODED'),('WeaponSpeed','250'),('MinWeaponSpeed','75'),('ScaleWeaponSpeed','Yes'),('WeaponRecoil','5'),('ProjectileObject','NukeCannonShell'),('ProjectileCollidesWith','STRUCTURES WALLS'),
 ('ProjectileDetonationFX','FX_FireBaseHowitzerExplosion'),('ProjectileDetonationOCL','OCL_ReforgedShellGroundCheck'),('FireFX','WeaponFX_GenericTankGunNoTracer'),('VeterancyFireFX','HEROIC WeaponFX_HeroicGenericTankGunNoTracer'),
 ('FireSound','StrategyCenter_ArtilleryRound'),('DelayBetweenShots','3500'),('ClipSize','0'),('ClipReloadTime','0'),('BallisticRange','275')))
yaz('WeaponReforged.ini','; Avenger: sekiz Stinger, yalniz ucak ve helikopter ile balistik fuzeler (Scud, Tomahawk). Yere atamaz'+silah('NWAvengerStinger',('PrimaryDamage','50.0'),('PrimaryDamageRadius','5.0'),('AttackRange','300.0'),('DamageType','EXPLOSION'),('DeathType','EXPLODED'),
 ('WeaponSpeed','750'),('ProjectileObject','PatriotMissile'),('ProjectileExhaust','MissileExhaust'),('VeterancyProjectileExhaust','HEROIC HeroicMissileExhaust'),('FireFX','FX_StingerMissileIgnition'),('FireSound','StingerMissileWeapon'),
 ('ProjectileDetonationFX','WeaponFX_StingerMissileDetonation'),('RadiusDamageAffects','ALLIES ENEMIES NEUTRALS'),('DelayBetweenShots','300'),('ClipSize','8'),('ClipReloadTime','2000'),('AutoReloadsClip','Yes'),('AutoReloadWhenIdle','2100'),('ShowsAmmoPips','Yes'),
 ('AntiAirborneVehicle','Yes'),('AntiAirborneInfantry','No'),('AntiGround','No'),('AntiBallisticMissile','Yes'),('ProjectileCollidesWith','STRUCTURES')))

# ==== GLA Gizlilik: BMP-1 =========================================================================
# Can: Scorpion'un (Reforged v6: 455) %25 altinda; fiyat, sure, hiz, zirh ve gelistirmeler Scorpion'unki. Roket gelistirmesi raydaki fuzeyi, hurda topu guclendirir.
HAFIF_CAN=341
HAFIF_SILAH=''.join('  WeaponSet\n    Conditions = '+k+'\n    Weapon     = PRIMARY '+t+'\n    Weapon     = SECONDARY '+f+'\n  End\n' for k,t,f in (('None','NWBmpGun','None'),('PLAYER_UPGRADE','NWBmpGun','ScorpionMissileWeapon'),
 ('CRATEUPGRADE_ONE','NWBmpGunPlusOne','None'),('CRATEUPGRADE_ONE PLAYER_UPGRADE','NWBmpGunPlusOne','ScorpionMissileWeapon'),('CRATEUPGRADE_TWO','NWBmpGunPlusOne','None'),('CRATEUPGRADE_TWO PLAYER_UPGRADE','NWBmpGunPlusOne','ScorpionMissileWeaponPlusTwo')))
HAFIF_CIZ=lambda s:s.replace('        WeaponLaunchBone  = PRIMARY TurretMS\n','        WeaponLaunchBone  = PRIMARY TurretMS\n        HideSubObject     = Fuze01\n').replace('      TrackMarks ',''.join('      ConditionState = WEAPONSET_PLAYER_UPGRADE'+h+'\n        Model            = NWBmp'+d+'\n        ShowSubObject    = Fuze01\n        WeaponFireFXBone = SECONDARY WeaponA\n        WeaponLaunchBone = SECONDARY WeaponA\n      End\n' for h,d in (('',''),(' REALLYDAMAGED','_D'),(' RUBBLE','_D')))+'      TrackMarks ',1)
KAMEO=lambda *a:''.join(f'  UpgradeCameo{i}       = {(list(a)+["None"]*5)[i-1]}\n' for i in range(1,6))
yaz('TalentsReforged.ini','''
; ---- GLA Gizlilik: BMP-1. Dogustan gizliligi YOK; GPS Karistirici diger araclar gibi gizler (Default/Object.ini) ----
ObjectReskin Slth_GLATankBMP1 Slth_GLATankScorpion
End

Object Slth_GLATankBMP1
'''+resim('NWBmp')+alan(DisplayName='OBJECT:NWBmp',BuildCost=600,BuildTime='7.0')+KAMEO('Upgrade_GLAScorpionRocket','Upgrade_GLAAPRockets','Upgrade_GLAToxinShells','Upgrade_GLAJunkRepair')+(kutu('NWBmp') if MODEL else '')+''''''+HAFIF_SILAH+'''  UnitSpecificSounds
    VoiceCreate    = NoSound
    TurretMoveLoop = TurretMoveLoop
    VoiceEnter     = ScorpionTankVoiceMove
  End
'''+govde('ModuleTag_02',HAFIF_CAN)+(HAFIF_CIZ(ciz('NWBmp','ModuleTag_01_Reforged',yunus='TurretEL'))+olum('NWBmp',('ModuleTag_ReforgedTankToss','ModuleTag_06_Reforged','ModuleTag_ReforgedTankBlast'),'ModuleTag_11') if MODEL else '')
+canart(None,'Upgrade_StealthTalent7B',68,'ModuleTag_StealthTalent7B_Unite')+kaldir('ModuleTag_APRocketParts','ModuleTag_ToxinShellParts')+(kaldir('ModuleTag_JunkRepairParts') if MODEL else '')+'End')

# ==== Cin Piyade: Type 86 =========================================================================
yaz('TalentsReforged.ini','''
; ---- Cin Piyade: Type 86. Bes asker tasir, iceriden ates edilmez ----
ObjectReskin Infa_ChinaTankType86 ChinaTankBattleMaster
End

Object Infa_ChinaTankType86
'''+resim('NWType86')+alan(DisplayName='OBJECT:NWType86',Side='ChinaInfantryGeneral',BuildCost=800,BuildTime='11.0',CommandSet='NWType86CommandSet',KindOf='+TRANSPORT')+KAMEO()+(kutu('NWType86') if MODEL else '')+'''  Prerequisites
    Object = Infa_ChinaWarFactory
  End
  WeaponSet
    Conditions = None
    Weapon     = PRIMARY NWType86Gun
  End
  ArmorSet
    Conditions = None
    Armor      = HumveeArmor
    DamageFX   = TankDamageFX
  End
  SoundEnter = HumveeEnter
  SoundExit  = HumveeExit
  UnitSpecificSounds
    VoiceCreate     = NoSound
    TurretMoveStart = NoSound
    TurretMoveLoop  = TurretMoveLoop
    VoiceCrush      = BattleMasterTankVoiceCrush
    VoiceEnter      = BattleMasterTankVoiceMove
    VoiceUnload     = BattleMasterTankVoiceMove
  End
'''+govde('ModuleTag_02',320)+(ciz('NWType86','ModuleTag_01_Reforged',yunus='TurretEL')+olum('NWType86',('ModuleTag_12_Reforged','ModuleTag_ReforgedTankBurn','ModuleTag_ReforgedTankBlast'),'ModuleTag_10') if MODEL else '')
+'''  RemoveModule ModuleTag_03_Reforged
  AddModule
    Behavior = TransportAIUpdate ModuleTag_03_Unite
      Turret
        TurretTurnRate        = 100
        TurretPitchRate       = 120
        AllowsPitch           = Yes
        ControlledWeaponSlots = PRIMARY
      End
      AutoAcquireEnemiesWhenIdle = Yes
    End
    Locomotor = SET_NORMAL ScorpionLocomotor
  End
  AddModule
    Behavior = TransportContain ModuleTag_Tasima_Unite
      Slots                 = 5
      DamagePercentToUnits  = 10%
      AllowInsideKindOf     = INFANTRY
      ExitDelay             = 250
      NumberOfExitPaths     = 1
      GoAggressiveOnExit    = Yes
      ScatterNearbyOnExit   = No
      PassengersAllowedToFire = No
    End
  End
'''+canart(None,'Upgrade_InfantryTalent8B',80,'ModuleTag_InfantryTalent8B_Unite')
+kaldir('ModuleTag_04','ModuleTag_06','ModuleTag_07','ModuleVet_01','ModuleTag_UraniumParts','ModuleTag_NuclearTankParts','ModuleTag_ChinaTalent7A')+'End')

# ==== Cin Tank: Troop Crawler =====================================================================
yaz('TalentsReforged.ini','''
; ---- Cin Tank: Troop Crawler. Kapasite 8 -> 5, can 240 -> 400 (BattleMaster kadar), fiyat 1400 -> 1200 ----
Object Tank_ChinaVehicleTroopCrawler
'''+alan(BuildCost=1200)+govde('ModuleTag_02',400)+'''  ReplaceModule ModuleTag_06
    Behavior = TransportContain ModuleTag_06_Unite
      Slots                = 5
      InitialPayload       = Tank_ChinaInfantryRedguard 5
      ScatterNearbyOnExit  = No
      HealthRegen%PerSec   = 10
      DamagePercentToUnits = 10%
      AllowInsideKindOf    = INFANTRY
      ExitDelay            = 250
      NumberOfExitPaths    = 3
      GoAggressiveOnExit   = Yes
    End
  End
End''')

# ==== ABD Lazer: Railgun Carrier ==================================================================
yaz('TalentsReforged.ini','''
; ---- ABD Lazer: Railgun Carrier. Uzun menzilli, yavas atisli, tek hedefe ----
ObjectReskin NWRailgunLaserBeam Lazr_PaladinLaserBeam
End

Object NWRailgunLaserBeam
  ReplaceModule ModuleTag_01
    Draw = W3DLaserDraw ModuleTag_01_Unite
      Texture             = EXLaser.tga
      NumBeams            = 4
      InnerBeamWidth      = 1.2
      InnerColor          = R:235 G:245 B:255 A:250
      OuterBeamWidth      = 6.0
      OuterColor          = R:40 G:90 B:220 A:120
      Tile                = No
      ScrollRate          = 0
      Segments            = 1
      SegmentOverlapRatio = 0
    End
  End
  ReplaceModule ModuleTag_03
    Behavior = LifetimeUpdate ModuleTag_03_Unite
      MinLifetime = 260
      MaxLifetime = 260
    End
  End
End

ObjectReskin Lazr_AmericaVehicleRailgun Lazr_AmericaVehicleTomahawk
End

Object Lazr_AmericaVehicleRailgun
'''+resim('NWRailgun')+alan(DisplayName='OBJECT:NWRailgun',BuildCost=1500,BuildTime='20.0',ShroudClearingRange=340,KindOf='+ATTACK_NEEDS_LINE_OF_SIGHT',CommandSet='NWRailgunCommandSet')+(kutu('NWRailgun') if MODEL else '')+'''  WeaponSet
    Conditions = None
    Weapon     = PRIMARY NWRailgunWeapon
  End
  ArmorSet
    Conditions = None
    Armor      = HumveeArmor
    DamageFX   = TankDamageFX
  End
  VoiceSelect = CrusaderTankVoiceSelect
  VoiceMove   = CrusaderTankVoiceMove
  VoiceGuard  = CrusaderTankVoiceMove
  VoiceAttack = CrusaderTankVoiceAttack
  UnitSpecificSounds
    VoiceCreate     = NoSound
    TurretMoveStart = NoSound
    TurretMoveLoop  = TurretMoveLoopLoud
    SoundEject      = PilotSoundEject
    VoiceEject      = PilotVoiceEject
    VoiceCrush      = CrusaderTankVoiceCrush
    VoiceEnter      = CrusaderTankVoiceMove
  End
'''+govde('ModuleTag_02',240)+(ciz('NWRailgun','ModuleTag_01',yunus='TurretEL')+olum_tek('NWRailgun','ModuleTag_05')+'''  ReplaceModule ModuleTag_12
    Behavior = CreateObjectDie ModuleTag_12_Unite
      DeathTypes   = NONE +CRUSHED +SPLATTED
      CreationList = OCL_NWRailgunCrushed
    End
  End
'''+kaldir('ModuleTag_TrainingParts') if MODEL else '')+'''  ReplaceModule ModuleTag_03
    Behavior = AIUpdateInterface ModuleTag_03_Unite
      Turret
        TurretTurnRate        = 45
        TurretPitchRate       = 45
        AllowsPitch           = Yes
        MinPhysicalPitch      = -10
        ControlledWeaponSlots = PRIMARY
      End
      AutoAcquireEnemiesWhenIdle = Yes
    End
    Locomotor = SET_NORMAL TomahawkLocomotor
  End
End''')

# ==== Paladin: M109 sinifi obus ===================================================================
def paladin(o,bedel,ana):
    s=f'\nObject {o}\n'+resim('NWPaladin')+alan(BuildCost=bedel,BuildTime='14.0',VisionRange=180,ShroudClearingRange=300,KindOf='-ATTACK_NEEDS_LINE_OF_SIGHT +DONT_AUTO_CRUSH_INFANTRY')+(kutu('NWPaladin') if MODEL else '')
    s+=f'''  WeaponSet
    Conditions = None
    Weapon     = PRIMARY NWPaladinHowitzer
  End
'''+govde('ModuleTag_02',320)+canart('ModuleTag_18','Upgrade_AmericaCompositeArmor',64)
    if ana:s+=canart('ModuleTag_USATalent7A','Upgrade_USATalent7A',64)+'''  ReplaceModule ModuleTag_USATalent10B
    Behavior = AutoHealBehavior ModuleTag_USATalent10B_Unite
      TriggeredBy       = Upgrade_USATalent10B
      HealingAmount     = 3
      HealingDelay      = 1000
      StartHealingDelay = 5000
    End
  End
'''
    if MODEL:s+=ciz('NWPaladin','ModuleTag_01_Reforged',yunus='TurretEL')+olum('NWPaladin',('ModuleTag_05_Reforged','ModuleTag_06_Reforged','ModuleTag_ReforgedTankBlast'),'ModuleTag_14')+kaldir('ModuleTag_ArmorPlates','ModuleTag_TrainingParts')
    return s+'''  ReplaceModule ModuleTag_03_Reforged
    Behavior = AIUpdateInterface ModuleTag_03_Unite
      Turret
        TurretTurnRate        = 70
        TurretPitchRate       = 60
        AllowsPitch           = Yes
        FirePitch             = 40
        ControlledWeaponSlots = PRIMARY
      End
      AutoAcquireEnemiesWhenIdle = No NotWhileAttacking
    End
    Locomotor = SET_NORMAL CrusaderLocomotor
  End
'''+kaldir('ModuleTag_07_Missiles','ModuleTag_07_Infantry')+'End\n'
yaz('TalentsReforged.ini','; ---- Paladin: tank -> kundagi motorlu obus; fuze dusuren ve piyade yakan lazerler kalkti. Yildiz kilidi durur ----\n; Dugmesi yalniz ABD ve Boss\'ta; Lazer ve Super Silah nesneleri tanimli ama uretilmez, tutarli olsun diye donustu'
 +paladin('AmericaTankPaladin',1000,1)+paladin('SupW_AmericaTankPaladin',1200,0)+paladin('Lazr_AmericaTankPaladin',1000,0)+paladin('Boss_TankPaladin',1000,0))

# ==== Avenger: Stinger ============================================================================
def avenger(o,cizim,can,parca):
    s=f'\nObject {o}\n'+resim('NWAvenger')+(kutu('NWAvenger') if MODEL else '')+f'''  VoiceAttack = AvengerVoiceAttack
  WeaponSet
    Conditions = None
    Weapon     = PRIMARY NWAvengerStinger
  End
'''+(govde('ModuleTag_02',can) if can else '')
    m='NWAvenger' if MODEL else 'AVHUMMER';d='NWAvenger_D' if MODEL else 'AVHUMMER_D'
    ku='Turret' if MODEL else 'TurretUp01';ag='WeaponA' if MODEL else 'WeaponB'
    dr=lambda b,x:f'''      {b}
        Model            = {x}
        Turret           = {ku}
'''+('        TurretPitch      = TurretEL\n' if MODEL else '        HideSubObject    = Turret MuzzleFX01\n        ShowSubObject    = TurretUp01 Housecolor03\n')+f'''        WeaponFireFXBone = PRIMARY {ag}
        WeaponLaunchBone = PRIMARY {ag}
      End
'''
    s+=f'  RemoveModule {cizim}\n  AddModule\n    Draw = W3DTruckDraw ModuleTag_01_Unite\n      OkToChangeModelColor = Yes\n'+dr('DefaultConditionState',m)+dr('ConditionState = REALLYDAMAGED',d)+dr('ConditionState = RUBBLE',d)+f'''      TrackMarks                = EXTireTrack.tga
      Dust                      = RocketBuggyDust
      DirtSpray                 = RocketBuggyDirtSpray
      PowerslideSpray           = RocketBuggyDirtPowerSlide
      LeftFrontTireBone         = Tire01
      RightFrontTireBone        = Tire02
      LeftRearTireBone          = Tire03
      RightRearTireBone         = Tire04
      TireRotationMultiplier    = 0.2
      PowerslideRotationAddition = 1.25
    End
  End
  ReplaceModule ModuleTag_03
    Behavior = AIUpdateInterface ModuleTag_03_Unite
      Turret
        TurretTurnRate        = 180
        TurretPitchRate       = 180
        AllowsPitch           = Yes
        NaturalTurretPitch    = 20
        ControlledWeaponSlots = PRIMARY
      End
      AutoAcquireEnemiesWhenIdle = Yes
      MoodAttackCheckRate        = 250
    End
    Locomotor = SET_NORMAL AvengerLocomotor
  End
'''
    if MODEL:s+=olum('NWAvenger',('ModuleTag_05','ModuleTag_06'),'ModuleTag_14')
    return s+kaldir('ModuleTag_Laser_One','ModuleTag_Laser_Two','ModuleTag_OverlordContain',*parca)+'End\n'
yaz('TalentsReforged.ini','; ---- Avenger: isaretleme, ucak ve fuze lazerleri yerine sekiz Stinger. ABD Lazer\'inki DEGISMEZ ----'
 +avenger('AmericaTankAvenger','ModuleTag_01',0,('ModuleTag_TrainingParts',))+''.join(avenger(o,'ModuleTag_01_Reforged',0,('ModuleTag_ArmorPlates','ModuleTag_TrainingParts')) for o in('AirF_AmericaTankAvenger','SupW_AmericaTankAvenger','Boss_TankAvenger')))
if MODEL:
    yaz('TalentsReforged.ini','; ---- Enkaz ----')
    for m in KUTU:enkaz(m)

# ==== dugmeler, kumeler ===========================================================================
R=lambda m,ea:m+'_B' if MODEL else ea
yaz('CommandSetReforged.ini',dugme('Slth_Command_ConstructGLATankBMP1','Slth_GLATankBMP1','NWBmp',R('NWBmp','SUScorpion'),'ConstructNWBmp')
+dugme('Infa_Command_ConstructChinaTankType86','Infa_ChinaTankType86','NWType86',R('NWType86','SNBattlemaster'),'ConstructNWType86')
+dugme('Lazr_Command_ConstructAmericaVehicleRailgun','Lazr_AmericaVehicleRailgun','NWRailgun',R('NWRailgun','SACTomahawk'),'ConstructNWRailgun')
+''.join(f'\nCommandButton {b}\n'+(f'  ButtonImage   = {i}_B\n' if MODEL and i else '')+(f'  DescriptLabel = CONTROLBAR:ToolTipConstruct{e}\n' if e else '')+'End\n' for b,i,e in
 (('Command_ConstructAmericaVehicleAvenger','NWAvenger','NWAvenger'),('AirF_Command_ConstructAmericaVehicleAvenger','NWAvenger','NWAvenger'),('SupW_Command_ConstructAmericaVehicleAvenger','NWAvenger','NWAvenger'),('Boss_Command_ConstructAmericaVehicleAvenger','NWAvenger','NWAvenger'),
  ('Tank_Command_ConstructChinaVehicleTroopCrawler',None,'NWTankCrawler'))+((('Command_ConstructAmericaVehiclePaladin','NWPaladin',None),('Boss_Command_ConstructAmericaVehiclePaladin','NWPaladin',None),('Command_PurchaseSciencePaladinTank','NWPaladin',None)) if MODEL else ()))
+kume('NWType86CommandSet',{**{i:'Command_TransportExit' for i in range(1,6)},9:'Command_Evacuate',11:'Command_AttackMove',13:'Command_Guard',14:'Command_Stop'})
+kume('NWRailgunCommandSet',{1:'Command_ConstructAmericaVehicleBattleDrone',2:'Command_ConstructAmericaVehicleScoutDrone',3:'Command_ConstructAmericaVehicleHellfireDrone',11:'Command_AttackMove',13:'Command_Guard',14:'Command_Stop'})
+kume('Slth_GLAArmsDealerCommandSet',{1:'Slth_Command_ConstructGLATankBMP1',2:'Slth_Command_ConstructGLAVehicleTechnical',3:'Slth_Command_ConstructGLAVehicleRadarVan',4:'Slth_Command_ConstructGLAVehicleQuadCannon',5:'Slth_Command_ConstructGLAVehicleToxinTruck',
 6:'Slth_Command_ConstructGLAVehicleRocketBuggy',8:'Slth_Command_ConstructGLAVehicleBombTruck',10:'Slth_Command_ConstructGLAVehicleBattleBus',11:'Slth_Command_ConstructGLAVehicleCombatBike',12:'Command_UpgradeGLACamoNetting',13:'Command_SetRallyPoint',14:'Command_Sell',15:'Command_ConstructGLAVehicleCombatBikeTerrorist'})
+''.join(kume('Infa_ChinaWarFactoryCommandSet'+u,{1:'Infa_Command_ConstructChinaTankType86',3:'Infa_Command_ConstructChinaVehicleTroopCrawler',4:'Infa_Command_ConstructChinaVehicleListeningOutpost',6:'Command_UpgradeChinaChainGuns',7:'Infa_Command_ConstructChinaTankDragon',
 8:'Command_UpgradeChinaBlackNapalm',9:'Infa_Command_ConstructChinaVehicleInfernoCannon',10:'Infa_Command_ConstructChinaVehicleNukeLauncher',11:'Infa_Command_ConstructChinaTankECM',12:m,13:'Command_SetRallyPoint',14:'Command_Sell'}) for u,m in(('','Command_UpgradeChinaMines'),('Upgrade','Command_UpgradeEMPMines')))
+kume('Lazr_AmericaWarFactoryCommandSet',{1:'Lazr_Command_ConstructAmericaTankCrusader',2:'Lazr_Command_ConstructAmericaVehicleRailgun',3:'Lazr_Command_ConstructAmericaVehicleHumvee',4:'Lazr_Command_ConstructAmericaVehicleMedic',6:'Lazr_Command_ConstructAmericaVehicleSentryDrone',
 7:'Lazr_Command_ConstructAmericaVehicleAvenger',8:'Lazr_Command_ConstructAmericaVehicleMicrowave',9:'Command_UpgradeAmericaSentryDroneGun',11:'Command_UpgradeAmericaTOWMissile',13:'Command_SetRallyPoint',14:'Command_Sell'}))
yaz('AIDataReforged.ini','''; Unite/general: bilgisayarin kusatma toplari (AIPlayer.cpp:6130). Paladin'in yildizi yoksa o takima top eklenmez; bu yuzden
; iki Tomahawk'a bir Paladin. Yeni tanklar listeye girmez: tarafa ozgu birimi motor kendisi one alir (ensureDoctrine).

AIData
  SideInfo America
    Artillery = AmericaVehicleTomahawk AmericaVehicleTomahawk AmericaTankPaladin
  End
  SideInfo AmericaLaserGeneral
    Artillery = Lazr_AmericaVehicleRailgun
  End
End''')
g=f'{CIK}/ini/MappedImages/HandCreated/NWGeneralGorsel.ini'
if MODEL:open(g,'w',newline='\n').write('; Unite/general: dugme ve portre resimleri; yalniz kendi modellerimizin goruntusu. Oran 5:4.\n'+''.join(f'''
MappedImage {m}_{h}
  Texture = {m}Resim.tga
  TextureWidth = 256
  TextureHeight = 256
  Coords = {c}
  Status = NONE
End
''' for m in KUTU for h,c in(('L','Left:0 Top:0 Right:200 Bottom:160'),('B','Left:0 Top:162 Right:100 Bottom:242'))))
elif os.path.exists(g):os.remove(g)
os.makedirs(f'{CIK}/general/ini-ek',exist_ok=True)
for d in F:open(f'{CIK}/general/ini-ek/{d}','w',newline='\n').write(F[d].rstrip()+'\n')
for d in os.listdir(f'{CIK}/general/ini-ek'):
    if d not in F:os.remove(f'{CIK}/general/ini-ek/{d}')
print({d:len(s) for d,s in F.items()})
