"""Görev 6-7 metinleri. Kaynak: notes/faz2/hikaye/DIYALOG-KAMPANYA-1.csv (görev 6 = K1_M5_*, görev 7 = K1_M7_*); rütbe her yerde Yüzbaşı (D7).
(*) CSV'de olmayan ya da akışa uydurulan satır."""
import etiketler
from etiketler import MEHMET_SOZ, str_yaz
K06 = [
 ('MAP:NW_Kosovo06',      'Kosova 06 - Semadaki Kalkan'),
 ('MAP:NW_YuzbasiMehmet', 'Yüzbaşı Mehmet'), ('MAP:NW_K01_Sayac', 'Sonraki dalga (Boşluk: hemen gönder):'), MEHMET_SOZ,
 # Brifing: kullanıcının HeyGen metni; yalnız yazım düzeltildi, ekrana sığması için etiketlere bölündü
 ('MAP:NW_K06_Hikaye1', 'Anlatıcı: Rüzgârlı ve engebeli bir dağ vadisi, stratejik yükseltiler.'),
 ('MAP:NW_K06_Hikaye2', 'Anlatıcı: Katliam emirlerine karşı çıkarak telsiz kodlarını getiren Milorad,'),
 ('MAP:NW_K06_Hikaye3', 'Anlatıcı: düşman hava filosunun şehri topyekûn bombalamak üzere havalandığını bildirir.'),
 ('MAP:NW_K06_Hikaye4', "Anlatıcı: NATO'nun Uçuşa Yasak Bölge ilan edebilmesi için"),
 ('MAP:NW_K06_Hikaye5', 'Anlatıcı: vadideki on kritik tepeye Hava Savunma Bataryaları kurulması ve hava taarruzunun kırılması şarttır.'),
 ('MAP:NW_K06_Brifing1', "Albay Ahmet (telsiz): Mehmet, Milorad'ın verdiği istihbarat NATO karargâhı tarafından doğrulandı. İşin rengi değişti."),
 ('MAP:NW_K06_Brifing2', 'Albay Ahmet (telsiz): Vadinin 10 kritik noktasına acilen hava savunma sistemleri (SAM) inşa edin. Gökyüzünü kilitleyin.'),
 ('MAP:NW_K06_Mehmet1',   'Yüzbaşı Mehmet: BM bayrağı indirilmiş. Burası boşaltılmış.'),                                              # P01_L01 (ülke adı çıkarıldı)
 ('MAP:NW_K06_Anlatici1', 'Anlatıcı: Kapının önünde bırakılmış eşyalar, çaresiz insanların son izleriydi.'),
 ('MAP:NW_K06_Gozlemci1', 'BM gözlemcisi: Bizi geri çektiler. Ben kalmayı seçtim ama yetişemedim.'),
 ('MAP:NW_K06_Milorad1',  'Milorad: Ben Milorad. Katliam emrini reddettim. Hava filosunun kodlarını getirdim. Artık sizin taraftayım.'),            # P03_L02
 ('MAP:NW_K06_Ahmet1', 'Albay Ahmet (telsiz): Uçuşa yasak bölge ilanı için hava savunması şart. Vadideki on tepeye hava savunması kurmalısın.'),  # P04_L01 (uyarlandı)
 ('MAP:NW_K06_Milorad2',  'Milorad: Helikopterler de jetler de kuzeyden gelecek. Güney yolundan da karadan sızacaklar.'),           # (*)
 ('MAP:NW_K06_Mehmet2', 'Yüzbaşı Mehmet: Bir daha olmayacak. Kimse bir daha buradan geçmeyecek.'),                                   # P04_L02
 ('MAP:NW_K06_Hedef',     "Görev: On tepenin her birine Patriot kur, onunu da 15 dalga boyunca ayakta tut. Komuta Merkezi'ni koru."),
 ('MAP:NW_K06_HedefOrta',     "Görev: On tepenin her birine Patriot kur, onunu da 10 dalga boyunca ayakta tut. Komuta Merkezi'ni koru."),
 ('MAP:NW_K06_Sayac',     'Patriot kurulan tepe (hedef 10):'),                                                                         # P05_L01 (uyarlandı)
 ('MAP:NW_K06_IlkTepe',   'Milorad: Bataryayı gördüler. Kurdukça daha kalabalık gelecekler, inşaat ekiplerini koruyun!'),              # (*)
 ('MAP:NW_K06_Kara',      'Astsubay Selim: Yüzbaşım, güney yolunda hareket var. Tepelere sızmaya çalışıyorlar.'),                      # (*)
 ('MAP:NW_K06_Kalkan',    'Albay Ahmet (telsiz): On tepe de tamam! İlan yayınlanana kadar hepsini ayakta tut.'),                        # (*)
 ('MAP:NW_K06_KalkanSayac', 'Uçuşa yasak bölge ilanı:'),
 ('MAP:NW_K06_Kayip',     'Albay Ahmet (telsiz): Kalkan delindi! Yıkılan bataryayı yeniden kur.'),                                      # (*)
 ('MAP:NW_K06_Zafer1',    'Anons: Uçuşa yasak bölge ilan edildi.'),                                                                    # ZAFER_L01
 ('MAP:NW_K06_Zafer2',    'Albay Ahmet (telsiz): Gökyüzü artık bizim. Ama düşman zırhlıları son vadide toplanıyor.'),                   # ZAFER_L02 (sonraki görev 7)
 ('MAP:NW_K06_Zafer3',    'Yüzbaşı Mehmet: Gökyüzü tek başına yetmez komutanım.'),                                                     # ZAFER_L03
 ('MAP:NW_K06_Yenilgi',   'Albay Ahmet (telsiz): Karargâh düştü. Geri çekil Mehmet!'),                                                  # YENILGI_L01
]
K07 = [
 ('MAP:NW_Kosovo07',      'Kosova 07 - Son Hesaplaşma'),
 ('MAP:NW_YuzbasiMehmet', 'Yüzbaşı Mehmet'), ('MAP:NW_K01_Sayac', 'Sonraki dalga (Boşluk: hemen gönder):'), MEHMET_SOZ,
 ('MAP:NW_K07_SiloMilo',  'Silo Milo'),
 # Brifing: kullanıcının HeyGen metni; yalnız yazım düzeltildi, ekrana sığması için etiketlere bölündü
 ('MAP:NW_K07_Hikaye1', 'Anlatıcı: Fırtınalı ve karlı son vadi boğazı, genel taarruz cephesi.'),
 ('MAP:NW_K07_Hikaye2', 'Anlatıcı: Katliamların baş sorumlusu Silo Milo, tüm zırhlı tugayını ve Akrepler özel birliklerini'),
 ('MAP:NW_K07_Hikaye3', 'Anlatıcı: ana üssü yok etmek üzere vadiye sürer.'),
 ('MAP:NW_K07_Brifing1', 'Albay Ahmet (telsiz): Mehmet, Silo Milo katliamların baş sorumlusudur.'),
 ('MAP:NW_K07_Brifing2', 'Albay Ahmet (telsiz): Bu adamı ve özel birliğini burada durdurmazsak Kosova düşer.'),
 ('MAP:NW_K07_Brifing3', 'Albay Ahmet (telsiz): NATO uçakları yolda ama gelene kadar ana üssü elde tutmak zorundasınız.'),
 ('MAP:NW_K07_Brifing4', 'Albay Ahmet (telsiz): Bu senin ve timinin en büyük sınavı. Başarılar yüzbaşı.'),
 ('MAP:NW_K07_BrifingYanit1', 'Yüzbaşı Mehmet: Emredersiniz albayım, bütün mevzilere duyurulsun.'),
 ('MAP:NW_K07_BrifingYanit2', 'Yüzbaşı Mehmet: Son mermimize, son nefesimize kadar buradayız. Silo Milo bu vadiden geçemeyecek.'),
 ('MAP:NW_K07_Ahmet1',    'Albay Ahmet (telsiz): Mehmet, tüm birliklerini topla. Silo Milo geliyor. Bu son.'),                          # P01_L01
 ('MAP:NW_K07_Mehmet1', 'Yüzbaşı Mehmet: Gel bakalım, geleceğin varsa göreceğin de var!'),                                                                        # P01_L02
 ('MAP:NW_K07_Ahmet2',    'Albay Ahmet (telsiz): Katliamların beyni. Tanklarını vadiye sürdü, arkasında kimseyi bırakmıyor.'),          # P01_L03
 ('MAP:NW_K07_Selim1',    'Astsubay Selim: Yüzbaşım, ufukta tanklar var. Onlarcası.'),                                                 # P02_L01
 ('MAP:NW_K07_Ahmet3',    'Albay Ahmet (telsiz): NATO hava desteği yolda. Uçaklar gelene kadar dayan Mehmet.'),                         # P03_L01 (süre sayaçta; oyun hızına göre değişir)
 ('MAP:NW_K07_Hedef',     'Görev: NATO uçakları gelene kadar üssü savun. Komuta Merkezi yıkılmasın, Mehmet ölmesin.'),
 ('MAP:NW_K07_Sayac',     "NATO'nun varışına kalan:"),
 ('MAP:NW_K07_Dogu',      'Astsubay Selim: Doğu geçidinden Akrep milisleri geliyor! Yanlarında roketatarlar var.'),                            # (*)
 ('MAP:NW_K07_Bati',      'Astsubay Selim: Batı kanyonunda tank sesi. Ağır geliyorlar!'),                                              # (*)
 ('MAP:NW_K07_Yaklasti',  'Albay Ahmet (telsiz): Uçaklar havada Mehmet. Az kaldı, hattı bırakma!'),                                    # (*)
 ('MAP:NW_K07_Nato',      'Albay Ahmet (telsiz): NATO uçakları üzerinizde! Başınızı eğin!'),                                            # (*)
 ('MAP:NW_K07_Boss1',     'Silo Milo nihayet sahaya indi. Komuta tankı vadinin ağzını kapatıyor.'),                                    # BOSS_L01
 ('MAP:NW_K07_Boss2',     'Yüzbaşı Mehmet: Geliyor. Hazır ol.'),                                                                       # BOSS_L02
 ('MAP:NW_K07_Hedef2',    "Görev: Silo Milo'nun komuta tankını ve sahada kalan bütün düşmanı yok et."),
 ('MAP:NW_K07_Zirh',      'Silo Milo, kalan zırh (yüzde):'),
 ('MAP:NW_K07_Zafer1',    'Anons: Silo Milo etkisiz hâle getirildi.'),                                                                 # ZAFER_L01
 ('MAP:NW_K07_Zafer2',    "Albay Ahmet (telsiz): Bitti Mehmet. Kosova'da gün doğuyor."),                                                # ZAFER_L02
 ('MAP:NW_K07_Zafer3',    'Doktor Arben: Biz burada kalmaya devam edeceğiz. Ama artık yalnız değiliz.'),                               # ZAFER_L03
 ('MAP:NW_K07_Zafer4',    'Elena: Çocuklar sabah ışığını gördü. İlk kez bu kadar çok güldüler.'),                                      # ZAFER_L04
 ('MAP:NW_K07_Zafer5',    'Dren: Dağ bizimdi zaten. Şimdi de öyle.'),                                                                  # ZAFER_L05
 ('MAP:NW_K07_Zafer6',    'Luan: Bu savaşı dünyaya anlatacağım. Kimse unutmayacak.'),                                                  # ZAFER_L06
 ('MAP:NW_K07_Zafer7',    'Milorad: Yanlış taraftaydım, çok uzun süre. Geç kalmadım umarım.'),                                         # ZAFER_L07
 ('MAP:NW_K07_Zafer8',    'Yüzbaşı Mehmet: Geç kalmadın.'),                                                                            # ZAFER_L08
 ('MAP:NW_K07_Yenilgi',   'Albay Ahmet (telsiz): Komuta Merkezi düştü. Geri çekil Mehmet!'),                                            # YENILGI_L01
 ('MAP:NW_K07_Yenilgi2',  'Albay Ahmet (telsiz): Mehmet! Mehmet, cevap ver!'),                                                         # (*)
]
YUKLEME = [
 ('LOAD:NW_K06_1', '- On tepenin her birine Patriot kur.'),
 ('LOAD:NW_K06_2', '- Onunu aynı anda ayakta tut, uçuşa yasak bölge ilan edilsin.'),
 ('LOAD:NW_K06_3', "- Komuta Merkezi'ni ve santralleri helikopterlerden, jetlerden ve sızma timlerinden koru."),
 ('LOAD:NW_K07_1', '- NATO uçakları gelene kadar üssü savun.'),
 ('LOAD:NW_K07_2', "- Silo Milo'nun komuta tankını ve kalan düşmanı yok et."),
 ('LOAD:NW_K07_3', "- Komuta Merkezi'ni ve Yüzbaşı Mehmet'i kaybetme."),
]
etiketler.METIN.update(dict(K06 + K07 + YUKLEME))          # nwharita.yazi_araligi bu sözlüğü okur
def ortak_ek(): return [e for e in K06 + K07 if e[0] not in ('MAP:NW_YuzbasiMehmet', 'MAP:NW_K01_Sayac', MEHMET_SOZ[0])] + YUKLEME
