#!/usr/bin/env python3
"""NW/unite/v2-abd2 katmani: Seyir Fuzesi Salvosu (butun ABD), Lazer Generali railgun'lari ve LRRC, Super Silah Generali Stryker, Sentinel, Ozel Kuvvetler, SR-72 bombasi.
   python3 uret_ini.py <bu katman olmadan kurulu Run> <EA INI koku> <cikti NW/unite> [--modelsiz]      Lisans: GPL-3.0-or-later
   Komut kumeleri kurulu halden okunur, yalniz bos yuvaya eklenir: oteki ABD katmanlari degisince yeniden calistirin."""
import os,sys,math
sys.dont_write_bytecode=True;_B=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(_B,'..','..','..','test'))
import db
RUN,EA,CIK=sys.argv[1:4];MODEL='--modelsiz' not in sys.argv
D=db.yukle(RUN,EA);O,TB=D.objs,D.t
assert 'NWSalvoMissile' not in O,'taban Run bu katmani icermemeli'
K={}
def yaz(d,s):K[d]=K.get(d,'')+s.strip('\n')+'\n\n'
T,C,W,U,L,P='TalentsReforged.ini','CommandSetReforged.ini','WeaponReforged.ini','UpgradeReforged.ini','ObjectCreationListReforged.ini','SpecialPowerReforged.ini'
for d in(T,C,W,U,L,P):yaz(d,'; Unite/abd2: Seyir Fuzesi Salvosu, railgun, Stryker, Sentinel, Ozel Kuvvetler. kaynak/abd2/uret_ini.py uretti; elle duzenlemeyin.')
def alan(**k):return ''.join(f'  {a:<20}= {b}\n' for a,b in k.items())
def nesne(o,s):return f'\nObject {o}\n{s}End\n'
def reskin(o,k):return f'\nObjectReskin {o} {k}\nEnd\n'
def ic(sat):return ''.join(f'      {x}\n' for x in sat)
def ekle(m,etk,*sat,tur='Behavior',**k):return f'  AddModule\n    {tur} = {m} {etk}\n'+ic([*sat,*(f'{a:<16} = {b}' for a,b in k.items())])+'    End\n  End\n'
def degis(eski,m,yeni,sat,tur='Behavior'):return f'  ReplaceModule {eski}\n    {tur} = {m} {yeni}\n'+ic(sat)+'    End\n  End\n'
def kaldir(*t):return ''.join(f'  RemoveModule {x}\n' for x in t)
def degisAI(eski,m,yeni,sat,loko):return f'  ReplaceModule {eski}\n    Behavior = {m} {yeni}\n'+ic(sat)+'    End\n'+''.join(f'    Locomotor = {a} {b}\n' for a,b in loko.items())+'  End\n'
def govde(eski,can,sup=None):return degis(eski,'ActiveBody','ModuleTag_02_Abd2',[f'MaxHealth               = {can}.0',f'InitialHealth           = {can}.0']+([f'SubdualDamageCap        = {can*2}','SubdualDamageHealRate   = 500','SubdualDamageHealAmount = 50'] if sup is None else []),'Body')
def can(etk,yuk,n):return ekle('MaxHealthUpgrade',etk,TriggeredBy=yuk,AddMaxHealth=f'{n}.0',ChangeType='ADD_CURRENT_HEALTH_TOO')
def silah(ad,*a):return f'\nWeapon {ad}\n'+''.join(f'  {k:<24}= {v}\n' for k,v in a)+'End\n'
def kopya(yeni,eski,sil=(),**deg):          # var olan silahin son hali + fark
    a={};cok=[]
    for x in TB['Weapon'][eski]:
        if x[0] in('ScatterTarget','WeaponBonus'):cok.append((x[0],' '.join(x[1:])))
        else:a.pop(x[0],None);a[x[0]]=' '.join(x[1:])
    for k in sil:a.pop(k,None)
    a.update({k:str(v) for k,v in deg.items()});return silah(yeni,*a.items(),*cok)
def kume(ad,h):return f'\nCommandSet {ad}\n'+''.join(f'  {i:<2} = {h[i]}\n' for i in sorted(h))+'End\n'
def eski_kume(ad):return {int(x[0]):x[1] for x in TB['CommandSet'][ad]}
def koy(h,b,*yuvalar):
    if b not in h.values():h[next(i for i in yuvalar if i not in h)]=b      # v2-abd1 yeniden uretilince dugme zaten yerindedir
def dugme(ad,komut,**k):return f'\nCommandButton {ad}\n  Command          = {komut}\n'+''.join(f'  {a:<16} = {b}\n' for a,b in k.items())+'End\n'
def yamadugme(ad,**k):return f'\nCommandButton {ad}\n'+''.join(f'  {a:<17} = {b}\n' for a,b in k.items())+'End\n'
def uret(ad,o,etk,res):return dugme(ad,'UNIT_BUILD',Object=o,TextLabel='CONTROLBAR:Construct'+etk,ButtonImage=res,ButtonBorderType='BUILD',DescriptLabel='CONTROLBAR:ToolTipConstruct'+etk)
def on(*n):return '  Prerequisites\n'+''.join(f'    Object = {x}\n' for x in n)+'  End\n'
def set_(kos,*s):return f'  WeaponSet\n    Conditions        = {kos}\n'+''.join(f'    {x}\n' for x in s)+'  End\n'
def etiket(o,m,parca=''):return [t for t,(k,_) in O[o].mod.items() if k==m and parca in t]
def portre(m):return alan(SelectPortrait=m+'_L',ButtonImage=m+'_B') if MODEL else ''
R=lambda m,ea:m+'_B' if MODEL else ea
bes=lambda x:int(math.ceil(x/5-1e-9)*5)                                      # 5'in katina yukari
def loko(ad,kaynak,**deg):
    a={}
    for x in TB['Locomotor'][kaynak]:a[x[0]]=' '.join(x[1:])
    a.update({k:str(v) for k,v in deg.items()});return f'\nLocomotor {ad}\n'+''.join(f'  {k:<28} = {v}\n' for k,v in a.items())+'End\n'

