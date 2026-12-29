# NW paketi

| Yol | İçerik |
|:--|:--|
| `haritalar/` | Kosova 1–7 |
| `kareler/` | Çizgi roman kareleri: `kaynak/kare/kareler.py` üretir (doku + levha modeli) |
| `kampanya/` | Senaryo sırası |
| `turkiye/` | Türkiye ordusu: INI ekleri, model, doku, metin |
| `unite/` | Birim değişiklikleri: F-16, AH-1 Cobra, AH-64 Apache, Türkiye tankı, fiyatlar |
| `yerli/` | Türkiye'nin dört birimi (Bayraktar TB2, Bayraktar Kızılelma, T-155 Fırtına, TR-300 Kasırga) ve Hava Üssü; `turkiye/` ve `unite/` ile birlikte kurulur |
| `ordu/` | Türkiye'nin tam ordusu: 8 yeni birim, M60T ana tank, 7 yükseltme, 7 general gücü, 10 yetenek kartı, süper silah (Tayfun Füze Üssü ve üç fırlatıcısı); öteki üç katmanla birlikte kurulur |
| `bilim/` | Geliştirme merkezi denemesi, varsayılan kapalı (`-Bilim`); `unitesiz/`: `-UniteHaric` ile kullanılan karşılıklar |
| `ceviri/` | Türkçe düzeltmeler ve NW metinleri |
| `kaynak/model/` | Model ve doku üreticileri, `.blend` dosyaları |
| `kaynak/harita/` | Harita üreticisi |
| `VARLIKLAR.md` | Her varlığın kökeni ve lisansı |
| `yayin-haric.txt` | `-Yayin` kurulumunda kopyalanmayan, hiçbir yerden anılmayan varlıklar; `test/denetle_yayin.py --liste` üretir |
| `paket.ps1` | Kurar ve günceller; `-Kaldir` geri alır, `-Yayin` dağıtım kurulumu yapar (aşağıda), `-TurkiyeHaric` orduyu kurmaz, `-UniteHaric` birim değişikliklerini, `-YerliHaric` dört yeni birimi (ve `ordu/`yu) kurmaz, `-OrduHaric` yalnız `ordu/`yu kurmaz, `-DengeHaric` denge katmanını kurmaz, `-Bilim` geliştirme merkezini açar |

