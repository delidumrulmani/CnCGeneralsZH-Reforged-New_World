#Requires -Version 5.1
<#
  Oyuncuya gidecek kurulum zip'ini uretir: <Kok>\yayin\NewWorld-<surum>-kurulum.zip ve .zip.sha256
    powershell -ExecutionPolicy Bypass -File kurulum\dagitim\paketle.ps1 [-Dene | -DeneKaldir]
  Kok, icinde reforged6 (yoksa reforged) agaci olan klasordur; verilmezse bu betikten yukari dogru aranir. Varsayilanlar (<Agac> = o agac):
    -Derleme  <Agac>\GeneralsMD\Run          bizim generals.exe; NW paketi kurulu olabilir (degisen dosyalarin *.nw-yedek hali okunur)
    -NW       <Agac>\NW          -Lisans  <Agac>  (LICENSE.md, NOTICE.md, GeneralsMD\Code\Data)
    -Resmi    game-r                         baslaticinin kurdugu, degistirilmemis Reforged. Yalniz okunur; pakete adi, boyu ve SHA-256'si girer
    -Ses      tools\ses-motoru\cikti\ses\tr  yalniz NW_*.wav; -SesYok ile sessiz paket
    -Cikti    yayin
    -Surum    NW\SURUM        -KaynakSurumu   agacin HEAD commit'i, yoksa kaynak etiketi
    -KaynakAdresi  .../tree/newworld-<surum>-source   bu exe'nin tam kaynagi; yayimlanmadan zip dagitilmaz (GPL)
  Paket Reforged'in butun gevsek verisini tasir, oyuncudaki Reforged daha yeni de olsa kurulur. -DarVeri: yalniz degisen dosyalar; baska surumde durur.
  -Dene       : zip'i gecici klasore acar, -Resmi'den <Kok>\test\dagitim-deneme altina kurar, yeniden kurar, denetler. Zip zaten varsa yeniden uretmez.
  -DeneKaldir : ayni deneme, sonunda kaldirma da denenir
  -YayinsizDeneme : paket.ps1 -Yayin anahtarini tanimasa da uretir; yalniz sinama icindir
  Ag kullanmaz. Var olan surumun uzerine yazmaz.
#>
param(
    [string]$KaynakAdresi,
    [string]$KaynakSurumu,
    [string]$Kok,
    [string]$Derleme,
    [string]$Resmi,
    [string]$NW,
    [string]$Lisans,
    [string]$Ses,
    [switch]$SesYok,
    [string]$Surum,
    [string]$Taban = 'v6.0.1',
    [string]$Cikti,
    [switch]$DarVeri,
    [switch]$Dene,
    [switch]$DeneKaldir,
    [switch]$YayinsizDeneme
)
$ErrorActionPreference = 'Stop'
$TamVeri = -not $DarVeri; if ($DeneKaldir) { $Dene = [switch]$true }
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$bolu   = [string][System.IO.Path]::DirectorySeparatorChar
$utf8   = New-Object System.Text.UTF8Encoding($false)
$bom    = New-Object System.Text.UTF8Encoding($true)
$latin1 = [System.Text.Encoding]::GetEncoding(28591)