# ==== Seyir Fuzesi Salvosu ========================================================================
# Isin topunun hasari (gecici olcum: test/salvo_hesap.py): 40 darbe x 100 = 4000; alan toplami 22,18 M hasar x birim kare (iz dahil).
# Salvo: 8 fuze x 500 = 4000; yaricap 42 -> 8 x 500 x pi x 42^2 = 22,17 M. Hasar turu ayni (PARTICLE_BEAM): zirh carpanlari da ayni kalir.
# Engellenemez: fuze BALLISTIC_MISSILE / SMALL_MISSILE degildir (SCUD Firtinasi gibi; WeaponSet.cpp getVictimAntiMask, PointDefenseLaserUpdate), UNATTACKABLE Avenger'in AntiProjectile silahini da kapatir; bastirma (ECM) almaz.
GUC='SuperweaponParticleUplinkCannon'
yaz(W,'; Seyir Fuzesi Salvosu: 8 x 500, yaricap 42. Hesap: test/salvo_hesap.py'+silah('NWSalvoWarhead',('PrimaryDamage','500.0'),('PrimaryDamageRadius','42.0'),('AttackRange','600.0'),('DamageType','PARTICLE_BEAM'),('DeathType','EXPLODED'),('WeaponSpeed','99999.0'),('ProjectileObject','NWSalvoMissile'),
 ('ProjectileExhaust','TomahawkMissileExhaust'),('ProjectileDetonationFX','WeaponFX_BombTruckHighExplosiveBombDetonation'),('RadiusDamageAffects','SELF ALLIES ENEMIES NEUTRALS'),('DelayBetweenShots','0'),('ClipSize','1'),('ClipReloadTime','0'),('AutoReloadsClip','No'),('ProjectileCollidesWith','STRUCTURES')))
yaz(L,'''; Salvo: Cin topcu atesinin yontemi. Fuzeler harita kenarindan ucar; ilki tam hedefe, otekiler 120 yaricapa rastgele (mantik RNG'si, senkron). 4 saniyeye yayilir.
ObjectCreationList SUPERWEAPON_NWCruiseSalvo
  DeliverPayload
    Transport                      = NWSalvoCarrier
    FormationSize                  = 8
    FormationSpacing               = 26.0
    WeaponConvergenceFactor        = 1.0
    WeaponErrorRadius              = 120
    DelayDeliveryMax               = 4000
    StartAtPreferredHeight         = Yes
    StartAtMaxSpeed                = Yes
    MaxAttempts                    = 1
    DropDelay                      = 0
    DeliveryDistance               = 450
    VisibleItemsDroppedPerInterval = 1
    VisibleNumBones                = 1
    VisiblePayloadTemplateName     = NWSalvoMissile
    VisiblePayloadWeaponTemplate   = NWSalvoWarhead
    InheritTransportVelocity       = Yes
    SelfDestructObject             = Yes
    DeliveryDecalRadius            = 160
    DeliveryDecal
      Texture                   = SCCScudStorm_GLA
      Style                     = SHADOW_ALPHA_DECAL
      OpacityMin                = 25%
      OpacityMax                = 50%
      OpacityThrobTime          = 500
      Color                     = R:80 G:150 B:255 A:255
      OnlyVisibleToOwningPlayer = Yes
    End
  End
End''')
yaz(P,f'''; Ad ve tur ayni kaldi: geri sayim, bilgisayar betikleri, sesli uyarilar ve Turnuva Kurallari guce adiyla bakar. Doldurma suresi degismez.
SpecialPower {GUC}
  InitiateSound      = TomahawkWeapon
  RadiusCursorRadius = 160
End''')
s='''; ---- Seyir fuzesi: ucarken tasiyici (gorunuru fuzenin kendisi), hedefe 450 kala gercek fuze ----'''+loko('NWSalvoLocomotor','ChinaArtilleryBarrageCannonLocomotor',Speed=240,SpeedDamaged=240,MinSpeed=240,Acceleration=240,AccelerationDamaged=240,PreferredHeight=150)
s+=reskin('NWSalvoCarrier','ChinaArtilleryCannon')+nesne('NWSalvoCarrier',alan(DisplayName='OBJECT:TomahawkMissile',Side='America',KindOf='+NO_COLLIDE',VisionRange='0.0',RadarPriority='NOT_ON_RADAR')
 +ekle('W3DModelDraw','ModuleTag_Ciz_Abd2','DefaultConditionState','  Model           = AVTomahawk_M','  ParticleSysBone = None TomahawkMissileExhaust','End','ConditionState = DOOR_1_OPENING','  Model = NONE','End','ConditionState = DOOR_1_CLOSING','  Model = NONE','End',tur='Draw')
 +degisAI(etiket('ChinaArtilleryCannon','DeliverPayloadAIUpdate')[0],'DeliverPayloadAIUpdate','ModuleTag_AI_Abd2',[],{'SET_NORMAL':'NWSalvoLocomotor'}))
