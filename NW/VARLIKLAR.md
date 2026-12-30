# Varlıklar

Paketteki her model, doku ve harita bu proje için üretildi; üreticileri `kaynak/` altındadır. Birim ve bina gövdelerinin çoğu Meshy (meshy.ai, ücretli plan) ile, bizim yazdığımız tariflerden üretildi; `kaynak/meshy/` onları oyun modeline çevirir (parçalar, kemikler, general rengi, hasarlı hâl, 500 üçgen altı uzak model). Çizgi roman kareleri ve konuşma sesleri yapay zekâ ile üretildi.
Lisans: GPL-3.0-or-later. Yazar: Delidumrul. **Dış varlık yok:** EA modeli ya da dokusu, gerçek ürün modeli, marka ve logo kullanılmadı. F-16, AH-1 Cobra, AH-64 Apache, Bayraktar TB2, Bayraktar Kızılelma, T-155 Fırtına, TR-300 Kasırga, M60T, Korkut, Kaplan STA, Cobra II, T129 ATAK, Akıncı ve Tayfun yalnız genel biçim olarak çizildi; adlar tanım içindir, üreticilerle ilişki yoktur.

| Dosya | Üretici |
|:--|:--|
| LRRC, Railgun Tank, Railgun Savunma Kulesi, Lancer, Fortress, Xian, Hercules, Stryker, Sentinel, Technical Stinger, Seyir Füzesi Salvosu, Paladin, Avenger, Sheridan, BMP, Type 86, F-14, F-16, F-18, YF-23, SR-71, SR-72, Cobra, Apache, Helix, Avcı, santraller ve Türkiye birimleriyle binaları: `NW*.w3d`, `NW*.tga` | **Meshy** gövdesi + `kaynak/meshy/cevir.py` ve aynı klasördeki `.toml`. Rotor, iniş takımı, füze gibi parçalar aşağıdaki eski üreticilerden gelir |
| `turkiye/model/NWArGe.w3d`, `turkiye/doku/NWArGe.tga` | `kaynak/model/uret_arge.py`, `NWArGe.blend` |
| `turkiye/model/NWArGe_D.w3d`, `NWArGe_E.w3d`, `turkiye/doku/NWArGe_D.tga` (ortak doku) | `kaynak/model/uret_hasar.py`, `NWArGe_D.blend`, `NWArGe_E.blend` |
| `turkiye/model/NWMrap.w3d`, `turkiye/doku/NWMrap.tga` (kurgusal araç) | `kaynak/model/uret_mrap.py`, `NWMrap.blend` |
| `turkiye/doku/NWTurkiyeOrdu.tga`, `NWTurkiyeDugme.tga` | `kaynak/model/gorsel.py`: yukarıdaki modellerin görüntüsü |
| `turkiye/doku/NWTurkiye.tga` | `kaynak/model/bayrak.py`: Türk bayrağı ve arma, kamuya açık geometriden |
| `unite/model/NWF16*.w3d`, `unite/doku/NWF16.tga`, `NWF16_D.tga` | `kaynak/unite/uret_f16.py`, `NWF16*.blend` |
| `unite/model/NWCobra*.w3d`, `NWApache*.w3d`, `unite/doku/NWCobra*.tga`, `NWApache*.tga` | `kaynak/unite/uret_heli.py`, `NWCobra*.blend`, `NWApache*.blend` |
| `unite/model/NWTank*.w3d`, `unite/doku/NWTank*.tga` (kurgusal tasarım) | `kaynak/unite/uret_tank.py`, `NWTank*.blend` |
| `unite/doku/*Resim.tga` | `kaynak/unite/gorsel.py`: yalnız bu modellerin görüntüsü |
| `yerli/model/NWTB2*.w3d`, `NWKizilelma*.w3d`, `yerli/doku/NWTB2*.tga`, `NWKizilelma*.tga` | `kaynak/yerli/uret_iha.py`, `ortak2.py`, `NWTB2*.blend`, `NWKizilelma*.blend` |
| `yerli/model/NWFirtina*.w3d`, `NWKasirga*.w3d`, `NWRoket.w3d`, `yerli/doku/NWFirtina*.tga`, `NWKasirga*.tga` | `kaynak/yerli/uret_topcu.py`, `ortak2.py`, `NWFirtina*.blend`, `NWKasirga*.blend`, `NWRoket.blend`; bayrak kamuya açık geometriden |
| `yerli/doku/*Resim.tga` | `kaynak/unite/gorsel.py`: yalnız bu modellerin görüntüsü |
| `ordu/model/NWM60T*.w3d`, `NWKorkut.w3d`, `NWKaplan.w3d` ve aynı adlı `ordu/doku/*.tga` | `kaynak/ordu/uret_zirhli.py`, aynı adlı `.blend` |
| `ordu/model/NWCobra2.w3d`, `NWAmbulans.w3d`, `NWTayfun.w3d`, `NWTayfun_A.w3d`, `NWTayfun_D.w3d`, `NWTayfunFz.w3d` ve dokuları | `kaynak/ordu/uret_tekerli.py`, `.blend`; ambulansta düz yeşil artı, korunan amblem yok |
| `ordu/model/NWAtak*.w3d`, `NWAkinci.w3d` ve dokuları | `kaynak/ordu/uret_atak.py`, `uret_akinci.py`, `.blend` |
| `ordu/model/NWTayfunUs*.w3d` ve dokuları | `kaynak/ordu/uret_us.py`, `NWTayfunUs*.blend` |
| `ordu/doku/*Resim.tga` | `kaynak/unite/gorsel.py`: yalnız bu modellerin görüntüsü |
| `kareler/model/NWK*.w3d`, `kareler/doku/NWK*.dds` | Yapay zekâ ile çizildi (Qwen-Image-Edit, Apache-2.0; bir bölümü Google Gemini), karakterler kurgusaldır; `kaynak/kare/kareler.py` doku ve levhaya çevirir |
| `haritalar/*/*.map` | `kaynak/harita/` |
| `haritalar/*/*.tga` (menü önizlemesi, 128×128) | `kaynak/harita/`: arazi verisinden çizilir, ekran görüntüsü değildir |

