#!/usr/bin/env python3
"""NW/ordu ve NW/bilim/ordu altindaki INI ve metinlerin ureticisi: python uret_ini.py <NW>. Lisans: GPL-3.0-or-later.
Turkiye'nin tam ordusu; yerli/ katmanindan sonra eklenir. Model dosyasi yoksa yer tutucu model yazilir (YER)."""
import os,sys
NW=sys.argv[1];K=NW+'/ordu'
def yaz(p,s,kok=K):
    p=os.path.join(kok,p);os.makedirs(os.path.dirname(p),exist_ok=True);s=s.strip('\n')+'\n';s.encode('ascii') if p.endswith('.ini') else 0
    open(p,'w',newline='',encoding='utf-8').write(s)
VAR={f[:-4] for f in os.listdir(K+'/model')}
RES={f[:-9] for f in os.listdir(K+'/doku') if f.endswith('Resim.tga')}
YER={'NWM60T':'NWTank','NWCobra2':'NWMrap','NWAtak':'NWCobra','NWAkinci':'NWTB2','NWTayfun':'NWKasirga','NWTayfunFz':'NWRoket','NWTayfunUs':'NWArGe'}
def M(a):return a if a in VAR else YER.get(a)
# ==== degerler (tek yer) ==========================================================================
M60=dict(kr=600,sure=7,can=455)                       # GLA Scorpion ile ayni: fiyat, sure, can, hiz (ScorpionLocomotor), zirh (TankArmor); menzil Crusader (150)
KAR=dict(kr=300,sure=5,can=100)
KOM=dict(kr=1500,sure=20,can=200)
CO2=dict(kr=700,sure=9,can=270,sez=250)
AMB=dict(kr=600,sure=10,can=240)
ATK=dict(kr=1400,sure=18,can=210,top=6,fuze=60,klip=4,dol=15000)
TAY=dict(kr=5000,sure=60,can=4000,arac=300,hiz=30,sarj=300000,cikis=150000,yeni=60000,ic=1500,icr=60,dis=450,disr=200,sac=90)
# ==================================================================================================
O=[]                                                    # TalentsReforged parcalari
def obj(ad,govde,kaynak=None):O.append((f'ObjectReskin {ad} {kaynak}\nEnd\n\n' if kaynak else '')+f'Object {ad}\n{govde.strip(chr(10))}\nEnd\n')
def sil(*t):return ''.join(f'  RemoveModule {x if x.startswith("ModuleTag") or x.startswith("Module") else "ModuleTag_"+x}\n' for x in t)
def ekle(m):return '  AddModule\n'+m.strip('\n')+'\n  End\n'
def degis(tag,m):return f'  ReplaceModule {tag}\n'+m.strip('\n')+'\n  End\n'
def tazele(tag,m):return f'  RemoveModule {tag}\n  AddModule\n'+m.strip('\n')+'\n  End\n'      # modulun TURU degisiyorsa: ReplaceModule baska turu atlar (ThingTemplate.cpp parseReplaceModule)
def mod(tur,tag,**k):return f'    {tur} {tag}\n'+''.join(f'      {a} = {v}\n' for a,v in k.items())+'    End\n'
def can(tag,h,arac=True):return degis(tag,mod('Body = ActiveBody',f'{tag}_Ordu',MaxHealth=f'{h}.0',InitialHealth=f'{h}.0',**({'SubdualDamageCap':h*2,'SubdualDamageHealRate':500,'SubdualDamageHealAmount':50} if arac else {})))
def mhu(tag,up,n):return ekle(mod('Behavior = MaxHealthUpgrade',tag,TriggeredBy=up,AddMaxHealth=f'{n}.0',ChangeType='ADD_CURRENT_HEALTH_TOO'))
def bonus(tag,up):return ekle(mod('Behavior = WeaponBonusUpgrade',tag,TriggeredBy=up))
def xp(tag,up,n):return ekle(mod('Behavior = ExperienceScalarUpgrade',tag,TriggeredBy=up,AddXPScalar=n))
def kidem(tag,sci,sv):return ekle(mod('Behavior = VeterancyGainCreate',tag,StartingLevel=sv,ScienceRequired=sci))
def onar(tag,up,n):return ekle(mod('Behavior = AutoHealBehavior',tag,TriggeredBy=up,HealingAmount=n,HealingDelay=1000,StartHealingDelay=5000))
def indir(tag,up,kind,y):return ekle(mod('Behavior = CostModifierUpgrade',tag,TriggeredBy=up,EffectKindOf=kind,Percentage=f'-{y}%'))
def cameo(*u):return ''.join(f'  UpgradeCameo{i+1}       = {u[i] if i<len(u) else "None"}\n' for i in range(5))
def bas(ad,set_,resim=None,ea=None,**k):
    r=(f'  SelectPortrait      = {resim}_L\n  ButtonImage         = {resim}_B\n' if resim in RES else '')
    return r+f'  DisplayName         = OBJECT:{ad}\n  Side                = Turkiye\n'+(f'  CommandSet          = {set_}\n' if set_ else '')+''.join(f'  {a:<19} = {v}\n' for a,v in k.items())
def on(*p,bilim=None):return '  Prerequisites\n'+''.join(f'    Object = {x}\n' for x in p)+(f'    Science = {bilim}\n' if bilim else '')+'  End\n'
def geo(M_,m,h,kucuk='Yes'):return f'  Geometry            = BOX\n  GeometryIsSmall     = {kucuk}\n  GeometryMajorRadius = {M_}\n  GeometryMinorRadius = {m}\n  GeometryHeight      = {h}\n'
def ses(k,yarat=True):return f'  VoiceSelect         = {k}VoiceSelect\n  VoiceMove           = {k}VoiceMove\n  VoiceGuard          = {k}VoiceMove\n  VoiceAttack         = {k}VoiceAttack\n'
def tekerdraw(tag,m,teker,yr,ek='',durum='',son='',hasar=True):
    d=(m+'_D') if (m+'_D') in VAR or m in('NWKasirga','NWTank') else None
    return f'''    Draw = W3DTruckDraw {tag}
      OkToChangeModelColor = Yes
      DefaultConditionState
        Model = {m}
{ek}      End
'''+(f'''      ConditionState = REALLYDAMAGED
        Model = {d}
      End
      ConditionState = RUBBLE
        Model = {d}
      End
''' if d and hasar else '')+durum+f'''      TrackMarks                 = EXTireTrack.tga
      Dust                       = RocketBuggyDust
      DirtSpray                  = RocketBuggyDirtSpray
      PowerslideSpray            = RocketBuggyDirtPowerSlide
'''+''.join(f'      {a} = {b}\n' for a,b in teker)+f'''      TireRotationMultiplier     = {yr}
      PowerslideRotationAddition = 0
    End
'''
T4=[('LeftFrontTireBone','Tire01'),('RightFrontTireBone','Tire02'),('LeftRearTireBone','Tire03'),('RightRearTireBone','Tire04')]
T6=[('LeftFrontTireBone','Tire01'),('RightFrontTireBone','Tire02'),('MidLeftRearTireBone','Tire03'),('MidRightRearTireBone','Tire04'),('LeftRearTireBone','Tire05'),('RightRearTireBone','Tire06')]
U='Upgrade_Turkiye';C='SCIENCE_TurkiyeKart'
# kademeli gelistirmeler: kod adi, simge no, hedefler, kazanc alani, (3 kademe), bedel alani, (3 kademe). Degerler toplamdir, ust uste binmez.
BEDEL=((1500,30),(2000,45),(3000,60));ART=(5,10,15);EKS=(3,6,9)
URET=['TurkiyeInfantry'+x for x in('Rifleman','Karaok','Commando','Engineer')]+['TurkiyeVehicle'+x for x in('Dozer','SupplyTruck','MRAP','AirDefense','TankDestroyer','Firtina','Kasirga','Cobra','Ambulance','Atak')]+['TurkiyeTankMBT','TurkiyeJetTB2','TurkiyeJetKizilelma']
KD=[('AdvancedTargeting',['TurkiyeVehicleTankDestroyer'],'Range',1,'RateOfFire',-1),
('DomesticProduction',URET,'Cost',-1,'BuildTime',1),
('ReactiveArmor',['TurkiyeTankMBT','TurkiyeVehicleFirtina','TurkiyeVehicleTankDestroyer'],'Health',1,'Speed',-1),
('SmartMunitions',['TurkiyeJetTB2','TurkiyeJetKizilelma','TurkiyeVehicleAtak'],'Damage',1,'Cost',1),
('AirburstAmmo',['TurkiyeVehicleAirDefense'],'Damage',1,'Speed',-1),
('GuidedShell',['TurkiyeVehicleFirtina'],'Damage',1,'BuildTime',1),
('MineHull',['TurkiyeVehicleMRAP','TurkiyeVehicleCobra','TurkiyeVehicleAmbulance'],'Health',1,'Cost',1)]
OKUL=['TurkiyeInfantryRifleman','TurkiyeInfantryKaraok','TurkiyeInfantryCommando','TurkiyeTankMBT']+['TurkiyeVehicle'+x for x in('MRAP','AirDefense','TankDestroyer','Firtina','Kasirga','Atak')]+['TurkiyeJetTB2','TurkiyeJetKizilelma']
TEK=[('Countermeasures',45,KD[3][1],'Cost:9%'),('MilitaryAcademy',60,OKUL,'BuildTime:9%')]      # kademesiz: 3000 kredi, bedel %9
# ---------------------------------------------------------------- birimler
# M60T: NWTank'in yerine gecer (ayni nesne adi: betikler ve yetenekler bozulmaz)
m=M('NWM60T');h=m+'_D'
O.append('; ==== M60T: ana tank. Nesne adi TurkiyeTankMBT kalir; ad, resim, model, fiyat ve onkosul degisir ====\n')
obj('NWM60THulk',degis('ModuleTag_01',f'''    Draw = W3DModelDraw ModuleTag_01_Ordu
      DefaultConditionState
        Model         = {h}
        HideSubObject = TurretFX01
      End
    End'''),'DeadCrusaderHulk')
