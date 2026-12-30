# Meshy gövdeleri

Meshy'nin ürettiği `.glb` gövdeyi oyun modeline çevirir: parçalar, kemikler, general rengi, oyuncu rengi panoları, hasarlı ve enkaz hâli, 500 üçgen altı uzak model.
*Turns a Meshy `.glb` body into a game model: parts, bones, faction colour, player-colour panels, damaged and wreck states, a far model under 500 triangles.*

```
python -I cevir.py <OpenSAGE.BlenderPlugin> <çıktı> <birim>.toml <GLB klasörü>
python -I bak.py   <OpenSAGE.BlenderPlugin> <resim.png> YENI=<model.w3d>:<doku klasörü>
```

- Her birimin ayarı kendi `.toml` dosyasındadır; alanların açıklaması `lrrc.toml` içinde.
- `eski` satırları rotor, iniş takımı ve füze gibi parçaları `kaynak/` altındaki `.blend` dosyalarından alır.
- GLB dosyaları büyük olduğu için depoda yok; isteyen issue açabilir. *The GLB files are too large for the repo; open an issue to get them.*
