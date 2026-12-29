#Requires -Version 5.1
<#
  NW paketinden yayin arsivi uretir: Turkiye takimi ve deneme katmanlari (bilim) arsive girmez, icindeki NW\YAYIN dosyasi
  paket.ps1'i dagitim kurulumuna (-Yayin) gecirir. Sonuc, tam paketi -Yayin ile kurmakla aynidir.
    powershell -ExecutionPolicy Bypass -File kurulum\yayinla.ps1 [-Kok <klasor>]
  Kok verilmezse bu betigin bir ust klasorudur. Kaynak: <Kok>\reforged\NW ya da <Kok>\NW
  Cikti: <Kok>\yayin\NewWorld-<surum>.zip ve .zip.sha256
  Surum NW\SURUM dosyasindan okunur; var olan surumun uzerine yazilmaz.
#>
param([string]$Kok = (Split-Path -Parent $PSScriptRoot))
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

$IZINLI = @('.md', '.txt', '.ps1', '.str', '.ini', '.map', '.tga', '.dds', '.w3d', '.py', '.blend')
$YASAK  = @('*.big', '*.csf', '*.bik', '*.exe', '*.dll', '*.pfx', '*_strings.json')

function Ozet([System.IO.Stream]$akis) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try { return ([System.BitConverter]::ToString($sha.ComputeHash($akis)) -replace '-', '').ToLowerInvariant() }
    finally { $sha.Dispose() }
}
function DosyaOzeti([string]$p) {
    $a = [System.IO.File]::OpenRead($p)
    try { return (Ozet $a) } finally { $a.Dispose() }
}

if (-not (Test-Path -LiteralPath $Kok -PathType Container)) { throw "Kok klasor yok: $Kok" }
$Kok      = (Resolve-Path -LiteralPath $Kok).ProviderPath
$reforged = Join-Path $Kok 'reforged'
if (-not (Test-Path -LiteralPath $reforged -PathType Container)) { $reforged = $Kok }
$nw       = Join-Path $reforged 'NW'
$yayin    = Join-Path $Kok 'yayin'
$gerekli  = @((Join-Path $nw 'SURUM'), (Join-Path $nw 'paket.ps1'), (Join-Path $reforged 'LICENSE.md'), (Join-Path $reforged 'NOTICE.md'))
foreach ($p in $gerekli) { if (-not (Test-Path -LiteralPath $p -PathType Leaf)) { throw "Gerekli dosya yok: $p" } }

$surum = [System.IO.File]::ReadAllText((Join-Path $nw 'SURUM')).Trim()
if ($surum -cnotmatch '\A[0-9]+\.[0-9]+\.[0-9]+\z') { throw "SURUM bicimi a.b.c olmali: '$surum'" }
$ad    = "NewWorld-$surum.zip"
$zip   = Join-Path $yayin $ad
$ozetD = "$zip.sha256"
foreach ($p in @($zip, $ozetD)) { if (Test-Path -LiteralPath $p) { throw "Bu surum zaten var; NW\SURUM degerini artirin: $p" } }

# --- icerik denetimi: tek uygunsuz dosya yayini durdurur
$kaynak = New-Object 'System.Collections.Generic.Dictionary[string,string]' ([StringComparer]::Ordinal)
$hata = @()
# dagitima girmeyenler: Turkiye takimi, gelistirme merkezi denemesi ve bunlarin kaynaklari
$DISARI = @('README.md', 'turkiye/', 'yerli/', 'ordu/', 'bilim/', 'unite/turkiye/', 'denge/bedel/', 'denge/fiyat/', 'denge/ceviri/',
    'kaynak/README.md', 'kaynak/model/', 'kaynak/ordu/', 'kaynak/yerli/', 'kaynak/unite/uret_tank.py', 'kaynak/unite/NWTank')
