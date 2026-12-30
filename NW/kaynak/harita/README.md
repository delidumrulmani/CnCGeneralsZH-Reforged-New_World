# Harita üreticisi

Kosova 1–7 haritaları (`.map`, önizleme `.tga`, `map.ini`, `map.str`) burada kodla üretilir. Oyun dosyası gerekmez; betik tabloları bu deponun `GeneralsMD/Code` ağacından okunur (`NW_KOD` ile değişir).

    pip install numpy scipy pillow
    python -B uret.py <çıktı>

| Dosya | İş |
|:--|:--|
| `gorev_kosova01–07.py`, `map_bas_*.ini`, `map_ortak.ini` | Görevler: birimler, dalgalar, betikler, `map.ini` |
| `nwharita.py`, `ek345.py`, `ortak67.py` | Arazi, takımlar, betik yazımı, inşa sınırı, ışık |
| `arazi.py`, `dekor*.py`, `dogal67.py`, `yerlesim67.py` | Doğal arazi, yollar, köyler |
| `etiketler*.py` | Metinler |
| `kare_plani.py` | Çizgi roman kareleri: hangi söz hangi karede; `map.ini` nesneleri |
| `sesli.txt` | Seslendirilen etiketler: yazıyla birlikte aynı adlı `SPEECH_PLAY` çalınır |
| `mapfmt.py`, `bigtool.py`, `scriptdefs.py` | Dosya biçimleri ve betik tabloları |
| `dogrula*.py`, `sema.py` | Denetim; adları kendi oyun kopyanızdaki `INIZH.big` ile karşılaştırır |

## Çizgi roman kareleri
`../kare/kareler.py <png klasörü> <NW klasörü>` PNG'leri `kareler/` altına doku + model yapar (eksikse yer tutucu); `../kare/dogrula_kare.py <NW>` geri okur. Betik kamerayı `CAMERA_ENABLE_SLAVE_MODE` ile karenin `KAMERA` kemiğine bağlar, `DONUS` sözünde bırakır. Plan değişince haritalar **ve** kareler yeniden üretilir.

`test-haritalar/` ve `goruntu-haritalar/` yalnız ölçüm içindir, pakete girmez.

## 2. oynayış turu (kalıcı kurallar)
- Söz aralığı = ses süresi (`ses_sure.py`) + 0,5 gerçek sn. Ara sahnede 1 oyun sn = 1 gerçek sn, oyunda 2/3 (`nwharita.yazi_araligi`). Yeni ses kaydından sonra `ses_sure.py`'ye satır eklenir.
- Yazı hızı ve sayaç yeri `paket.ps1` ile gelir (`Language.ini`, `InGameUI.ini`); `map.ini` bu blokları kabul etmez.
- Zor 15 dalga (`onbes(kalıp)`), kolay ve orta 10 dalga (`orta_dalga`); ara `ARA = 60` oyun sn (ekranda 1:00). Görev 5'te uygulanmaz.
- Denetim zorluğu: `NW_ZORLUK=easy|normal|hard` (varsayılan hard).
- Açılışta harita açılmaz: `brifing_basla` yalnız kendi birliğinin çevresini açar, içinde hedef varsa üretim durur.
- Tek başına `DISPLAY_TEXT` kullanılmaz: `duyuru()`. Karlı modeli olmayan yapı: `KARSIZ`.