s+=reskin('NWSalvoMissile','TomahawkMissile')+nesne('NWSalvoMissile',alan(KindOf='-BALLISTIC_MISSILE -SMALL_MISSILE +UNATTACKABLE')+degis('ModuleTag_02','ActiveBody','ModuleTag_02_Abd2',['MaxHealth     = 10000.0','InitialHealth = 10000.0'],'Body'))
yaz(T,s)
def uydu_ciz():
    dur=lambda k,m,ps:f'      ConditionState = {k}\n        Model           = {m}\n'+''.join(f'        ParticleSysBone = {a} {b}\n' for a,b in ps)+'      End\n'
    hs=[('Smoke01','SmolderingSmoke'),('Smoke02','SmolderingSmoke'),('Fire01','SmolderingFireLarge')];ha=[('Smoke01','SmokeFactionLarge'),('Smoke02','SmolderingSmoke'),('Fire01','SmolderingFireLarge'),('Fire02','SmolderingFireLarge'),('Spark01','LiveWireSparks')]
    u=lambda x:[(f'Isik0{i}','ParticleUplinkCannon_OuterNode'+x) for i in(1,4,5)]
    is_={'':[], 'DOOR_1_OPENING':u('LightFlare'),'DOOR_1_WAITING_OPEN':u('MediumFlare'),'DOOR_1_WAITING_TO_CLOSE':[(f'Isik0{i}','ParticleUplinkCannon_OuterNodeIntenseFlare') for i in range(1,6)]+[('Isik01','ParticleUplinkCannon_InnerConnectorMediumFlare'),('Isik02','BuildUpBlueSpark'),('Isik03','BuildUpBlueSpark')]}
    r=''
    for d,ps in is_.items():
        for h,m,a in(('','NWUydu',[]),('DAMAGED','NWUydu_D',hs),('REALLYDAMAGED','NWUydu_E',ha)):r+=dur(' '.join(x for x in(d,h) if x) or 'NONE',m,ps+a)
    r+=dur('RUBBLE','NWUydu_E',ha);ins=lambda k,x:f'      ConditionState = AWAITING_CONSTRUCTION PARTIALLY_CONSTRUCTED ACTIVELY_BEING_CONSTRUCTED{k}\n        Model = {x}\n        Flags = ADJUST_HEIGHT_BY_CONSTRUCTION_PERCENT\n      End\n'
    return ['OkToChangeModelColor = Yes']+(r+ins('','NWUydu')+ins(' DAMAGED','NWUydu_D')+ins(' REALLYDAMAGED','NWUydu_E')+'      ConditionState = AWAITING_CONSTRUCTION\n        Model = NONE\n      End\n'+''.join(f'      AliasConditionState = {x}\n' for x in('AWAITING_CONSTRUCTION DAMAGED','AWAITING_CONSTRUCTION REALLYDAMAGED','SOLD','SOLD DAMAGED','SOLD REALLYDAMAGED'))).strip().split('\n')
s='; ---- Uydu yer istasyonu: isin topu binasinin yerinde. Fiyat, sure, enerji, can, on kosul, taban olcusu ve super silah siniri ayni; nesne adi kalir (bilgisayarin us listesi adla ister) ----'
BINA=('AmericaParticleCannonUplink','AirF_AmericaParticleCannonUplink','Lazr_AmericaParticleCannonUplink','SupW_AmericaParticleCannonUplink','Boss_ParticleCannonUplink')
for o in BINA:
    ol=etiket(o,'SlowDeathBehavior');assert len(ol)==1 and len(etiket(o,'SpecialAbility'))==1,o
    s+=nesne(o,portre('NWUydu')+alan(DisplayName='OBJECT:NWCruiseSalvo')
     +(kaldir(*[t for t,(m,_) in O[o].mod.items() if m.endswith('Draw')])+ekle('W3DModelDraw','ModuleTag_01_Abd2',*uydu_ciz(),tur='Draw') if MODEL else '')
     +kaldir(*etiket(o,'SpecialAbility'),*etiket(o,'ParticleUplinkCannonUpdate'))
     +ekle('OCLSpecialPower','ModuleTag_Salvo_Abd2',SpecialPowerTemplate=GUC,OCL='SUPERWEAPON_NWCruiseSalvo',CreateLocation='CREATE_AT_EDGE_NEAR_SOURCE')
     +ekle('MissileLauncherBuildingUpdate','ModuleTag_SalvoIsik_Abd2',SpecialPowerTemplate=GUC,DoorOpenTime=11667,DoorWaitOpenTime=14000,DoorCloseTime=3000)
     +degis(ol[0],'SlowDeathBehavior','ModuleTag_18_Abd2',['ExemptStatus     = UNDER_CONSTRUCTION','DestructionDelay = 2000','FX               = INITIAL FX_BuildingDie','FX               = FINAL FX_StructureMediumDeath','OCL              = FINAL OCL_LargeStructureDebris']))
yaz(T,s)
yaz(C,'; Salvo dugmeleri: isin gibi surulmez (CAN_USE_WAYPOINTS yok), hedef dairesi SCUD Firtinasi gibi'+''.join(yamadugme(b,Options='NEED_SPECIAL_POWER_SCIENCE NEED_TARGET_POS CONTEXTMODE_COMMAND',TextLabel='CONTROLBAR:NWCruiseSalvo'+('Shortcut' if 'Shortcut' in b else ''),ButtonImage='NWSimgeSalvo' if MODEL else 'SSScudStorm',DescriptLabel='CONTROLBAR:ToolTipNWCruiseSalvo',RadiusCursorType='SCUDSTORM')
 for b in('Command_FireParticleUplinkCannon','Command_FireParticleUplinkCannonFromShortcut','SupW_Command_FireParticleUplinkCannon','SupW_Command_FireParticleUplinkCannonFromShortcut'))
 +''.join(yamadugme(p+'Command_ConstructAmericaParticleCannonUplink',TextLabel='CONTROLBAR:ConstructNWCruiseSalvo',**({'ButtonImage':'NWUydu_B'} if MODEL else {}),DescriptLabel='CONTROLBAR:ToolTipConstructNWCruiseSalvo') for p in('','AirF_','SupW_','Lazr_','Boss_')))

