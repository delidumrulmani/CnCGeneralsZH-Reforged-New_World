"""Görev 3-5 metinleri (Türkçe asıl, UTF-8). Kaynak: DIYALOG-KAMPANYA-1.csv; (y) = CSV'de yok, burada yazıldı.
Rütbe her yerde Yüzbaşı (D7)."""
from etiketler import METIN, MEHMET_SOZ, str_yaz
MEHMET = ('MAP:NW_YuzbasiMehmet', 'Yüzbaşı Mehmet')
K03 = [
 ('MAP:NW_Kosovo03', 'Kosova 03 - Cephanelik Baskını'), MEHMET,
 ('MAP:NW_K03_Depo', 'Mühimmat Deposu'), ('MAP:NW_K03_Muhendis', 'İstihkâm Mühendisi'),
 # Brifing: kullanıcının HeyGen metni; yalnız yazım düzeltildi, ekrana sığması için etiketlere bölündü
 ('MAP:NW_K03_Hikaye1', 'Anlatıcı: Yoğun ormanlık bir dağ geçidi, sisli bir gündüz.'),
 ('MAP:NW_K03_Hikaye2', 'Anlatıcı: Eski Yugoslav ordusundan kalma dağ altı devasa mühimmat sığınağı keşfedilmiştir. Çelik takviyeli kapılar kilitlidir.'),
 ('MAP:NW_K03_Hikaye3', "Anlatıcı: Yüzbaşı Mehmet'in mühendis timi kaynak ekipmanıyla kapıyı keserken, düşman üç koldan,"),
 ('MAP:NW_K03_Hikaye4', "Anlatıcı: Kuzeybatı Geçidi, Doğu Sırtı ve Güney Vadi'den, sığınağı kuşatıp yok etmeye çalışır."),
 ('MAP:NW_K03_Brifing1', 'Albay Ahmet (telsiz): Mehmet, o mühimmat sonraki operasyonlarımız için kritik önemde.'),
 ('MAP:NW_K03_Brifing2', 'Albay Ahmet (telsiz): Mühendislerin kapıyı keserken onları ne pahasına olursa olsun koru. Zamanla yarışıyorsunuz.'),
 ('MAP:NW_K03_Dren1', 'Dren: Ben Dren. Bu yolu yalnızca avcılar bilir. Ve ben.'),                                          # P01_L00 ("avlar" düzeltildi)
 ('MAP:NW_K03_Mehmet1', 'Yüzbaşı Mehmet: Depo kapıları zincirli. Anahtar yok.'),                                # P01_L01
 ('MAP:NW_K03_Ahmet1', 'Albay Ahmet (telsiz): Kilitler elektronik. Açılması zaman alır. O zamana kadar dayan.'),       # P01_L02
 ('MAP:NW_K03_Selim1', 'Astsubay Selim: Kapı sistemini çözüyorum yüzbaşım. Yüzde yüze ulaşınca açılır. O zamana kadar düşmanı yaklaştırmayın!'),  # P02_L01
 ('MAP:NW_K03_Hedef', "Görev: Mühendisler kapıyı açana dek depoyu koru."),                          # (y)
 ('MAP:NW_K03_Ilerleme', 'Depo kapısı, yüzde:'),                                                                # (y)
 ('MAP:NW_K03_Dalga1', 'Dren: Kuzeybatı patikasında hareket var. Mühendislerin peşindeler!'),                   # (y)
 ('MAP:NW_K03_Selim2', 'Astsubay Selim: Yüzde elli! Gürültüyü duymuşlar, üzerimize geliyorlar!'),              # P03_L01
 ('MAP:NW_K03_MuhYok', 'Astsubay Selim: Mühendisler vuruldu! Kapı çalışması durdu, yeni ekip yolda.'),          # (y)
 ('MAP:NW_K03_MuhSayac', 'Yeni mühendis ekibi:'), ('MAP:NW_K03_Sayac', 'Sonraki dalga (Boşluk: hemen gönder):'),                                                               # (y)
 ('MAP:NW_K03_MuhGeldi', 'Astsubay Selim: Yeni mühendisler üsten çıktı, kapıya gidiyorlar.'),                   # (y)
 ('MAP:NW_K03_SonDalga', 'Son dalga! Hattı tut, Yüzbaşı.'),
 ('MAP:NW_K03_Zafer1', 'Yüzbaşı Mehmet: Bu modern teçhizat! Tam ihtiyacımız olan şey.'),                        # P04_L01
 ('MAP:NW_K03_Zafer2', 'Depo açıldı. Yeni birimler ve geliştirmeler kullanıma hazır.'),                         # P04_L02
 ('MAP:NW_K03_Zafer3', 'Albay Ahmet (telsiz): Güzel. Şimdi şehre yaklaş. Hastanenin ışığı hâlâ yanıyor ama ne kadar süre yanacağını bilmiyoruz.'),  # ZAFER_L01
 ('MAP:NW_K03_Yenilgi', 'Astsubay Selim: Savunma çöktü yüzbaşım! Depoya erişemiyoruz!'),                        # YENILGI_L01
 MEHMET_SOZ,
]
K04 = [
 ('MAP:NW_Kosovo04', 'Kosova 04 - Sahra Hastanesi'), MEHMET, MEHMET_SOZ,
 ('MAP:NW_K04_Hastane', 'Sahra Hastanesi'), ('MAP:NW_K04_Obus', 'Roket Bataryası'), ('MAP:NW_K04_YakitDepo', 'Yakıt Deposu'),
 # Brifing: kullanıcının HeyGen metni; yalnız yazım düzeltildi, ekrana sığması için etiketlere bölündü
 ('MAP:NW_K04_Hikaye1', 'Anlatıcı: Priştine kenar mahalleleri, sisli ve dumanlı harabe bir şehir.'),
 ('MAP:NW_K04_Hikaye2', 'Anlatıcı: Şehir ağır bombardıman altında kalmış, sadece sahra hastanesinin tek bir kanadı ayakta kalmıştır.'),
 ('MAP:NW_K04_Hikaye3', 'Anlatıcı: Hastanenin jeneratör yakıtı bitmek üzeredir'),
 ('MAP:NW_K04_Hikaye4', 'Anlatıcı: ve elektrik kesilirse onlarca yoğun bakım hastası hayatını kaybedecektir.'),
 ('MAP:NW_K04_Hikaye5', 'Anlatıcı: Düşman obüs ve Grad roketatarları hastaneyi vurmaya başlamıştır.'),
 ('MAP:NW_K04_Brifing1', 'Albay Ahmet (telsiz): Mehmet, Doktor Arben ve hastalarının yaşaması sana bağlı.'),
 ('MAP:NW_K04_Brifing2', 'Albay Ahmet (telsiz): Çevredeki terk edilmiş ikmal araçlarından enerji ve tıbbi kaynak toplayın,'),
 ('MAP:NW_K04_Brifing3', 'Albay Ahmet (telsiz): bu sırada hastaneyi hedef alan düşman unsurlarını imha edin.'),
 ('MAP:NW_K04_Arben1', 'Doktor Arben: Ben Doktor Arben. Jeneratör zor çalışıyor. Yaralılar cihazlara bağlı.'),                    # P01_L01
 ('MAP:NW_K04_Mehmet1', 'Yüzbaşı Mehmet: Enerjiyi nasıl sağlarız?'),                                            # P02_L01
 ('MAP:NW_K04_Arben2', 'Doktor Arben: Şehirde dört yakıt deposu var. Yakıt biterse içerideki yaralıları kaybederiz.'),  # P02_L02 (uyarlandı)
 ('MAP:NW_K04_Ahmet1', 'Albay Ahmet (telsiz): Hem savunma hem enerji. İkisini birden yürüt Mehmet.'),           # P03_L01
 ('MAP:NW_K04_Selim1', "Astsubay Selim: İki boş Humvee var yüzbaşım. Ranger'lar binsin."),  # (y)
 ('MAP:NW_K04_Hedef', 'Görev: 4 yakıt deposuna ulaş, 2 roket bataryasını yok et ve 15 dalgayı püskürt. Hastane ayakta, jeneratör çalışır kalsın.'),  # (y)
 ('MAP:NW_K04_HedefOrta', 'Görev: 4 yakıt deposuna ulaş, 2 roket bataryasını yok et ve 10 dalgayı püskürt. Hastane ayakta, jeneratör çalışır kalsın.'),  # (y)
 ('MAP:NW_K04_Yakit', 'Jeneratör yakıtı:'), ('MAP:NW_K04_Sayac', 'Sonraki dalga (Boşluk: hemen gönder):'),
 ('MAP:NW_K04_DepoAlindi', 'Yakıt alındı: jeneratöre +30.'),                                                    # (y)
 ('MAP:NW_K04_BataryaSustu', 'Bir roket bataryası susturuldu.'),                                                # (y)
 ('MAP:NW_K04_Ahmet2', 'Albay Ahmet (telsiz): Roket bataryaları hastaneyi dövüyor. Yerlerini bul ve sustur!'), # (y)
 ('MAP:NW_K04_Arben3', 'Doktor Arben: Enerji düşüyor! Bir şeyler yapmak lazım, çabuk!'),                                  # P04_L01
 ('MAP:NW_K04_SonDalga', 'Son dalga! Hattı tut, Yüzbaşı.'),
 ('MAP:NW_K04_Zafer1', 'Doktor Arben: Yaralıların hepsi kurtuldu. Size minnettarız.'),                          # ZAFER_L01
 ('MAP:NW_K04_Zafer2', 'Albay Ahmet (telsiz): BM birliğinden ses çıkmıyor.'), # ZAFER_L02 (görev sırasına uyarlandı)
 ('MAP:NW_K04_Zafer3', 'Albay Ahmet (telsiz): Yerel kaynaklardan duyduğumuza göre şehir merkezinde keskin nişancılar sivilleri katlediyorlarmış.'),
 ('MAP:NW_K04_Zafer4', 'Albay Ahmet (telsiz): Durumlar feci, derhal oraya geçin!'),
 ('MAP:NW_K04_YenilgiYakit', 'Doktor Arben: Elektrik kesildi. Yaralıları kaybettik.'),                          # YENILGI_L01
 ('MAP:NW_K04_YenilgiHastane', 'Albay Ahmet (telsiz): Hastane düştü Mehmet. Toparlan, yeniden deneyeceğiz.'),   # (y)
]
K05 = [
 ('MAP:NW_Kosovo05', 'Kosova 05 - Hayalet Keskin Nişancılar'), MEHMET, MEHMET_SOZ,
 ('MAP:NW_K05_Kule', 'Saat Kulesi'),
 # Brifing: kullanıcının HeyGen metni; yalnız yazım düzeltildi, ekrana sığması için etiketlere bölündü
 ('MAP:NW_K05_Hikaye1', 'Anlatıcı: Priştine şehir meydanı, dar sokaklar, saat kulesi ve yüksek apartman çatıları; yoğun sis.'),
 ('MAP:NW_K05_Hikaye2', 'Anlatıcı: Şehrin ana meydanına hâkim saat kulesi ve yedi farklı bina çatısına yerleşen özel eğitimli düşman keskin nişancıları,'),
 ('MAP:NW_K05_Hikaye3', 'Anlatıcı: sivil halkı ve yardım görevlilerini hedef almaktadır.'),
 ('MAP:NW_K05_Hikaye4', 'Anlatıcı: Şehre gizlice sızıp sekiz keskin nişancı noktasını imha etmek gerekmektedir.'),
 ('MAP:NW_K05_Brifing1', 'Albay Ahmet (telsiz): Mehmet, bu yapılanlar bir insanlık suçudur. O nişancıların yerlerini tek tek tespit edin.'),
 ('MAP:NW_K05_Brifing2', 'Albay Ahmet (telsiz): Özel avcı timlerinle o binaları temizle ve halkın güvenliğini sağla.'),
 ('MAP:NW_K05_Ahmet1', 'Albay Ahmet (telsiz): Bu görevde malzeme yok, üretim binası yok. Elindeki birliklerle idare edeceksin.'),  # M6_P01_L01
 ('MAP:NW_K05_Luan1', 'Luan: Ben Luan, gazeteciyim. Saat kulesindeki adam en tehlikelisi. Oradan beş mahalleyi gözetliyor.'),          # M6_P01_L02 (kuleye uyarlandı)
 ('MAP:NW_K05_Mehmet1', 'Yüzbaşı Mehmet: Keskin nişancılar her yerde. Başımı kaldırsam...'),                    # M6_P02_L01
 ('MAP:NW_K05_Selim1', 'Astsubay Selim: Yüzbaşım, tek tek avlamamız lazım. Sekiz tane.'),                       # M6_P03_L01 (sayı görev belgesinden)
 ('MAP:NW_K05_Mehmet2', 'Yüzbaşı Mehmet: Sakin ol. Nefes al. Hedefe odaklan.'),                                 # M6_P04_L01
 ('MAP:NW_K05_Hedef', 'Görev: 8 keskin nişancıyı etkisiz hâle getir, Mehmet hayatta kalsın.'),  # (y)
 ('MAP:NW_K05_Sayi', 'Etkisiz keskin nişancı (hedef 8):'),                                                      # M6_P06_L01 (sayaç biçimi)
 ('MAP:NW_K05_Alarm', 'Alarm! Devriyeler ateş sesine geliyor.'),                                                # (y)
 ('MAP:NW_K05_Ahmet2', 'Albay Ahmet (telsiz): Dalgalar da yaklaşıyor, dikkat et!'),                             # M6_P05_L01
 ('MAP:NW_K05_SonDalga', 'Son takviye geliyor! Dikkatli ol, Yüzbaşı.'),                                         # (y)
 ('MAP:NW_K05_Zafer1', 'Yüzbaşı Mehmet: Şehir temiz.'),                                                         # M6_ZAFER_L01 (vadi -> şehir)
 ('MAP:NW_K05_Zafer2', 'Albay Ahmet (telsiz): Aferin evlat. Ama yol uzun, daha çok iş var.'),                   # M6_ZAFER_L02
 ('MAP:NW_K05_Yenilgi', 'Albay Ahmet (telsiz): Birlik düştü, toparlanın, geri çekiliyoruz.'),                    # kullanıcının sözü (oynayış notu)
]
YUKLEME = [
 ('LOAD:NW_K03_1', '- Mühendisler deponun kapısını açana dek dayan.'), ('LOAD:NW_K03_2', '- Depo yıkılmasın.'),
 ('LOAD:NW_K03_3', '- Mühendisleri koru: onlar yokken kapı çalışması durur.'),
 ('LOAD:NW_K04_1', '- 4 yakıt deposuna ulaş, jeneratörü çalışır tut.'), ('LOAD:NW_K04_2', '- 2 roket bataryasını yok et.'),
 ('LOAD:NW_K04_3', '- Sahra Hastanesi ayakta kalsın.'),
 ('LOAD:NW_K05_1', '- 8 keskin nişancıyı etkisiz hâle getir.'), ('LOAD:NW_K05_2', '- Yüzbaşı Mehmet hayatta kalsın.'),
 ('LOAD:NW_K05_3', '- Nişancılar gizli: keşif dronuyla bul.'),
]
METIN.update(dict(K03 + K04 + K05 + YUKLEME))          # yazi_araligi() bu sözlükten okur
EK = [e for e in K03 + [e for e in K04 + K05 if e != MEHMET_SOZ] if e != MEHMET] + YUKLEME