def olum(eski,yeni,p,sure,d,fx,ocl):return degis(eski,f'''    Behavior = SlowDeathBehavior {yeni}
      DeathTypes               = ALL -CRUSHED -SPLATTED
      ProbabilityModifier      = {p}
      DestructionDelay         = {sure}
      DestructionDelayVariance = {d}
{fx}      OCL                      = {ocl} OCL_NWM60TWreck
      FX                       = FINAL FX_GenericTankDeathExplosion
    End''')
obj('TurkiyeTankMBT',bas('TurkiyeM60T',None,'NWM60T',BuildCost=M60['kr'],BuildTime=f"{M60['sure']}.0")+cameo(U+'ReactiveArmor_L1',U+'MilitaryAcademy')+on('TurkiyeWarFactory')+geo(15.5,8.4,12.0)+'  WeaponSet\n    Conditions = None\n    Weapon     = PRIMARY NWM60TGun\n  End\n'+can('ModuleTag_02_Unite',M60['can'])+tazele('ModuleTag_03_Reforged','''    Behavior = AIUpdateInterface ModuleTag_03_Ordu
      Turret
        TurretTurnRate        = 180
        TurretPitchRate       = 120
        AllowsPitch           = Yes
        AimFromMuzzle         = Yes
        MinPhysicalPitch      = -15
        ControlledWeaponSlots = PRIMARY
      End
      AutoAcquireEnemiesWhenIdle = Yes
    End''')+'  Locomotor = SET_NORMAL ScorpionLocomotor\n'+degis('ModuleTag_01_Unite',f'''    Draw = W3DTankDraw ModuleTag_01_Ordu
      OkToChangeModelColor = Yes
      DefaultConditionState
        Model             = {m}
        Turret            = Turret
        WeaponFireFXBone  = PRIMARY TurretMS
        WeaponRecoilBone  = PRIMARY Barrel
        WeaponMuzzleFlash = PRIMARY TurretFX
        WeaponLaunchBone  = PRIMARY TurretMS
      End
      ConditionState = REALLYDAMAGED
        Model = {h}
      End
      ConditionState = RUBBLE
        Model = {h}
      End
      TrackMarks              = EXTnkTrack.tga
      TreadAnimationRate      = 2.0
      TreadDriveSpeedFraction = 0.3
      TreadPivotSpeedFraction = 0.6
    End''')+olum('ModuleTag_10_Unite','ModuleTag_10_Ordu',20,200,100,'      FX                       = INITIAL FX_GenericTankDeathEffect\n      OCL                      = INITIAL OCL_ReforgedTankWreckFire\n','MIDPOINT')
+olum('ModuleTag_11_Unite','ModuleTag_11_Ordu',20,6000,1000,'      FX                       = INITIAL FX_CrusaderCatchFire\n      OCL                      = INITIAL OCL_ReforgedTankWreckFire\n','FINAL')
+olum('ModuleTag_NWTankBlast','ModuleTag_NWM60TBlast',60,100,50,'      OCL                      = FINAL OCL_ReforgedTankWreckFire\n','MIDPOINT')
+degis('ModuleTag_15_Unite',mod('Behavior = CreateObjectDie','ModuleTag_15_Ordu',DeathTypes='NONE +CRUSHED +SPLATTED',CreationList='OCL_NWM60TCrushed'))
+xp('ModuleTag_NWOkul',U+'MilitaryAcademy',0.3)+kidem('ModuleTag_NWEgitim','SCIENCE_TurkiyeTankEgitimi','VETERAN')
+mhu('ModuleTag_NWKart7A','Upgrade_TurkiyeKart7A',91)+kidem('ModuleTag_NWKart10A',C+'10A','ELITE')+xp('ModuleTag_NWKart6B','Upgrade_TurkiyeKart6B',0.5)+onar('ModuleTag_NWKart10B','Upgrade_TurkiyeKart10B',5))

O.append('; ==== Karaok Gunner: tanksavar piyade; Kisla, onkosul yok ====\n')
obj('TurkiyeInfantryKaraok',bas('TurkiyeInfantryKaraok','TurkiyeInfantryKaraokCommandSet',BuildCost=KAR['kr'],BuildTime=f"{KAR['sure']}.0")+cameo(U+'MilitaryAcademy')+on('TurkiyeBarracks')
+sil('Armor01','03','TrainingParts','ChemSuitParts','AmericaTalent6B','USATalent7B')+xp('ModuleTag_NWOkul',U+'MilitaryAcademy',0.3)+xp('ModuleTag_NWKart6B','Upgrade_TurkiyeKart6B',0.5)+mhu('ModuleTag_NWKart9A','Upgrade_TurkiyeKart9A',25),'AmericaInfantryMissileDefender')
O.append('; ==== Maroon Beret: kahraman (kisi adi yok); gizlenir, tirmanir, patlayici kurar. Sesler Pathfinder: Burton replikleri kendi adini soyler ====\n')
obj('TurkiyeInfantryCommando',bas('TurkiyeInfantryCommando','TurkiyeInfantryCommandoCommandSet',BuildCost=KOM['kr'],BuildTime=f"{KOM['sure']}.0")+cameo(U+'MilitaryAcademy')+on('TurkiyeBarracks','TurkiyeDefenseIndustry')
+ses('Pathfinder')+'''  VoiceFear           = PathfinderVoiceFear
  UnitSpecificSounds
    VoiceMelee        = PathfinderVoiceAttack
    VoiceCreate       = PathfinderVoiceCreate
    VoiceGarrison     = PathfinderVoiceGarrison
    VoiceEnter        = PathfinderVoiceMove
    VoiceEnterHostile = PathfinderVoiceMove
    VoiceGetHealed    = PathfinderVoiceMove
  End
'''+sil('Armor01','12','TrainingParts','ChemSuitParts','AmericaTalent6B')+degis('ModuleTag_07',mod('Behavior = StealthUpdate','ModuleTag_07_Ordu',StealthDelay=2000,StealthForbiddenConditions='FIRING_PRIMARY',HintDetectableConditions='IS_FIRING_WEAPON',FriendlyOpacityMin='50.0%',FriendlyOpacityMax='100.0%',InnateStealth='Yes',OrderIdleEnemiesToAttackMeUponReveal='Yes'))
+degis('ModuleTag_08',mod('Behavior = SpecialAbility','ModuleTag_08_Ordu',SpecialPowerTemplate='SpecialAbilityColonelBurtonRemoteCharges',UpdateModuleStartsAttack='Yes',InitiateSound='PathfinderVoiceMove'))
+degis('ModuleTag_10',mod('Behavior = SpecialAbility','ModuleTag_10_Ordu',SpecialPowerTemplate='SpecialAbilityColonelBurtonTimedCharges',UpdateModuleStartsAttack='Yes',InitiateSound='PathfinderVoiceMove'))
+xp('ModuleTag_NWOkul',U+'MilitaryAcademy',0.3)+xp('ModuleTag_NWKart6B','Upgrade_TurkiyeKart6B',0.5),'AmericaInfantryColonelBurton')

O.append('; ==== Cobra II: kesif araci; genis gorus, gizli birimi uzaktan gorur, makineli tufek. Asker tasimaz, gizlenmez ====\n')
m=M('NWCobra2')
obj('TurkiyeVehicleCobra',bas('TurkiyeVehicleCobra','TurkiyeVehicleCombatCommandSet','NWCobra2',KindOf='-CANNOT_RETALIATE -TRANSPORT +ATTACK_NEEDS_LINE_OF_SIGHT',BuildCost=CO2['kr'],BuildTime=f"{CO2['sure']}.0")+cameo(U+'MineHull_L1')+on('TurkiyeWarFactory')
+geo(14.0,6.5,13.0)+'''  WeaponSet
    Conditions = None
    Weapon     = PRIMARY HumveeGun
  End
  ArmorSet
    Conditions = None
    Armor      = HumveeArmor
    DamageFX   = TruckDamageFX
  End
'''+ses('Humvee')+'  SoundMoveStart      = HumveeMoveStart\n  SoundMoveStartDamaged = HumveeMoveStart\n'+degis('ModuleTag_01',tekerdraw('ModuleTag_01_Ordu',m,T4,0.286,'''        Turret            = Turret
        ShowSubObject     = Turret
        HideSubObject     = TurretUp01 Housecolor03 MuzzleFXUp01
        WeaponFireFXBone  = PRIMARY Muzzle
        WeaponMuzzleFlash = PRIMARY MuzzleFX
''' if m=='NWMrap' else '''        Turret            = Turret
        WeaponFireFXBone  = PRIMARY Muzzle
        WeaponMuzzleFlash = PRIMARY MuzzleFX
'''))+sil('33','04','06')+can('ModuleTag_02',CO2['can'])+degis('ModuleTag_03',mod('Behavior = StealthDetectorUpdate','ModuleTag_03_Ordu',DetectionRate=900,DetectionRange=CO2['sez']))
+tazele('ModuleTag_99','''    Behavior = AIUpdateInterface ModuleTag_99_Ordu
      Turret
        TurretTurnRate        = 180
        RecenterTime          = 5000
        ControlledWeaponSlots = PRIMARY
      End
      AutoAcquireEnemiesWhenIdle = Yes
      MoodAttackCheckRate        = 250
    End
    Locomotor = SET_NORMAL HumveeLocomotor''')+degis('ModuleTag_07','''    Behavior = SlowDeathBehavior ModuleTag_07_Ordu
      DeathTypes          = ALL -CRUSHED -SPLATTED
      ProbabilityModifier = 25
      DestructionDelay    = 1
      OCL                 = INITIAL OCL_InitialHumveeDebris
      FX                  = FINAL FX_BattleMasterExplosionOneFinal
      OCL                 = FINAL OCL_FinalHumveeDebris
    End''')+onar('ModuleTag_NWKart10B','Upgrade_TurkiyeKart10B',3),'ChinaVehicleListeningOutpost')