# ==== ortak: enkaz, olum, tank cizimi =============================================================
def enkaz(m):
    yaz(T,reskin(m+'Hulk','DeadCrusaderHulk')+nesne(m+'Hulk','  ReplaceModule ModuleTag_01\n    Draw = W3DModelDraw ModuleTag_01_Abd2\n'+ic(['DefaultConditionState',f'  Model = {m}_E','End'])+'    End\n  End\n'))
    tek=f'  CreateObject\n    ObjectNames          = {m}Hulk\n    Count                = 1\n    Disposition          = SEND_IT_FLYING\n    DispositionIntensity = 0.1\n  End\n'
    mol=lambda a,n,g:f'  CreateDebris\n    ModelNames           = {" ".join(f"GXMammoth_D{i:02d}" for i in range(a,a+4))}\n    Count                = {n}\n    Mass                 = 5.0\n    Disposition          = SEND_IT_FLYING\n    DispositionIntensity = {g}\n  End\n'
    yaz(L,f'ObjectCreationList OCL_{m}Wreck\n{tek}{mol(1,2,2.5)}{mol(5,3,2.3)}End\n\nObjectCreationList OCL_{m}Crushed\n{tek}End')
def olum(o,m):
    s='';t3=etiket(o,'SlowDeathBehavior');assert len(t3)==3,(o,t3)
    for t,ol,ge,sap,fx in zip(t3,(20,20,60),(200,6000,100),(100,1000,50),('FX_GenericTankDeathEffect','FX_CrusaderCatchFire',None)):
        s+=degis(t,'SlowDeathBehavior',t+'_Abd2',['DeathTypes               = ALL -CRUSHED -SPLATTED',f'ProbabilityModifier      = {ol}',f'DestructionDelay         = {ge}',f'DestructionDelayVariance = {sap}']+([f'FX                       = INITIAL {fx}'] if fx else [])
         +['OCL                      = INITIAL OCL_ReforgedTankWreckFire',f'OCL                      = FINAL OCL_{m}Wreck','FX                       = FINAL FX_GenericTankDeathExplosion'])
    return s+degis(etiket(o,'CreateObjectDie')[0],'CreateObjectDie','ModuleTag_Ezilme_Abd2',['DeathTypes   = NONE +CRUSHED +SPLATTED',f'CreationList = OCL_{m}Crushed'])
def tank_ciz(o,m,tur='W3DTankDraw',ek=('TrackMarks              = EXTnkTrack.tga','TreadAnimationRate      = 2.0','TreadDriveSpeedFraction = 0.3','TreadPivotSpeedFraction = 0.6')):
    e=[t for t,(k,_) in O[o].mod.items() if k.endswith('Draw')];assert len(e)==1,(o,e)
    return kaldir(e[0])+ekle(tur,'ModuleTag_01_Abd2','OkToChangeModelColor = Yes','DefaultConditionState',f'  Model             = {m}','  Turret            = Turret','  TurretPitch       = TurretEL','  WeaponFireFXBone  = PRIMARY TurretMS','  WeaponRecoilBone  = PRIMARY Barrel','  WeaponMuzzleFlash = PRIMARY TurretFX','  WeaponLaunchBone  = PRIMARY TurretMS','End',
     'ConditionState = REALLYDAMAGED',f'  Model = {m}_D','End','ConditionState = RUBBLE',f'  Model = {m}_D','End',*ek,tur='Draw')
PARCA=lambda o:kaldir(*[t for t,(m,i) in O[o].mod.items() if m=='SubObjectsUpgrade'])

# ==== Lazer Generali: railgun =====================================================================
yaz(T,'; ---- Railgun izi: mavi beyaz, kisa omurlu. Uc silah da kullanir ----'+reskin('NWRailShotBeam','Lazr_CrusaderLaserBeam')+nesne('NWRailShotBeam',
 '  ReplaceModule ModuleTag_01\n    Draw = W3DLaserDraw ModuleTag_01_Abd2\n'+ic(['Texture             = EXLaser.tga','NumBeams            = 4','InnerBeamWidth      = 0.8','InnerColor          = R:235 G:245 B:255 A:250','OuterBeamWidth      = 4.5','OuterColor          = R:40 G:90 B:220 A:120','Tile                = No','ScrollRate          = 0','Segments            = 1','SegmentOverlapRatio = 0'])+'    End\n  End\n'
 +'  ReplaceModule ModuleTag_07\n    ClientUpdate = LaserUpdate ModuleTag_07_Abd2\n'+ic(['MuzzleParticleSystem = GenericBlueLaserFlare','TargetParticleSystem = GenericBlueLaserFlare','PunchThroughScalar   = 1.3'])+'    End\n  End\n'))
IZ=dict(LaserName='NWRailShotBeam')
yaz(W,'; Railgun: lazer silahlarinin sayilari aynen, yalniz iz, agiz alevi ve ses degisir'+kopya('NWRailTankGun','Lazr_CrusaderTankGun',**IZ,FireFX='WeaponFX_GenericTankGunNoTracer',VeterancyFireFX='HEROIC WeaponFX_HeroicGenericTankGunNoTracer',FireSound='PaladinTankWeapon')
 +''.join(kopya(y,e,**IZ,FireFX='WeaponFX_GenericTankGunNoTracer',FireSound='CrusaderTankWeapon') for y,e in(('NWRailDefenseGround','Lazr_PatriotMissileWeapon'),('NWRailDefenseAssist','Lazr_PatriotMissileAssistWeapon'),('NWRailDefenseAir','Lazr_PatriotMissileWeaponAir'))))
o='Lazr_AmericaTankCrusader';assert len(O[o].ws)==1
yaz(T,'; ---- Railgun Tank: Lazer Tankinin yerinde; fiyat, can, zirh, hiz, enerji ayni ----'+nesne(o,portre('NWRayTank')+alan(DisplayName='OBJECT:NWRailTank',VoiceSelect='CrusaderTankVoiceSelect',VoiceAttack='CrusaderTankVoiceAttack')
 +'  UnitSpecificSounds\n'+''.join(f'    {a:<15} = {b}\n' for a,b in(('VoiceCreate','CrusaderTankVoiceCreate'),('TurretMoveStart','NoSound'),('TurretMoveLoop','TurretMoveLoop'),('SoundEject','PilotSoundEject'),('VoiceEject','PilotVoiceEject'),('VoiceCrush','CrusaderTankVoiceCrush'),('VoiceEnter','CrusaderTankVoiceMove')))+'  End\n'
 +set_('None','Weapon            = PRIMARY NWRailTankGun')+(tank_ciz(o,'NWRayTank')+olum(o,'NWRayTank')+PARCA(o) if MODEL else '')))