INI ekleri ve haritaların `map.ini` dosyaları, oyunun ve Reforged'ın değerlerinden uyarlanmış ayarlar içerir. Oyunun dosyası, modeli, dokusu ve sesi pakette yoktur: yalnız adıyla çağrılır, sizin oyun kopyanızdan gelir.
*INI additions hold settings adapted from the game's and Reforged's values. No game files, models, textures or sounds are included.*

`-Bilim` açıkken GLA'nın Gizli Araştırma Laboratuvarı oyunun `UBRSRCHLB` ve `UBRSRCHLB_A1D` modellerini, bilgisayarın üs listesi de oyunun `AIData.ini`'sini kurulum sırasında aynı kopyadan alır.

## Yeniden üretim
Python 3.13; `<çıktı>` boş bir klasör.
```
pip install bpy==5.3.1 pillow numpy
git clone --recurse-submodules https://github.com/OpenSAGE/OpenSAGE.BlenderPlugin eklenti     # 0.7.4, 53d77d38
cd NW/kaynak/model
python -I uret_arge.py ../../../eklenti <çıktı>
python -I uret_hasar.py ../../../eklenti <çıktı>
python -I uret_mrap.py ../../../eklenti <çıktı>
python -I gorsel.py     <çıktı>
python -I bayrak.py     <çıktı>/Art/Textures/NWTurkiye.tga
python -I dogrula.py    <çıktı>/Art/W3D/NWArGe.w3d <çıktı>/Art/Textures
```
`Art/W3D` → `turkiye/model`, `Art/Textures` → `turkiye/doku`, `kaynak/*.blend` → `kaynak/model`.