O.append('; ==== Field Ambulance: piyadeyi ve araclari onarir, zehir temizler; EA modeli (yer tutucu) ====\n')
m='NWAmbulans' if 'NWAmbulans' in VAR else None
obj('TurkiyeVehicleAmbulance',bas('TurkiyeVehicleAmbulance','TurkiyeVehicleAmbulanceCommandSet','NWAmbulans',BuildCost=AMB['kr'],BuildTime=f"{AMB['sure']}.0")+cameo(U+'MineHull_L1')+on('TurkiyeWarFactory')
+(degis('ModuleTag_01',tekerdraw('ModuleTag_01_Ordu',m,T4,0.286,'''        Turret            = Turret
        WeaponFireFXBone  = PRIMARY Muzzle
        WeaponLaunchBone  = PRIMARY Muzzle
''')) if m else '')+sil('09','10','19','11','17','TrainingParts','AmericaTalent6B','USATalent10B')+onar('ModuleTag_NWKart10B','Upgrade_TurkiyeKart10B',2),'AmericaVehicleMedic')

O.append('; ==== T129 ATAK: 20 mm top ve 4 tanksavar fuzesi ====\n')
m=M('NWAtak');P=m+'_P'
obj('NWAtakRubbleHull',degis('ModuleTag_01',f'''    Draw = W3DModelDraw ModuleTag_01_Ordu
      DefaultConditionState
        Model = {m}_D
      End
    End'''),'ComancheRubbleHull')
if m=='NWAtak':obj('NWAtakBlades','  DisplayName = OBJECT:TurkiyeVehicleAtak\n'+degis('ModuleTag_01','''    Draw = W3DModelDraw ModuleTag_01_Ordu
      DefaultConditionState
        Model         = NWAtak_P
        Animation     = NWAtak_P.NWAtak_P
        AnimationMode = LOOP
      End
    End'''),'ComancheBlades')
obj('TurkiyeVehicleAtak',bas('TurkiyeVehicleAtak','TurkiyeVehicleCombatCommandSet','NWAtak',BuildCost=ATK['kr'],BuildTime=f"{ATK['sure']}.0")+cameo(U+'SmartMunitions_L1',U+'Countermeasures',U+'MilitaryAcademy')+on('TurkiyeAirfield')+geo(20.0,3.0,16.0,'No')
+'''  WeaponSet
    Conditions        = None
    Weapon            = PRIMARY NWAtakCannonWeapon
    PreferredAgainst  = PRIMARY INFANTRY
    AutoChooseSources = PRIMARY FROM_PLAYER FROM_SCRIPT FROM_AI
    Weapon            = SECONDARY NWAtakMissileWeapon
    PreferredAgainst  = SECONDARY VEHICLE STRUCTURE
    AutoChooseSources = SECONDARY FROM_PLAYER FROM_SCRIPT FROM_AI
  End
'''+degis('ModuleTag_01',f'''    Draw = W3DModelDraw ModuleTag_01_Ordu
      OkToChangeModelColor = Yes
{'      ProjectileBoneFeedbackEnabledSlots = SECONDARY'+chr(10) if m=='NWCobra' else ''}      DefaultConditionState
        Model             = {m}
        Animation         = {m}.{m}
        AnimationMode     = LOOP
        Turret            = Turret
{"        HideSubObject     = MissileUpgrade"+chr(10) if m=="NWCobra" else ""}        WeaponFireFXBone  = PRIMARY Muzzle
        WeaponMuzzleFlash = PRIMARY TurretFX
        WeaponFireFXBone  = SECONDARY WeaponA
        WeaponLaunchBone  = SECONDARY WeaponA
      End
'''+''.join(f'''      ConditionState = {d}
        Model             = {m}_D
        Animation         = {m}_D.{m}_D
        AnimationMode     = LOOP
      End
''' for d in('REALLYDAMAGED','RUBBLE','RUBBLE SPECIAL_DAMAGED'))+'    End')+can('ModuleTag_04',ATK['can'],False)
+degis('ModuleTag_08',f'''    Behavior = HelicopterSlowDeathBehavior ModuleTag_08_Ordu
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
      BladeObjectName                = {'NWAtakBlades' if m=='NWAtak' else 'NWCobraBlades'}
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
      FinalRubbleObject              = NWAtakRubbleHull
    End''')+sil('02','03','Armor01','10','TrainingParts','CountermeasureParts','AmericaTalent6B','USATalent8B','USATalent8B_Heal')+'@KT4000@'+xp('ModuleTag_NWOkul',U+'MilitaryAcademy',0.3)
+xp('ModuleTag_NWKart6B','Upgrade_TurkiyeKart6B',0.5)+mhu('ModuleTag_NWKart8B','Upgrade_TurkiyeKart8B',42),'AmericaVehicleComanche')
def karsi(dol):return ekle(mod('Behavior = CountermeasuresBehavior','ModuleTag_NWKarsiTedbir',TriggeredBy=U+'Countermeasures',FlareTemplateName='CountermeasureFlare',FlareBoneBaseName='Flare',VolleySize=2,VolleyArcAngle='60.0',VolleyVelocityFactor='2.0',DelayBetweenVolleys=1000,NumberOfVolleys=3,ReloadTime=dol,EvasionRate='30%',ReactionLaunchLatency=0,MissileDecoyDelay=200))+ekle(mod('Behavior = ArmorUpgrade','ModuleTag_NWKarsiZirh',TriggeredBy=U+'Countermeasures'))
O[-1]=O[-1].replace('@KT4000@',karsi(4000))

O.append('; ==== var olan birimlere yukseltme ve kart baglari ====\n')
sg=lambda ad,a,b:(f'  SelectPortrait      = {a}_L\n  ButtonImage         = {a}_B\n' if a in RES else '')+f'  DisplayName         = OBJECT:{b}\n'
okul=xp('ModuleTag_NWOkul',U+'MilitaryAcademy',0.3)+xp('ModuleTag_NWKart6B','Upgrade_TurkiyeKart6B',0.5)
k10=lambda n:onar('ModuleTag_NWKart10B','Upgrade_TurkiyeKart10B',n)
def govdem(ad,m,kemik):return ''
if 'NWKorkut' in VAR:kork=tazele('ModuleTag_01','''    Draw = W3DTankDraw ModuleTag_01_Ordu
      OkToChangeModelColor = Yes
      DefaultConditionState
        Model             = NWKorkut
        Turret            = Turret
        TurretPitch       = TurretEL
        WeaponFireFXBone  = PRIMARY Muzzle
        WeaponMuzzleFlash = PRIMARY MuzzleFX
        WeaponFireFXBone  = SECONDARY Muzzle
        WeaponMuzzleFlash = SECONDARY MuzzleFX
      End
      TrackMarks              = EXTnkTrack.tga
      TreadAnimationRate      = 2.0
      TreadDriveSpeedFraction = 0.3
      TreadPivotSpeedFraction = 0.6
    End''')+geo(14.0,7.8,14.0)
else:kork=''
if 'NWKaplan' in VAR:kapl=tazele('ModuleTag_01','''    Draw = W3DTankDraw ModuleTag_01_Ordu
      OkToChangeModelColor = Yes
      DefaultConditionState
        Model            = NWKaplan
        Turret           = Turret
        WeaponFireFXBone = PRIMARY WeaponA
        WeaponLaunchBone = PRIMARY WeaponA
      End
      TrackMarks              = EXTnkTrack.tga
      TreadAnimationRate      = 2.0
      TreadDriveSpeedFraction = 0.3
      TreadPivotSpeedFraction = 0.6
    End''')+geo(13.0,7.4,12.0)