if MODEL:enkaz('NWRayTank')
def kule_ciz(m):
    b=[f'  WeaponFireFXBone = {x} WeaponA' for x in('PRIMARY','SECONDARY','TERTIARY')]+[f'  WeaponRecoilBone = {x} Barrel' for x in('PRIMARY','SECONDARY','TERTIARY')]
    r=['OkToChangeModelColor = Yes','DefaultConditionState',f'  Model            = {m}','  Turret           = Turret','  TurretPitch      = TurretEL',*b,'End','ConditionState = DAMAGED',f'  Model            = {m}_D','  ParticleSysBone  = Smoke01 SmolderingSmoke','End','ConditionState = REALLYDAMAGED',f'  Model            = {m}_D','  ParticleSysBone  = Smoke01 SmokeFactionLarge','  ParticleSysBone  = Fire01 SmolderingFire','End','ConditionState = RUBBLE',f'  Model            = {m}_E','  ParticleSysBone  = Smoke01 SmolderingSmoke','  ParticleSysBone  = Fire01 SmolderingFire','End']
    for k,x in(('',''),(' DAMAGED','_D'),(' REALLYDAMAGED','_D')):r+=[f'ConditionState = AWAITING_CONSTRUCTION PARTIALLY_CONSTRUCTED ACTIVELY_BEING_CONSTRUCTED{k}',f'  Model = {m}{x}','  Flags = ADJUST_HEIGHT_BY_CONSTRUCTION_PERCENT','End']
    return r+['ConditionState = AWAITING_CONSTRUCTION','  Model = NONE','End']+['AliasConditionState = '+x for x in('AWAITING_CONSTRUCTION DAMAGED','AWAITING_CONSTRUCTION REALLYDAMAGED','SOLD','SOLD DAMAGED','SOLD REALLYDAMAGED')]
o='Lazr_AmericaPatriotBattery'
ws=O[o].ws;assert len(ws)==1;DG={'Lazr_PatriotMissileWeapon':'NWRailDefenseGround','Lazr_PatriotMissileAssistWeapon':'NWRailDefenseAssist','Lazr_PatriotMissileWeaponAir':'NWRailDefenseAir'}
yaz(T,'; ---- Railgun Defense: Lazer Savunma Kulesinin yerinde; fiyat, can, enerji, menzil ve hasar ayni ----'+nesne(o,portre('NWRayKule')+alan(DisplayName='OBJECT:NWRailDefense')
 +set_('None',*[f'{x[0]} = '+' '.join(DG.get(y,y) for y in x[1:]) for x in ws[0] if x[0]!='Conditions'])+(degis('ModuleTag_01','W3DModelDraw','ModuleTag_01_Abd2',kule_ciz('NWRayKule'),'Draw')+kaldir('ModuleTag_Fracture') if MODEL else '')))
yaz(C,'; Lazer Generali'+yamadugme('Lazr_Command_ConstructAmericaTankCrusader',TextLabel='CONTROLBAR:ConstructNWRailTank',**({'ButtonImage':'NWRayTank_B'} if MODEL else {}),DescriptLabel='CONTROLBAR:ToolTipConstructNWRailTank')
 +yamadugme('Lazr_Command_ConstructAmericaPatriotBattery',TextLabel='CONTROLBAR:ConstructNWRailDefense',**({'ButtonImage':'NWRayKule_B'} if MODEL else {}),DescriptLabel='CONTROLBAR:ToolTipConstructNWRailDefense'))
lzp={x[0]:x[1] for x in TB['Weapon']['Lazr_PaladinTankGun']};assert(lzp['PrimaryDamage'],lzp['DelayBetweenShots'])==('70.0','1000')
# LRRC: onceki Railgun Carrier nesnesi (Tomahawk'tan turetildi: bilgisayarin Tomahawk isteyen ekipleri bunu uretir). Sayilar oyunun Paladin'i; menzil Cin'in Inferno topu
inf={x[0]:x[1] for x in TB['Weapon']['InfernoCannonGun'] if len(x)>1};o='Lazr_AmericaVehicleRailgun'
yaz(W,'; LRRC: Lazer Generali Paladininin ozgun hasari ve atis hizi (70 / 1 sn), Cin topcusunun menzili; egik atis. Hasar turu topcu patlamasi (yeni Paladin gibi). Mermi izi mavi, dususu Cin topcusunun patlamasi'+kopya('NWLrrcGun','PaladinTankGun',PrimaryDamage=lzp['PrimaryDamage'],DelayBetweenShots=lzp['DelayBetweenShots'],AttackRange=inf['AttackRange'],MinimumAttackRange=inf['MinimumAttackRange'],MinTargetPitch=-90,MaxTargetPitch=79,ProjectileObject='NWLrrcShell',DamageType='EXPLOSION',DeathType='EXPLODED',
 WeaponSpeed=350,MinWeaponSpeed=100,ScaleWeaponSpeed='Yes',WeaponRecoil=8,ProjectileDetonationFX='WeaponFX_InfernoTankShellDetonation',FireSound='OverlordTankWeapon',BallisticRange=inf['AttackRange']))
