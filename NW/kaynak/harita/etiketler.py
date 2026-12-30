"""Görev metinleri (Türkçe asıl). map.str ve ortak.str UTF-8'dir; Reforged ikisini de UTF-8 okur."""
MEHMET_SOZ = ('MAP:NW_K03_YenilgiMehmet', 'Albay Ahmet (telsiz): Mehmet! Mehmet, cevap ver!')      # kullanıcı onayı: yedi görevde aynı söz, aynı ses
K01 = [
 ('MAP:NW_Kosovo01',      'Kosova 01 - İlk Mevzi'),
 ('MAP:NW_YuzbasiMehmet', 'Yüzbaşı Mehmet'),
 # Brifing: kullanıcının HeyGen metni; yalnız yazım düzeltildi, ekrana sığması için etiketlere bölündü
 ('MAP:NW_K01_Prolog1', "Anlatıcı: Bir kış sabahı. Kosova'dan çok uzakta, sıradan bir lojistik deposu."),
 ('MAP:NW_K01_Prolog2', 'Yüzbaşı Mehmet: Yüz kırk dört battaniye... yüz kırk üç. Yine biri eksik.'),
 ('MAP:NW_K01_Prolog3', 'Astsubay Selim: Yüzbaşım, Albay Ahmet sizi arıyor. Acil dedi.'),
 ('MAP:NW_K01_Prolog4', "Albay Ahmet (telsiz): Mehmet, rutin işleri bırak. Kosova'da terk edilmiş sandığımız bir üsten sinyal aldık."),
 ('MAP:NW_K01_Prolog5', 'Albay Ahmet (telsiz): Seni helikopterle alıyorlar. Yarım saatin var.'),
 ('MAP:NW_K01_Prolog6', 'Yüzbaşı Mehmet: Emredersiniz komutanım.'),
 ('MAP:NW_K01_Prolog7', 'Albay Ahmet (telsiz): Sen sadece ayakta kal evlat.'),
 ('MAP:NW_K01_Prolog8', 'Astsubay Selim: Ben de geliyorum yüzbaşım. Sizi tek başına bırakmam.'),
 ('MAP:NW_K01_Prolog9', 'Yüzbaşı Mehmet: Aşağıdaki köylerde bacalardan duman çıkmıyordu.'),
 ('MAP:NW_K01_Hikaye1', 'Anlatıcı: Kosova sınır vadisi, karlı ve sisli bir kış gecesi.'),
 ('MAP:NW_K01_Hikaye2', 'Anlatıcı: Sırp milisleri ve paramiliter unsurlar bölgeyi abluka altına almış,'),
 ('MAP:NW_K01_Hikaye3', 'Anlatıcı: sivil sığınaklarına giden tek geçiş güzergâhı olan harabe Yugoslav sınır karargâhını ele geçirmek üzere harekete geçmiştir.'),
 ('MAP:NW_K01_Hikaye4', 'Anlatıcı: Yüzbaşı Mehmet ve timi karargâhı savunmakla görevlendirilir.'),
 ('MAP:NW_K01_Brifing1', "Albay Ahmet (telsiz): Mehmet, sesim geliyor mu? Sahaya ayak bastığını biliyorum. Kosova'da durum bildiğinden de vahim."),
 ('MAP:NW_K01_Brifing2', 'Albay Ahmet (telsiz): Sırp birlikleri ve paramiliter gruplar sivil halkı kıskaca almış durumda.'),
 ('MAP:NW_K01_Brifing3', 'Albay Ahmet (telsiz): NATO müdahale kararı alana kadar o masum insanların tek güvencesi sensin ve timin.'),
 ('MAP:NW_K01_Brifing4', 'Albay Ahmet (telsiz): Bölgedeki yerel temas noktalarıyla irtibata geç. Allah yardımcınız olsun.'),
 ('MAP:NW_K01_BrifingYanit1', 'Yüzbaşı Mehmet: Anlaşıldı albayım. Türk özel kuvvetleri sahada.'),
 ('MAP:NW_K01_BrifingYanit2', 'Yüzbaşı Mehmet: Son sivil güvenliğe kavuşana kadar mevziyi terk etmek yok. Tamam.'),
 ('MAP:NW_K01_BrifingArben1', 'Albay Ahmet (telsiz): Mehmet, yerel halk haklı. O karargâh stratejik bir kapı.'),
 ('MAP:NW_K01_BrifingArben2', 'Albay Ahmet (telsiz): Derhal komuta merkezini kur, barikatları güçlendir ve ilk taarruz dalgasına karşı hattı tut.'),
 # Açılış — kaynak: notes/faz2/hikaye/DIYALOG-KAMPANYA-1.csv (K1_M1_*), akış: GOREV-01-ILK-MEVZI.md §3.1
 ('MAP:NW_K01_Ahmet1',  'Albay Ahmet (telsiz): Mehmet, beni duyuyor musun? Sırp milisleri destek hatlarımızı kesti. İkmal yok, takviye yok.'),   # K1_M1_P02_L01
 ('MAP:NW_K01_Mehmet1', 'Yüzbaşı Mehmet: Burası bir üs mü? Yarısı yıkılmış.'),                                                                   # K1_M1_P01_L01
 ('MAP:NW_K01_Selim1',  'Astsubay Selim: Duvarlarda ABD işaretleri var yüzbaşım. Ama içeride kimse yok.'),                                        # K1_M1_P01_L02
 ('MAP:NW_K01_Ahmet2',  'Albay Ahmet (telsiz): O üs son noktamız. Düşerse Kosovalılar yalnız kalır. Son umut sensin.'),                           # K1_M1_P03_L01
 ('MAP:NW_K01_Mehmet2', 'Yüzbaşı Mehmet: Elimde ne var komutanım?'),                                                                              # K1_M1_P03_L02
 ('MAP:NW_K01_Ahmet3',  'Albay Ahmet (telsiz): Üssün kalıntıları, biraz kaynak ve sen.'),                                                         # K1_M1_P03_L03
 ('MAP:NW_K01_Hedef',   "Görev: Ranger'larınla harabe binaları ele geçir ve 15 düşman dalgasını püskürt."),
 ('MAP:NW_K01_HedefOrta',   "Görev: Ranger'larınla harabe binaları ele geçir ve 10 düşman dalgasını püskürt."),
 ('MAP:NW_K01_UsAlindi', 'Karargâh ele geçirildi. Nakit Ödülü etkin: öldürdüğün her düşman para kazandırır.'),
 ('MAP:NW_K01_Dalga1',  'Astsubay Selim: Yüzbaşım, ufukta toz bulutu! Geliyorlar.'),                                                               # K1_M1_P04_L01 (uyarlandı)
 ('MAP:NW_K01_Selim2',  'Astsubay Selim: Yüzbaşım, bu kez motor sesi var! Araçlar geliyor.'),                                                   # K1_M1_P04_L01
 ('MAP:NW_K01_Mehmet3', 'Yüzbaşı Mehmet: Bunlar ABD araçları! Üstelik yanlarında Çin yapımı olanlar da var. Nasıl ele geçirdiler?'),               # K1_M1_P04_L02
 ('MAP:NW_K01_SonDalga', 'Son dalga! Hattı tut, Yüzbaşı.'),
 ('MAP:NW_K01_Zafer',   'Albay Ahmet (telsiz): Üs ayakta. İyi iş çıkardın Mehmet. Ama bu daha başlangıç. Kuzeyde bir okul var ve içinde sığınan insanlar.'),  # K1_M1_ZAFER_L01
 ('MAP:NW_K01_Yenilgi', 'Albay Ahmet (telsiz): Mehmet, üs düştü! Toparlan, yeniden deneyeceğiz.'),                                               # K1_M1_YENILGI_L01
 ('MAP:NW_K01_Sayac', 'Sonraki dalga (Boşluk: hemen gönder):'), MEHMET_SOZ,
]
# Kaynak: notes/faz2/hikaye/DIYALOG-KAMPANYA-1.csv (K1_M2_*); rütbe her yerde Yüzbaşı (D7).
K02 = [
 ('MAP:NW_Kosovo02',     'Kosova 02 - Okul Kalkanı'),
 ('MAP:NW_YuzbasiMehmet', 'Yüzbaşı Mehmet'),
 ('MAP:NW_K02_Okul',     'Prekaz İlkokulu'), MEHMET_SOZ,
 # Brifing: kullanıcının HeyGen metni; yalnız yazım düzeltildi, ekrana sığması için etiketlere bölündü
 ('MAP:NW_K02_Hikaye1', 'Anlatıcı: Prekaz kasabası, sisli şafak vakti.'),
 ('MAP:NW_K02_Hikaye2', "Anlatıcı: Köyü bombalanan masum köylüler ve seksenden fazla çocuk, Prekaz İlkokulu'nun sığınağına toplanmıştır."),
 ('MAP:NW_K02_Hikaye3', 'Anlatıcı: Sırp zırhlı kolları okulu haritadan silmek için ilerlemektedir.'),
 ('MAP:NW_K02_Hikaye4', 'Anlatıcı: NATO tahliye konvoyu gelene kadar okulun ayakta kalması şarttır.'),
 ('MAP:NW_K02_Brifing1', "Albay Ahmet (telsiz): Mehmet, Elena'nın sesi karargâha kadar geldi. O okuldaki tek bir çocuğun kılına zarar gelmeyecek."),
 ('MAP:NW_K02_Brifing2', 'Albay Ahmet (telsiz): Bölgeye acilen savunma kuleleri kurun ve o zırhlıları okula yaklaştırmayın.'),
 ('MAP:NW_K02_Mehmet1',  'Yüzbaşı Mehmet: Burası bir okul. Pencereler çuvallarla kapatılmış.'),                                     # P01_L01
 ('MAP:NW_K02_Elena1', 'Elena: Drita öğretmenim, çocukları bodrum kata alıyorum!'),                                               # P01_L02
 ('MAP:NW_K02_Drita1',   'Öğretmen Drita: Bizi bırakmayın. Yirmi aile burada sığınıyor.'),                                          # P02_L01
 ('MAP:NW_K02_Mehmet2',  'Yüzbaşı Mehmet: Kimse bu kapıdan içeri girmeyecek. Söz veriyorum.'),                                      # P02_L02
 ('MAP:NW_K02_Ahmet1',   'Albay Ahmet (telsiz): Mehmet, Sırp milisleri o yöne ilerliyor. Yanlarında zırhlılar var, Çin yapımı.'),   # P03_L01
 ('MAP:NW_K02_Ahmet2',   'Albay Ahmet (telsiz): Üsten uzakta olacaksın, tek kepçen var, dikkat et!'),                                # kullanıcının sözü (2. tur)
 ('MAP:NW_K02_Drita2',   'Öğretmen Drita: Bu okul benim yirmi yıllık hayatım. Yıkılmasına izin verme.'),                            # P04_L01
 ('MAP:NW_K02_Drita3',   'Öğretmen Drita: Okulda tüm köyün çocukları var, zarar görmesine izin verme, bizi bu canilerden koruyun!'),   # kullanıcının sözü (2. tur)
 ('MAP:NW_K02_Selim1',   'Astsubay Selim: Hedefleri okul olacak yüzbaşım. Savunmayı yola dizelim.'),                                # P04_L02 (teğmenim -> yüzbaşım)
 ('MAP:NW_K02_Hedef',    'Görev: Prekaz İlkokulu ayakta kalsın. Kuzeyden ve doğudan gelen 15 dalgayı püskürt.'),
 ('MAP:NW_K02_HedefOrta',    'Görev: Prekaz İlkokulu ayakta kalsın. Kuzeyden ve doğudan gelen 10 dalgayı püskürt.'),
 ('MAP:NW_K02_Sayac',    'Sonraki dalga (Boşluk: hemen gönder):'),
 ('MAP:NW_K02_SonDalga', 'Son dalga! Hattı tut, Yüzbaşı.'),
 ('MAP:NW_K02_Zafer1',   'Öğretmen Drita: Hepimiz sağız. Kurtardınız bizi. Minnettarız.'),                                          # kullanıcının sözü (2. tur)
 ('MAP:NW_K02_Zafer2',   'Yüzbaşı Mehmet: Henüz bitmedi. Komutanım, sıradaki ne?'),                                                 # ZAFER_L02
 ('MAP:NW_K02_Zafer3',   'Albay Ahmet (telsiz): Güneyde bir depo var. İçinde bizi ayakta tutacak şeyler olabilir.'),                # ZAFER_L03
 ('MAP:NW_K02_Yenilgi',  'Albay Ahmet (telsiz): Okul düştü Mehmet. Toparlan, bunu geri alacağız.'),                                 # YENILGI_L01
]
# yükleme ekranı (yalnız ortak.str)
K02_YUKLEME = [
 ('LOAD:NW_K02_1', "- Prekaz İlkokulu'nu ayakta tut."),
 ('LOAD:NW_K02_2', '- Kuzey ve doğu yolundan gelen bütün dalgaları durdur.'),
 ('LOAD:NW_K02_3', '- Savunmayı yola diz: Patriot ve Fire Base.'),
]
METIN = dict(K01 + K02 + K02_YUKLEME)
def str_yaz(etiketler):
    for k, v in etiketler: assert '"' not in v and '\\' not in v, k
    return ''.join('%s\n"%s"\nEND\n\n' % kv for kv in etiketler).encode('utf-8')
def ortak_ek():
    """ceviri/ortak.str'de henüz olmayan etiketler"""
    return [e for e in K01 if e[0] == 'MAP:NW_K01_Sayac' or 'Brifing' in e[0]] + [e for e in K02 if e[0] != 'MAP:NW_YuzbasiMehmet' and e != MEHMET_SOZ] + K02_YUKLEME