else:kapl=''
obj('TurkiyeVehicleAirDefense',sg(0,'NWKorkut','TurkiyeKorkut')+cameo(U+'AirburstAmmo_L1',U+'MilitaryAcademy')+kork+sil('22','ChainGunParts','ChinaTalent7B')+okul+mhu('ModuleTag_NWKart7B','Upgrade_TurkiyeKart7B',75)+k10(3))
obj('TurkiyeVehicleTankDestroyer',sg(0,'NWKaplan','TurkiyeKaplan')+cameo(U+'AdvancedTargeting_L1',U+'ReactiveArmor_L1',U+'MilitaryAcademy')+kapl+sil('08','APRocketParts','JunkRepairParts','GLATalent7A')+okul+mhu('ModuleTag_NWKart7B','Upgrade_TurkiyeKart7B',60)+k10(3))
obj('TurkiyeVehicleMRAP',sg(0,'','TurkiyeKirpi')+cameo(U+'MineHull_L1',U+'MilitaryAcademy')+sil('06','07','14','08','09','10','TrainingParts','AmericaTalent6B','USATalent10B')+okul+k10(3))
obj('TurkiyeVehicleFirtina',cameo(U+'GuidedShell_L1',U+'ReactiveArmor_L1',U+'MilitaryAcademy')+okul+kidem('ModuleTag_NWEgitim','SCIENCE_TurkiyeTopcuEgitimi','VETERAN')+mhu('ModuleTag_NWKart9B','Upgrade_TurkiyeKart9B',65)+k10(3))
obj('TurkiyeVehicleKasirga',cameo(U+'MilitaryAcademy')+okul+kidem('ModuleTag_NWEgitim','SCIENCE_TurkiyeTopcuEgitimi','VETERAN')+mhu('ModuleTag_NWKart9B','Upgrade_TurkiyeKart9B',45)+k10(2))
obj('TurkiyeJetTB2',cameo(U+'SmartMunitions_L1',U+'Countermeasures',U+'MilitaryAcademy')+karsi(0)+okul+mhu('ModuleTag_NWKart8B','Upgrade_TurkiyeKart8B',20))
obj('TurkiyeJetKizilelma',cameo(U+'SmartMunitions_L1',U+'Countermeasures',U+'MilitaryAcademy')+karsi(0)+okul)
obj('TurkiyeInfantryRifleman',cameo('Upgrade_InfantryCaptureBuilding',U+'InfantryRifle',U+'MilitaryAcademy')+okul+mhu('ModuleTag_NWKart9A','Upgrade_TurkiyeKart9A',45))
for a in('TurkiyeAntiTankEmplacement','TurkiyeLowAltitudeTower'):obj(a,mhu('ModuleTag_NWKart8A','Upgrade_TurkiyeKart8A',250))
obj('TurkiyeVehicleDozer',indir('ModuleTag_NWKart6A','Upgrade_TurkiyeKart6A','VEHICLE',15))
guc=lambda tag,sp,ocl,loc,ust='':ekle(f'''    Behavior = OCLSpecialPower {tag}
      SpecialPowerTemplate = {sp}
{ust}      OCL                  = {ocl}
{f"      CreateLocation       = {loc}{chr(10)}" if loc else ""}    End''')
uc=lambda s,o:''.join(f'      UpgradeOCL           = {s}{i} {o}{i}\n' for i in(3,2))
obj('TurkiyeCommandCenter',indir('ModuleTag_NWKart6A','Upgrade_TurkiyeKart6A','VEHICLE',15)+guc('ModuleTag_NWTopcuAtesi','SuperweaponTurkiyeTopcuAtesi','SUPERWEAPON_ArtilleryBarrage1','CREATE_AT_EDGE_NEAR_SOURCE',uc('SCIENCE_TurkiyeTopcuAtesi','SUPERWEAPON_ArtilleryBarrage'))
+guc('ModuleTag_NWHavaIndirme','SuperweaponTurkiyeHavaIndirme','SUPERWEAPON_NWHavaIndirme1','CREATE_AT_EDGE_NEAR_SOURCE',uc('SCIENCE_TurkiyeHavaIndirme','SUPERWEAPON_NWHavaIndirme'))
+guc('ModuleTag_NWElektronikHarp','SuperweaponTurkiyeElektronikHarp','SUPERWEAPON_EMPPulse','CREATE_AT_EDGE_NEAR_SOURCE')+guc('ModuleTag_NWAkinci','SuperweaponTurkiyeAkinci','SUPERWEAPON_NWAkinci','CREATE_AT_EDGE_NEAR_SOURCE'))
for a in('TurkiyeWarFactory','TurkiyeAirfield'):obj(a,indir('ModuleTag_NWKart6A','Upgrade_TurkiyeKart6A','VEHICLE',15))

O.append('; ==== Akinci Taarruzu ucagi: gucun tasiyicisi, secilemez ====\n')
m=M('NWAkinci')
obj('NWAkinciJet',f'''  DisplayName         = OBJECT:NWAkinciJet
  Side                = Turkiye
  SoundAmbient        = B3BomberAmbientLoop
{"  Scale               = 1.5"+chr(10) if m=="NWTB2" else ""}'''+geo(18.0,14.0,8.0,'No')+degis('ModuleTag_01',f'''    Draw = W3DModelDraw ModuleTag_01_Ordu
      OkToChangeModelColor = Yes
      DefaultConditionState
        Model         = {m}
        Animation     = {m}.{m}
        AnimationMode = LOOP
{"        HideSubObject = LANDINGGEAR"+chr(10) if m=="NWTB2" else ""}      End
    End''')+sil('04','05','Laser_One','Armor01','12','CountermeasureParts'),'AirF_AmericaJetB3')

O.append(f'''; ==== Super silah ====
; Bina: ortak sayacin herkese gorunen sahibi (sayac yalniz STRUCTURE'da cizilir) ve uc firlaticinin kaynagi. Kendisi ates etmez.
; Firlaticilar ayni sablonu tasir; sayac oyuncu basinadir. UpdateModuleStartsAttack = Yes: emir dongusunde sayac sifirlanmaz, secili
; butun firlaticilar ayni karede atar; sayaci bir kare sonra SpecialAbilityUpdate sifirlar. SpecialPowerCreate BILEREK yok: ortak sayaci hazir yapardi.
; Ortak sayac ilk sorguda hazir baslar; bu yuzden firlaticilar binadan 0, {TAY['cikis']//1000}, {TAY['cikis']*2//1000}. saniyede cikar.
''')
m=M('NWTayfunFz')
obj('NWTayfunMissile',f'''  DisplayName         = OBJECT:NWTayfunMissile
  ShroudClearingRange = 250
{"  Scale               = 1.6"+chr(10) if m=="NWRoket" else ""}'''+degis('ModuleTag_01',f'''    Draw = W3DModelDraw ModuleTag_01_Ordu
      OkToChangeModelColor = Yes
      DefaultConditionState
        Model = {m}
      End
    End''')+sil('09')+degis('ModuleTag_07',mod('Behavior = SpecialPowerCompletionDie','ModuleTag_07_Ordu',SpecialPowerTemplate='SuperweaponTurkiyeTayfun'))+degis('ModuleTag_08',mod('Behavior = FireWeaponWhenDeadBehavior','ModuleTag_08_Ordu',DeathWeapon='NWTayfunBlastWeapon',StartsActive='Yes')),'ScudStormMissile')
m=M('NWTayfun')
turret='        Turret            = Turret\n        TurretPitch       = TurretEL\n' if m=='NWKasirga' else ''
kalk=f'''      ConditionState = PACKING
        Model = NWTayfun_A
      End
''' if 'NWTayfun_A' in VAR else ''
obj('TurkiyeVehicleTayfun',bas('TurkiyeVehicleTayfun','TurkiyeVehicleTayfunCommandSet','NWTayfun',KindOf='-CAN_ATTACK -SALVAGER -WEAPON_SALVAGER',BuildCost=1000,BuildTime='60.0',IsTrainable='No',ExperienceValue='100 100 100 100')+cameo()+on('TurkiyeTayfunBase')
+ses('Tomahawk')+geo(20.0,6.5,14.0)+'''  WeaponSet
    Conditions = None
    Weapon     = PRIMARY NONE
  End
'''+degis('ModuleTag_01',tekerdraw('ModuleTag_01_Ordu',m,T6,0.444,turret+'        WeaponLaunchBone  = PRIMARY WeaponA\n',kalk))+can('ModuleTag_02',TAY['arac'])+degis('ModuleTag_03',f'''    Behavior = AIUpdateInterface ModuleTag_03_Ordu
{"      Turret"+chr(10)+"        TurretTurnRate        = 45"+chr(10)+"        ControlledWeaponSlots = PRIMARY"+chr(10)+"      End"+chr(10) if turret else ""}      AutoAcquireEnemiesWhenIdle = No
    End
    Locomotor = SET_NORMAL NWTayfunLocomotor''')+sil('04','06','23','24','APRocketParts','JunkRepairParts','AnthraxBetaParts')
+degis('ModuleTag_09','''    Behavior = SlowDeathBehavior ModuleTag_09_Ordu
      DeathTypes               = ALL -CRUSHED -SPLATTED
      DestructionDelay         = 500
      DestructionDelayVariance = 100
      FX                       = INITIAL FX_GenericTankDeathEffect
      OCL                      = INITIAL OCL_ReforgedTankWreckFire
      OCL                      = MIDPOINT OCL_NWTayfunWreck
      FX                       = FINAL FX_AmericaVehicleTomahawkDeathExplosion
    End''')+ekle('''    Behavior = OCLSpecialPower ModuleTag_NWTayfunGuc
      SpecialPowerTemplate     = SuperweaponTurkiyeTayfun
      UpdateModuleStartsAttack = Yes
      OCL                      = SUPERWEAPON_NWTayfun
      CreateLocation           = USE_OWNER_OBJECT
    End''')+ekle(mod('Behavior = SpecialAbilityUpdate','ModuleTag_NWTayfunSayac',SpecialPowerTemplate='SuperweaponTurkiyeTayfun',StartAbilityRange='1000000.0',PreparationTime=0,PackTime=5000,NeedToFaceTarget='No'))+onar('ModuleTag_NWKart10B','Upgrade_TurkiyeKart10B',3),'GLAVehicleScudLauncher')