yaz(T,'; ---- LRRC: Paladin ve Tomahawk yerine tek topcu araci. Fuze durdurucusu yok ----'+reskin('NWLrrcShell','NukeCannonShell')+nesne('NWLrrcShell',degis('ModuleTag_01_Reforged','W3DModelDraw','ModuleTag_01_Abd2',['DefaultConditionState','  Model           = AVTankShel','  ParticleSysBone = None GenericBlueLaserFlare','  ParticleSysBone = None JetContrailBlue','End'],'Draw'))
 +nesne(o,alan(BuildCost=1100,BuildTime='12.0',VisionRange=180,ShroudClearingRange=300,KindOf='-ATTACK_NEEDS_LINE_OF_SIGHT',ExperienceValue='100 100 200 400',ExperienceRequired='0 200 300 600',UpgradeCameo5='Upgrade_AmericaCompositeArmor')+set_('None','Weapon            = PRIMARY NWLrrcGun')+'  ArmorSet\n    Conditions = None\n    Armor      = TankArmor\n    DamageFX   = TankDamageFX\n  End\n'
 +govde('ModuleTag_02_Unite',500)+can('ModuleTag_Kompozit_Abd2','Upgrade_AmericaCompositeArmor',100)+degisAI('ModuleTag_03_Unite','AIUpdateInterface','ModuleTag_03_Abd2',['Turret','  TurretTurnRate        = 180','  TurretPitchRate       = 120','  AllowsPitch           = Yes','  MinPhysicalPitch      = -10','  ControlledWeaponSlots = PRIMARY','End','AutoAcquireEnemiesWhenIdle = Yes'],{'SET_NORMAL':'CrusaderLocomotor'})))
yaz(C,yamadugme('Lazr_Command_ConstructAmericaVehicleRailgun',TextLabel='CONTROLBAR:ConstructNWLrrc',DescriptLabel='CONTROLBAR:ToolTipConstructNWLrrc'))

# Avenger (Lazer Generali): "butun taraflar" maddesi geregi lazer yerine kucuk fuzeler. Govde, kule ve silah oteki generallerin Avenger'indan okunur; fiyat ve can degismez
o,k='Lazr_AmericaTankAvenger','SupW_AmericaTankAvenger'
def satir(i):
    r=[]
    for x in i:r.append(x[0] if len(x)==1 else f'{x[0]} = '+' '.join(x[1:]))
    return r
assert O[k].ws[0][1][2]=='NWAvengerStinger'
yaz(W,"; Avenger (Lazer Generali): gelen fuzeleri kucuk fuzeyle keser; sayilar eski nokta savunma lazerinin"+''.join(kopya(f'NWLazrIntercept{i}','AvengerPointDefenseLaser'+n,DeathType='EXPLODED',LaserName='NWStingerTrail',LaserBoneName=f'WeaponA0{i+2}',FireFX='FX_StingerMissileIgnition',FireSound='StingerMissileWeapon',ProjectileDetonationFX='WeaponFX_StingerMissileDetonation') for i,n in((1,'One'),(2,'Two'))))
s=reskin('NWStingerTrail','Lazr_CrusaderLaserBeam')+nesne('NWStingerTrail','  ReplaceModule ModuleTag_01\n    Draw = W3DLaserDraw ModuleTag_01_Abd2\n'+ic(['Texture             = EXLaser.tga','NumBeams            = 2','InnerBeamWidth      = 0.5','InnerColor          = R:255 G:236 B:200 A:170','OuterBeamWidth      = 1.8','OuterColor          = R:150 G:150 B:150 A:90','Tile                = No','ScrollRate          = 0','Segments            = 1','SegmentOverlapRatio = 0'])+'    End\n  End\n'
 +'  ReplaceModule ModuleTag_07\n    ClientUpdate = LaserUpdate ModuleTag_07_Abd2\n      TargetParticleSystem = BlueSparks02\n    End\n  End\n'+degis('ModuleTag_04','LifetimeUpdate','ModuleTag_04_Abd2',['MinLifetime = 300','MaxLifetime = 300']))
g_=O[k].f;x=''
cz=[t for t,(m,_) in O[k].mod.items() if m.endswith('Draw')][0];e=[t for t,(m,_) in O[o].mod.items() if m.endswith('Draw')][0]
x+=kaldir(e)+ekle(O[k].mod[cz][0],'ModuleTag_01_Abd2',*satir(O[k].mod[cz][1]),tur='Draw')
ai=etiket(k,'AIUpdateInterface')[0];x+=degisAI(etiket(o,'AIUpdateInterface')[0],'AIUpdateInterface','ModuleTag_03_Abd2',satir(O[k].mod[ai][1]),{'SET_NORMAL':O[k].loco['SET_NORMAL'][0]})
if MODEL:
    for a_,b_ in zip(etiket(o,'SlowDeathBehavior'),etiket(k,'SlowDeathBehavior')):x+=degis(a_,'SlowDeathBehavior',a_+'_Abd2',satir(O[k].mod[b_][1]))
    x+=degis(etiket(o,'CreateObjectDie')[0],'CreateObjectDie','ModuleTag_Ezilme_Abd2',satir(O[k].mod[etiket(k,'CreateObjectDie')[0]][1]))
for i,t in((1,'ModuleTag_Laser_One'),(2,'ModuleTag_Laser_Two')):x+=degis(t,'PointDefenseLaserUpdate',f'ModuleTag_Kes{i}_Abd2',[f'WeaponTemplate = NWLazrIntercept{i}']+[y for y in satir(O[o].mod[t][1]) if not y.startswith('WeaponTemplate')])
x+=kaldir(*etiket(o,'OverlordContain'),*etiket(o,'SubObjectsUpgrade'))
yaz(T,'; ---- Avenger (Lazer Generali): lazer yerine Stinger fuzeleri ----'+s+nesne(o,alan(**{a_:' '.join(g_[a_]) for a_ in('SelectPortrait','ButtonImage','GeometryMajorRadius','GeometryMinorRadius','GeometryHeight','VoiceAttack')})+set_('None','Weapon            = PRIMARY NWAvengerStinger')+x))
yaz(C,yamadugme('Lazr_Command_ConstructAmericaVehicleAvenger',ButtonImage=' '.join(g_['ButtonImage']),DescriptLabel='CONTROLBAR:ToolTipConstructNWAvenger'))

