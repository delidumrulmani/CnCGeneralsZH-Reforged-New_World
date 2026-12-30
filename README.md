# NewWorld

Zero Hour için topluluk modu · *community mod for Zero Hour*

[CnCGeneralsZH-Reforged](https://github.com/olcayseygan/CnCGeneralsZH-Reforged) v6.0.1 üstünde çalışır · *runs on top of CnCGeneralsZH-Reforged v6.0.1*

- **Kosova 1998–99:** 7 görev, çizgi roman kareleri, Türkçe ses · *7 missions, comic panels, Turkish voices*
- **ABD, Çin, GLA:** yeni birimler, kademeli geliştirmeler, yeniden kurulan denge · *new units, tiered upgrades, rebalanced*
- **Boşluk tuşu:** sonraki dalgayı hemen gönderir · *Space sends the next wave*
- **Türkiye ordusu:** geliştiriliyor, oyuncu paketinde yok · *work in progress, not in the player package*

## Oyna · Play

1. Zero Hour (Steam ya da EA App) kurulu olsun · *have Zero Hour installed*
2. [zerohour.gg](https://zerohour.gg) başlatıcısıyla Reforged'ı kurun · *install Reforged with its launcher*
3. [Releases](../../releases) sayfasından `NewWorld-…-kurulum.zip` dosyasını indirip açın, `KUR.bat`'a çift tıklayın · *download, unzip, double-click `KUR.bat`*

Kendi oyununuza dokunulmaz; ayrı bir NewWorld kopyası kurulur, `KALDIR.bat` siler. · *Your own game is not touched; `KALDIR.bat` removes the copy.*
Çevrimiçi oyunda herkeste aynı NewWorld sürümü gerekir; resmi Reforged odalarına girilmez. · *Online play needs the same NewWorld version on every machine; it cannot join the official rooms.*

## Bu depoda ne var · What is here

**Yalnız bizim dosyalarımız.** Reforged'dan değiştirmeden aldığımız dosyalar bu görünümden çıkarıldı; eksiksiz kaynak [`newworld-0.4.0-source`](../../tree/newworld-0.4.0-source) dalındadır. · ***Only our files.** Files taken unchanged from Reforged were removed from this view; the complete source is on the branch [`newworld-0.4.0-source`](../../tree/newworld-0.4.0-source).*

| Yol · Path | İçerik · Content |
|:--|:--|
| `NW/` | Görevler, birimler, metin, kareler ve üreticileri · *missions, units, text, panels and their generators* |
| `GeneralsMD/Code/` | Değiştirdiğimiz ya da eklediğimiz 68 motor dosyası · *the 68 engine files we changed or added* |
| `motor.patch` | Aynı motor değişiklikleri, yama olarak · *the same engine changes as a patch* |
| `kurulum/` | Oyuncu paketi üreticisi · *player package builder* |

Taban · *base*: Reforged [`959203c06`](https://github.com/olcayseygan/CnCGeneralsZH-Reforged/commit/959203c066baf0fede2768c04d1a318d553ab34c)

## Derle · Build

Windows x64, Visual Studio 2022+ (C++ masaüstü + ATL):

```
git clone --branch newworld-0.4.0-source --depth 1 https://github.com/delidumrulmani/CnCGeneralsZH-Reforged-New_World
```

`.big` dosyalarınızı `GeneralsMD\Run\` altına kopyalayın, `build.bat Release` çalıştırın, sonra paketi kurun · *copy your `.big` files, build, then install the pack*:

```
powershell -ExecutionPolicy Bypass -File NW\paket.ps1 -Hedef GeneralsMD\Run
```

## Katkı · Contributing

Hata, çeviri, harita ve denge önerileri için issue ya da PR açın. Yalnız kendi ürettiğiniz ya da serbest lisanslı içerik ekleyin.
*Open an issue or a PR. Only add your own or freely licensed content.*

## Atıflar · Credits

- **[CnCGeneralsZH-Reforged](https://github.com/olcayseygan/CnCGeneralsZH-Reforged)**, Olcay Seygan: bu modun temeli olan motor · *the engine this mod is built on*
- macOS/Linux: İlyas Akın, Andreas Berger
- Electronic Arts: 2025'te yayımlanan özgün kaynak kodu · *the original source release*
- [TheSuperHackers/GeneralsGameCode](https://github.com/TheSuperHackers/GeneralsGameCode): topluluk düzeltmeleri · *community fixes*
- Kareler ve sesler yapay zekâ ile · *panels and voices are AI-generated*: Qwen-Image-Edit (Apache-2.0), Google Gemini, [Chatterbox](https://github.com/resemble-ai/chatterbox) (MIT)
- Birim ve bina gövdeleri · *unit and building bodies*: [Meshy](https://www.meshy.ai), bizim tariflerimizden · *from our own prompts*
- Model araçları · *model tools*: [Blender](https://www.blender.org), [OpenSAGE.BlenderPlugin](https://github.com/OpenSAGE/OpenSAGE.BlenderPlugin)

## Lisans · License

Ticari amaç gütmeyen bir topluluk projesidir. *A non-commercial community project.* Bu bir niyet beyanıdır, ek koşul değildir · *a statement of intent, not an extra term*.

GPL-3.0 + EA'nın ek şartları · *plus EA's additional terms*: [LICENSE.md](LICENSE.md), [NOTICE.md](NOTICE.md). Varlıklar · *assets*: [NW/VARLIKLAR.md](NW/VARLIKLAR.md).
Electronic Arts ile bağlantılı değildir · *Not affiliated with Electronic Arts.* Oyun dosyası içermez · *Contains no game files.*