m=M('NWTayfunUs')
def binadraw(m):
    D_,E_=m+'_D',m+'_E';an=lambda x:f'        Animation     = {x}.{x}\n        AnimationMode = LOOP\n'
    ins=lambda k,x:f'''      ConditionState = AWAITING_CONSTRUCTION PARTIALLY_CONSTRUCTED ACTIVELY_BEING_CONSTRUCTED{k}
        Model = {x}
        Flags = ADJUST_HEIGHT_BY_CONSTRUCTION_PERCENT
      End
'''
    return f'''    Draw = W3DModelDraw ModuleTag_01_Ordu
      OkToChangeModelColor   = Yes
      AnimationsRequirePower = No
      ConditionState = NONE
        Model         = {m}
{an(m)}        Flags         = ADJUST_HEIGHT_BY_CONSTRUCTION_PERCENT
      End
      ConditionState = DAMAGED
        Model           = {D_}
{an(D_)}        ParticleSysBone = Smoke01 SmolderingSmoke
        ParticleSysBone = Smoke02 SmolderingSmoke
      End
      ConditionState = REALLYDAMAGED
        Model           = {E_}
        ParticleSysBone = Smoke01 SmokeFactionLarge
        ParticleSysBone = Smoke02 SmolderingSmoke
        ParticleSysBone = Fire01 SmolderingFire
        ParticleSysBone = Fire02 SmolderingFire
      End
      AliasConditionState = RUBBLE
'''+ins('',m)+ins(' DAMAGED',D_)+ins(' REALLYDAMAGED',E_)+'''      ConditionState = AWAITING_CONSTRUCTION
        Model = NONE
      End
      AliasConditionState = AWAITING_CONSTRUCTION DAMAGED
      AliasConditionState = AWAITING_CONSTRUCTION REALLYDAMAGED
      AliasConditionState = SOLD
      AliasConditionState = SOLD DAMAGED
      AliasConditionState = SOLD REALLYDAMAGED
    End'''
us=(56.0,40.0,35.0) if m=='NWArGe' else (55.0,45.0,24.0)
obj('TurkiyeTayfunBase',bas('TurkiyeTayfunBase','TurkiyeTayfunBaseCommandSet','NWTayfunUs',KindOf='-POWERED +AUTO_RALLYPOINT',BuildCost=TAY['kr'],BuildTime=f"{TAY['sure']}.0",EnergyProduction=0)+on('TurkiyeDefenseIndustry')
+geo(*us,'No')+'  FactoryExitWidth    = 20\n'+degis('ModuleTag_01',binadraw(m))+sil('03','04','05','02_Fix','Fracture','16','11','12','15')+degis('ModuleTag_18','''    Behavior = SlowDeathBehavior ModuleTag_18_Ordu
      ExemptStatus     = UNDER_CONSTRUCTION
      DestructionDelay = 1500
      FX               = INITIAL FX_StructureMediumDeath
      OCL              = FINAL OCL_LargeStructureDebris
      FX               = FINAL FX_StructureMediumDeath
    End''')+ekle(f'''    Behavior = OCLSpecialPower ModuleTag_NWTayfunSayac
      SpecialPowerTemplate     = SuperweaponTurkiyeTayfun
      UpdateModuleStartsAttack = Yes
      ScriptedSpecialPowerOnly = Yes
      OCL                      = None
      CreateLocation           = USE_OWNER_OBJECT
    End''')+ekle(mod('Behavior = MissileLauncherBuildingUpdate','ModuleTag_NWTayfunKapi',SpecialPowerTemplate='SuperweaponTurkiyeTayfun',DoorOpenTime=4000,DoorWaitOpenTime=2000,DoorCloseTime=4000))
+ekle(f'''    Behavior = QueueProductionExitUpdate ModuleTag_NWTayfunCikis
      UnitCreatePoint   = X:0.0 Y:0.0 Z:0.0
      NaturalRallyPoint = X:{us[0]+20} Y:0.0 Z:0.0
      ExitDelay         = {TAY['cikis']}
    End''')+ekle(mod('Behavior = SpawnBehavior','ModuleTag_NWTayfunFirlatici',SpawnNumber=3,SpawnReplaceDelay=TAY['yeni'],SpawnTemplateName='TurkiyeVehicleTayfun',CanReclaimOrphans='No',SpawnedRequireSpawner='Yes',SlavesHaveFreeWill='Yes')),'AmericaParticleCannonUplink')