Birimler · *units*; `<çıktı>` ayrı bir boş klasör, `gorsel.py` için yanında `onizle` klasörü de gerekir:
```
cd ../unite
mkdir <çıktı>/../onizle
python -I uret_f16.py  ../../../eklenti <çıktı>
python -I uret_heli.py ../../../eklenti <çıktı> Apache
python -I uret_heli.py ../../../eklenti <çıktı> Cobra
python -I uret_tank.py ../../../eklenti <çıktı>
python -I gorsel.py    <çıktı> NWF16 NWTank NWCobra NWApache
python -I dogrula.py   <çıktı>/Art/W3D/NWF16.w3d <çıktı>/Art/Textures
python -I uret_ini.py  ../../unite
```
Dört yeni birim; ayrı bir boş `<çıktı>`:
```
cd ../yerli
python -I uret_iha.py   ../../../eklenti <çıktı>
python -I uret_topcu.py ../../../eklenti <çıktı>
python -I ../unite/gorsel.py <çıktı> NWTB2 NWKizilelma NWFirtina NWKasirga
python -I uret_ini.py   ../../yerli
```
Ordu katmanı; ayrı bir boş `<çıktı>`:
```
cd ../ordu
python -I uret_zirhli.py  ../../../eklenti <çıktı>
python -I uret_tekerli.py ../../../eklenti <çıktı>
python -I uret_atak.py    ../../../eklenti <çıktı>
python -I uret_akinci.py  ../../../eklenti <çıktı>
python -I uret_us.py      ../../../eklenti <çıktı>
python -I ../unite/gorsel.py <çıktı> NWM60T NWKorkut NWKaplan NWCobra2 NWAmbulans NWTayfun NWAtak NWAkinci NWTayfunUs
python -I uret_ini.py     ../..
```
`uret_ini.py` INI ve metinleri yeniden yazar; modeli bulunmayan nesne EA modeliyle kurulur.

`_D` hasarlı, `_E` enkaz modelidir. Çıktı `yerli/` ve `kaynak/yerli/` altına aynı düzende konur.

Birimlerde `Art/W3D` → `unite/model`, `Art/Textures` → `unite/doku`, `kaynak/*.blend` → `kaynak/unite`. `uret_ini.py`, `unite/` altındaki INI ve metinleri yerinde yeniden yazar.

Araçlar pakete girmez: OpenSAGE.BlenderPlugin (LGPL-3.0, OpenSAGE Developers), Blender `bpy` (GPL, Blender Foundation).

## Hoparlör direği (`unite/cin/`)

`NWHop*.w3d` (11 bina, 242 üçgen) ve `NWHoparlor.tga`: `kaynak/cin/uret_hoparlor.py` kodla çizer; örnek `.blend` `kaynak/cin/NWHoparlor.blend`. Oyunun modeli ya da dokusu kullanılmadı. Gatling Topu'nun tek namlulu görünümü yeni model değildir: oyunun modelinde ikinci namlu parçası gizlenir.

## Model kuralları
- 1 birim = 1 oyun birimi, ön yüz +X. Ad en çok 15 karakter; model, ağaç ve animasyon adı aynıdır.
- Adı `HOUSECOLOR` ile başlayan mesh oyuncu rengine boyanır; dokusu açık gri olmalıdır.
- Ar-Ge kemikleri: `Smoke01-03`, `Fire01-02`, `Sparks01-02`, `ExitStart`, `ExitEnd`; `ANTEN` yalnız NWArGe ve NWArGe_D'de.
- MRAP kemik adları oyunun Humvee tanımıyla aynıdır: tekerlek, kule, namlu, 5 yolcu yuvası, 3 çıkış, duman.

## General birimleri (`unite/general/`)
| Dosya | Üretici |
|:--|:--|
| `unite/model/` ve `unite/doku/` altında `NWBmp*`, `NWType86*`, `NWPaladin*`, `NWRailgun*`, `NWAvenger*` | `kaynak/genel/uret_genel.py` ve aynı adlı `.blend` dosyaları |
| Aynı modellerin `*Resim.tga` portreleri | `kaynak/genel/gorsel.py`: yalnız bu modellerin görüntüsü |

BMP-1, Type 86, M109 Paladin ve Avenger yalnız genel biçim olarak çizildi; Railgun Carrier kurgusaldır. Marka, logo ve birlik işareti yoktur. `_D` hasarlı, `_E` enkaz modelidir.
```
cd NW/kaynak/genel
python -I uret_genel.py ../../../eklenti <çıktı>
python -I gorsel.py     <çıktı> NWBmp NWType86 NWPaladin NWRailgun NWAvenger
python -I uret_ini.py   ../../unite
```
Model üreticisi `kaynak/unite/ortak.py` ile `kaynak/yerli/ortak2.py` dosyalarını kullanır.

## Uçaklar ve M551 (`unite/ucak/`)
| Dosya | Üretici |
|:--|:--|
| `NWSr71*`, `NWSheridan*`, `NWF16*` (sırt yakıt tankları ve beşinci füze eklendi) | `kaynak/ucak/uret_ucak.py` ve aynı adlı `.blend` dosyaları |
| `NWSr71Resim.tga`, `NWSheridanResim.tga` | `kaynak/ucak/gorsel.py`: yalnız bu modellerin görüntüsü |
| `NWSimgeler.tga` (altı yükseltme ve yetenek simgesi) | `kaynak/ucak/simge.py`: kodla çizim |
| `NWStinger*` (model, doku; portresi `kaynak/genel/gorsel.py`) | `kaynak/gla/uret_gla.py`: kodla çizim |
| `NWGlaSimge.tga`, `NWYukSimge.tga` (27 geliştirme simgesi) | `kaynak/gla/simge.py`: kodla çizim |