# ==== Super Silah Generali ========================================================================
# Stryker: Humvee (240) < 340 < Abrams (480)
yaz(W,'; Stryker: 25 hasar/sn (Abrams 30)'+kopya('NWStrykerGun','CrusaderTankGun',PrimaryDamage='55.0',DelayBetweenShots=2200)
 +'\n; Ozel Kuvvetler: Ranger tufegi x 1,25 hasar'+kopya('NWSpecialForcesRifle','RangerAdvancedCombatRifle',PrimaryDamage=float({x[0]:x[1] for x in TB['Weapon']['RangerAdvancedCombatRifle'] if len(x)>1}['PrimaryDamage'])*1.25)
 +'\n; SR-72: Blackbird bombasi x 1,15 (400 -> 460); yakit-hava bombasi yok'+kopya('NWSr72BombWeapon','AuroraBombWeapon',PrimaryDamage=f"{float({x[0]:x[1] for x in TB['Weapon']['AuroraBombWeapon'] if len(x)>1}['PrimaryDamage'])*1.15:g}.0"))
k='SupW_AmericaTankCrusader';o='SupW_AmericaVehicleStryker'
s='; ---- Stryker: tekerlekli hafif tank. Humvee 240 < 340 < Abrams 420 can; hiz 50 ----'+loko('NWStrykerLocomotor','HumveeLocomotor',Speed=50,SpeedDamaged=40)+reskin(o,k)
s+=nesne(o,portre('NWStryker')+alan(DisplayName='OBJECT:NWStryker',BuildCost=950,BuildTime='9.0')+(alan(GeometryMajorRadius='15.0',GeometryMinorRadius='6.6',GeometryHeight='13.0') if MODEL else '')+on('SupW_AmericaWarFactory')+set_('None','Weapon            = PRIMARY NWStrykerGun')+govde('ModuleTag_02_Reforged',340)
 +kaldir(*etiket(k,'MaxHealthUpgrade'))+can('ModuleTag_Kompozit_Abd2','Upgrade_AmericaCompositeArmor',68)+degisAI(etiket(k,'AIUpdateInterface')[0],'AIUpdateInterface','ModuleTag_03_Abd2',['Turret','  TurretTurnRate        = 180','  TurretPitchRate       = 120','  AllowsPitch           = Yes','  AimFromMuzzle         = Yes','  MinPhysicalPitch      = -15','  ControlledWeaponSlots = PRIMARY','End','AutoAcquireEnemiesWhenIdle = Yes'],{'SET_NORMAL':'NWStrykerLocomotor'})
 +(tank_ciz(k,'NWStryker','W3DTankTruckDraw',('TrackMarks                = EXTireTrack.tga','Dust                      = RocketBuggyDust','DirtSpray                 = RocketBuggyDirtSpray','LeftFrontTireBone         = Tire01','RightFrontTireBone        = Tire02','MidLeftFrontTireBone      = Tire03','MidRightFrontTireBone     = Tire04','MidLeftRearTireBone       = Tire05','MidRightRearTireBone      = Tire06','LeftRearTireBone          = Tire07','RightRearTireBone         = Tire08','TireRotationMultiplier    = 0.2'))+olum(k,'NWStryker')+PARCA(k) if MODEL else ''))
yaz(T,s)
if MODEL:enkaz('NWStryker')
# Sentinel: baska generalin Sentry'sinden turetilir; ayni generaldeki kaynaktan turetilirse motor ikisini ayni birim sayar (ThingTemplate::isEquivalentTo)
k='Lazr_AmericaVehicleSentryDrone';o='SupW_AmericaVehicleSentinel';sk=O['SupW_AmericaVehicleSentryDrone'];bed=bes(int(sk.f['BuildCost'][0])*1.15)
assert set(O[k].mod)==set(sk.mod)
b=['  Turret            = Turret','  TurretPitch       = TurretEL','  WeaponFireFXBone  = PRIMARY WeaponA','  WeaponLaunchBone  = PRIMARY WeaponA'];g='  {}SubObject     = ROKETUP01 HOUSECOLOR02'
sc=['OkToChangeModelColor = Yes','DefaultConditionState','  Model             = NWSentinel',*b,g.format('Hide'),'End','ConditionState = REALLYDAMAGED','  Model             = NWSentinel_D',g.format('Hide'),'End','ConditionState = RUBBLE','  Model             = NWSentinel_D',g.format('Hide'),'End','AliasConditionState = RUBBLE WEAPONSET_PLAYER_UPGRADE',
 'ConditionState = WEAPONSET_PLAYER_UPGRADE','  Model             = NWSentinel',g.format('Show'),'End','ConditionState = WEAPONSET_PLAYER_UPGRADE REALLYDAMAGED','  Model             = NWSentinel_D',g.format('Show'),'End']
yaz(T,'; ---- Sentinel: Sentry Drone ile ayni govde ve kurallar, tufek yerine Missile Defender roketi (ayni silah nesnesi; lazer isaretleme yok) ----'+reskin(o,k)+nesne(o,portre('NWSentinel')+alan(DisplayName='OBJECT:NWSentinel',Side='AmericaSuperWeaponGeneral',BuildCost=bed)+on('SupW_AmericaWarFactory')
 +set_('None','Weapon            = PRIMARY NONE')+set_('PLAYER_UPGRADE','Weapon            = PRIMARY MissileDefenderMissileWeapon')+(kaldir(*[t for t,(m,_) in O[k].mod.items() if m.endswith('Draw')])+ekle('W3DTankDraw','ModuleTag_01_Abd2',*sc,tur='Draw')+PARCA(k) if MODEL else '')))