O.insert(0,f'''; Ordu: Turkiye'nin tam ordusu. Yontem Turkiye ve Yerli katmanlariyla ayni: ObjectReskin kaynagi kopyalar, ayni adli Object yalniz farki yazar.
; uret_ini.py uretti; elle duzenlemeyin. Yeni kaynaklar ayridir: Missile Defender, Burton, Listening Outpost, Medic, Comanche, SCUD Launcher, Particle Cannon.

Locomotor NWTayfunLocomotor
  Surfaces                       = GROUND
  Appearance                     = FOUR_WHEELS
  Speed                          = {TAY['hiz']}
  SpeedDamaged                   = 20
  TurnRate                       = 60
  TurnRateDamaged                = 45
  Acceleration                   = 120
  AccelerationDamaged            = 90
  Braking                        = 50
  MinTurnSpeed                   = 10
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
''')
yaz('ini-ek/TalentsReforged.ini','\n'.join(O))
# ---------------------------------------------------------------- silahlar, OCL, ozel guc
yaz('ini-ek/WeaponReforged.ini',f'''; Ordu: silahlar. Yazilmayan alan motor varsayilanidir.

; T129 ATAK: top yalniz yere; fuzeler yere, dolum havada
Weapon NWAtakCannonWeapon
  DamageType           = COMANCHE_VULCAN
  PrimaryDamage        = {ATK['top']}.0
  AttackRange          = 200.0
  DelayBetweenShots    = 100
  AntiAirborneInfantry = Yes
  FireSound            = ComancheWeaponMachineGun
  FireFX               = WeaponFX_Comanche20mmCannonFire
  VeterancyFireFX      = HEROIC WeaponFX_HeroicComanche20mmCannonFire
End

Weapon NWAtakMissileWeapon
  DamageType                 = JET_MISSILES
  DeathType                  = EXPLODED
  PrimaryDamage              = {ATK['fuze']}.0
  PrimaryDamageRadius        = 5.0
  SecondaryDamage            = 30.0
  SecondaryDamageRadius      = 25.0
  ScatterRadiusVsInfantry    = 20.0
  AttackRange                = 200.0
  WeaponSpeed                = 99999
  ProjectileObject           = ComancheAntiTankMissile
  ProjectileExhaust          = MissileExhaust
  VeterancyProjectileExhaust = HEROIC HeroicComancheMissileExhaust
  ProjectileDetonationFX     = WeaponFX_ComancheAntiTankMissileDetonation
  ProjectileCollidesWith     = STRUCTURES
  FireSound                  = ComancheMissileWeapon
  DelayBetweenShots          = 500
  ClipSize                   = {ATK['klip']}
  ClipReloadTime             = {ATK['dol']}
  AutoReloadWhenIdle         = {ATK['dol']+100}
  ShowsAmmoPips              = Yes
End

; Gelistirme carpanlari UpgradeReforged.ini UnitModifier satirlarindadir.

; M60T: menzil Crusader kadar (150); atis gucu onceki gibi 60 / 2 sn
Weapon NWM60TGun
  DamageType              = ARMOR_PIERCING
  DeathType               = NORMAL
  PrimaryDamage           = 60.0
  PrimaryDamageRadius     = 5.0
  ScatterRadiusVsInfantry = 10.0
  RadiusDamageAffects     = ALLIES ENEMIES NEUTRALS
  AttackRange             = 150.0
  MinTargetPitch          = -15
  MaxTargetPitch          = 15
  WeaponSpeed             = 400
  WeaponRecoil            = 5
  ProjectileObject        = GenericTankShell
  ProjectileCollidesWith  = STRUCTURES WALLS
  ProjectileDetonationFX  = WeaponFX_GenericTankShellDetonation
  FireFX                  = WeaponFX_GenericTankGunNoTracer
  VeterancyFireFX         = HEROIC WeaponFX_HeroicGenericTankGunNoTracer
  FireSound               = CrusaderTankWeapon
  DelayBetweenShots       = 2000
End

; Tayfun: atis silahi hasar vermez, fuze olunce patlama silahi calisir (SCUD Firtinasi'nin yontemi). Firlatici basina 1 fuze:
; 3 x {TAY['ic']} (yaricap {TAY['icr']}) + 3 x {TAY['dis']} (yaricap {TAY['disr']}); SCUD Firtinasi 9 x 500 (50) + 9 x 150 (200) ve zehir.
; Merkezdeki bina ikisinde de 4500 alir. Alan toplami (hasar x alan) 205 / 194 milyon: %5,6 fazlasi zehir olmamasinin karsiligi.
; Engellenemez: fuze ScudStormMissile kopyasidir, KindOf yalniz PROJECTILE; nokta savunmasi ve AntiBallisticMissile silahlari onu goremez.
Weapon NWTayfunLaunchWeapon
  DamageType           = EXPLOSION
  DeathType            = EXPLODED
  PrimaryDamage        = 0.0
  AttackRange          = 999999
  WeaponSpeed          = 99999
  ProjectileObject     = NWTayfunMissile
  ProjectileExhaust    = ScudMissileExhaust
  FireFX               = WeaponFX_ScudStormMissile
  FireSound            = ScudStormLaunch
  ScatterTargetScalar  = {TAY['sac']}
  ScatterTarget        = X:0.000 Y:0.000
  ScatterTarget        = X:0.700 Y:0.250
  ScatterTarget        = X:-0.600 Y:0.450
  ScatterTarget        = X:0.150 Y:-0.750
  ScatterTarget        = X:-0.500 Y:-0.500
  ScatterTarget        = X:0.550 Y:-0.450
  ScatterTarget        = X:0.050 Y:0.750
  ClipSize             = 1
  ClipReloadTime       = 1000
  AcceptableAimDelta   = 180
  ProjectileCollidesWith = STRUCTURES
End

Weapon NWTayfunBlastWeapon
  DamageType            = EXPLOSION
  DeathType             = EXPLODED
  PrimaryDamage         = {TAY['ic']}.0
  PrimaryDamageRadius   = {TAY['icr']}.0
  SecondaryDamage       = {TAY['dis']}.0
  SecondaryDamageRadius = {TAY['disr']}.0
  AttackRange           = 200.0
  WeaponSpeed           = 600
  FireFX                = WeaponFX_BombTruckHighExplosiveBombDetonation
  RadiusDamageAffects   = ALLIES ENEMIES NEUTRALS
End
''')
moloz=lambda a,n,g:f'''  CreateDebris
    ModelNames           = {' '.join(f'GXMammoth_D{i:02d}' for i in range(a,a+4))}
    Count                = {n}
    Mass                 = 5.0
    Disposition          = SEND_IT_FLYING
    DispositionIntensity = {g}
  End
'''
enk=lambda ad,o,m=True:f'''ObjectCreationList {ad}
  CreateObject
    ObjectNames          = {o}
    Count                = 1
    Disposition          = SEND_IT_FLYING
    DispositionIntensity = 0.1
  End
{moloz(1,3,2.5)+moloz(5,4,2.3) if m else ''}End
'''
halka=lambda tex,r,g,b:f'''    DeliveryDecal
      Texture                   = {tex}
      Style                     = SHADOW_ALPHA_DECAL
      OpacityMin                = 25%
      OpacityMax                = 50%
      OpacityThrobTime          = 500
      Color                     = R:{r} G:{g} B:{b} A:255
      OnlyVisibleToOwningPlayer = Yes
    End
'''
yaz('ini-ek/ObjectCreationListReforged.ini','; Ordu: enkaz, general gucleri, Tayfun atisi\n\n'+enk('OCL_NWM60TWreck','NWM60THulk')+'\n'+enk('OCL_NWM60TCrushed','NWM60THulk',False)+'\n'+enk('OCL_NWTayfunWreck','NWKasirgaHulk')+''.join(f'''
ObjectCreationList SUPERWEAPON_NWHavaIndirme{i}
  DeliverPayload
    Transport              = AmericaJetCargoPlane
    StartAtPreferredHeight = Yes
    StartAtMaxSpeed        = Yes
    MaxAttempts            = 4
    DropOffset             = X:0 Y:0 Z:-10
    DropDelay              = 150
    ParachuteDirectly      = Yes
    PutInContainer         = AmericaParachute
    Payload                = TurkiyeInfantryRifleman {n}
    DeliveryDistance       = 0
    PreOpenDistance        = 300
    DeliveryDecalRadius    = 50
{halka('SCCParadrop_USA',227,10,23)}  End
End
''' for i,n in((1,5),(2,10),(3,15)))+f'''
ObjectCreationList SUPERWEAPON_NWAkinci
  DeliverPayload
    Transport              = NWAkinciJet
    StartAtPreferredHeight = Yes
    StartAtMaxSpeed        = Yes
    MaxAttempts            = 1
    DropOffset             = X:0 Y:0 Z:-2
    DropVariance           = X:30 Y:40 Z:0
    DropDelay              = 130
    Payload                = CarpetBomb 14
    DeliveryDistance       = 500
    DeliveryDecalRadius    = 180
{halka('SCCCarpBomb',227,10,23)}  End
End

; emri alan firlaticidan, onun WeaponA kemiginden cikar (createAndFireTempWeapon)
ObjectCreationList SUPERWEAPON_NWTayfun
  FireWeapon
    Weapon = NWTayfunLaunchWeapon
  End
End
''')
sp=lambda ad,enum,sure,sci,yar,gor=None,ek='':f'''SpecialPower {ad}
  Enum               = {enum}
  ReloadTime         = {sure}
{f"  RequiredScience    = {sci}{chr(10)}" if sci else ""}  PublicTimer        = {"No" if sci else "Yes"}
  SharedSyncedTimer  = Yes
{f"  ViewObjectDuration = 30000{chr(10)}  ViewObjectRange    = {gor}{chr(10)}" if gor else ""}  RadiusCursorRadius = {yar}
  ShortcutPower      = {"Yes" if sci else "No"}
  AcademyClassify    = ACT_SUPERPOWER
  AIFiresWhenReady   = Yes
{ek}End
'''
yaz('ini-ek/SpecialPowerReforged.ini','''; Ordu: general gucleri ve Tayfun. Turler EA'nin; ad ve bilim bizim, boylece Cin'in ve ABD'nin bilimleri gerekmez.
; Tayfun kisayolda yok: kisayol tek nesne atesler (findMostReadyShortcutSpecialPowerOfType).

'''+'\n'.join((sp('SuperweaponTurkiyeTopcuAtesi','SPECIAL_ARTILLERY_BARRAGE',300000,'SCIENCE_TurkiyeTopcuAtesi1',125,250,'  InitiateSound      = FireArtilleryCannonSound\n'),
sp('SuperweaponTurkiyeHavaIndirme','SPECIAL_PARADROP_AMERICA',240000,'SCIENCE_TurkiyeHavaIndirme1',50),sp('SuperweaponTurkiyeElektronikHarp','SPECIAL_EMP_PULSE',360000,'SCIENCE_TurkiyeElektronikHarp',200,250),
sp('SuperweaponTurkiyeAkinci','SPECIAL_CARPET_BOMB',240000,'SCIENCE_TurkiyeAkinci',180,250),sp('SuperweaponTurkiyeTayfun','SPECIAL_SCUD_STORM',TAY['sarj'],None,200,None,'  InitiateSound      = ScudStormInitiated\n'))))
# ---------------------------------------------------------------- bilimler ve kartlar
S=[]
def bil(ad,on_,et,ek='',puan=1,ver='Yes'):S.append(f'Science {ad}\n  PrerequisiteSciences     = {on_}\n  SciencePurchasePointCost = {puan}\n  IsGrantable              = {ver}\n  DisplayName              = SCIENCE:{et}\n  Description              = CONTROLBAR:ToolTipScience{et}\n{ek}End\n')
A='SCIENCE_AMERICA'
bil('SCIENCE_TurkiyeTankEgitimi',A+' SCIENCE_Rank1','TurkiyeTankEgitimi');bil('SCIENCE_TurkiyeTopcuEgitimi',A+' SCIENCE_Rank1','TurkiyeTopcuEgitimi')
for k in('TopcuAtesi','HavaIndirme'):
    for i in(1,2,3):bil(f'SCIENCE_Turkiye{k}{i}',(A if i==1 else f'SCIENCE_Turkiye{k}{i-1}')+' SCIENCE_Rank3',f'Turkiye{k}')