- **Taban: Reforged v6.0.1.** Paket v6'nın modül etiketlerine ve `BallisticRange` alanına göre üretildi; v5 kurulumunda `paket.ps1` hiçbir dosyaya dokunmadan durur.
- **`-Yayin`:** Türkiye takımı (`turkiye/`, `yerli/`, `ordu/`) ve geliştirme merkezi denemesi (`bilim/`) olmadan kurar. ABD, Çin ve GLA değişiklikleri, denge katmanı ve Kosova 1–7 kurulur. `kurulum/yayinla.ps1` aynı içeriği zip yapar; zip'teki `NW/YAYIN` dosyası anahtarı kendiliğinden açar.
- `denge/turkiyesiz/`: denge katmanının Türkiye kurulmadığında kullanılan karşılığı. `uret_bedel.py` ve `uret_fiyat.py`, `-TurkiyeHaric -DengeHaric` kurulmuş `Run` ile koşulur.
- Yayın denetimi: `test/denetle_yayin.py` (eksik metin, doku, düğme; Türkiye izi), `test/denetle_kosova.py` (görev nesneleri ve metinleri).
- Motor değişiklikleri `GeneralsMD/Code/` altında ve `motor.patch` içindedir; NewWorld ile resmî Reforged birlikte çevrimiçi oynayamaz.
- `unite/cin/`: Çin fiyatları (paletli savaş aracı −%15, asker −%20, yükseltme +%25), tek namlulu Gatling Topu ve "2. Silah", Bilinçaltı Mesajlar'dan sonra yayın yapan Propaganda Merkezi, Çin Piyade'nin binalarına eklenen Hoparlör Kulesi. INI'sini `kaynak/cin/uret_ini.py` üretir (girdi: bu katman olmadan kurulmuş `Run`); Çin birimlerinin fiyatı ya da düğme kümesi değişirse yeniden koşulur. Metinleri `unite/ceviri/cin-*.str`.
- Motor her derlemede INI ve metinleri yeniler; ardından `paket.ps1` yeniden çalıştırılır.
- Kurulan dosyaların listesi `Run\nw-paket.json` içindedir. `-Kaldir` yalnız paketin yazdığı, sonradan değişmemiş dosyayı geri alır.
- ı, İ, ş, ğ harfleri komşularıyla aynı görünsün diye `paket.ps1`, `Language.ini`'yi kendi `.big` dosyanızdan türetip yazı tipini Arial yapar.
- Görev sesleri pakette değildir: `paket.ps1` bunları `NW\ses\tr` ya da `<kök>\tools\ses-motoru\cikti\ses\tr` klasöründeki `NW_*.wav` dosyalarından kurar, yoksa uyarır ve görevler sessiz oynanır. `ses-dili.ps1` sesi oyunun metin diline bağlar.
- Birim adları İngilizce; bina, yetenek ve yükseltmeler Türkçe.
- Ana menüsünde New World satırı olmayan motorda (resmî Reforged) Kosova, ABD senaryosunun yerine geçer; paket kurulu iken resmî çevrimiçi görev merkezindeki ABD senaryosu oynanmaz.
- `unite/general/`: general başına birimler (BMP-1, Çin Piyade Hafif Tankı, Railgun Carrier, obüs Paladin, Stinger füzeli Avenger, Çin Tank Generali'nin Troop Crawler'ı); INI'sini `kaynak/genel/uret_ini.py` üretir.
- `unite/ucak/`: SR-71 Blackbird (4. general yıldızı), F-22, F-16'ya Yeni Yakıt Tankları, Humvee'ye Ateş Mazgalları (Fire Ports), gizli bombardıman uçakları ve Uçak Generali'nin değişiklikleri (Burton'ın lazer işaretli Tomahawk'ı, M551 Sheridan, Afterburner Motorlar, lazer savunmaları kalktı).
- `unite/motor/`: Radara Görünmezlik Kaplaması, Comanche'nin radara görünmezliği ve Daha Fazla Hedef Yanıltma Fişeği. Yalnız `nw-radar.patch` ile derlenen `generals.exe` bulunursa kurulur; `paket.ps1` sonucu "Radar" satırında yazar. INI'leri `kaynak/ucak/uret_ini.py`, metinleri `kaynak/ucak/metin.py` üretir.
- `unite/taarruz/`: ABD'de Kömür Santrali, Süper Silah'ta Doğal Gaz Santrali (Daha İyi Dönüştürücüler), Tamir Dronu ile dört pervaneli Silahlı Dron, Uçak Generali'nin Bombardıman Üssü (B-1, B-52), SR-72. En son eklenir. INI'leri `kaynak/abd/uret_ini.py <bu katman olmadan kurulu Run> <EA INI> NW/unite`, metinleri `kaynak/abd/metin.py` üretir (`kaynak/ucak/metin.py`'den sonra çalışır).
- `unite/v2-<ad>/`: ikinci tur katmanları; en son, alfabetik sırayla eklenir. Yeni etiketleri `unite/ceviri/<ad>-ortak.str` ve `<ad>-turkce.str`, bilgisayar oyuncunun üs listesine eklenecek yapılar `yz-us.txt` içindedir.
- `unite/v2-abd1/`: Hercules, Tomcat, BlackWidow, Hornet, Avcı, topçu Paladin, füze kesen Avenger, Radar Emici Kaplama, Yeni Yakıt Tankları, Yeni Nesil Motorlar, Büyük Havalimanı. INI'yi `kaynak/abd1/uret_ini.py <bu katman olmadan kurulu Run> <EA INI> NW/unite`, metni `kaynak/abd1/metin.py NW/unite <Run>` üretir; komut kümelerini kurulu halden okur, başka katman eklenince yeniden koşulur.
- `unite/v2-abd2/`: Seyir Füzesi Salvosu (bütün ABD), Lazer Generali'nde Railgun Tank, Railgun Savunma Kulesi ve LRRC, füzeli Avenger; Süper Silah Generali'nde Stryker, Sentinel, Özel Kuvvetler ve SR-72 bombası. `taarruz`'dan sonra eklenir. Sıra: `kaynak/abd2/uret_ini.py <bu katman olmadan kurulu Run> <EA INI> NW/unite`, sonra `kaynak/abd2/metin.py NW/unite <Patch.str> <Turkish/Generals.str>`. Öteki ABD katmanları değişince ikisi yeniden çalışır; ardından `test/uret.py` ile `bilim/`.
- `unite/cin2/`: Çin'in ikinci katmanı. Hibrit Motorlar, Tungsten Başlıklı Mermiler, Makineli Tüfek Kulesi, Helix (yeni gövde ve zırh), Xian Bombardıman Uçağı ile Geniş Havalimanı, Yeşil Enerji Santrali, Nükleer general reaktörü ve başlıkları, Katmanlı Zırh, Nişancı, Özel Kuvvetler, Kevlar Zırh. En son eklenir ve `UnitModifier`, `ModifierGroup`, `RequiresUpgrade`, `NextLevelButton` alanlarını tanıyan motor ister. INI'sini `kaynak/cin2/uret_ini.py`, metnini `kaynak/cin2/metin.py` üretir.
- `unite/gla/`: dört GLA tarafına Technical Stinger, üç kademeli hurda geliştirmesi (İkmal Deposu); Scorpion Roketi Saray'a taşındı. `taarruz/`dan sonra eklenir. INI ve metinleri `kaynak/gla/uret_ini.py NW/unite`, modeli `kaynak/gla/uret_gla.py`, simgeleri `kaynak/gla/simge.py` üretir.
- `denge/`: `bedel/` var olan geliştirmelere kademe ve dezavantaj (UnitModifier; yeni motor ister), `fiyat/` son fiyat ayarı (birim başına en çok %15), `ceviri/` ipuçları. Bütün katmanlardan sonra eklenir (Türkiye takımı hiç kurulmuyorsa `turkiyesiz/` karşılığı); `-Bilim` ile yalnız `fiyat/` kurulur. Tablo `kaynak/denge/tablo.py`; `uret_bedel.py` ve `uret_fiyat.py` kurulu paketten üretir, ölçüm `kaynak/denge/olcum/`, denetim `test/denetle_bedel.py`.
- **Motor şartı (bütün katmanlar):** paket `UnitModifier`, `ModifierGroup`, `RequiresUpgrade`, `SalvageLevel`, `NextLevelButton` alanlarını kullanır. `generals.exe` bunları tanımıyorsa `paket.ps1` hiçbir dosyaya dokunmadan durur ve yeniden derlemeyi ister. `-UniteHaric -TurkiyeHaric` kurulumu bu alanları kullanmaz, eski motorla da kurulur.
- **Yeniden üretme sırası:** `cin2` > `abd1` (v2-abd1 ve v2-abd2 kurulu değilken) > `abd2` (yalnız v2-abd2 kurulu değilken; `v2-abd1` ondan önce yüklendiği için onun düğmelerini anamaz) > `test/uret.py` ile `bilim/`.