F-22 Raptor oyunun kendi modelini (`AVRaptor`) adıyla çağırır; dosyası pakette yoktur. SR-71 ve M551 yalnız genel biçim olarak çizildi; marka, logo ve birlik işareti yoktur.

## Santraller, dron, Bombardıman Üssü ve bombardıman uçakları (`unite/taarruz/`)

| Dosya | Kaynak |
| :--- | :--- |
| `NWKomur*`, `NWGaz*`, `NWBombUs*`, `NWQuad*`, `NWB1*`, `NWB52*`, `NWSr72*` | `kaynak/abd/uret_taarruz.py` ve aynı adlı `.blend` dosyaları |
| Bunların `*Resim.tga` dosyaları | `kaynak/abd/gorsel.py`: yalnız bu modellerin görüntüsü |
| `NWTaarruzSimge.tga` | `kaynak/abd/simge.py`: kodla çizim |

Baca dumanı, bomba modeli ve inşaat iskelesi oyunun kendi varlıklarını adıyla çağırır; dosyaları pakette yoktur. Uçaklar ve yapılar genel biçim olarak çizildi; marka, logo ve birlik işareti yoktur.

## Avcı uçakları ve kurtarma aracı (`unite/v2-abd1/`)

| Dosya | Kaynak |
| :--- | :--- |
| `NWF14*`, `NWF18*`, `NWYf*`, `NWHercules*` | `kaynak/abd1/uret_model.py` ve aynı adlı `.blend` dosyaları |
| Bunların `*Resim.tga` dosyaları | `kaynak/abd1/gorsel.py`: yalnız bu modellerin görüntüsü |
| `NWAbd1Simge.tga` | `kaynak/abd1/simge.py`: kodla çizim |

Modeller gerçek araçların genel biçiminden kodla çizildi; marka, logo ve birlik işareti yoktur. Kıvılcım, patlama ve ses oyunun kendi varlıklarıdır, adıyla çağrılır.


## Uydu istasyonu, railgun araçları, Stryker, Sentinel (`unite/v2-abd2/`)

| Dosya | Kaynak |
|:--|:--|
| `NWUydu*`, `NWRayTank*`, `NWRayKule*`, `NWStryker*`, `NWSentinel*` | `kaynak/abd2/uret_abd2.py` ve aynı adlı `.blend` dosyaları |
| `NWUyduResim`, `NWRayTankResim`, `NWRayKuleResim`, `NWStrykerResim`, `NWSentinelResim` | `kaynak/abd2/gorsel.py`: kendi modellerimizin görüntüsü |
| `NWOzelKuvvetResim.tga`, `NWSalvoSimge.tga` | `kaynak/abd2/simge.py`: kodla çizim |

Hepsi bu proje için sıfırdan üretildi, GPL-3.0-or-later. Seyir füzesi, topçu mermisi ve Özel Kuvvetler askeri oyunun kendi modelini adıyla kullanır; dosyası pakette yoktur.

## Çin'in ikinci katmanı (`unite/cin2/`)

| Dosya | Kaynak |
|:--|:--|
| `NWHelix*`, `NWH6*`, `NWGenisUs*`, `NWYesil*`, `NWMgAlev*`, `NWHopGH.w3d` | `kaynak/cin2/uret_cin2.py` ve aynı adlı `.blend` dosyaları |
| `NWHelixResim`, `NWH6Resim`, `NWGenisUsResim`, `NWYesilResim` | `kaynak/cin2/gorsel.py` (kendi modellerimizin görüntüsü) |
| `NWCin2Simge1.tga`, `NWCin2Simge2.tga` | `kaynak/cin2/simge.py` (on bir simge) |

Gerçek araçların yalnız genel biçimi örnek alındı; oyunun modeli ya da dokusu, marka, logo ve birlik işareti kullanılmadı. Nişancı ve Özel Kuvvetler oyundaki modelleri adıyla kullanır.