function Klasor([string]$p) { $t = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($p); if (-not [System.IO.Directory]::Exists($t)) { throw "Klasor yok: $t" }; [System.IO.Path]::GetFullPath($t).TrimEnd('\', '/') }
function Yol([string]$kok, [string]$goreli) { [System.IO.Path]::Combine($kok, $goreli.Replace('/', $bolu)) }
function Goreli([string]$kok, [string]$tam) { $tam.Substring($kok.Length + 1).Replace('\', '/') }
function Sozluk { return ,([System.Collections.Generic.Dictionary[string, string]]::new([StringComparer]::OrdinalIgnoreCase)) }
function AkisOzeti($a) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try { [System.BitConverter]::ToString($sha.ComputeHash($a)).Replace('-', '').ToLowerInvariant() } finally { $sha.Dispose() }
}
function Ozet([string]$p) { $a = [System.IO.File]::OpenRead($p); try { AkisOzeti $a } finally { $a.Dispose() } }
function Koy([string]$k, [string]$t) { [void][System.IO.Directory]::CreateDirectory([System.IO.Path]::GetDirectoryName($t)); [System.IO.File]::Copy($k, $t); [System.IO.File]::SetAttributes($t, [System.IO.FileAttributes]::Normal) }
function Yaz([string]$t, [string]$metin, $kod) { [void][System.IO.Directory]::CreateDirectory([System.IO.Path]::GetDirectoryName($t)); [System.IO.File]::WriteAllText($t, (($metin -replace "`r?`n", "`r`n").TrimEnd() + "`r`n"), $kod) }
function WavMi([string]$p) {
    $a = [System.IO.File]::OpenRead($p); $b = New-Object byte[] 12
    try { return ($a.Length -gt 44 -and $a.Read($b, 0, 12) -eq 12 -and $latin1.GetString($b, 0, 4) -ceq 'RIFF' -and $latin1.GetString($b, 8, 4) -ceq 'WAVE') } finally { $a.Dispose() }
}
function Boy([string]$p) { (New-Object System.IO.FileInfo($p)).Length }

# ==== girdiler ====================================================================================
if (-not $Kok) {
    $Kok = $PSScriptRoot
    while ($Kok -and -not ([System.IO.Directory]::Exists((Join-Path $Kok 'reforged6')) -or [System.IO.File]::Exists([System.IO.Path]::Combine($Kok, 'reforged', 'NW', 'paket.ps1')))) { $Kok = [System.IO.Path]::GetDirectoryName($Kok) }
    if (-not $Kok) { throw 'Proje koku bulunamadi (icinde reforged6 ya da reforged\NW olan klasor); -Kok ile verin.' }
}
$Kok = Klasor $Kok
$agac = Join-Path $Kok 'reforged6'; if (-not [System.IO.Directory]::Exists($agac)) { $agac = Join-Path $Kok 'reforged' }
if (-not $Derleme) { $Derleme = Yol $agac 'GeneralsMD/Run' }
if (-not $Resmi) { $Resmi = Join-Path $Kok 'game-r' }
if (-not $NW) { $NW = Join-Path $agac 'NW' }
if (-not $Lisans) { $Lisans = $agac }
if (-not $Cikti) { $Cikti = Join-Path $Kok 'yayin' }
if (-not $Ses) { $Ses = Yol $Kok 'tools/ses-motoru/cikti/ses/tr' }
if (-not $SesYok -and -not [System.IO.Directory]::Exists($Ses)) { throw "Gorev sesleri yok: $Ses (sessiz paket icin -SesYok)" }
if (-not $KaynakSurumu -and (Get-Command git -CommandType Application -ErrorAction SilentlyContinue)) {
    # git'in uyari satirlari 5.1'de hataya donusmesin
    $eap = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    try {
        $c = [string](& git -C $Lisans rev-parse HEAD 2>$null | Select-Object -First 1)
        if ($c -cmatch '\A[0-9a-f]{40}\z') {
            $KaynakSurumu = $c
            if (@(& git -C $Lisans status --porcelain --untracked-files=no 2>$null).Count) { Write-Warning "Depoda commit edilmemis degisiklik var; paketteki exe $c commit'inden farkli olabilir. Once commit edip yeniden derleyin." }
        }
    } finally { $ErrorActionPreference = $eap }
}
$Derleme = Klasor $Derleme; $Resmi = Klasor $Resmi; $NW = Klasor $NW; $Lisans = Klasor $Lisans; if (-not $SesYok) { $Ses = Klasor $Ses }
$kurucu = Join-Path $PSScriptRoot 'kurucu'; $sablon = Join-Path $PSScriptRoot 'OKUBENI.sablon.txt'
$Cikti = [System.IO.Path]::GetFullPath($ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Cikti))
foreach ($p in (Join-Path $Derleme 'generals.exe'), (Join-Path $Derleme 'dx11shaders.shipped'), (Join-Path $Resmi 'generals.exe'), (Join-Path $Resmi 'INIZH.big'), (Yol $Resmi 'Data/INI/CampaignReforged.ini'), (Join-Path $NW 'paket.ps1'), (Join-Path $NW 'ses-dili.ps1'), (Join-Path $NW 'VARLIKLAR.md'), (Join-Path $Lisans 'LICENSE.md'), (Join-Path $Lisans 'NOTICE.md'), $sablon) {
    if (-not [System.IO.File]::Exists($p)) { throw "Gerekli dosya yok: $p" }
}
if ([System.IO.File]::Exists((Join-Path $Resmi 'nw-paket.json'))) { throw "-Resmi degistirilmemis kurulum olmali; burada NW paketi kurulu: $Resmi" }
if (-not $Surum) { $Surum = [System.IO.File]::ReadAllText((Join-Path $NW 'SURUM')).Trim() }
if ($Surum -cnotmatch '\A[0-9]+\.[0-9]+\.[0-9]+\z') { throw "Surum bicimi a.b.c olmali: '$Surum'" }
if ($Taban -cnotmatch '\Av[0-9]+(\.[0-9]+)+\z') { throw "Taban bicimi v6.0.1 gibi olmali: '$Taban'" }
$etiket = "newworld-$Surum-source"
if (-not $KaynakAdresi) { $KaynakAdresi = "https://github.com/delidumrulmani/CnCGeneralsZH-Reforged-New_World/tree/$etiket" }
if (-not $KaynakSurumu) { $KaynakSurumu = $etiket }
if ($KaynakAdresi -cnotmatch '\Ahttps://[^\s"]+\z') { throw 'KaynakAdresi https:// ile baslayan bir adres olmali (GPL: exe ile birlikte kaynak kodu da sunulur).' }
if ($KaynakSurumu -cnotmatch '\A[0-9A-Za-z._/-]{3,}\z') { throw 'KaynakSurumu, bu exe''nin derlendigi commit ya da etiket olmali.' }
$zip = Join-Path $Cikti "NewWorld-$Surum-kurulum.zip"
$hazir = $Dene -and [System.IO.File]::Exists($zip) -and [System.IO.File]::Exists("$zip.sha256")
if (-not $hazir) { foreach ($p in $zip, "$zip.sha256") { if ([System.IO.File]::Exists($p)) { throw "Bu surum zaten var; -Surum verin, NW\SURUM degerini artirin ya da eski zip'i kaldirin: $p" } } }
$yayinVar = (Get-Command (Join-Path $NW 'paket.ps1')).Parameters.ContainsKey('Yayin')
if (-not $yayinVar -and -not $YayinsizDeneme) { throw 'NW\paket.ps1 -Yayin anahtarini tanimiyor: Turkiye takimi ve bitmemis isler oyuncuya giderdi.' }

# ==== kurallar ====================================================================================
$YASAK_AD   = '\.(big|csf|bik|pfx|p12|snk|pem|key|pdb|dll|env)$|_strings\.json$'
$NW_UZANTI  = @('.ini', '.str', '.txt', '.map', '.tga', '.dds', '.w3d', '.ps1')
$NW_ATLA    = '(^|/)(kaynak|test|sinama|__pycache__)/|\.(py|pyc|blend|md)$'
$VERI       = '^(Art/(Textures|W3D)/.+\.(tga|dds|w3d)|Window/.+\.wnd|Data/(Patch\.str|[A-Za-z]+/Generals\.str|INI/.+\.ini|Cursors/.+\.ani|Audio/.+\.wav|Scripts/.+\.scb)|Install_Final\.bmp|dx11shaders\.shipped)$'

# Klasorun gevsek motor verisi: goreli yol -> okunacak dosya. NW'nin degistirdigi dosyada yedegi, ekledigi dosyada hicbiri
function GevsekVeri([string]$kok) {
    $s = Sozluk; $nwd = @{}
    $b = Join-Path $kok 'nw-paket.json'
    if ([System.IO.File]::Exists($b)) { foreach ($d in @(([System.IO.File]::ReadAllText($b, $utf8) | ConvertFrom-Json).dosyalar)) { $nwd[[string]$d.yol] = [string]$d.tur } }
    $f = @(Get-ChildItem -LiteralPath $kok -File)
    foreach ($k in 'Art', 'Data', 'Window') { $t = Join-Path $kok $k; if ([System.IO.Directory]::Exists($t)) { $f += @(Get-ChildItem -LiteralPath $t -Recurse -File) } }
    foreach ($x in $f) {
        $y = Goreli $kok $x.FullName
        if ($y -notmatch $VERI) { continue }
        $k = $x.FullName
        if ($nwd.ContainsKey($y)) {
            if ([System.IO.File]::Exists("$k.nw-yedek")) { $k = "$k.nw-yedek" }
            elseif ($nwd[$y] -ceq 'yeni') { continue }
            else { throw "NW'nin degistirdigi dosyanin yedegi yok; motoru yeniden derleyin: $k" }
        } elseif ($latin1.GetString([System.IO.File]::ReadAllBytes($k)).IndexOf('NW-PAKET', [StringComparison]::Ordinal) -ge 0) { throw "NW paketinin urettigi dosya, bildirimsiz: $k" }
        $s[$y] = $k
    }
    return ,$s
}
function SatirsizOzet([string]$p) {
    if ($p -notmatch '\.(ini|str|wnd)(\.nw-yedek)?$') { return (Ozet $p) }
    $m = New-Object System.IO.MemoryStream(, $latin1.GetBytes($latin1.GetString([System.IO.File]::ReadAllBytes($p)).Replace("`r", '')))
    try { AkisOzeti $m } finally { $m.Dispose() }
}

if (-not $hazir) {
$gecici = Join-Path $Cikti ('.g' + [guid]::NewGuid().ToString('N').Substring(0, 8))
$ust = "NewWorld-$Surum"; $sahne = Join-Path $gecici $ust; $dosyalar = Join-Path $sahne 'dosyalar'
try {
    [void][System.IO.Directory]::CreateDirectory($dosyalar)

    # ==== exe =====================================================================================
    $exe = Join-Path $Derleme 'generals.exe'; $exeOzet = Ozet $exe; $resmiOzet = Ozet (Join-Path $Resmi 'generals.exe')
    if ($exeOzet -ceq $resmiOzet) { throw 'Derlemedeki generals.exe resmi Reforged dosyasinin aynisi; o dagitilmaz.' }
    $ham = [System.IO.File]::ReadAllBytes($exe); $pe = $(if ($ham.Length -gt 64) { [BitConverter]::ToInt32($ham, 60) } else { 0 })
    if ($ham.Length -lt 512 -or $ham[0] -ne 0x4D -or $ham[1] -ne 0x5A -or $pe -lt 64 -or $pe + 6 -gt $ham.Length -or $latin1.GetString($ham, $pe, 4) -cne "PE$([char]0)$([char]0)" -or [BitConverter]::ToUInt16($ham, $pe + 4) -ne 0x8664) { throw 'generals.exe 64 bit Windows programi degil.' }
    if ($latin1.GetString($ham) -match '[A-Za-z]:\\Users\\([^\\\x00]{1,60})') { Write-Warning "generals.exe icinde bilgisayarinizdan bir yol var (derleyici yazar): $($Matches[0])" }
    if (-not $latin1.GetString($ham).Contains('NW_Region')) { throw 'Bu generals.exe NewWorld motoru degil (NW_Region adi yok): Kosova gorunmezdi. Dogru agaci derleyin.' }
    if ($latin1.GetString([System.IO.File]::ReadAllBytes((Join-Path $Resmi 'generals.exe'))).Contains('NW_Region')) { throw "-Resmi klasorundeki generals.exe bizim derlememiz; baslaticinin kurdugu temiz kurulumu verin: $Resmi" }
    $ham = $null

    # ==== motorun degisen verisi ==================================================================
    $r = GevsekVeri $Resmi; $d = GevsekVeri $Derleme
    if ($r.Count -lt 20) { throw "-Resmi klasorunde Reforged verisi yok gibi ($($r.Count) dosya): $Resmi" }
    $motor = @(); $degisen = @(); $kaynaksiz = @(); $bayat = @()
    # derlemenin koydugu her gevsek dosya agactan gelir; agacta olmayan (EA'nin kendi dosyasi ya da artik) pakete girmez
    $depo = Yol $Lisans 'GeneralsMD/Code/Data'; if (-not [System.IO.Directory]::Exists($depo)) { throw "Agacin veri klasoru yok: $depo" }
    foreach ($y in @($d.Keys | Sort-Object)) {
        $k = $d[$y]; $o = SatirsizOzet $k; $ayni = $r.ContainsKey($y) -and $o -ceq (SatirsizOzet $r[$y])
        $dy = Yol $depo ($y -creplace '^Data/', '')
        if (-not [System.IO.File]::Exists($dy)) { if (-not $ayni) { $kaynaksiz += $y }; continue }
        if ((SatirsizOzet $dy) -cne $o) { $bayat += $y }
        if (-not $ayni) { $degisen += $y }
        if ($ayni -and -not $TamVeri -and $y -cne 'dx11shaders.shipped') { continue }
        if ($ayni) { $k = $r[$y] }                                          # satir sonu farkliysa resmi bayt (ag denetim toplami)
        Koy $k (Yol $dosyalar "motor/$y"); $motor += $y
    }
    if ($kaynaksiz.Count) { Write-Warning "Derleme klasorunde olup agacta (GeneralsMD\Code\Data) olmayan $($kaynaksiz.Count) dosya pakete girmedi: $(($kaynaksiz | Select-Object -First 5) -join ', ')" }
    if ($bayat.Count) { Write-Warning "Derlemedeki $($bayat.Count) dosya agactakinden farkli; once yeniden derleyin: $(($bayat | Select-Object -First 5) -join ', ')" }
    $yok = @($r.Keys | Where-Object { $_ -cmatch '^(Data/INI|Window)/' -and -not $d.ContainsKey($_) })
    if ($yok.Count) { Write-Warning "Resmide olup derlemede olmayan $($yok.Count) veri dosyasi (oyuncuda resmi hali varsa o kullanilir): $(($yok | Select-Object -First 5) -join ', ')" }
    Koy $exe (Yol $dosyalar 'motor/generals.exe')

    # ==== NW paketi ===============================================================================
    $hedefNW = Join-Path $dosyalar 'NW'; $hata = @()
    foreach ($f in @(Get-ChildItem -LiteralPath $NW -Recurse -File -Force)) {
        $y = Goreli $NW $f.FullName
        if ($f.Attributes -band [System.IO.FileAttributes]::ReparsePoint) { $hata += "baglanti: $y"; continue }
        if ($y -match $YASAK_AD) { $hata += "yasak: $y"; continue }
        if ($y -match $NW_ATLA) { continue }
        if ($y -cin 'SURUM', 'YAYIN') { continue }                            # asagida yazilir
        if ($y -cmatch '\Ases/') { continue }                                 # ses yalniz -Ses klasorunden girer
        if ($NW_UZANTI -cnotcontains $f.Extension) { $hata += "izin disi: $y"; continue }
        if ($f.Extension -ceq '.ps1' -and $y -cnotin 'paket.ps1', 'ses-dili.ps1') { $hata += "beklenmedik betik: $y"; continue }
        Koy $f.FullName (Yol $hedefNW $y)
    }
    if ($hata.Count) { throw ("Paketleme durduruldu:`n  " + ($hata -join "`n  ")) }
    [System.IO.File]::WriteAllText((Join-Path $hedefNW 'SURUM'), "$Surum`n", $utf8)
    if ($yayinVar) { [System.IO.File]::WriteAllText((Join-Path $hedefNW 'YAYIN'), "Dagitim kurulumu: paket.ps1 bu dosyayi gorunce -Yayin gibi davranir.`r`n", $utf8) }
    $sesSayi = 0
    if (-not $SesYok) {
        $atlanan = @()
        foreach ($f in @(Get-ChildItem -LiteralPath $Ses -File)) {
            if ($f.Name -cnotmatch '\ANW_[A-Za-z0-9_]+\.wav\z') { $atlanan += $f.Name; continue }
            if (-not (WavMi $f.FullName)) { throw "Ses dosyasi RIFF/WAVE degil: $($f.FullName)" }
            Koy $f.FullName (Yol $hedefNW "ses/tr/$($f.Name)"); $sesSayi++
        }
        if (-not $sesSayi) { throw "NW_*.wav yok: $Ses (sessiz paket icin -SesYok)" }
        if ($atlanan.Count) { Write-Host "Ses klasorunde NW_*.wav olmayan $($atlanan.Count) dosya alinmadi." }
        # SES-LISANS.md: dagitimdan once model kartinin lisansi mit olmali
        $ms = @(Get-ChildItem -LiteralPath (Yol $Kok 'tools/ses-motoru') -Recurse -File -Filter 'model-surum.json' -ErrorAction SilentlyContinue)
        $kart = @(foreach ($f in $ms) { [string]([System.IO.File]::ReadAllText($f.FullName) | ConvertFrom-Json).kart_lisansi })
        if (@($kart | Where-Object { $_ -and $_ -ine 'mit' }).Count) { throw "Ses modelinin lisansi mit degil ($($kart -join ', ')): $($ms[0].FullName)" }
        if (-not @($kart | Where-Object { $_ }).Count) { Write-Warning 'Ses modelinin lisansi dogrulanamadi: tools altinda kart_lisansi yazan model-surum.json yok. SES-LISANS.md bunu dagitimdan once ister.' }
    }

    # ==== deneme kurulumu: gereksiz klasor ve varliklari ayiklar ==================================
    # Bir parca, cikarilinca kurulum ciktisi ve iletileri harfi harfine ayni kaliyorsa gereksizdir.
    $deneme = Join-Path $gecici 'deneme'
    function DenemeKur {
        if ([System.IO.Directory]::Exists($deneme)) { [System.IO.Directory]::Delete($deneme, $true) }
        foreach ($y in $r.Keys) { Koy $r[$y] (Yol $deneme $y) }
        foreach ($f in @(Get-ChildItem -LiteralPath (Join-Path $dosyalar 'motor') -Recurse -File)) { $t = Yol $deneme (Goreli (Join-Path $dosyalar 'motor') $f.FullName); if ([System.IO.File]::Exists($t)) { [System.IO.File]::Delete($t) }; Koy $f.FullName $t }
        $p = @{ Hedef = $deneme }; if ($yayinVar) { $p['Yayin'] = $true }
        $cik = @(& (Join-Path $hedefNW 'paket.ps1') @p 3>&1 6>&1 | ForEach-Object { "$_" })
        return ($cik -join "`n") + "`n" + [System.IO.File]::ReadAllText((Join-Path $deneme 'nw-paket.json'), $utf8)
    }
    Write-Host 'Deneme kurulumu...'
    $tamCikti = DenemeKur
    $ayikla = Join-Path $gecici 'ayiklanan'; [void][System.IO.Directory]::CreateDirectory($ayikla)
    $cikan = @(); $aday = @('turkiye', 'yerli', 'ordu', 'bilim', 'unite/turkiye', 'denge/bedel', 'denge/fiyat', 'denge/ceviri' | Where-Object { [System.IO.Directory]::Exists((Yol $hedefNW $_)) })
    function Cikar([string[]]$parca) {
        foreach ($k in $parca) { $t = Yol $ayikla $k; [void][System.IO.Directory]::CreateDirectory([System.IO.Path]::GetDirectoryName($t)); [System.IO.Directory]::Move((Yol $hedefNW $k), $t) }
        $ayni = $false; try { $ayni = (DenemeKur) -ceq $tamCikti } catch { }
        if (-not $ayni) { foreach ($k in $parca) { [System.IO.Directory]::Move((Yol $ayikla $k), (Yol $hedefNW $k)) } }
        return $ayni
    }
    if ($aday.Count) {
        if (Cikar $aday) { $cikan += $aday } else { foreach ($k in $aday) { if (Cikar @($k)) { $cikan += $k } } }
    }
    $kurulan = @{}; foreach ($x in @((($tamCikti.Substring($tamCikti.IndexOf("`n{") + 1)) | ConvertFrom-Json).dosyalar)) { $kurulan[[System.IO.Path]::GetFileName([string]$x.yol)] = 1 }
    $bos = @(Get-ChildItem -LiteralPath $hedefNW -Recurse -File | Where-Object { $_.Extension -cin '.tga', '.dds', '.w3d', '.wav' -and -not $kurulan.ContainsKey($_.Name) })
    if ($bos.Count) {
        $tasi = @(foreach ($f in $bos) { , @($f.FullName, (Yol (Join-Path $ayikla 'varlik') (Goreli $hedefNW $f.FullName))) })
        foreach ($c in $tasi) { [void][System.IO.Directory]::CreateDirectory([System.IO.Path]::GetDirectoryName($c[1])); [System.IO.File]::Move($c[0], $c[1]) }
        $ayni = $false; try { $ayni = (DenemeKur) -ceq $tamCikti } catch { }
        if ($ayni) { $cikan += "$($bos.Count) kullanilmayan varlik" } else { foreach ($c in $tasi) { [System.IO.File]::Move($c[1], $c[0]) } }
    }
    if ((DenemeKur) -cne $tamCikti) { throw 'Ayiklanmis paket ayni kurulumu vermedi.' }
    [System.IO.Directory]::Delete($deneme, $true); [System.IO.Directory]::Delete($ayikla, $true)

    # ==== kurucu ve belgeler ======================================================================
    foreach ($b in 'KUR.bat', 'OYNA.bat', 'KALDIR.bat') {
        $m = [System.IO.File]::ReadAllText((Join-Path $kurucu $b), $utf8)
        if ($m -cmatch '[^\x00-\x7F]') { throw "bat dosyasi ASCII olmali: $b" }
        Yaz $(if ($b -ceq 'KUR.bat') { Join-Path $sahne $b } else { Yol $dosyalar "kok/$b" }) $m $utf8
    }
    Yaz (Join-Path $dosyalar 'kur.ps1') ([System.IO.File]::ReadAllText((Join-Path $kurucu 'kur.ps1'), $utf8)) $bom
    Yaz (Join-Path $sahne 'OKUBENI.txt') ([System.IO.File]::ReadAllText($sablon, $utf8).Replace('@SURUM@', $Surum).Replace('@TABANUSTU@', $(if ($TamVeri) { ' ya da daha yenisi / or newer' })).Replace('@TABAN@', $Taban)) $bom
    Koy (Join-Path $Lisans 'LICENSE.md') (Join-Path $sahne 'LICENSE.md')
    $not = [System.IO.File]::ReadAllText((Join-Path $Lisans 'NOTICE.md'), $utf8)
    if ($sesSayi -and -not $not.Contains('resemble-ai/chatterbox')) {
        $satir = [System.IO.File]::ReadAllText((Join-Path $PSScriptRoot 'NOTICE-ses.md'), $utf8)
        $not = $not.TrimEnd() + "`n`n" + $satir
    }
    Yaz (Join-Path $sahne 'NOTICE.md') $not $utf8
    # varlik listesinden, pakette olmayan Turkiye varliklarinin satirlari duser (kurulum\yayinla.ps1 ile ayni kural)
    $vl = [System.IO.File]::ReadAllText((Join-Path $NW 'VARLIKLAR.md'), $utf8) -split "`r?`n"
    if ($yayinVar) { $vl = @($vl | Where-Object { $_ -cnotmatch '^\| `(turkiye|yerli|ordu|bilim)/' -and $_ -cnotmatch 'NWTank' }) }
    Yaz (Join-Path $sahne 'VARLIKLAR.md') ("Yollar kaynak deposundaki NW klasorune goredir / paths are relative to NW in the source repository: KAYNAK.txt`n`n" + ($vl -join "`n")) $utf8
    Yaz (Join-Path $sahne 'KAYNAK.txt') @"
NewWorld $Surum - kaynak kodu / source code

generals.exe ve bu paketteki veriler GNU GPL v3 ile Electronic Arts'in ek sartlari altindadir (LICENSE.md, NOTICE.md).
generals.exe and the data in this package are under the GNU GPL v3 with Electronic Arts' additional terms.

Bu surumun tam kaynagi (motor, model ve harita ureticileri, .blend dosyalari):
Complete corresponding source of this version (engine, model and map generators, .blend files):
  $KaynakAdresi
  commit / tag: $KaynakSurumu

Uzerine kuruldugu proje / based on: https://github.com/olcayseygan/CnCGeneralsZH-Reforged ($Taban)
generals.exe SHA-256: $exeOzet
"@ $bom

    # ==== oyuncudaki kurulumun beklenen hali ======================================================
    $gevsek = @(foreach ($y in @($r.Keys | Sort-Object)) { [ordered]@{ yol = $y; sha256 = Ozet $r[$y]; gerekli = [System.IO.File]::Exists((Yol $depo ($y -creplace '^Data/', ''))) } })
    foreach ($f in @(Get-ChildItem -LiteralPath $Resmi -File | Where-Object { $_.Extension -ieq '.dll' } | Sort-Object Name)) {
        $gevsek += [ordered]@{ yol = $f.Name; sha256 = Ozet $f.FullName; gerekli = [bool]($f.Name -match '^(av|sw)[a-z]+-\d+\.dll$') }
    }
    if (@($gevsek | Where-Object { $_.yol -match '\.dll$' -and $_.gerekli }).Count -lt 5) { throw "-Resmi klasorunde beklenen FFmpeg dosyalari (avcodec-62.dll ...) yok: $Resmi" }
    $arsiv = @(Get-ChildItem -LiteralPath $Resmi -File -Filter 'Reforged*.big' | Sort-Object Name | ForEach-Object { [ordered]@{ yol = $_.Name; boy = $_.Length } })
    if (-not $arsiv.Count) { throw "-Resmi klasorunde Reforged*.big yok: $Resmi" }
    $oyunArsivi = @(Get-ChildItem -LiteralPath $Resmi -File -Filter '*.big' | Where-Object { $_.Name -notlike 'Reforged*' } | Sort-Object Name | ForEach-Object { [ordered]@{ yol = $_.Name } })
    $zg = Join-Path $Resmi 'ZH_Generals'
    if ([System.IO.Directory]::Exists($zg)) { $oyunArsivi += @(Get-ChildItem -LiteralPath $zg -File -Filter '*.big' | Sort-Object Name | ForEach-Object { [ordered]@{ yol = "ZH_Generals/$($_.Name)" } }) }

    $liste = @(Get-ChildItem -LiteralPath $dosyalar -Recurse -File | ForEach-Object { $y = Goreli $dosyalar $_.FullName; [pscustomobject][ordered]@{ yol = $y; boy = $_.Length; sha256 = Ozet $_.FullName } } | Sort-Object yol)
    $j = [ordered]@{ bicim = 1; surum = $Surum; taban = $Taban; yayin = [bool]$yayinVar; tamVeri = [bool]$TamVeri; resmiExe = $resmiOzet; dosyalar = $liste; gevsek = $gevsek; arsiv = $arsiv; oyunArsivi = $oyunArsivi }
    Yaz (Join-Path $dosyalar 'paket.json') ($j | ConvertTo-Json -Depth 5 -Compress) $utf8

    # ==== son denetim: paketteki her dosya, adi ve icerigiyle ======================================
    $hata = @(); $sahnedeki = @(Get-ChildItem -LiteralPath $sahne -Recurse -File -Force)
    $resmiOzetler = @{ $resmiOzet = 'generals.exe' }; foreach ($x in $gevsek) { if ($x.yol -match '\.dll$') { $resmiOzetler[$x.sha256] = $x.yol } }
    $IZIN_KOK = @('KUR.bat', 'OKUBENI.txt', 'LICENSE.md', 'NOTICE.md', 'VARLIKLAR.md', 'KAYNAK.txt', 'dosyalar/kur.ps1', 'dosyalar/paket.json', 'dosyalar/kok/OYNA.bat', 'dosyalar/kok/KALDIR.bat', 'dosyalar/motor/generals.exe')
    foreach ($f in $sahnedeki) {
        $y = Goreli $sahne $f.FullName; $neden = $null
        $bas = New-Object byte[] 4; $a = [System.IO.File]::OpenRead($f.FullName); try { [void]$a.Read($bas, 0, 4) } finally { $a.Dispose() }
        $im = $latin1.GetString($bas)
        if ($IZIN_KOK -ccontains $y) { }
        elseif ($y -clike 'dosyalar/motor/*' -and $y.Substring(15) -match $VERI) { }
        elseif ($y -clike 'dosyalar/NW/*' -and ($f.Name -cin 'SURUM', 'YAYIN' -or $NW_UZANTI -ccontains $f.Extension)) { }
        elseif ($y -cmatch '\Adosyalar/NW/ses/tr/NW_[A-Za-z0-9_]+\.wav\z' -and (WavMi $f.FullName)) { }
        else { $neden = 'izin listesinde degil' }
        if ($y -match $YASAK_AD) { $neden = 'yasak ad' }
        elseif ($im -cmatch '\A(BIGF|BIG4| FSC|BIK[a-z]|KB2[a-z])') { $neden = "oyun arsivi, metni ya da videosu (imza '$im')" }
        elseif ($im.StartsWith('MZ', [StringComparison]::Ordinal) -and $y -cne 'dosyalar/motor/generals.exe') { $neden = 'gizlenmis program' }
        elseif ($resmiOzetler.ContainsKey((Ozet $f.FullName))) { $neden = 'resmi Reforged dosyasi' }
        elseif ($f.Extension -match '^\.(txt|md|ps1|bat|json|ini|str)$' -or $f.Name -cin 'SURUM', 'YAYIN') {
            $m = [System.IO.File]::ReadAllText($f.FullName, $utf8)
            if ($m -match 'PRIVATE KEY-----') { $neden = 'gizli anahtar' } elseif ($m -match '[A-Za-z]:\\+Users\\+[^\\<%$\s]') { $neden = 'kisisel klasor yolu' }
        }
        if ($y -cmatch '[^\x20-\x7E]' -or "$ust/$y".Length -gt 130) { $neden = 'ad ASCII ve kisa olmali' }
        if ($neden) { $hata += "$neden : $y" }
    }
    if ($hata.Count) { throw ("Paketleme durduruldu:`n  " + ($hata -join "`n  ")) }

    # ==== zip =====================================================================================
    $gz = Join-Path $gecici 'cikti.zip'; $beklenen = @{}
    $ar = [System.IO.Compression.ZipFile]::Open($gz, [System.IO.Compression.ZipArchiveMode]::Create)
    try {
        foreach ($f in @($sahnedeki | Sort-Object FullName)) {
            $y = "$ust/" + (Goreli $sahne $f.FullName); $beklenen[$y] = Ozet $f.FullName
            [void][System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($ar, $f.FullName, $y)
        }
    } finally { $ar.Dispose() }
    $n = 0; $ar = [System.IO.Compression.ZipFile]::OpenRead($gz)
    try { foreach ($e in $ar.Entries) { $a = $e.Open(); try { $o = AkisOzeti $a } finally { $a.Dispose() }; if ($beklenen[$e.FullName] -cne $o) { throw "Zip denetimi tutmadi: $($e.FullName)" }; $n++ } } finally { $ar.Dispose() }
    if ($n -ne $beklenen.Count) { throw 'Zip eksik.' }
    $zo = Ozet $gz; [System.IO.File]::Move($gz, $zip)
    [System.IO.File]::WriteAllText("$zip.sha256", "$zo  $([System.IO.Path]::GetFileName($zip))`n", [System.Text.Encoding]::ASCII)
} finally {
    if ([System.IO.Directory]::Exists($gecici)) { [System.IO.Directory]::Delete($gecici, $true) }
}
Write-Host "Paket   : $zip"
Write-Host ("Icerik  : {0} dosya, {1:0.0} MB" -f $n, ((Boy $zip) / 1MB))
Write-Host "SHA256  : $zo"
Write-Host ("Ayiklama: {0}" -f $(if ($cikan.Count) { $cikan -join ', ' } else { 'yok' }))
Write-Host "Ses     : $(if ($sesSayi) { "$sesSayi kayit (tr)" } else { 'yok, gorevler sessiz' })"
Write-Host "Veri    : $(if ($TamVeri) { "butun gevsek veri ($($motor.Count) dosya)" } else { 'yalniz degisen dosyalar' })"
Write-Host "Resmi $Taban'den farkli motor verisi ($($degisen.Count)); gonderilmeden once gozden gecirin:"
$degisen | Select-Object -First 60 | ForEach-Object { Write-Host "  $_" }
if ($degisen.Count -gt 60) { Write-Host "  ... ve $($degisen.Count - 60) dosya daha" }
if (-not $yayinVar) { Write-Warning 'YAYIMLAMAYIN: -Yayin olmadan uretildi, yalniz sinama.' }
}
Write-Host "Kaynak  : $KaynakAdresi ($KaynakSurumu)"
Write-Warning 'Bu adres herkese acik olarak yayimlanmadan zip dagitilmaz (GPL v3).'

# ==== -Dene: zip'i oyuncu gibi kur =================================================================
if ($Dene) {
    $m = [System.IO.File]::ReadAllText("$zip.sha256").Trim() -split '\s+'
    if ((Ozet $zip) -cne $m[0]) { throw "Zip, .sha256 dosyasiyla uyusmuyor: $zip" }
    $dh = Yol $Kok 'test/dagitim-deneme'; $yeniKlasor = -not [System.IO.Directory]::Exists($dh)
    # LOCALAPPDATA gecici klasore cevrilir: kullanicinin gercek kurulumunun yeri ezilmesin
    $dg = [System.IO.Path]::Combine([System.IO.Path]::GetTempPath(), 'nwd' + [guid]::NewGuid().ToString('N').Substring(0, 8))
    $eskiYerel = $env:LOCALAPPDATA; $kabuk = (Get-Process -Id $PID).Path
    # butun dosyalarin ozeti, boyu, tarihi ve isaretleri; arsivler dahil, birkac dakika surebilir
    function Goruntu([string]$k) {
        $sha = New-Object System.Security.Cryptography.SHA256CryptoServiceProvider; $s = Sozluk
        foreach ($f in @(Get-ChildItem -LiteralPath $k -Recurse -File -Force)) {
            $a = New-Object System.IO.FileStream($f.FullName, 'Open', 'Read', 'ReadWrite', 4194304)
            try { $s[(Goreli $k $f.FullName)] = "$([System.BitConverter]::ToString($sha.ComputeHash($a))) $($f.Length) $($f.LastWriteTimeUtc.Ticks) $([int]$f.Attributes)" } finally { $a.Dispose() }
        }
        return ,$s
    }
    function Kur([string[]]$ek, [string]$ne) {
        Write-Host "Deneme  : $ne"
        & $kabuk -NoProfile -ExecutionPolicy Bypass -File $betik -Sessiz -KisayolYok -Hedef $dh @ek | ForEach-Object { Write-Host "  | $_" }
        if ($LASTEXITCODE -ne 0) { throw "Deneme basarisiz ($ne): kur.ps1 cikis $LASTEXITCODE. Kopya: $dh" }
    }
    try {
        [void][System.IO.Directory]::CreateDirectory($dg); $env:LOCALAPPDATA = $dg
        [System.IO.Compression.ZipFile]::ExtractToDirectory($zip, (Join-Path $dg 'z'))
        $pd = Yol $dg "z/NewWorld-$Surum/dosyalar"; $betik = Join-Path $pd 'kur.ps1'
        Write-Host 'Deneme  : ozgun klasorun ozeti aliniyor...'
        $once = Goruntu $Resmi
        $oyun = Join-Path $dh 'oyun'
        function Denetle {
            $h = @(); $pj = [System.IO.File]::ReadAllText((Join-Path $pd 'paket.json'), $utf8) | ConvertFrom-Json
            if (-not [System.IO.File]::Exists((Join-Path $dh 'kurulum-tamam.txt'))) { $h += 'kurulum-tamam.txt yok' }
            $nj = [System.IO.File]::ReadAllText((Join-Path $oyun 'nw-paket.json'), $utf8) | ConvertFrom-Json; $nwy = @{}
            foreach ($d in @($nj.dosyalar)) { $nwy[[string]$d.yol] = 1; $t = Yol $oyun $d.yol; if (-not [System.IO.File]::Exists($t) -or (Ozet $t) -cne $d.sha256) { $h += "NW dosyasi: $($d.yol)" } }
            foreach ($d in @($pj.dosyalar)) {
                if ($d.yol -cnotlike 'motor/*') { continue }
                $y = $d.yol.Substring(6); $t = Yol $oyun $y
                if ($nwy.ContainsKey($y) -and [System.IO.File]::Exists("$t.nw-yedek")) { $t = "$t.nw-yedek" }
                if (-not [System.IO.File]::Exists($t) -or (Ozet $t) -cne $d.sha256) { $h += "motor dosyasi: $y" }
            }
            foreach ($d in @($pj.arsiv)) { $t = New-Object System.IO.FileInfo((Yol $oyun $d.yol)); if (-not $t.Exists -or $t.Length -ne [long]$d.boy) { $h += "arsiv: $($d.yol)" } }
            if ($h.Count) { throw ("Deneme denetimi: $($h.Count) sorun`n  " + (($h | Select-Object -First 20) -join "`n  ")) }
            Write-Host "Deneme  : denetim temiz (NW $(@($nj.dosyalar).Count) dosya)"
        }
        function OzgunAyni {
            $simdi = Goruntu $Resmi
            $f = @(@($once.Keys) + @($simdi.Keys) | Sort-Object -Unique | Where-Object { -not $once.ContainsKey($_) -or -not $simdi.ContainsKey($_) -or $once[$_] -cne $simdi[$_] })
            if ($f.Count) { throw "OZGUN KLASOR DEGISTI ($($f.Count) dosya): $(($f | Select-Object -First 10) -join ', ')" }
            Write-Host "Deneme  : ozgun klasor degismedi ($($once.Count) dosya)"
        }
        Kur @('-Kaynak', $Resmi) 'kurma'; Denetle
        Kur @('-Kaynak', $Resmi) 'yeniden kurma'; Denetle
        if ($DeneKaldir) {
            Kur @('-Kaldir') 'kaldirma'
            if ([System.IO.Directory]::Exists($oyun)) { throw "Kaldirmadan sonra dosya kaldi: $oyun" }
            if ($yeniKlasor) {
                foreach ($y in 'KALDIR.bat', 'veri/Options.ini') { $t = Yol $dh $y; if ([System.IO.File]::Exists($t)) { [System.IO.File]::Delete($t) } }
                foreach ($t in (Join-Path $dh 'veri'), $dh) { if ([System.IO.Directory]::Exists($t) -and -not [System.IO.Directory]::GetFileSystemEntries($t).Length) { [System.IO.Directory]::Delete($t) } }
            }
        }
        OzgunAyni
        Write-Host $(if ($DeneKaldir) { 'Deneme  : TEMIZ, kaldirildi' } else { "Deneme  : TEMIZ. Oynamak icin: $(Join-Path $dh 'OYNA.bat')" })
    } finally {
        $env:LOCALAPPDATA = $eskiYerel
        if ([System.IO.Directory]::Exists($dg)) { [System.IO.Directory]::Delete($dg, $true) }
    }
}