# Ozel Kuvvetler
k='Lazr_AmericaInfantryRanger';o='SupW_AmericaInfantrySpecialForces';r=O['SupW_AmericaInfantryRanger'];assert r.can()==O[k].can()
G='Upgrade_NWSpecialForcesGear'
yaz(U,f'; Ic kullanim: Ozel Kuvvetler dogustan tam techizatli gorunur\nUpgrade {G}\n  DisplayName = OBJECT:NWSpecialForces\n  Type        = OBJECT\n  BuildTime   = 0.0\n  BuildCost   = 0\nEnd')
s='; ---- Ozel Kuvvetler: Ranger + %30 can, +%10 hiz, +%25 hasar, +%30 fiyat; sersemletici bomba dogustan ----'+loko('NWSpecialForcesLocomotor','BasicHumanLocomotor',Speed=22,SpeedDamaged=11)+reskin(o,k)
s+=nesne(o,portre('NWOzelKuvvet')+alan(DisplayName='OBJECT:NWSpecialForces',Side='AmericaSuperWeaponGeneral',BuildCost=bes(int(r.f['BuildCost'][0])*1.3),CommandSet='NWSpecialForcesCommandSet',UpgradeCameo1='Upgrade_AmericaAdvancedTraining',UpgradeCameo2='Upgrade_InfantryCaptureBuilding',UpgradeCameo3='Upgrade_AmericaChemicalSuits',UpgradeCameo4='NONE')
 +on('SupW_AmericaBarracks','SupW_AmericaStrategyCenter')+set_('None','Weapon            = PRIMARY NWSpecialForcesRifle','AutoChooseSources = PRIMARY FROM_SCRIPT FROM_AI DEFAULT_SWITCH_WEAPON','Weapon            = SECONDARY RangerFlashBangGrenadeWeapon','AutoChooseSources = SECONDARY FROM_SCRIPT FROM_AI')
 +govde('ModuleTag_03',int(r.can()*1.3+.5),0)+degisAI('ModuleTag_06','AIUpdateInterface','ModuleTag_06_Abd2',['AutoAcquireEnemiesWhenIdle = Yes'],{'SET_NORMAL':'NWSpecialForcesLocomotor'})+kaldir(*etiket(k,'WeaponSetUpgrade'))
 +ekle('GrantUpgradeCreate','ModuleTag_Techizat_Abd2',UpgradeToGrant=G)+''.join(degis(t,'SubObjectsUpgrade',t+'_Abd2',['TriggeredBy    = '+G,'ShowSubObjects = '+p]) for t,p in(('ModuleTag_FlashBangParts','FLASHUP01'),('ModuleTag_TrainingParts','TRAINUP01'))))
yaz(T,s)
# SR-72
o='SupW_AmericaJetAurora'
yaz(T,'; ---- SR-72: gaz (yakit-hava) bombasi yerine Blackbird bombasi x 1,15 ----'+nesne(o,alan(VoiceSelect='AuroraBomberVoiceSelect',VoiceAttack='AuroraBomberVoiceAttack')+set_('None','Weapon            = PRIMARY NWSr72BombWeapon')))
wf,bk=eski_kume('SupW_AmericaWarFactoryCommandSet'),eski_kume('SupW_AmericaBarracksCommandSet')
koy(wf,'SupW_Command_ConstructAmericaVehicleStryker',1,5,12);koy(wf,'SupW_Command_ConstructAmericaVehicleSentinel',5,12);koy(bk,'SupW_Command_ConstructAmericaInfantrySpecialForces',6,5,9)
yaz(C,'; Super Silah Generali'+uret('SupW_Command_ConstructAmericaVehicleStryker','SupW_AmericaVehicleStryker','NWStryker',R('NWStryker','SACLeopard'))+uret('SupW_Command_ConstructAmericaVehicleSentinel','SupW_AmericaVehicleSentinel','NWSentinel',R('NWSentinel','SAsentry'))+uret('SupW_Command_ConstructAmericaInfantrySpecialForces','SupW_AmericaInfantrySpecialForces','NWSpecialForces',R('NWOzelKuvvet','SARanger'))
 +dugme('Command_NWSpecialForcesFlashBang','SWITCH_WEAPON',WeaponSlot='SECONDARY',Options='CHECK_LIKE OK_FOR_MULTI_SELECT',TextLabel='CONTROLBAR:FlashBangGrenadeMode',ButtonImage='SSFlashbang',ButtonBorderType='ACTION',DescriptLabel='CONTROLBAR:ToolTipSwitchToUSAFlashBang')
 +kume('SupW_AmericaWarFactoryCommandSet',wf)+kume('SupW_AmericaBarracksCommandSet',bk)+kume('NWSpecialForcesCommandSet',{1:'Command_AmericaRangerCaptureBuilding',2:'Command_AmericaRangerSwitchToMachineGun',4:'Command_NWSpecialForcesFlashBang',11:'Command_AttackMove',13:'Command_Guard',14:'Command_Stop'}))

# ==== goruntuler, dosyalar ========================================================================
g=f'{CIK}/ini/MappedImages/HandCreated/NWAbd2Gorsel.ini'
if MODEL:
    img=lambda ad,dk,n,c:f'\nMappedImage {ad}\n  Texture = {dk}\n  TextureWidth = {n}\n  TextureHeight = {n}\n  Coords = {c}\n  Status = NONE\nEnd\n';s='; Unite/abd2: dugme ve portre resimleri (kendi modellerimizin goruntusu, kendi cizimlerimiz).\n'
    for m in('NWUydu','NWRayTank','NWRayKule','NWStryker','NWSentinel','NWOzelKuvvet'):s+=img(m+'_L',m+'Resim.tga',256,'Left:0 Top:0 Right:200 Bottom:160')+img(m+'_B',m+'Resim.tga',256,'Left:0 Top:162 Right:100 Bottom:242')
    open(g,'w',newline='\n').write(s+img('NWSimgeSalvo','NWSalvoSimge.tga',128,'Left:0 Top:0 Right:100 Bottom:80'))
elif os.path.exists(g):os.remove(g)
y=f'{CIK}/v2-abd2/ini-ek';os.makedirs(y,exist_ok=True)
for d in os.listdir(y):os.remove(f'{y}/{d}')
for d,s in K.items():s.encode('ascii');open(f'{y}/{d}','w',newline='\n').write(s.rstrip()+'\n')
print({d:len(s) for d,s in K.items()});print('Sentinel',bed,'| fabrika',wf,'| kisla',bk)