bil('SCIENCE_TurkiyeElektronikHarp',A+' SCIENCE_Rank5','TurkiyeElektronikHarp');bil('SCIENCE_TurkiyeAkinci',A+' SCIENCE_Rank5','TurkiyeAkinci')
KART=[f'{r}{h}' for r in range(6,11) for h in 'AB']
for k in KART:bil(C+k,f'SCIENCE_Rank{k[:-1]}','TurkiyeKart'+k,f'  GrantsUpgrade            = Upgrade_TurkiyeKart{k}\n',0,'No')
yaz('ini-ek/ScienceReforged.ini','; Ordu: general gucleri ve on yetenek karti (rutbe 6-10, puan 0; biri secilince oteki kapanir)\n\n'+'\n'.join(S))
yaz('ini-ek/PlayerTemplateReforged.ini',f'''; Ordu: yetenek kartlari ve bilgisayarin gozde birimleri (pistli ucak bu listede olmadikca bilgisayar onu fazla parasiyla uretmez)

PlayerTemplate FactionTurkiye
  TalentSciences = {' '.join(C+k for k in KART)}
  AIDoctrine     = TurkiyeTankMBT TurkiyeVehicleAtak TurkiyeJetTB2 TurkiyeJetKizilelma TurkiyeVehicleFirtina TurkiyeVehicleKasirga
End
''')
# ---------------------------------------------------------------- yukseltmeler: kod adi, bedel, sure, resim
YK=[k[0] for k in KD]
yuzde=lambda t,k:f'{t*k}%'
kart_=''.join(f'\nUpgrade Upgrade_TurkiyeKart{k}\n  DisplayName = SCIENCE:TurkiyeKart{k}\n  Type        = PLAYER\n  BuildTime   = 0.0\n  BuildCost   = 0\nEnd\n' for k in KART)
yb=''
for a,h,ka,ki,ba,bi in KD:
    for k in(1,2,3):yb+=f"""
Upgrade {U}{a}_L{k}
  DisplayName     = UPGRADE:Turkiye{a}{k}
  Type            = PLAYER
  BuildTime       = {BEDEL[k-1][1]}.0
  BuildCost       = {BEDEL[k-1][0]}
  ButtonImage     = NWYuk{a}{k}
  UnitModifier    = Targets:{','.join(h)} {ka}:{yuzde(ki,ART[k-1])} {ba}:{yuzde(bi,EKS[k-1])}
  ModifierGroup   = Turkiye{a}
  ModifierLevel   = {k}
"""+(f'  RequiresUpgrade = {U}{a}_L{k-1}\n' if k>1 else '')+'End\n'
for a,sn,h,b in TEK:yb+=f"""
Upgrade {U}{a}
  DisplayName  = UPGRADE:Turkiye{a}
  Type         = PLAYER
  BuildTime    = {sn}.0
  BuildCost    = 3000
  ButtonImage  = NWYuk{a}
  UnitModifier = Targets:{','.join(h)} {b}
End
"""
yaz('ini-ek/UpgradeReforged.ini','; Ordu: Savunma Sanayi Tesisi gelistirmeleri ve kart gelistirmeleri. Kademeli: 1500 / 2000 / 3000, kazanc %5 / 10 / 15, bedel %3 / 6 / 9; kademesiz: 3000, bedel %9.\n; Yeni motor alanlari ister (UnitModifier). MPT Tufegi NW/turkiye altindadir.\n'+yb+kart_)
# ---------------------------------------------------------------- dugmeler, kumeler
B=[]
def dug(ad,kom,**k):B.append(f'CommandButton {ad}\n  Command          = {kom}\n'+''.join(f'  {a:<16} = {v}\n' for a,v in k.items())+'End\n')
def rs(m,ea):return m+'_B' if m in RES else ea
def yap(kisa,nesne,resim,kom='UNIT_BUILD'):dug('Command_Construct'+kisa,kom,Object=nesne,TextLabel='CONTROLBAR:Construct'+kisa,ButtonImage=resim,ButtonBorderType='BUILD',DescriptLabel='CONTROLBAR:ToolTipConstruct'+kisa)
yap('TurkiyeM60T','TurkiyeTankMBT',rs('NWM60T','NWTank_B'));yap('TurkiyeKirpi','TurkiyeVehicleMRAP','NWTurkiyeMrap');yap('TurkiyeKorkut','TurkiyeVehicleAirDefense',rs('NWKorkut','SNGatlingTank'));yap('TurkiyeKaplan','TurkiyeVehicleTankDestroyer',rs('NWKaplan','SURocketBuggy'))
yap('TurkiyeInfantryKaraok','TurkiyeInfantryKaraok','SAMissleDefender');yap('TurkiyeInfantryCommando','TurkiyeInfantryCommando','SABurton');yap('TurkiyeVehicleCobra','TurkiyeVehicleCobra',rs('NWCobra2','NWTurkiyeMrap'));yap('TurkiyeVehicleAmbulance','TurkiyeVehicleAmbulance',rs('NWAmbulans','SAAmbulance'))
yap('TurkiyeVehicleAtak','TurkiyeVehicleAtak',rs('NWAtak','NWCobra_B'));yap('TurkiyeTayfunBase','TurkiyeTayfunBase',rs('NWTayfunUs','NWKasirga_B'),'DOZER_CONSTRUCT')
for a,k in [(a,k) for a in YK for k in(1,2,3)]+[(t[0],0) for t in TEK]:
    e=str(k) if k else '';l=f'_L{k}' if k else ''
    dug(f'Command_UpgradeTurkiye{a}{l}','PLAYER_UPGRADE',Upgrade=f'{U}{a}{l}',TextLabel=f'CONTROLBAR:UpgradeTurkiye{a}{e}',ButtonImage=f'NWYuk{a}{e}',ButtonBorderType='UPGRADE',DescriptLabel=f'CONTROLBAR:ToolTipUpgradeTurkiye{a}{e}',**({'NextLevelButton':f'Command_UpgradeTurkiye{a}_L{k+1}'} if k in(1,2) else {}))
B.append('CommandButton Command_UpgradeTurkiyeInfantryRifle\n  ButtonImage = NWYukInfantryRifle\nEnd\n')      # NW/turkiye'deki dugme; yalniz resmi degisir
dug('Command_TurkiyeSelectTayfun','SELECT_ALL_UNITS_OF_TYPE',Object='TurkiyeVehicleTayfun',TextLabel='CONTROLBAR:TurkiyeSelectTayfun',ButtonImage=rs('NWTayfun','NWKasirga_B'),ButtonBorderType='ACTION',DescriptLabel='CONTROLBAR:ToolTipTurkiyeSelectTayfun')
dug('Command_TurkiyeTayfun','SPECIAL_POWER',SpecialPower='SuperweaponTurkiyeTayfun',Options='OK_FOR_MULTI_SELECT NEED_TARGET_POS CONTEXTMODE_COMMAND',TextLabel='CONTROLBAR:TurkiyeTayfun',ButtonImage='SSScudStorm',ButtonBorderType='ACTION',DescriptLabel='CONTROLBAR:ToolTipTurkiyeTayfun',RadiusCursorType='SCUDSTORM',InvalidCursorName='GenericInvalid')
GC=[('TopcuAtesi','SSBarrage','ARTILLERYBARRAGE',3),('HavaIndirme','SACParatroopers','PARADROP',3),('ElektronikHarp','SSEMP','EMPPULSE',0),('Akinci',rs('NWAkinci','SAB3Carpet'),'CARPETBOMB',0)]
for a,r,c,n in GC:
    sc=' '.join(f'SCIENCE_Turkiye{a}{i}' for i in(1,2,3)) if n else f'SCIENCE_Turkiye{a}'
    for son,kom,et in(('','SPECIAL_POWER',''),('FromShortcut','SPECIAL_POWER_FROM_SHORTCUT','NoHotKey')):dug(f'Command_Turkiye{a}{son}',kom,SpecialPower='SuperweaponTurkiye'+a,Options='NEED_SPECIAL_POWER_SCIENCE NEED_TARGET_POS CONTEXTMODE_COMMAND',Science=sc,TextLabel=f'CONTROLBAR:{et}Turkiye{a}',ButtonImage=r,ButtonBorderType='ACTION',DescriptLabel='CONTROLBAR:ToolTipFireTurkiye'+a,RadiusCursorType=c,InvalidCursorName='GenericInvalid')
    for i in((1,2,3) if n else('',)):dug(f'Command_PurchaseScienceTurkiye{a}{i}','PURCHASE_SCIENCE',Science=f'SCIENCE_Turkiye{a}{i}',ButtonImage=r,ButtonBorderType='UPGRADE')
