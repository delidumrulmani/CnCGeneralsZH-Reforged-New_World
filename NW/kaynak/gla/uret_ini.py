#!/usr/bin/env python3
"""NW/unite/gla INI'leri ve unite/ceviri/gla-*.str ureticisi: python uret_ini.py <NW/unite>. Lisans: GPL-3.0-or-later.
Technical Stinger (dort GLA tarafi), hurda gelistirmeleri (3 kademe). Yeni motor alanlari ister: UnitModifier, ModifierGroup, ModifierLevel, RequiresUpgrade, SalvageLevel, NextLevelButton."""
import os,sys
U=sys.argv[1];K=U+'/gla/ini-ek';os.makedirs(K,exist_ok=True)
def yaz(ad,s,kok=K):
    s=s.strip('\n')+'\n';s.encode('ascii') if ad.endswith('.ini') else 0;os.makedirs(kok,exist_ok=True);open(kok+'/'+ad,'w',encoding='utf-8',newline='').write(s)
# ==== degerler (tek yer) ==========================================================================
QUAD={'':750,'Chem_':800,'Demo_':800,'Slth_':750}                 # Quad Cannon fiyati; Technical Stinger bunun %90'i, 5'in katina yukari
FIYAT=lambda p:-(-QUAD[p]*90//100//5)*5
CAN=180                                                          # Technical: can 180, TruckArmor, TechnicalLocomotor
YER,HAVA=20,30                                                   # Stinger Site askerinin fuzesi (yere / havaya). Us 3 asker x 1 fuze / 2 sn; arac 2 fuze / 2 sn = 2/3 = -%33
KAT=((0,100),(1,115),(2,130))                                    # hurda silah kademesi: fuze hasari
HURDA=((1,1500,30,3),(2,2000,45,6),(3,3000,60,9))                # kademe, bedel, sure, toplayan araclarin fiyat artisi (kumulatif)
# ==================================================================================================
TARAF=(('','GLA'),('Chem_','GLAToxinGeneral'),('Demo_','GLADemolitionGeneral'),('Slth_','GLAStealthGeneral'))
S=lambda v:(f'{v:.2f}'.rstrip('0').rstrip('.')+('.0' if float(v).is_integer() else ''))
def silah(ad,hasar,hava,mermi,iz):
    f=[('DamageType','EXPLOSION'),('DeathType','EXPLODED'),('PrimaryDamage',S(hasar)),('PrimaryDamageRadius','10.0' if hava else '5.0'),('ScatterRadiusVsInfantry','10.0'),('AttackRange','400.0' if hava else '225.0'),('WeaponSpeed','600' if hava else '750'),
     ('ProjectileObject',mermi),('ProjectileExhaust',iz),('VeterancyProjectileExhaust','HEROIC '+('HeroicMissileExhaust' if iz=='MissileExhaust' else iz)),('ProjectileDetonationFX','WeaponFX_StingerMissileDetonation'),('ProjectileCollidesWith','STRUCTURES'),
     ('FireFX','FX_StingerMissileIgnition'),('FireSound','StingerMissileWeapon'),('RadiusDamageAffects','ALLIES ENEMIES NEUTRALS'),('ClipSize','2'),('DelayBetweenShots','500'),('ClipReloadTime','1500'),('AutoReloadWhenIdle','1600'),('AutoReloadsClip','Yes')]
    f+=[('AntiGround','No'),('AntiAirborneVehicle','Yes'),('AntiBallisticMissile','Yes')] if hava else [('AntiGround','Yes'),('WeaponBonus','PLAYER_UPGRADE DAMAGE 125%')]
    return f'\nWeapon {ad}\n'+''.join(f'  {a:<26} = {b}\n' for a,b in f)+'End\n'
W=['; Unite/gla: Technical Stinger. Iki asker nobetlese atar: 2 fuze / 2 sn (0,5 sn ara + 1,5 sn dolum). Hasar ve menzil Stinger Site askerininki.\n; Zehirli Generalin fuzesi zehir gelistirmesiyle guclenir (Z = Sarbon Gama). 1, 2: hurda silah kademeleri. uret_ini.py uretti; elle duzenlemeyin.\n']
for k,y in KAT:
    e=str(k) if k else ''
    W+=[silah('NWTekStinger'+e,YER*y/100,0,'StingerMissile','MissileExhaust'),silah(f'NWTekStinger{e}Air',HAVA*y/100,1,'StingerMissile','MissileExhaust')]
    for z,a,b,iz in(('Chem',20,30,'Chem_InfantryStingerMissileExhaust'),('ChemZ',40,50,'Chem_InfantryStingerMissileExhaustGamma')):W+=[silah(f'NWTekStinger{z}{e}',a*y/100,0,'Chem_StingerMissile',iz),silah(f'NWTekStinger{z}{e}Air',b*y/100,1,'Chem_StingerMissile',iz)]
yaz('WeaponReforged.ini',''.join(W))
# ---------------------------------------------------------------- nesneler
def ekle(m):return '  AddModule\n'+m.strip('\n')+'\n  End\n'
def mod(tur,tag,**k):return ekle(f'    {tur} {tag}\n'+''.join(f'      {a} = {v}\n' for a,v in k.items())+'    End')
sil=lambda *t:''.join(f'  RemoveModule ModuleTag_{x}\n' for x in t)
def wset(p):
    s=''
    for k,_ in KAT:
        e=str(k) if k else '';c=['None','CRATEUPGRADE_ONE','CRATEUPGRADE_TWO'][k]
        for kos,t in((c,'Chem' if p=='Chem_' else ''),)+(((c if k else '',"ChemZ"),) if p=='Chem_' else ()):
            if t=='ChemZ':kos=(kos+' PLAYER_UPGRADE').strip()
            s+=f'''  WeaponSet
    Conditions            = {kos}
    Weapon                = PRIMARY NWTekStinger{t}{e}
    AutoChooseSources     = PRIMARY FROM_PLAYER FROM_AI FROM_SCRIPT
    Weapon                = SECONDARY NWTekStinger{t}{e}Air
    PreferredAgainst      = SECONDARY BALLISTIC_MISSILE AIRCRAFT
'''+('    Weapon                = TERTIARY TerroristSuicideNotARealWeapon\n    AutoChooseSources     = TERTIARY NONE\n' if p=='Demo_' else '')+'    ShareWeaponReloadTime = Yes\n  End\n'
    return s
def nesne(p,side):
    ad=p+'GLAVehicleStinger';ek=''
    if p=='':ek+=mod('Behavior = LocomotorSetUpgrade','ModuleTag_NWYetenek7A',TriggeredBy='Upgrade_GLATalent7A')
    if p=='Slth_':ek+=mod('Behavior = MaxHealthUpgrade','ModuleTag_NWYetenek7B',TriggeredBy='Upgrade_StealthTalent7B',AddMaxHealth='36.0',ChangeType='ADD_CURRENT_HEALTH_TOO')
    if p=='Chem_':ek+=mod('Behavior = WeaponSetUpgrade','ModuleTag_NWZehir',TriggeredBy='Chem_Upgrade_GLAAnthraxGamma')
    if p=='Demo_':ek+=mod('Behavior = FireWeaponWhenDeadBehavior','ModuleTag_NWIntihar',DeathWeapon='Demo_SuicideDynamitePackPlusFire',StartsActive='No',TriggeredBy='Demo_Upgrade_SuicideBomb',DeathTypes='NONE +SUICIDED')+mod('Behavior = FireWeaponWhenDeadBehavior','ModuleTag_NWPatlama',DeathWeapon='Demo_DestroyedWeapon',StartsActive='No',TriggeredBy='Demo_Upgrade_SuicideBomb',DeathTypes='ALL -SUICIDED')+mod('Behavior = CommandSetUpgrade','ModuleTag_NWIntiharKume',CommandSet='Demo_GLAVehicleQuadCannonUpgrade',TriggeredBy='Demo_Upgrade_SuicideBomb')
    kameo=['Upgrade_GLAAPRockets','Upgrade_GLAJunkRepair']+{'Chem_':['Chem_Upgrade_GLAAnthraxGamma'],'Demo_':['Demo_Upgrade_SuicideBomb']}.get(p,[])
    return f'''
ObjectReskin {ad} GC_Chem_GLAVehicleQuadCannon
End

Object {ad}
  SelectPortrait      = NWStinger_L
  ButtonImage         = NWStinger_B
  DisplayName         = OBJECT:NWStinger
  Side                = {side}
  BuildCost           = {FIYAT(p)}
  BuildTime           = 6.0
  VisionRange         = 200
  CommandSet          = {'Demo_GLAVehicleQuadCannon' if p=='Demo_' else 'GLAVehicleQuadCannon'}
'''+''.join(f'  UpgradeCameo{i+1}       = {(kameo+["None"]*5)[i]}\n' for i in range(5))+f'''  Prerequisites
    Object = {p}GLAArmsDealer
    Object = {p}GLAPalace
  End
  Geometry            = BOX
  GeometryIsSmall     = Yes
  GeometryMajorRadius = 13.5
  GeometryMinorRadius = 5.8
  GeometryHeight      = 13.0
{wset(p)}  ArmorSet
    Conditions = None
    Armor      = TruckArmor
    DamageFX   = TruckDamageFX
  End
  VoiceSelect         = TechnicalVoiceSelect
  VoiceMove           = TechnicalVoiceMove
  VoiceGuard          = TechnicalVoiceMove
  VoiceAttack         = TechnicalVoiceAttack
  VoiceAttackAir      = TechnicalVoiceAttack
  SoundMoveStart      = TechnicalMoveStart
  SoundMoveStartDamaged = TechnicalMoveStart
  UnitSpecificSounds
    VoiceCreate           = TechnicalVoiceCreate
    TurretMoveStart       = NoSound
    TurretMoveLoop        = NoSound
    TruckLandingSound     = RocketBuggyLand
    TruckPowerslideSound  = RocketBuggyPowerslide
    VoiceSalvage          = TechnicalVoiceSalvage
    VoiceCrush            = TechnicalVoiceCrush
    VoiceEnter            = TechnicalVoiceMove
  End
{sil('01','02','03','05','12')}'''+ekle('''    Draw = W3DTruckDraw ModuleTag_01_Gla
      OkToChangeModelColor = Yes
      DefaultConditionState
        Model            = NWStinger
        Turret           = Turret
        WeaponFireFXBone = PRIMARY Exhaust
        WeaponLaunchBone = PRIMARY WeaponA
        WeaponFireFXBone = SECONDARY Exhaust
        WeaponLaunchBone = SECONDARY WeaponA
      End
      ConditionState = REALLYDAMAGED
        Model = NWStinger_D
      End
      ConditionState = RUBBLE
        Model = NWStinger_D
      End
      TrackMarks                 = EXTireTrack.tga
      Dust                       = TechnicalDust
      DirtSpray                  = RocketBuggyDirtSpray
      PowerslideSpray            = RocketBuggyDirtPowerSlide
      LeftFrontTireBone          = Tire01
      RightFrontTireBone         = Tire02
      LeftRearTireBone           = Tire03
      RightRearTireBone          = Tire04
      TireRotationMultiplier     = 0.334
      PowerslideRotationAddition = 2.5
    End''')+mod('Body = ActiveBody','ModuleTag_02_Gla',MaxHealth=f'{CAN}.0',InitialHealth=f'{CAN}.0',SubdualDamageCap=CAN*2,SubdualDamageHealRate=500,SubdualDamageHealAmount=50)+ekle('''    Behavior = AIUpdateInterface ModuleTag_03_Gla
      Turret
        TurretTurnRate        = 240
        NaturalTurretAngle    = 0
        ControlledWeaponSlots = PRIMARY SECONDARY
      End
      AutoAcquireEnemiesWhenIdle = Yes Stealthed
      MoodAttackCheckRate        = 250
    End''')+'  Locomotor = SET_NORMAL TechnicalLocomotor\n'+('  Locomotor = SET_NORMAL_UPGRADED GLATalentTechnicalLocomotor\n' if p=='' else '')+mod('Behavior = SlowDeathBehavior','ModuleTag_05_Gla',DeathTypes='ALL -CRUSHED -SPLATTED'+(' -SUICIDED' if p=='Demo_' else ''),DestructionDelay=500,DestructionDelayVariance=300,FX='FINAL FX_BattleMasterExplosionOneFinal',OCL='FINAL OCL_NWStingerWreck')+mod('Behavior = VeterancyGainCreate','ModuleTag_NWEgitim',StartingLevel='VETERAN',ScienceRequired='SCIENCE_TechnicalTraining')+(mod('Behavior = SlowDeathBehavior','ModuleTag_NWIntiharOlum',DeathTypes='NONE +SUICIDED',DestructionDelay=0,FX='INITIAL FX_TerroristExplode',OCL='FINAL OCL_NWStingerWreck') if p=='Demo_' else '')+ek+'End\n'
T='''; Unite/gla: Technical Stinger. Kaynak, serbest oyunda dugmesi olmayan bir Quad Cannon kopyasidir: motor ayni kaynakli birimleri denk
; sayar (ThingTemplate::isEquivalentTo), boylece Technical ve Quad Cannon'dan ayri kalir. Degerler Technical'in. uret_ini.py uretti; elle duzenlemeyin.

ObjectReskin NWStingerHulk DeadCrusaderHulk
End

Object NWStingerHulk
  ReplaceModule ModuleTag_01
    Draw = W3DModelDraw ModuleTag_01_Gla
      DefaultConditionState
        Model = NWStinger_E
      End
    End
  End
End
'''
yaz('TalentsReforged.ini',T+''.join(nesne(p,s) for p,s in TARAF))
yaz('ObjectCreationListReforged.ini','''; Unite/gla: Technical Stinger enkazi

ObjectCreationList OCL_NWStingerWreck
  CreateObject
    ObjectNames          = NWStingerHulk
    Count                = 1
    Disposition          = SEND_IT_FLYING
    DispositionIntensity = 0.1
  End
  CreateDebris
    ModelNames           = GXMammoth_D05 GXMammoth_D06 GXMammoth_D07 GXMammoth_D08
    Count                = 3
    Mass                 = 5.0
    Disposition          = SEND_IT_FLYING
    DispositionIntensity = 2.3
  End
End''')
# ---------------------------------------------------------------- hurda gelistirmeleri
AR=('GLATankScorpion','GLAVehicleQuadCannon','GLAVehicleToxinTruck','GLAVehicleScudLauncher','GLAVehicleTechnical','GLATankMarauder','GLAVehicleStinger')
hedef=','.join([p+a for p,_ in TARAF for a in AR]+['Slth_GLATankBMP1'])
AD='Upgrade_GLASalvage_L'
yaz('UpgradeReforged.ini','''; Unite/gla: hurda gelistirmeleri. Kademe alinmadan hurda yalniz para ve tamir verir. L1: ilk silah kademesi, L2: ikincisi, L3: ustune kidem.
; Bedel: hurda toplayan silahli araclarin fiyati artar (toplam deger; ust uste binmez).
'''+''.join(f'''
Upgrade {AD}{k}
  DisplayName     = UPGRADE:GLASalvage{k}
  Type            = PLAYER
  BuildTime       = {s}.0
  BuildCost       = {b}
  ButtonImage     = NWHurda{k}
  SalvageLevel    = {k}
  UnitModifier    = Targets:{hedef} Cost:{f}%
  ModifierGroup   = GLASalvage
  ModifierLevel   = {k}
'''+(f'  RequiresUpgrade = {AD}{k-1}\n' if k>1 else '')+'End\n' for k,b,s,f in HURDA))
# ---------------------------------------------------------------- dugmeler, kumeler
def dug(ad,kom,**k):return f'\nCommandButton {ad}\n  Command          = {kom}\n'+''.join(f'  {a:<16} = {v}\n' for a,v in k.items())+'End\n'
def kum(ad,l):return f'\nCommandSet {ad}\n'+''.join(f'  {i:<2} = {v}\n' for i,v in sorted(l.items()))+'End\n'
C='; Unite/gla: Technical Stinger Silah Tuccari\'nda; onun yeri icin Scorpion Roketi Saray\'a tasindi (Silah Tuccari\'nin 14 yuvasi dolu).\n; Hurda gelistirmeleri Ikmal Deposu\'nda, tek yuvada zincir. Kume yeniden yazilinca butunuyle degisir. uret_ini.py uretti.\n'
for p,_ in TARAF:C+=dug(p+'Command_ConstructGLAVehicleStinger','UNIT_BUILD',Object=p+'GLAVehicleStinger',TextLabel='CONTROLBAR:ConstructNWStinger',ButtonImage='NWStinger_B',ButtonBorderType='BUILD',DescriptLabel='CONTROLBAR:ToolTipConstructNWStinger')
for k,*_ in HURDA:C+=dug(f'Command_{AD}{k}','PLAYER_UPGRADE',Upgrade=f'{AD}{k}',TextLabel=f'CONTROLBAR:UpgradeGLASalvage{k}',ButtonImage=f'NWHurda{k}',ButtonBorderType='UPGRADE',DescriptLabel=f'CONTROLBAR:ToolTipUpgradeGLASalvage{k}',**({'NextLevelButton':f'Command_{AD}{k+1}'} if k<3 else {}))
R,S_='Command_SetRallyPoint','Command_Sell'
B=('Scorpion','Technical','RadarVan','QuadCannon','ToxinTruck','RocketBuggy','Marauder','BombTruck','ScudLauncher')
def silahci(p):
    q=lambda x:p+'Command_ConstructGLA'+('Tank' if x in('Scorpion','Marauder') else 'Vehicle')+x
    d={i+1:q(x) for i,x in enumerate(B)};d.update({10:p+'Command_ConstructGLAVehicleStinger',11:q('CombatBike'),12:q('BattleBus'),13:R,14:S_})
    if p=='Demo_':d[1]='Demo_Command_ConsturctGLATankScorpion'                     # EA'nin yazimi
    return d
cik={i:'Command_StructureExit' for i in range(1,6)}
def saray(p,son,intihar=None):return {**cik,6:'Command_Evacuate',7:'Command_UpgradeGLAFortifiedStructure',8:'Command_UpgradeGLAArmTheMob',**son,**({13:intihar} if intihar else {}),14:S_}
ROK='Command_UpgradeGLAScorpionRocket'
C+=kum('GLAArmsDealerCommandSet',silahci(''))+kum('Chem_GLAArmsDealerCommandSet',silahci('Chem_'))+kum('Demo_GLAArmsDealerCommandSet',silahci('Demo_'))+kum('Demo_GLAArmsDealerCommandSetUpgrade',silahci('Demo_'))
C+=kum('Slth_GLAArmsDealerCommandSet',{1:'Slth_Command_ConstructGLATankBMP1',**{i:'Slth_Command_ConstructGLAVehicle'+x for i,x in((2,'Technical'),(3,'RadarVan'),(4,'QuadCannon'),(5,'ToxinTruck'),(6,'RocketBuggy'),(8,'BombTruck'),(9,'Stinger'),(10,'BattleBus'),(11,'CombatBike'))},7:ROK,12:'Command_UpgradeGLACamoNetting',13:R,14:S_,15:'Command_ConstructGLAVehicleCombatBikeTerrorist'})
C+=kum('GLAPalaceCommandSet',saray('',{9:'Command_UpgradeGLACamouflage',10:'Command_UpgradeGLAToxinShells',11:'Command_UpgradeGLAAnthraxBeta',12:ROK}))
C+=kum('Chem_GLAPalaceCommandSet',saray('Chem_',{11:'Chem_Command_UpgradeGLAAnthraxGamma',12:ROK}))
C+=kum('Demo_GLAPalaceCommandSet',saray('Demo_',{12:ROK},'Demo_UpgradeSuicideBomb'))+kum('Demo_GLAPalaceCommandSetUpgrade',saray('Demo_',{12:ROK},'Demo_Command_TertiarySuicide'))
C+=kum('Slth_GLAPalaceCommandSet',saray('Slth_',{10:'Command_UpgradeGLAToxinShells',11:'Command_UpgradeGLAAnthraxBeta',12:'Command_UpgradeGLACamoNetting'}))
H=f'Command_{AD}1'
for p,_ in TARAF:
    d={1:p+'Command_ConstructGLAWorker',3:H,13:R,14:S_}
    if p=='Slth_':d[12]='Command_UpgradeGLACamoNetting'
    C+=kum(p+'GLASupplyStashCommandSet',d)
C+=kum('Demo_GLASupplyStashCommandSetUpgrade',{1:'Demo_Command_ConstructGLAWorker',2:'Demo_Command_TertiarySuicide',3:H,13:R,14:S_})
yaz('CommandSetReforged.ini',C)
# ---------------------------------------------------------------- resimler
res=lambda ad,t,a:f'\nMappedImage {ad}\n  Texture       = {t}\n  TextureWidth  = 256\n  TextureHeight = 256\n  Coords        = Left:{a[0]} Top:{a[1]} Right:{a[2]} Bottom:{a[3]}\n  Status        = NONE\nEnd\n'
yaz('NWGlaGorsel.ini','; Unite/gla: portre, dugme ve gelistirme simgeleri (kendi cizimimiz)\n'+res('NWStinger_L','NWStingerResim.tga',(0,0,200,160))+res('NWStinger_B','NWStingerResim.tga',(0,162,100,242))+''.join(res(f'NWHurda{k}','NWGlaSimge.tga',((k-1)%2*102,(k-1)//2*82,(k-1)%2*102+100,(k-1)//2*82+80)) for k in(1,2,3)),U+'/ini/MappedImages/HandCreated')
# ---------------------------------------------------------------- metin: (Ingilizce, Turkce)
G=' \\n \\n '
M={'OBJECT:NWStinger':('Technical Stinger',)*2,'CONTROLBAR:ConstructNWStinger':('Technical Stin&ger',)*2,
'CONTROLBAR:ToolTipConstructNWStinger':('Two Stinger gunners on a Technical: mobile missile defense. A third weaker than a Stinger Site and as fragile as a Technical'+G+'Requires a Palace'+G+'Strong vs: aircraft \\n Weak vs: tanks, infantry',
 'Technical üstünde iki Stinger atıcısı: gezici füze savunması. Stinger Mevziinden üçte bir zayıf, Technical kadar dayanıksız'+G+'Saray gerektirir'+G+'Güçlü: hava araçları \\n Zayıf: tanklar, piyade')}
for k,(en,ten),(tr,ttr) in((1,('&Use Salvage','Salvage upgrades vehicle weapons to the first level'),('&Hurdaları Kullan','Hurda toplayan araçların silahı bir kademe güçlenir')),
 (2,('&Better Salvage','Salvage upgrades vehicle weapons to the second level'),('&Hurdalarda Verimi Arttır','Hurda toplayan araçların silahı ikinci kademeye çıkar')),
 (3,('Master of &Salvage','Vehicles with full weapons also gain rank from salvage'),('&Hurdalarda Ustalaş','Silahı tam olan araç hurdadan kıdem de kazanır'))):
    f=HURDA[k-1][3];M[f'UPGRADE:GLASalvage{k}']=(en.replace('&',''),tr.replace('&',''));M[f'CONTROLBAR:UpgradeGLASalvage{k}']=(en,tr)
    M[f'CONTROLBAR:ToolTipUpgradeGLASalvage{k}']=(f'Gain: {ten} \\n Cost: these vehicles cost {f} percent more',f'Kazanç: {ttr} \\n Bedel: bu araçların fiyatı yüzde {f} artar')
for f,i,b in(('gla-ortak.str',0,'// Unite/gla: Ingilizce -> Data\\Patch.str'),('gla-turkce.str',1,'// Unite/gla: Turkce -> Data\\Turkish\\Generals.str')):yaz(f,b+'\n\n'+'\n\n'.join(f'{e}\n"{v[i]}"\nEND' for e,v in M.items()),U+'/ceviri')
print('gla:',{p or 'GLA':FIYAT(p) for p in QUAD},len(M),'etiket')