$haricYol = Join-Path $nw 'yayin-haric.txt'
$HARIC = @(if (Test-Path -LiteralPath $haricYol) { foreach ($x in [System.IO.File]::ReadAllLines($haricYol)) { if ($x -and $x[0] -ne '#') { [System.IO.Path]::GetFileName($x.Trim()) } } })
$nwOn = (Get-Item -LiteralPath $nw -Force).FullName.TrimEnd('\', '/')
foreach ($f in @(Get-ChildItem -LiteralPath $nw -Recurse -Force)) {
    $goreli = $f.FullName.Substring($nwOn.Length + 1) -replace '\\', '/'
    if ($f.Attributes -band [System.IO.FileAttributes]::ReparsePoint) { $hata += "baglanti: $goreli"; continue }
    if ($f.PSIsContainer) { continue }
    if (@($DISARI | Where-Object { $goreli.StartsWith($_, [StringComparison]::Ordinal) }).Count -or $HARIC -ccontains $f.Name) { continue }
    if ($goreli.Contains('__pycache__')) { continue }
    $yasakli = $false
    foreach ($d in $YASAK) { if ($f.Name.ToLowerInvariant() -clike $d) { $yasakli = $true } }
    if ($yasakli) { $hata += "yasak: $goreli"; continue }
    if (($goreli -cne 'SURUM') -and ($IZINLI -cnotcontains $f.Extension)) { $hata += "izin disi: $goreli"; continue }
    $kaynak["NW/$goreli"] = $f.FullName
}
if (-not $kaynak.ContainsKey('NW/denge/turkiyesiz/fiyat/ini-ek/TalentsReforged.ini')) { $hata += 'denge\turkiyesiz eksik: kaynak\denge ureticileri -TurkiyeHaric kurulumla kosulmali' }
if ($hata.Count) { throw ("Yayin durduruldu:`n  " + ($hata -join "`n  ")) }
$kaynak['LICENSE.md'] = Join-Path $reforged 'LICENSE.md'
$kaynak['NOTICE.md']  = Join-Path $reforged 'NOTICE.md'

# --- OKUBENI: betik ASCII kalsin diye Turkce harfler \uXXXX yazilir
$sablon = @'
NEWWORLD  @SURUM@
==============================
Zero Hour i\u00e7in topluluk modu \u00b7 community mod for Zero Hour

Command & Conquer Generals - Zero Hour i\u00e7in Reforged \u00fczerine kurulan T\u00fcrk\u00e7e
metin ve senaryo paketi. Oyunun kendisini i\u00e7ermez.

GEREKS\u0130N\u0130M
  - Lisansl\u0131 Command & Conquer Generals - Zero Hour
  - CnCGeneralsZH-Reforged v6.0.1 (kurulmu\u015f ve \u00e7al\u0131\u015f\u0131r durumda)
    https://github.com/olcayseygan/CnCGeneralsZH-Reforged
  - Bu paketle ayn\u0131 yay\u0131ndan NewWorld generals.exe. Resm\u00ee Reforged exe'si paketin yeni
    alanlar\u0131n\u0131 tan\u0131maz; kurulum bunu g\u00f6r\u00fcr ve hi\u00e7bir dosyaya dokunmadan durur.

KURMA
  1. Oyunu kapat\u0131n. Zip dosyas\u0131n\u0131 bo\u015f bir klas\u00f6re \u00e7\u0131kar\u0131n.
  2. O klas\u00f6rde PowerShell a\u00e7\u0131p a\u015fa\u011f\u0131daki komutu \u00e7al\u0131\u015ft\u0131r\u0131n. T\u0131rnak i\u00e7ine
     Reforged'\u0131n generals.exe dosyas\u0131n\u0131n bulundu\u011fu klas\u00f6r\u00fc yaz\u0131n:

     powershell -ExecutionPolicy Bypass -File NW\paket.ps1 -Hedef "<generals.exe klas\u00f6r\u00fc>"

  3. Dil: Options > Gameplay > Language = Turkish
  Steam klas\u00f6r\u00fcne kurulmaz; Reforged'\u0131n ayr\u0131 bir kopyas\u0131n\u0131 kullan\u0131n.
  Reforged g\u00fcncellenirse paketi yeniden kurun.

KALDIRMA
     powershell -ExecutionPolicy Bypass -File NW\paket.ps1 -Hedef "<generals.exe klas\u00f6r\u00fc>" -Kaldir

  Paketin yazd\u0131\u011f\u0131 dosyalar ve haritalar silinir, de\u011fi\u015fenler \u00f6zg\u00fcn h\u00e2line d\u00f6ner.
  Sonradan de\u011fi\u015ftirdi\u011finiz ya da Reforged'\u0131n yeniledi\u011fi dosyalara dokunulmaz.

OYNAMA
  Tek Oyuncu > NEW WORLD: Kosova, 7 g\u00f6rev. Serbest oyunda ABD, \u00c7in ve GLA taraflar\u0131
  yeni birim ve geli\u015ftirmeleriyle oynan\u0131r.

\u00c7OK OYUNCULU
  Odadaki herkeste paketin ayn\u0131 s\u00fcr\u00fcm\u00fc, ayn\u0131 se\u00e7eneklerle kurulu olmal\u0131d\u0131r.

L\u0130SANS VE KAYNAK
  Bu paket GNU Genel Kamu Lisans\u0131 s\u00fcr\u00fcm 3 (GPL v3) ve Electronic Arts'\u0131n ek
  \u015fartlar\u0131 alt\u0131nda da\u011f\u0131t\u0131l\u0131r. Tam metin LICENSE.md, at\u0131flar NOTICE.md i\u00e7indedir.
  Hi\u00e7bir garanti verilmez. Paketin kayna\u011f\u0131 NW klas\u00f6r\u00fcn\u00fcn kendisidir; model ve harita
  \u00fcreticileri NW\kaynak i\u00e7inde, varl\u0131klar\u0131n k\u00f6keni NW\VARLIKLAR.md i\u00e7indedir.
  Reforged kayna\u011f\u0131 : https://github.com/olcayseygan/CnCGeneralsZH-Reforged
  \u00d6zg\u00fcn EA kayna\u011f\u0131: https://github.com/electronicarts/CnC_Generals_Zero_Hour

  Bu proje Electronic Arts Inc. ile ba\u011flant\u0131l\u0131 de\u011fildir; EA taraf\u0131ndan
  onaylanmam\u0131\u015f ya da desteklenmemi\u015ftir. Command & Conquer ad\u0131 ve markalar\u0131
  sahiplerine aittir.
'@
$metin = [regex]::Replace($sablon, '\\u([0-9a-f]{4})', { param($m) [string][char][Convert]::ToInt32($m.Groups[1].Value, 16) })
$metin = ($metin.Replace('@SURUM@', $surum) -replace "`r?`n", "`r`n") + "`r`n"
$utf8bom = New-Object System.Text.UTF8Encoding($true)
[byte[]]$okubeni = $utf8bom.GetPreamble() + $utf8bom.GetBytes($metin)

$beklenen = New-Object 'System.Collections.Generic.Dictionary[string,string]' ([StringComparer]::Ordinal)
foreach ($k in $kaynak.Keys) { $beklenen[$k] = DosyaOzeti $kaynak[$k] }
$uretilen = New-Object 'System.Collections.Generic.Dictionary[string,object]' ([StringComparer]::Ordinal)
$uretilen['OKUBENI.txt'] = $okubeni
$uretilen['NW/YAYIN'] = [System.Text.Encoding]::ASCII.GetBytes("Dagitim kurulumu: paket.ps1 bu dosyayi gorunce -Yayin gibi davranir.`r`n")
# varlik listesinden, arsivde olmayan Turkiye varliklarinin satirlari duser
$vl = @([System.IO.File]::ReadAllLines((Join-Path $nw 'VARLIKLAR.md')) | Where-Object { $_ -cnotmatch '^\| `(turkiye|yerli|ordu|bilim)/' -and $_ -cnotmatch 'NWTank' })
$uretilen['NW/VARLIKLAR.md'] = (New-Object System.Text.UTF8Encoding($false)).GetBytes(($vl -join "`n") + "`n")
[void]$kaynak.Remove('NW/VARLIKLAR.md'); [void]$beklenen.Remove('NW/VARLIKLAR.md')
foreach ($k in $uretilen.Keys) { $bellek = New-Object System.IO.MemoryStream(, [byte[]]$uretilen[$k]); $beklenen[$k] = Ozet $bellek; $bellek.Dispose() }

# --- gecici ada yaz, dogrula, sonra asil ada tasi
New-Item -ItemType Directory -Path $yayin -Force | Out-Null
$gecici = Join-Path $yayin ('.' + [guid]::NewGuid().ToString('N') + '.gecici')
try {
    [string[]]$sirali = @($beklenen.Keys); [array]::Sort($sirali, [StringComparer]::Ordinal)
    $arsiv = [System.IO.Compression.ZipFile]::Open($gecici, [System.IO.Compression.ZipArchiveMode]::Create)
    try {
        foreach ($k in $sirali) {
            if ($kaynak.ContainsKey($k)) {
                [void][System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($arsiv, $kaynak[$k], $k)
            } else {
                $akis = $arsiv.CreateEntry($k).Open()
                try { [byte[]]$ub = $uretilen[$k]; $akis.Write($ub, 0, $ub.Length) } finally { $akis.Dispose() }
            }
        }
    } finally { $arsiv.Dispose() }

    $gorulen = New-Object 'System.Collections.Generic.Dictionary[string,bool]' ([StringComparer]::Ordinal)
    $arsiv = [System.IO.Compression.ZipFile]::OpenRead($gecici)
    try {
        foreach ($e in $arsiv.Entries) {
            $n = $e.FullName
            if ($n.Contains('\') -or -not $beklenen.ContainsKey($n) -or $gorulen.ContainsKey($n)) { throw "Zip icinde beklenmeyen yol: $n" }
            $akis = $e.Open()
            try { $o = Ozet $akis } finally { $akis.Dispose() }
            if ($o -cne $beklenen[$n]) { throw "Zip ozeti kaynakla tutmadi: $n" }
            $gorulen[$n] = $true
        }
    } finally { $arsiv.Dispose() }
    if ($gorulen.Count -ne $beklenen.Count) { throw "Zip eksik: $($gorulen.Count) / $($beklenen.Count) dosya" }
    foreach ($k in $kaynak.Keys) { if ((DosyaOzeti $kaynak[$k]) -cne $beklenen[$k]) { throw "Kaynak yayin sirasinda degisti: $k" } }

    $zipOzet = DosyaOzeti $gecici
    [System.IO.File]::Move($gecici, $zip)
} finally {
    if (Test-Path -LiteralPath $gecici) { Remove-Item -LiteralPath $gecici -Force }
}
[System.IO.File]::WriteAllText($ozetD, "$zipOzet  $ad`n", [System.Text.Encoding]::ASCII)

Write-Host "Yayin  : $zip"
Write-Host ("Icerik : {0} dosya, ozetler kaynakla ayni" -f $beklenen.Count)
Write-Host "SHA256 : $zipOzet"