for a,r in(('TankEgitimi','SNBattleTrain'),('TopcuEgitimi','SSArtilleryTraining')):dug('Command_PurchaseScienceTurkiye'+a,'PURCHASE_SCIENCE',Science='SCIENCE_Turkiye'+a,ButtonImage=r,ButtonBorderType='UPGRADE')
def kum(ad,d):B.append(f'CommandSet {ad}\n'+''.join(f'  {i:<2} = {v}\n' for i,v in sorted(d.items()))+'End\n')
c=lambda *a:{i+1:'Command_'+x for i,x in enumerate(a)}
SON={13:'Command_SetRallyPoint',14:'Command_Sell'};SAV={11:'Command_AttackMove',13:'Command_Guard',14:'Command_Stop'}
kum('TurkiyeDozerCommandSet',{**c('ConstructTurkiyePowerPlant','ConstructTurkiyeResearchCenter','ConstructTurkiyeBarracks','ConstructTurkiyeDefenseIndustry','ConstructTurkiyeSupplyCenter','ConstructTurkiyeTayfunBase','ConstructTurkiyeAntiTankEmplacement','ConstructTurkiyeCommandCenter','ConstructTurkiyeLowAltitudeTower','ConstructTurkiyeArmoredEmplacement','ConstructTurkiyeWarFactory'),13:'Command_ConstructTurkiyeAirfield',14:'Command_DisarmMinesAtPosition'})
kum('TurkiyeCommandCenterCommandSet',{1:'Command_ConstructTurkiyeVehicleDozer',3:'Command_ConstructTurkiyeInfantryEngineer',7:'Command_SpyDrone',8:'Command_EmergencyRepair',9:'Command_TurkiyeTopcuAtesi',10:'Command_TurkiyeHavaIndirme',11:'Command_TurkiyeElektronikHarp',12:'Command_TurkiyeAkinci',**SON})
kisla={1:'Command_ConstructTurkiyeInfantryRifleman',2:'Command_ConstructTurkiyeInfantryKaraok',3:'Command_ConstructTurkiyeInfantryCommando'}
kum('TurkiyeBarracksCommandSet',{**kisla,8:'Command_UpgradeAmericaRangerCaptureBuilding',**SON})
kum('TurkiyeWarFactoryCommandSet',{**c('ConstructTurkiyeKirpi','ConstructTurkiyeKaplan','ConstructTurkiyeKorkut','ConstructTurkiyeM60T','ConstructTurkiyeVehicleFirtina','ConstructTurkiyeVehicleKasirga','ConstructTurkiyeVehicleCobra','ConstructTurkiyeVehicleAmbulance'),**SON})
kum('TurkiyeAirfieldCommandSet',{**c('ConstructTurkiyeJetTB2','ConstructTurkiyeJetKizilelma','ConstructTurkiyeVehicleAtak'),**SON})
SIRA=[a+'_L1' for a in YK[2:4]]+['Countermeasures']+[a+'_L1' for a in YK[4:]]+['MilitaryAcademy'];yuk=['UpgradeTurkiye'+x for x in['InfantryRifle']+[a+'_L1' for a in YK[:2]]+SIRA]
kum('TurkiyeDefenseIndustryCommandSet',{**c(*yuk),14:'Command_Sell'})
kum('TurkiyeTayfunBaseCommandSet',{1:'Command_TurkiyeSelectTayfun',**SON})
kum('TurkiyeVehicleTayfunCommandSet',{1:'Command_TurkiyeTayfun',14:'Command_Stop'})
kum('TurkiyeInfantryKaraokCommandSet',{1:'Command_AmericaMissileDefenderLaserGuidedMissiles',**SAV})
kum('TurkiyeInfantryCommandoCommandSet',{1:'Command_ColonelBurtonKnifeAttack',2:'Command_ColonelBurtonTimedDemoCharge',4:'Command_ColonelBurtonRemoteDemoCharge',6:'Command_ColonelBurtonDetonateCharges',**SAV})
kum('TurkiyeVehicleAmbulanceCommandSet',{4:'Command_TransportExit',5:'Command_TransportExit',6:'Command_TransportExit',8:'Command_Evacuate',10:'Command_AmbulanceCleanupArea',**SAV})
ps='Command_PurchaseScience'
kum('SCIENCE_TURKIYE_CommandSetRank1',{1:ps+'TurkiyeTankEgitimi',2:ps+'TurkiyeTopcuEgitimi',3:ps+'SpyDrone'})
kum('SCIENCE_TURKIYE_CommandSetRank3',{1:ps+'TurkiyeKizilelma',2:ps+'TurkiyeKasirga',**{4+i:f'{ps}TurkiyeTopcuAtesi{i+1}' for i in range(3)},**{7+i:f'{ps}TurkiyeHavaIndirme{i+1}' for i in range(3)},**{10+i:f'{ps}EmergencyRepair{i+1}' for i in range(3)}})
kum('SCIENCE_TURKIYE_CommandSetRank8',{1:ps+'TurkiyeElektronikHarp',2:ps+'TurkiyeAkinci'})
kum('SpecialPowerShortcutTurkiye',{1:'Command_SpyDroneFromShortcut',2:'Command_TurkiyeTopcuAtesiFromShortcut',3:'Command_TurkiyeHavaIndirmeFromShortcut',4:'Command_EmergencyRepairFromShortcut',5:'Command_TurkiyeElektronikHarpFromShortcut',6:'Command_TurkiyeAkinciFromShortcut'})
yaz('ini-ek/CommandSetReforged.ini','; Ordu: dugmeler ve komut kumeleri. Yeniden yazilan kume butunuyle degisir. EA resimleri yer tutucu.\n\n'+'\n'.join(B))
# ---------------------------------------------------------------- bilgisayar
US=[('CommandCenter',500,500,-135,0),('PowerPlant',680,560,-45,2),('Barracks',320,620,-45,2),('WarFactory',560,720,45,2),('DefenseIndustry',800,650,-45,2),('Airfield',590,250,-135,1),('PowerPlant',680,430,-45,2),('ResearchCenter',420,310,-45,1),('LowAltitudeTower',560,380,-45,1),('AntiTankEmplacement',440,640,-45,1),('TayfunBase',850,420,-45,1)]
yaz('ini-ek/AIDataReforged.ini','''; Ordu: bilgisayar Turkiye. Us listesi oncekinin yerine gecer.
; Lojistik Merkezi listede YOK: Turkiye'nin kendi betigi olmadigindan ABD betigi AmericaSupplyCenter ister, yerini ikmal noktasina gore secer.
; Dozer bu istegi TurkiyeSupplyCenter olarak kurar (NW/turkiye TalentsReforged.ini, BuildVariations). Karsiligi olmayan oncelikli istek
; listenin geri kalanini kilitler (AISkirmishPlayer.cpp processBaseBuilding): Zirhli Arac Tesisi, Hava Ussu hic kurulmaz.

AIData

  SideInfo Turkiye
    Artillery = TurkiyeVehicleFirtina TurkiyeVehicleFirtina TurkiyeVehicleKasirga
    SkillSet1
'''+''.join(f'      Science = SCIENCE_{x}\n' for x in('TurkiyeTankEgitimi','TurkiyeKizilelma','TurkiyeKasirga','TurkiyeTopcuAtesi1','TurkiyeTopcuAtesi2','TurkiyeTopcuAtesi3','TurkiyeAkinci'))+'''    End
  End

  SkirmishBuildList Turkiye
'''+''.join(f'''    Structure Turkiye{a}
      Location           = X:{x}.00 Y:{y}.00
      Rebuilds           = {r}
      Angle              = {w}.00
      InitiallyBuilt     = No
      AutomaticallyBuild = Yes
    End
''' for a,x,y,w,r in US)+'  End\nEnd\n')
# ---------------------------------------------------------------- resimler
gs=[]
for m in sorted(RES):
    for s,co in(('L','Left:0 Top:0 Right:200 Bottom:160'),('B','Left:0 Top:162 Right:100 Bottom:242')):gs.append(f'MappedImage {m}_{s}\n  Texture       = {m}Resim.tga\n  TextureWidth  = 256\n  TextureHeight = 256\n  Coords        = {co}\n  Status        = NONE\nEnd\n')
sim=[a+str(k) for a in YK for k in(1,2,3)]+[t[0] for t in TEK]+['InfantryRifle']
for i,a in enumerate(sim):x,y=i%5*102,i//5*82;gs.append(f'MappedImage NWYuk{a}\n  Texture       = NWYukSimge.tga\n  TextureWidth  = 512\n  TextureHeight = 512\n  Coords        = Left:{x} Top:{y} Right:{x+100} Bottom:{y+80}\n  Status        = NONE\nEnd\n')
yaz('ini/MappedImages/HandCreated/NWOrduGorsel.ini','; Ordu: portre ve dugme resimleri; yalniz kendi modellerimizin goruntusu. Oran 5:4.\n\n'+'\n'.join(gs))
# ---------------------------------------------------------------- metin: etiket -> (Ingilizce, Turkce)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'metin.py'),encoding='utf-8').read())
for f,i,b in(('ortak',0,'// Ordu: Ingilizce -> Data\\Patch.str'),('turkce',1,'// Ordu: Turkce -> Data\\Turkish\\Generals.str')):yaz(f'ceviri/{f}.str',b+'\n\n'+'\n\n'.join(f'{e}\n"{v[i]}"\nEND' for e,v in METIN.items()))
# ---------------------------------------------------------------- gelistirme merkezi (-Bilim): Kisla ve Savunma Sanayi kumelerini bilim/turkiye yeniden yazar; yeni dugmeler burada geri konur
BB=[];B=BB
kum('TurkiyeBarracksCommandSet',{**kisla,**SON,18:'NWGizli_Command_UpgradeAmericaRangerCaptureBuilding'})
kum('TurkiyeDefenseIndustryCommandSet',{**{i+1:'Command_UpgradeTurkiye'+y for i,y in enumerate(SIRA)},14:'Command_Sell',17:'NWGizli_Command_UpgradeTurkiyeAdvancedTargeting',18:'NWGizli_Command_UpgradeTurkiyeInfantryRifle'})
# merkezin Gelismis Hedefleme dugmesi (bilim/turkiye) ordu yokken gecerli eski gelistirmeyi satar: ordu varken kademeli olanina baglanir
BB.append('CommandButton NWMerkez_Command_UpgradeTurkiyeAdvancedTargeting\n  Upgrade          = Upgrade_TurkiyeAdvancedTargeting_L1\n  NextLevelButton  = Command_UpgradeTurkiyeAdvancedTargeting_L2\n  ButtonImage      = NWYukAdvancedTargeting1\n  DescriptLabel    = CONTROLBAR:ToolTipUpgradeTurkiyeAdvancedTargeting1\nEnd\n')
BB.append('CommandButton NWGizli_Command_UpgradeTurkiyeAdvancedTargeting\n  Upgrade          = Upgrade_TurkiyeAdvancedTargeting_L1\nEnd\n')
yaz('ini-ek/UpgradeReforged.ini','; Ordu, gelistirme merkezi acikken: merkezde alinan kademelerin bedeli\n\n'+'\n'.join(f'Upgrade Upgrade_TurkiyeAdvancedTargeting_L{i}\n  BuildCost        = {c}\nEnd\n' for i,c in((1,1500),(2,2000),(3,3000))),NW+'/bilim/ordu')
yaz('ini-ek/CommandSetReforged.ini','; Ordu, gelistirme merkezi acikken: yeni birim ve yukseltmelerin dugmeleri yerinde kalir\n\n'+'\n'.join(BB),NW+'/bilim/ordu')
kad=lambda t,n:''.join(mhu(f'ModuleTag_NW{t}{i+1}',f'Upgrade_NW{t}{i+1}',n).replace(f'{n}.0',str(n)) for i in range(3))
yaz('ini-ek/TalentsReforged.ini','; Ordu, gelistirme merkezi acikken: yeni birimlerin can kademeleri (%5 x 3). Kahraman haric; uretilmeyen firlatici haric.\n\n'+'\n'.join(f'Object {a}\n{kad(t,n)}End\n' for a,t,n in(('TurkiyeInfantryKaraok','Piyade',5),('TurkiyeVehicleCobra','Zirh',13),('TurkiyeVehicleAmbulance','Zirh',12)))+'\n; M60T: 370 can uzerinden (bilim/turkiye ordu yokken gecerli 500 canla hesaplandi)\nObject TurkiyeTankMBT\n'+''.join(f'  ReplaceModule ModuleTag_NWZirh{i}\n    Behavior = MaxHealthUpgrade ModuleTag_NWZirh{i}_Ordu\n      TriggeredBy  = Upgrade_NWZirh{i}\n      AddMaxHealth = 18.5\n      ChangeType   = ADD_CURRENT_HEALTH_TOO\n    End\n  End\n' for i in(1,2,3))+'End\n'+'\n; Muhendis, kisladaki en pahali siradan piyade kadar (Karaok Gunner)\nObject TurkiyeInfantryEngineer\n  BuildCost = 300\nEnd\n',NW+'/bilim/ordu')
print('ordu:',len(VAR),'model',len(RES),'resim',len(METIN),'etiket')
