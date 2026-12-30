#Requires -Version 5.1
<#
  NW paketini Reforged kurulumuna uygular ya da geri alir. <Run>: generals.exe klasoru, goreli olabilir.
    powershell -ExecutionPolicy Bypass -File NW\paket.ps1 -Hedef <Run>                  kur / guncelle
    powershell -ExecutionPolicy Bypass -File NW\paket.ps1 -Hedef <Run> -TurkiyeHaric    Turkiye takimi olmadan
    powershell -ExecutionPolicy Bypass -File NW\paket.ps1 -Hedef <Run> -UniteHaric      birim degisiklikleri olmadan
    powershell -ExecutionPolicy Bypass -File NW\paket.ps1 -Hedef <Run> -YerliHaric      TB2, Kizilelma, Firtina, Kasirga olmadan
    powershell -ExecutionPolicy Bypass -File NW\paket.ps1 -Hedef <Run> -OrduHaric       Turkiye'nin tam ordusu olmadan (once yerli birimler kalir)
    powershell -ExecutionPolicy Bypass -File NW\paket.ps1 -Hedef <Run> -Kaldir          geri al
    powershell -ExecutionPolicy Bypass -File NW\paket.ps1 -Hedef <Run> -DengeHaric     denge katmani (gelistirme bedelleri, son fiyat ayari) olmadan
    powershell -ExecutionPolicy Bypass -File NW\paket.ps1 -Hedef <Run> -Yayin          dagitim kurulumu: Turkiye takimi ve deneme katmanlari yok,
                                                                                       oteki takimlarin bitmis degisiklikleri ile Kosova 1-7 var
    ... -Bilim    gelistirme merkezi denemesiyle (varsayilan kapali; -Bilim'siz kurulum kaldirir)
  Degisen dosyalarin tabani HEDEFTEKI kopyadir; ozgun hali yaninda *.nw-yedek olarak durur.
  Yazilan her dosya ozetiyle <Run>\nw-paket.json icindedir: guncelleme artiklari, -Kaldir hepsini buna gore siler.
  Her sey yazmadan once dogrulanir; yazma yarida kalirsa geri alinir (surec olurse sonraki calistirmada).
#>
param(
    [Parameter(Mandatory = $true)][string]$Hedef,
    [switch]$Kaldir,
    [switch]$Bilim,
    [switch]$TurkiyeHaric,
    [switch]$UniteHaric,
    [switch]$YerliHaric,
    [switch]$OrduHaric,
    [switch]$DengeHaric,
    [switch]$Yayin
)
$ErrorActionPreference = 'Stop'
$utf8   = New-Object System.Text.UTF8Encoding($false)
$latin1 = [System.Text.Encoding]::GetEncoding(28591)
$ISARET = 'NW-PAKET'
$BILDIRIM = 'nw-paket.json'
# Yayin arsivi NW\YAYIN dosyasini tasir (kurulum\yayinla.ps1): orada anahtar verilmeden de dagitim kurulumu yapilir
if ([System.IO.File]::Exists((Join-Path $PSScriptRoot 'YAYIN'))) { $Yayin = [switch]$true }
if ($Yayin) {
    if ($Bilim) { throw '-Yayin ile -Bilim birlikte verilemez: gelistirme merkezi denemesi dagitima girmez.' }
    $TurkiyeHaric = [switch]$true
}

# ==== hedef =======================================================================================
$Hedef = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Hedef)
$Hedef = [System.IO.Path]::GetFullPath($Hedef).TrimEnd('\', '/')
if (-not [System.IO.File]::Exists((Join-Path $Hedef 'generals.exe'))) { throw "generals.exe yok: $Hedef" }
# yolun kendisi ya da ust klasorlerden birinin baglantisi Steam'e gidiyorsa durur
$bak = @($Hedef); $ust = $Hedef
while ($ust) {
    $bak += @((Get-Item -LiteralPath $ust -Force).Target | Where-Object { $_ })
    $ust = [System.IO.Path]::GetDirectoryName($ust)
}
foreach ($y in $bak) {
    if ($y.ToLowerInvariant() -cmatch '(^|[\\/])steamapps[\\/]+common([\\/]|$)') { throw "Steam kurulumu salt okunurdur; calisma kopyasini verin: $y" }
}

# ==== yardimcilar =================================================================================
function Tam([string]$goreli) { Join-Path $Hedef ($goreli.Replace('/', [string][System.IO.Path]::DirectorySeparatorChar)) }
function Mevcut([string]$goreli) { [System.IO.File]::Exists((Tam $goreli)) }
# Yazilacak yollarin <Hedef> altindaki hicbir halkasi baglanti olamaz: yazma baska klasore (Steam) gidebilir.
# Sabit bagli dosyalar (.big) baglanti sayilmaz; kopuk baglanti da yakalanir.
$bakilan = New-Object 'System.Collections.Generic.HashSet[string]' ([StringComparer]::OrdinalIgnoreCase)
function BaglantiDenetle($yollar) {
    foreach ($y in $yollar) {
        $u = [string]$y
        while ($u -and $bakilan.Add($u)) {
            $a = [int](New-Object System.IO.FileInfo((Tam $u))).Attributes          # yoksa -1
            if ($a -ne -1 -and ($a -band [int][System.IO.FileAttributes]::ReparsePoint)) {
                throw "Hedefin icinde baglanti (sembolik baglanti ya da junction) var; hicbir sey yazilmadi. Yerine gercek klasoru ya da dosyayi koyun: $(Tam $u)"
            }
            $i = $u.LastIndexOf('/'); $u = $(if ($i -gt 0) { $u.Substring(0, $i) } else { '' })
        }
    }
}
function Bayt([string]$goreli) { return ,[System.IO.File]::ReadAllBytes((Tam $goreli)) }
function Ozet([byte[]]$b) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try { ([System.BitConverter]::ToString($sha.ComputeHash($b))).Replace('-', '').ToLowerInvariant() } finally { $sha.Dispose() }
}
function Coz([byte[]]$b, $kod) { $kod.GetString($b).TrimStart([char]0xFEFF, [char]0xEF, [char]0xBB, [char]0xBF) }
function Kodla([string]$metin, $kod, [string]$ad) {
    $b = $kod.GetBytes($metin)
    if ($kod.GetString($b) -cne $metin) { throw "Metin bu kodlamaya sigmiyor: $ad" }
    return ,$b
}
function Kaynak([string]$p) { Coz ([System.IO.File]::ReadAllBytes((Join-Path $PSScriptRoot $p))) $utf8 }
function Isaretli([byte[]]$b) { ($latin1.GetString($b, 0, [Math]::Min($b.Length, 200)) -split "`n", 2)[0].Contains($ISARET) }
function Sil([string]$tam) { if ([System.IO.File]::Exists($tam)) { Remove-Item -LiteralPath $tam -Force } }
function BosKlasorSil([string]$goreli) {
    $d = Tam $goreli
    if ([System.IO.Directory]::Exists($d) -and -not @([System.IO.Directory]::GetFileSystemEntries($d)).Count) { [System.IO.Directory]::Delete($d) }
}

# ==== yazma: hepsi ya da hicbiri ==================================================================
# Gunluk satirlari: V = vardi (.nw-geri'ye alinir), Y = yoktu, D = acilan klasor
$gunluk = Join-Path $Hedef 'nw-paket.islem'
$biten  = Join-Path $Hedef 'nw-paket.biten'
function GunlukOku([string]$p) { foreach ($s in [System.IO.File]::ReadAllLines($p, $utf8)) { if ($s.Length -gt 2) { ,@($s.Substring(0, 1), $s.Substring(2)) } } }
function GeriAl {
    $satirlar = @(GunlukOku $gunluk); $hata = @()
    foreach ($s in $satirlar) {
        if ($s[0] -ceq 'D') { continue }
        $t = Tam $s[1]
        try {
            Sil "$t.nw-gecici"
            if ($s[0] -ceq 'Y') { Sil $t }
            elseif ([System.IO.File]::Exists("$t.nw-geri")) { Sil $t; [System.IO.File]::Move("$t.nw-geri", $t) }
        } catch { $hata += "$t : $($_.Exception.Message)" }
    }
    if ($hata.Count) { throw ("Geri alma tamamlanamadi; oyunu kapatip betigi yeniden calistirin:`n  " + ($hata -join "`n  ")) }
    [array]::Reverse($satirlar)
    foreach ($s in $satirlar) { if ($s[0] -ceq 'D') { BosKlasorSil $s[1] } }
    Sil $gunluk
}
function Bitir {
    foreach ($s in @(GunlukOku $biten)) { if ($s[0] -cne 'D') { Sil "$(Tam $s[1]).nw-geri" } }
    Sil $biten
}
# $isler: goreli yol -> bayt dizisi, ya da silinecekse $null
function Uygula($isler) {
    BaglantiDenetle @($isler.Keys | ForEach-Object { $_; "$_.nw-gecici"; "$_.nw-geri" })
    BaglantiDenetle $klasorler
    $yaz = @(); $satir = @(); $klasor = @()
    foreach ($y in $isler.Keys) {
        $b = $isler[$y]; $var = Mevcut $y
        if ($null -eq $b) { if (-not $var) { continue } }
        elseif ($var -and (Ozet (Bayt $y)) -ceq (Ozet $b)) { continue }
        $yaz += $y
        $satir += $(if ($var) { "V $y" } else { "Y $y" })
        $u = $y
        $yeniKlasor = @()
        while ($u.Contains('/')) {
            $u = $u.Substring(0, $u.LastIndexOf('/'))
            if ([System.IO.Directory]::Exists((Tam $u)) -or $klasor -ccontains $u) { break }
            $yeniKlasor = @($u) + $yeniKlasor
        }
        $klasor += $yeniKlasor
    }
    if (-not $yaz.Count) { return }
    $satir += @($klasor | ForEach-Object { "D $_" })
    [System.IO.File]::WriteAllLines($gunluk, [string[]]$satir, $utf8)
    try {
        foreach ($d in $klasor) { [void][System.IO.Directory]::CreateDirectory((Tam $d)) }
        foreach ($y in $yaz) {
            if ($null -eq $isler[$y]) { continue }
            $g = "$(Tam $y).nw-gecici"
            [System.IO.File]::WriteAllBytes($g, $isler[$y])
            if ((Ozet ([System.IO.File]::ReadAllBytes($g))) -cne (Ozet $isler[$y])) { throw "Geri okuma tutmadi: $y" }
        }
        foreach ($y in $yaz) {
            $t = Tam $y
            if ([System.IO.File]::Exists($t)) { Sil "$t.nw-geri"; [System.IO.File]::Move($t, "$t.nw-geri") }
            if ($null -ne $isler[$y]) { [System.IO.File]::Move("$t.nw-gecici", $t) }
        }
        [System.IO.File]::Move($gunluk, $biten)
    } catch {
        $neden = $_.Exception.Message
        GeriAl
        throw "Yazma basarisiz, butun degisiklikler geri alindi: $neden"
    }
    Bitir
}

# ==== kurulu durum ================================================================================
BaglantiDenetle @('Data', 'Art', 'Maps', $BILDIRIM, 'nw-paket.islem', 'nw-paket.biten')
foreach ($g in @($gunluk, $biten)) {
    if ([System.IO.File]::Exists($g)) { foreach ($s in @(GunlukOku $g)) { BaglantiDenetle @($s[1], "$($s[1]).nw-gecici", "$($s[1]).nw-geri") } }
}
if ([System.IO.File]::Exists($gunluk)) { GeriAl; Write-Host 'Yarim kalmis onceki islem geri alindi.' }
if ([System.IO.File]::Exists($biten)) { Bitir }

$isler   = [System.Collections.Generic.Dictionary[string, object]]::new([StringComparer]::OrdinalIgnoreCase)
$kurulu  = [System.Collections.Generic.Dictionary[string, object]]::new([StringComparer]::OrdinalIgnoreCase)   # yol -> tur, sha256
$klasorler = New-Object System.Collections.Generic.List[string]
$eskiSurum = $null; $bildirimsiz = $false; $birakilan = $false
function Kayit([string]$yol, [string]$tur, [string]$sha) { [pscustomobject][ordered]@{ yol = $yol; tur = $tur; sha256 = $sha } }

if (Mevcut $BILDIRIM) {
    $b = Coz (Bayt $BILDIRIM) $utf8 | ConvertFrom-Json
    if ($b.bicim -ne 1) { throw "$BILDIRIM daha yeni bir paketten; o paketin betigini kullanin." }
    $eskiSurum = [string]$b.surum
    foreach ($k in @($b.dosyalar)) { $kurulu[[string]$k.yol] = Kayit $k.yol $k.tur $k.sha256 }
    foreach ($k in @($b.klasorler)) { if ($k) { $klasorler.Add([string]$k) } }
    foreach ($y in @($kurulu.Keys) + @($klasorler)) {
        if ($y -cnotmatch '^(Data|Art|Maps)(/[^/\\:]+)*$' -or $y -cmatch '(^|/)\.\.?(/|$)') { throw "$BILDIRIM icinde beklenmedik yol: $y" }
    }
} else {
    # Bildirim oncesi surumler: yedekler ve isaretler kurulumu gosterir
    $veri = Tam 'Data'
    if ([System.IO.Directory]::Exists($veri)) {
        foreach ($f in Get-ChildItem -LiteralPath $veri -Recurse -File -Filter '*.nw-yedek') {
            $y = $f.FullName.Substring($Hedef.Length + 1).Replace('\', '/')
            $y = $y.Substring(0, $y.Length - '.nw-yedek'.Length)
            $kurulu[$y] = Kayit $y 'birlesik' ''
        }
    }
    $bildirimsiz = $kurulu.Count -gt 0
    if ($bildirimsiz) {
        $eskiSurum = 'bildirimsiz'
        if ([System.IO.Directory]::Exists((Tam 'Maps'))) { $klasorler.Add('Maps') }   # bosalirsa silinir
        # eski betik takim dosyalarina NW on ekini zorunlu tutuyordu: ad yeterli
        foreach ($c in @(@('Art/Textures', '.tga'), @('Art/W3D', '.w3d'), @('Data/INI/MappedImages/HandCreated', '.ini'))) {
            if (-not [System.IO.Directory]::Exists((Tam $c[0]))) { continue }
            foreach ($f in Get-ChildItem -LiteralPath (Tam $c[0]) -File) {
                if ($f.Name -cnotmatch '^NW[A-Z]' -or $f.Extension -cne $c[1]) { continue }
                $y = "$($c[0])/$($f.Name)"; $kurulu[$y] = Kayit $y 'yeni' (Ozet (Bayt $y))
            }
        }
        # harita: yalniz bu paketteki kopyayla ayni olan bizim sayilir
        foreach ($h in Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot 'haritalar') -Directory) {
            if ([System.IO.Directory]::Exists((Tam "Maps/$($h.Name)"))) { $klasorler.Add("Maps/$($h.Name)") }
            foreach ($f in Get-ChildItem -LiteralPath $h.FullName -File) {
                $y = "Maps/$($h.Name)/$($f.Name)"
                if (Mevcut $y) { $kurulu[$y] = Kayit $y 'yeni' (Ozet ([System.IO.File]::ReadAllBytes($f.FullName))) }
            }
        }
    }
}

# Artik istenmeyen dosyayi geri alma plani: yalniz bizim yazdigimiz ve sonradan degismemis olan gider
function Birak($k) {
    $y = $k.yol; $yedek = "$y.nw-yedek"
    if (-not (Mevcut $y)) {
        if (Mevcut $yedek) { $isler[$y] = Bayt $yedek; $isler[$yedek] = $null }
        return
    }
    $b = Bayt $y; $ayni = (Ozet $b) -ceq $k.sha256
    if ($k.tur -ceq 'birlesik') {
        if (-not $ayni -and -not (Isaretli $b)) {          # Reforged dosyayi yenilemis: hedefteki gunceldir
            $isler[$yedek] = $null; Write-Host "Guncel hali korundu: $y"; return
        }
        if (-not (Mevcut $yedek)) { Write-Warning "Paketli ama yedegi yok, birakildi (Reforged'i yeniden derleyin): $y"; return }
        if (-not $ayni -and $k.sha256) { $isler["$y.nw-degisik"] = $b; Write-Warning "Elle degistirilmis; kopyasi: $y.nw-degisik" }
        $isler[$y] = Bayt $yedek; $isler[$yedek] = $null
    } elseif ($ayni) {
        if (Mevcut $yedek) { $isler[$y] = Bayt $yedek; $isler[$yedek] = $null } else { $isler[$y] = $null }
    } else { $script:birakilan = $true; if (-not $bildirimsiz) { Write-Warning "Paketin yazdigindan farkli, birakildi: $y" } }
}
function KlasorleriTopla($liste) {
    foreach ($d in @($liste | Sort-Object -Property Length -Descending)) { BosKlasorSil $d }
}

if ($Kaldir) {
    if (-not $kurulu.Count) { Write-Host "Kurulu NW paketi yok: $Hedef"; return }
    foreach ($k in @($kurulu.Values)) { Birak $k }
    if ($bildirimsiz -and $birakilan) { throw 'Kurulum eski bir surumden; haritalari taninamadi, hicbir sey degismedi. Once bu paketi kurun, sonra -Kaldir ile yeniden calistirin.' }
    $isler[$BILDIRIM] = $null
    Uygula $isler
    KlasorleriTopla $klasorler
    Write-Host "NW paketi kaldirildi: $Hedef"
    return
}

# ==== paket: okuma ve dogrulama ===================================================================
# Paket Reforged v6 tabanina gore uretildi: v5'te modul etiketleri ve BallisticRange alani yok, oyun yuklemede dururdu.
$denge6 = 'Data/INI/BalanceReforged.ini'
if (Mevcut $denge6) {
    $b6 = $latin1.GetString((Bayt $denge6))
    if (-not $b6.Contains('BallisticRange')) { throw "Bu paket Reforged v6.0.1 ister; hedefteki veri daha eski. Hicbir sey degismedi: $Hedef" }
}
$surum = (Kaynak 'SURUM').Trim()
if ($surum -cnotmatch '\A[0-9]+\.[0-9]+\.[0-9]+\z') { throw "SURUM bicimi a.b.c olmali: '$surum'" }

# .str -> sirali etiket listesi. Blok: ETIKET / "metin" / END
function Bloklar([string]$metin) {
    $liste = New-Object System.Collections.Generic.List[object]
    $etiket = $null; $govde = $null
    foreach ($satir in ($metin -split "`r?`n")) {
        $t = $satir.Trim()
        if ($null -eq $etiket) {
            if ($t -ceq '' -or $t.StartsWith('//', [StringComparison]::Ordinal)) { continue }
            $etiket = $t; $govde = New-Object System.Collections.Generic.List[string]
        } elseif ($t -ceq 'END') {
            $liste.Add([pscustomobject]@{ Ad = $etiket; Govde = ($govde -join "`r`n") }); $etiket = $null
        } else { $govde.Add($satir) }
    }
    if ($null -ne $etiket) { throw "Kapanmamis blok: $etiket" }
    return ,$liste
}
function StrBirlestir([string]$taban, $ek, $cikar) {
    $ad = New-Object 'System.Collections.Generic.HashSet[string]' ([StringComparer]::OrdinalIgnoreCase)
    foreach ($b in $ek) { if (-not $ad.Add($b.Ad)) { throw "Etiket iki kez: $($b.Ad)" } }
    $sb = New-Object System.Text.StringBuilder
    [void]$sb.Append("// $ISARET  paket.ps1 uretti; elle duzenlemeyin. Ozgun: *.nw-yedek`r`n`r`n")
    $n = 0; $eski = Bloklar $taban
    if ($eski.Count -lt 1000) { throw "Beklenmedik etiket sayisi: $($eski.Count)" }
    foreach ($b in $eski) {
        if ($ad.Contains($b.Ad) -or ($cikar -and $cikar.Contains($b.Ad))) { continue }
        [void]$sb.Append("$($b.Ad)`r`n$($b.Govde)`r`nEND`r`n`r`n"); $n++
    }
    foreach ($b in $ek) { [void]$sb.Append("$($b.Ad)`r`n$($b.Govde)`r`nEND`r`n`r`n"); $n++ }
    return [pscustomobject]@{ Metin = $sb.ToString(); Sayi = $n }
}

$yeniKayit = [System.Collections.Generic.Dictionary[string, object]]::new([StringComparer]::OrdinalIgnoreCase)
# Kullanicinin elindeki kopya ezilmeden once saklanir
function Sakla([string]$y, [byte[]]$b) {
    $s = $(if ((Mevcut "$y.nw-yedek")) { "$y.nw-degisik" } else { "$y.nw-yedek" })
    $isler[$s] = $b; Write-Warning "Paketin yazmadigi dosya saklandi: $s"
}
# Birlesik dosyanin ozgun metni; Reforged dosyayi yenilediyse yedek tazelenir
function Taban([string]$y, $kod) {
    if (-not (Mevcut $y)) { throw "Reforged dosyasi yok: $(Tam $y)" }
    $b = Bayt $y
    if (-not (Isaretli $b)) { $isler["$y.nw-yedek"] = $b; return (Coz $b $kod) }
    if (-not (Mevcut "$y.nw-yedek")) { throw "Dosya paketli ama yedek yok; Reforged'i yeniden derleyin: $(Tam $y)" }
    if ($kurulu.ContainsKey($y) -and $kurulu[$y].sha256 -and (Ozet $b) -cne $kurulu[$y].sha256) { Sakla $y $b }
    return (Coz (Bayt "$y.nw-yedek") $kod)
}
function Birlesik([string]$y, [string]$metin, $kod) {
    $b = Kodla $metin $kod $y
    $isler[$y] = $b; $yeniKayit[$y] = Kayit $y 'birlesik' (Ozet $b)
}
# -Yayin: hicbir yerden anilmayan varliklar kopyalanmaz (liste: test\denetle_yayin.py --liste)
$haric = New-Object 'System.Collections.Generic.HashSet[string]' ([StringComparer]::OrdinalIgnoreCase)
if ($Yayin -and [System.IO.File]::Exists((Join-Path $PSScriptRoot 'yayin-haric.txt'))) {
    foreach ($x in ((Kaynak 'yayin-haric.txt') -split "`r?`n")) { $t = $x.Trim(); if ($t -and $t[0] -ne [char]'#') { [void]$haric.Add($t) } }
}
function Yeni([string]$y, [string]$kaynak) {
    if ($haric.Contains($y)) { return }
    if ($yeniKayit.ContainsKey($y)) { throw "Ayni hedefe iki dosya: $y" }
    $b = [System.IO.File]::ReadAllBytes($kaynak); $o = Ozet $b
    if ((Mevcut $y) -and -not $bildirimsiz) {
        $var = Bayt $y; $v = Ozet $var
        if ($v -cne $o -and -not ($kurulu.ContainsKey($y) -and $kurulu[$y].sha256 -ceq $v)) { Sakla $y $var }
    }
    $isler[$y] = $b; $yeniKayit[$y] = Kayit $y 'yeni' $o
}

# --- metin
$cikar = New-Object 'System.Collections.Generic.HashSet[string]' ([StringComparer]::OrdinalIgnoreCase)
foreach ($s in ((Kaynak 'ceviri/birim-adlari.txt') -split "`r?`n")) {
    $t = $s.Trim(); if ($t -and $t[0] -ne [char]'#') { [void]$cikar.Add($t) }
}
$turkiye = Join-Path $PSScriptRoot 'turkiye'
$turkiyeKur = [System.IO.Directory]::Exists($turkiye) -and -not $TurkiyeHaric
# Gorev metinleri: Patch.str butun dillerin altindadir, Turkish\Generals.str yalniz Turkcede ustune gelir (GameText.cpp:395-398).
# gorev-en.str varsa Patch.str Ingilizcesini, Turkish\Generals.str Turkcesini alir; yoksa Turkcesi her dilde gorunur.
$gorevTr = Bloklar (Kaynak 'ceviri/ortak.str')
$gorevEn = $null; $ortakEk = $gorevTr
if ([System.IO.File]::Exists((Join-Path $PSScriptRoot 'ceviri/gorev-en.str'))) {
    $gorevEn = Bloklar (Kaynak 'ceviri/gorev-en.str')
    [string[]]$e1 = @($gorevTr | ForEach-Object { $_.Ad }); [string[]]$e2 = @($gorevEn | ForEach-Object { $_.Ad })
    [array]::Sort($e1, [StringComparer]::Ordinal); [array]::Sort($e2, [StringComparer]::Ordinal)
    if (($e1 -join '|') -cne ($e2 -join '|')) { throw 'ceviri\ortak.str ile ceviri\gorev-en.str etiketleri ayni degil.' }
    $ortakEk = $gorevEn
}
$ortakEk.AddRange((Bloklar (Kaynak 'ceviri/ses-altyazi.str')))   # '*' ile baslayan altyazi cizilmez, gunluk temiz kalir
$unite = Join-Path $PSScriptRoot 'unite'
$uniteKur = [System.IO.Directory]::Exists($unite) -and -not $UniteHaric
if ($Bilim) { $ortakEk.AddRange((Bloklar (Kaynak $(if ($uniteKur) { 'bilim/ceviri/bilim.str' } else { 'bilim/unitesiz/ceviri/bilim.str' })))) }
if ($turkiyeKur) { $ortakEk.AddRange((Bloklar (Kaynak 'turkiye/ceviri/turkiye.str'))) }
$turkceEk = Bloklar (Kaynak 'ceviri/ek.str')
if ($gorevEn) { $turkceEk.AddRange($gorevTr) }
if ($uniteKur) {
    $ortakEk.AddRange((Bloklar (Kaynak 'unite/ceviri/ortak.str')))
    $turkceEk.AddRange((Bloklar (Kaynak 'unite/ceviri/turkce.str')))
    $ortakEk.AddRange((Bloklar (Kaynak 'unite/ceviri/cin-ortak.str')))
    $turkceEk.AddRange((Bloklar (Kaynak 'unite/ceviri/cin-turkce.str')))
    $ortakEk.AddRange((Bloklar (Kaynak 'unite/ceviri/cin2-ortak.str')))
    $turkceEk.AddRange((Bloklar (Kaynak 'unite/ceviri/cin2-turkce.str')))
    $ortakEk.AddRange((Bloklar (Kaynak 'unite/ceviri/gla-ortak.str')))
    $turkceEk.AddRange((Bloklar (Kaynak 'unite/ceviri/gla-turkce.str')))
}
# v2 katmanlari: unite\v2-<ad>\ini-ek (alfabetik sirayla), yeni etiketleri unite\ceviri\<ad>-ortak.str ve <ad>-turkce.str.
# Yeni motor alanlari kullanilir; tanimayan generals.exe'de kurulum asagida (MOTOR DENETIMI) yazmadan durur.
$v2Katman = @()
if ($uniteKur) {
    [string[]]$v2Ad = @(Get-ChildItem -LiteralPath $unite -Directory | Where-Object { $_.Name -cmatch '^v2-[a-z0-9]+\z' } | ForEach-Object { $_.Name })
    [array]::Sort($v2Ad, [StringComparer]::Ordinal)
    $v2Katman = $v2Ad
    foreach ($k in $v2Katman) {
        $a = $k.Substring(3)
        if ([System.IO.File]::Exists((Join-Path $unite "ceviri/$a-ortak.str"))) {
            $ortakEk.AddRange((Bloklar (Kaynak "unite/ceviri/$a-ortak.str")))
            $turkceEk.AddRange((Bloklar (Kaynak "unite/ceviri/$a-turkce.str")))
        }
    }
}
# yerli birimler Turkiye tankini ve unite enkaz listelerini kullanir: iki katman da kuruluysa eklenir
$yerli = Join-Path $PSScriptRoot 'yerli'
$yerliKur = [System.IO.Directory]::Exists($yerli) -and $turkiyeKur -and $uniteKur -and -not $YerliHaric
if ($yerliKur) {
    $ortakEk.AddRange((Bloklar (Kaynak 'yerli/ceviri/ortak.str')))
    $turkceEk.AddRange((Bloklar (Kaynak 'yerli/ceviri/turkce.str')))
}
# ordu: Turkiye'nin tam ordusu, yerli birimlere de baglanir; yalniz onlarla birlikte
$ordu = Join-Path $PSScriptRoot 'ordu'
$orduKur = [System.IO.Directory]::Exists($ordu) -and $yerliKur -and -not $OrduHaric
if ($orduKur) {
    $ortakEk.AddRange((Bloklar (Kaynak 'ordu/ceviri/ortak.str')))
    $turkceEk.AddRange((Bloklar (Kaynak 'ordu/ceviri/turkce.str')))
}
# denge: butun katmanlarin son halinden uretilir, yalniz hepsi kuruluysa. bedel\ -Bilim ile kurulmaz (kademeleri orada ayridir)
$denge = Join-Path $PSScriptRoot 'denge'
$dengeKur = [System.IO.Directory]::Exists($denge) -and $orduKur -and -not $DengeHaric
# Turkiye takimi hic kurulmuyorsa ayni katmanin Turkiye'siz uretilmis karsiligi
if (-not $turkiyeKur -and $uniteKur -and -not $DengeHaric -and [System.IO.Directory]::Exists((Join-Path $denge 'turkiyesiz'))) { $denge = Join-Path $denge 'turkiyesiz'; $dengeKur = $true }
$dengeKatman = @(foreach ($k in 'bedel', 'fiyat') { if ($dengeKur -and [System.IO.Directory]::Exists((Join-Path $denge "$k/ini-ek")) -and -not ($Bilim -and $k -ceq 'bedel')) { $k } })
if ($dengeKatman -ccontains 'bedel') {
    $dengeYol = $(if ($denge.EndsWith('turkiyesiz', [StringComparison]::Ordinal)) { 'denge/turkiyesiz' } else { 'denge' })
    $ortakEk.AddRange((Bloklar (Kaynak "$dengeYol/ceviri/ortak.str")))
    $turkceEk.AddRange((Bloklar (Kaynak "$dengeYol/ceviri/turkce.str")))
}
if (-not $turkiyeKur) {      # ortak katmanlarin metin dosyalarindaki Turkiye etiketleri
    $ortakEk = @($ortakEk | Where-Object { $_.Ad -cnotmatch 'Turkiye' })
    $turkceEk = @($turkceEk | Where-Object { $_.Ad -cnotmatch 'Turkiye' })
}
$tr = StrBirlestir (Taban 'Data/Turkish/Generals.str' $utf8) $turkceEk $cikar
$or = StrBirlestir (Taban 'Data/Patch.str' $utf8) $ortakEk $null
Birlesik 'Data/Turkish/Generals.str' $tr.Metin $utf8
Birlesik 'Data/Patch.str' $or.Metin $utf8

# --- kampanya
$ini = Taban 'Data/INI/CampaignReforged.ini' $latin1
$desen = New-Object System.Text.RegularExpressions.Regex('(?ms)^Campaign[ \t]+GEN_USA\b.*?(?=^Campaign[ \t]|\z)')
if ($desen.Matches($ini).Count -ne 1) { throw 'CampaignReforged.ini icinde tek GEN_USA blogu bulunamadi.' }
$m = $desen.Match($ini)
$kosova = ((Kaynak 'kampanya/kosova.ini') -replace "`r?`n", "`r`n").TrimEnd() + "`r`n`r`n"
# Ana menude New World satiri olan motor: Kosova kendi kampanyasidir, GEN_USA EA'nin kalir. Satirsiz motor (resmi Reforged): eskisi gibi ABD'nin yerine.
$menuWnd = 'Window/Menus/MainMenu.wnd'
$yeniSatir = $latin1.GetString((Bayt 'generals.exe')).Contains('NW_Region') -or ((Mevcut $menuWnd) -and $latin1.GetString((Bayt $menuWnd)).Contains('MainMenu.wnd:ButtonNewWorld'))
if ($yeniSatir) { $kampanya = $ini.TrimEnd() + "`r`n`r`n" + $kosova }
else {
    $kosova = $kosova -creplace '(?m)^Campaign NW_Region1\b', 'Campaign GEN_USA'
    $kampanya = $ini.Substring(0, $m.Index) + $kosova + $ini.Substring($m.Index + $m.Length)
}
Birlesik 'Data/INI/CampaignReforged.ini' ("; $ISARET  paket.ps1 uretti; ozgun: *.nw-yedek`r`n" + $kampanya) $latin1

# --- yazi tipi: motor U+0100 ve ustu harfleri (I-noktali, s-cedilla, g-breve...) satirin yazi tipiyle degil,
#     Language.ini > UnicodeFontName ile cizer (render2dsentence.cpp Get_Char_Data). Ikisi ayni ad olunca tek
#     yazi tipi nesnesi kullanilir. Arial her Windows'ta vardir; font dosyasi dagitilmaz.
$YAZI = 'Arial'
$rx = [System.Text.RegularExpressions.RegexOptions]'IgnoreCase, CultureInvariant, Multiline'
function Sayi4([byte[]]$b, [int]$i) { [long]$b[$i] * 16777216 + [long]$b[$i + 1] * 65536 + [long]$b[$i + 2] * 256 + [long]$b[$i + 3] }
function OkuTam($akis, [long]$yer, [int]$boy) {
    $b = New-Object byte[] $boy; $n = 0
    [void]$akis.Seek($yer, [System.IO.SeekOrigin]::Begin)
    while ($n -lt $boy) { $k = $akis.Read($b, $n, $boy - $n); if ($k -le 0) { throw 'arsiv erken bitti' }; $n += $k }
    return ,$b
}
# <Run>\*.big (yoksa ZH_Generals\*.big) icindeki Data\<dil>\Language.ini: dil -> metin
function DilDosyalari {
    $sonuc = New-Object 'System.Collections.Generic.SortedDictionary[string,string]' ([StringComparer]::Ordinal)
    foreach ($kl in @($Hedef, (Join-Path $Hedef 'ZH_Generals'))) {
        if ($sonuc.Count -or -not [System.IO.Directory]::Exists($kl)) { continue }
        # motorun onceligi: Patch*.big one gecer (son yuklenen kazanir), gerisinde alfabetik ilk kazanir
        [string[]]$ad = @([System.IO.Directory]::GetFiles($kl) | ForEach-Object { [System.IO.Path]::GetFileName($_) } | Where-Object { $_.ToLowerInvariant().EndsWith('.big', [StringComparison]::Ordinal) })
        [array]::Sort($ad, [StringComparer]::OrdinalIgnoreCase)
        $yama = @($ad | Where-Object { $_.StartsWith('Patch', [StringComparison]::OrdinalIgnoreCase) }); [array]::Reverse($yama)
        foreach ($f in $yama + @($ad | Where-Object { -not $_.StartsWith('Patch', [StringComparison]::OrdinalIgnoreCase) })) {
            $a = [System.IO.File]::Open((Join-Path $kl $f), 'Open', 'Read', 'ReadWrite')
            try {
                if ($a.Length -lt 16) { continue }
                $bas = OkuTam $a 0 16
                $boy = Sayi4 $bas 12                                    # ilk dosyanin yeri = dizinin sonu
                if ($latin1.GetString($bas, 0, 4) -cne 'BIGF' -or $boy -lt 16 -or $boy -gt $a.Length -or $boy -gt 67108864) { continue }
                $ham = OkuTam $a 0 ([int]$boy)
                foreach ($x in [regex]::Matches($latin1.GetString($ham), 'Data\\([a-z0-9_]+)\\Language\.ini\x00', $rx)) {
                    $dil = $x.Groups[1].Value.ToLowerInvariant()
                    if ($x.Index -lt 24 -or $sonuc.ContainsKey($dil)) { continue }
                    $yer = Sayi4 $ham ($x.Index - 8); $uz = Sayi4 $ham ($x.Index - 4)
                    if ($uz -lt 1 -or $uz -gt 1048576 -or ($yer + $uz) -gt $a.Length) { Write-Warning "Language.ini kaydi bozuk, atlandi: $f"; continue }
                    $sonuc[$dil] = $latin1.GetString((OkuTam $a $yer ([int]$uz)))
                }
            } finally { $a.Dispose() }
        }
    }
    return $sonuc
}
# Oyunun kendi dosyasi: once klasordeki, sonra .big icindeki (ayni oncelik). Bulunamazsa $null
function OyunDosyasi([string]$yol) {
    if (Mevcut $yol) { return $latin1.GetString((Bayt $yol)) }
    $aranan = [regex]::Escape($yol.Replace('/', '\'))
    foreach ($kl in @($Hedef, (Join-Path $Hedef 'ZH_Generals'))) {
        if (-not [System.IO.Directory]::Exists($kl)) { continue }
        [string[]]$ad = @([System.IO.Directory]::GetFiles($kl) | ForEach-Object { [System.IO.Path]::GetFileName($_) } | Where-Object { $_.ToLowerInvariant().EndsWith('.big', [StringComparison]::Ordinal) })
        [array]::Sort($ad, [StringComparer]::OrdinalIgnoreCase)
        $yama = @($ad | Where-Object { $_.StartsWith('Patch', [StringComparison]::OrdinalIgnoreCase) }); [array]::Reverse($yama)
        foreach ($f in $yama + @($ad | Where-Object { -not $_.StartsWith('Patch', [StringComparison]::OrdinalIgnoreCase) })) {
            $a = [System.IO.File]::Open((Join-Path $kl $f), 'Open', 'Read', 'ReadWrite')
            try {
                if ($a.Length -lt 16) { continue }
                $bas = OkuTam $a 0 16; $boy = Sayi4 $bas 12
                if ($latin1.GetString($bas, 0, 4) -cne 'BIGF' -or $boy -lt 16 -or $boy -gt $a.Length -or $boy -gt 67108864) { continue }
                $ham = OkuTam $a 0 ([int]$boy)
                # kayit: yer (4), uzunluk (4), ad, 0
                foreach ($x in [regex]::Matches($latin1.GetString($ham), "$aranan\x00", $rx)) {
                    if ($x.Index -lt 24 -or ($x.Index -gt 24 -and $ham[$x.Index - 9] -ne 0)) { continue }
                    $yer = Sayi4 $ham ($x.Index - 8); $uz = Sayi4 $ham ($x.Index - 4)
                    if ($uz -ge 1 -and $uz -le 16777216 -and ($yer + $uz) -le $a.Length) { return $latin1.GetString((OkuTam $a $yer ([int]$uz))) }
                }
            } finally { $a.Dispose() }
        }
    }
    return $null
}
# Boy ve kalinlik degismez, yalniz ad degisir. NativeDebugDisplay sabit genislikli kalir. Beklenmedik bicim: $null
function YaziTipiYama([string]$m) {
    $m = ($m -replace "`r?`n", "`n").TrimEnd() + "`n"
    $alan = 'CopyrightFont|MessageFont|MilitaryCaptionTitleFont|MilitaryCaptionFont|SuperweaponCountdownNormalFont|SuperweaponCountdownReadyFont|NamedTimerCountdownNormalFont|NamedTimerCountdownReadyFont|DrawableCaptionFont|DefaultWindowFont|DefaultDisplayStringFont|TooltipFontName|DrawGroupInfoFont|CreditsTitleFont|CreditsMinorTitleFont|CreditsNormalFont'
    $m = [regex]::Replace($m, "^([ \t]*(?:$alan)[ \t]*=[ \t]*)(?:`"[^`"\n]*`"|[^\s`";]+)(?=[ \t]+\d)", ('${1}"' + $YAZI + '"'), $rx)
    $m = [regex]::Replace($m, '^[ \t]*UnicodeFontName\b[^\n]*\n', '', $rx)
    $son = [regex]::Matches($m, '^[ \t]*End\b', $rx)
    if ($son.Count -ne 1 -or -not [regex]::IsMatch($m, '^[ \t]*Language\b', $rx)) { return $null }
    # tirnaksiz: parseAsciiString tek sozcuklu tirnakli adin sonunda tirnagi birakabilir
    $ek = "  UnicodeFontName = $YAZI`n"
    if (-not [regex]::IsMatch($m, '^[ \t]*MilitaryCaptionTitleFont\b', $rx)) { $ek += "  MilitaryCaptionTitleFont = `"$YAZI`" 12 Yes`n" }
    if (-not [regex]::IsMatch($m, '^[ \t]*MilitaryCaptionFont\b', $rx)) { $ek += "  MilitaryCaptionFont = `"$YAZI`" 12 No`n" }
    # gorev altyazisi: harf basina 2 yerine 1 kare, 750 yerine 100 ms gecikme. Ara sahnede motor 20 kare/sn yurur; ozgun hizda yazi
    # sesten 2-7 sn sonra biterdi ve konusmalar arasi beklerdi (kaynak/harita/nwharita.py yazi_araligi bu degerlere gore hesaplar)
    foreach ($a in @(@('MilitaryCaptionSpeed', '0'), @('MilitaryCaptionDelayMS', '100'))) {
        $m = [regex]::Replace($m, "^[ \t]*$($a[0])\b[^\n]*\n", '', $rx); $ek += "  $($a[0]) = $($a[1])`n"
    }
    $son = [regex]::Matches($m, '^[ \t]*End\b', $rx)
    return "; $ISARET  paket.ps1 uretti; -Kaldir geri alir`r`n" + $m.Insert($son[0].Index, $ek).Replace("`n", "`r`n")
}
$yaziSayi = 0
$diller = DilDosyalari
foreach ($dil in $diller.Keys) {
    $y = "Data/$dil/Language.ini"; $ham = $diller[$dil]; $tur = 'yeni'
    if (Mevcut $y) {
        $var = Bayt $y
        # kullanicinin kendi gevsek dosyasi tabandir; bizim urettigimiz her kurulumda arsivden yenilenir
        if (-not (Isaretli $var) -or (Mevcut "$y.nw-yedek")) { $ham = Taban $y $latin1; $tur = 'birlesik' }
        elseif ($kurulu.ContainsKey($y) -and (Ozet $var) -cne $kurulu[$y].sha256) { $isler["$y.nw-degisik"] = $var; Write-Warning "Elle degistirilmis; kopyasi: $y.nw-degisik" }
    }
    $m2 = YaziTipiYama $ham
    if (-not $m2) { [void]$isler.Remove("$y.nw-yedek"); Write-Warning "Beklenmedik bicim, yazi tipi duzeltmesi atlandi: $y"; continue }
    Birlesik $y $m2 $latin1; $yeniKayit[$y].tur = $tur; $yaziSayi++
}
if (-not $yaziSayi) { Write-Warning 'Language.ini hicbir .big icinde yok; Turkce harf duzeltmesi kurulmadi. Oyunun .big dosyalarini kopyalayip yeniden kurun.' }

# --- gorev sayaci ("Sonraki dalga: 1:30") general gucu simgelerinin ustune cikar: InGameUI.ini > NamedTimerCountdownPosition Y 0.666 -> 0.27.
#     Dosya oyuncunun kendi arsivinden turetilir. Yalniz cizim: cok oyunculu denetim toplamina girmez (InGameUI.cpp init: ini.load(..., NULL)).
#     map.ini'den verilemez: motor InGameUI blogunu haritada atlar (INI.cpp isMapINIBlock).
$y = 'Data/INI/InGameUI.ini'; $ham = $null; $tur = 'yeni'
if ((Mevcut $y) -and (-not (Isaretli (Bayt $y)) -or (Mevcut "$y.nw-yedek"))) { $ham = Taban $y $latin1; $tur = 'birlesik' }
elseif (Mevcut $y) { $ham = ($latin1.GetString((Bayt $y)) -split "`n", 2)[1] }
else { $ham = OyunDosyasi $y }
$sayacRx = '^([ \t]*NamedTimerCountdownPosition[ \t]*=[ \t]*X:[0-9.]+[ \t]+Y:)[0-9.]+'
if ($ham -and [regex]::Matches($ham, $sayacRx, $rx).Count -eq 1) {
    Birlesik $y ("; $ISARET  paket.ps1 uretti; -Kaldir geri alir`n" + [regex]::Replace($ham, $sayacRx, '${1}0.27', $rx)) $latin1; $yeniKayit[$y].tur = $tur
} else { [void]$isler.Remove("$y.nw-yedek"); Write-Warning 'InGameUI.ini bulunamadi ya da beklenmedik bicimde; gorev sayaci ozgun yerinde kaldi.' }

# --- haritalar
$haritalar = @(Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot 'haritalar') -Directory)
foreach ($h in $haritalar) {
    foreach ($f in Get-ChildItem -LiteralPath $h.FullName -File) { Yeni "Maps/$($h.Name)/$($f.Name)" $f.FullName }
}
foreach ($x in [regex]::Matches($kosova, '(?m)^\s*Map\s+Maps\\(\S+)')) {
    $y = 'Maps/' + $x.Groups[1].Value.Replace('\', '/')
    if (-not $yeniKayit.ContainsKey($y)) { throw "Kampanya haritasi pakette yok: $y" }
}

# --- cizgi roman kareleri (hikaye ve konusmalar): doku + model; nesneleri haritalarin map.ini'sinde, bu yuzden ag denetim toplami degismez
$kareSayi = 0
foreach ($c in @(@('doku', 'Art/Textures', '.dds'), @('model', 'Art/W3D', '.w3d'))) {
    foreach ($f in Get-ChildItem -LiteralPath (Join-Path (Join-Path $PSScriptRoot 'kareler') $c[0]) -File) {
        if ($f.Extension -cne $c[2] -or $f.Name -cnotmatch '^NWK') { throw "kareler\$($c[0]) yalniz NWK*$($c[2]) alir: $($f.Name)" }
        Yeni "$($c[1])/$($f.Name)" $f.FullName
        if ($c[0] -ceq 'model') { $kareSayi++ }
    }
}
foreach ($h in $haritalar) {
    foreach ($x in [regex]::Matches([System.IO.File]::ReadAllText((Join-Path $h.FullName 'map.ini')), '(?m)^\s*Model\s*=\s*(NWK\S+)')) {
        foreach ($y in @("Art/W3D/$($x.Groups[1].Value).w3d", "Art/Textures/$($x.Groups[1].Value).dds")) { if (-not $yeniKayit.ContainsKey($y)) { throw "Kare pakette yok: $y ($($h.Name))" } }
    }
}

# --- Turkiye takimi: ini-ek\<ad> -> Data\INI\<ad> sonuna eklenir; ini\, doku\ ve model\ yeni dosyadir (NW*)
if ($turkiyeKur) {
    $ekSayi = 0; $once = $yeniKayit.Count
    foreach ($f in Get-ChildItem -LiteralPath (Join-Path $turkiye 'ini-ek') -File) {
        if ($f.Extension -cne '.ini') { throw "ini-ek yalniz .ini alir: $($f.Name)" }
        $y = "Data/INI/$($f.Name)"
        if ($yeniKayit.ContainsKey($y)) { throw "ini-ek cakismasi: $y" }
        $ek = ((Coz ([System.IO.File]::ReadAllBytes($f.FullName)) $utf8) -replace "`r?`n", "`r`n").TrimEnd()
        if ($ek -cmatch '[^\x00-\x7F]') { throw "ini-ek ASCII olmali: $($f.Name)" }
        Birlesik $y ("; $ISARET  paket.ps1 uretti; ozgun: *.nw-yedek`r`n" + (Taban $y $latin1).TrimEnd() + "`r`n`r`n" + $ek + "`r`n") $latin1
        $ekSayi++
    }
    foreach ($c in @(@('ini', 'Data/INI', '.ini'), @('doku', 'Art/Textures', '.tga'), @('model', 'Art/W3D', '.w3d'))) {
        $kok = (Get-Item -LiteralPath (Join-Path $turkiye $c[0])).FullName
        foreach ($f in Get-ChildItem -LiteralPath $kok -Recurse -File) {
            if ($f.Extension -cne $c[2] -or $f.Name -cnotmatch '^NW') { throw "turkiye\$($c[0]) yalniz NW*$($c[2]) alir: $($f.Name)" }
            Yeni "$($c[1])/$($f.FullName.Substring($kok.Length + 1).Replace('\', '/'))" $f.FullName
        }
    }
}

# --- birim degisiklikleri (F-16, Cobra, Apache, Turkiye tanki, fiyatlar): unite\<ortak|abd|general|ucak|motor|turkiye>\ini-ek\<ad>,
#     onceki katmanlarin ekinden sonra ayni dosyanin sonuna eklenir; sira onemli: nesneleri son halinden kopyalar
if ($uniteKur) {
    $uniteEk = 0; $uniteOnce = $yeniKayit.Count
    # motor katmani: radara gorunmezlik ve ek fisek. Alanlari tanimayan exe yuklemede durur; o yuzden yalniz taniyana kurulur
    $radarli = $latin1.GetString((Bayt 'generals.exe')).Contains('RADAR_STEALTH')
    foreach ($katman in @('ortak', 'abd', 'general', 'ucak', 'motor', 'turkiye')) {
        if ($katman -ceq 'turkiye' -and -not $turkiyeKur) { continue }
        if ($katman -ceq 'motor' -and -not $radarli) { continue }
        foreach ($f in Get-ChildItem -LiteralPath (Join-Path (Join-Path $unite $katman) 'ini-ek') -File) {
            if ($f.Name -cnotmatch 'Reforged\.ini\z' -or $f.Name -ceq 'CampaignReforged.ini') { throw "unite ini-ek yalniz *Reforged.ini alir: $($f.Name)" }
            $y = "Data/INI/$($f.Name)"
            $ek = ((Coz ([System.IO.File]::ReadAllBytes($f.FullName)) $utf8) -replace "`r?`n", "`r`n").TrimEnd()
            if ($ek -cmatch '[^\x00-\x7F]') { throw "ini-ek ASCII olmali: $($f.Name)" }
            if ($yeniKayit.ContainsKey($y)) { $once2 = $latin1.GetString($isler[$y]) }
            else { $once2 = "; $ISARET  paket.ps1 uretti; ozgun: *.nw-yedek`r`n" + (Taban $y $latin1) }
            Birlesik $y ($once2.TrimEnd() + "`r`n`r`n" + $ek + "`r`n") $latin1
            $uniteEk++
        }
    }
    # Cin katmani (fiyatlar, Gatling Topu, hoparlorler): oteki katmanlardan sonra; sayilari onlarin son halinden turetildi
    foreach ($f in Get-ChildItem -LiteralPath (Join-Path $unite 'cin/ini-ek') -File) {
        $y = "Data/INI/$($f.Name)"
        $ek = ((Coz ([System.IO.File]::ReadAllBytes($f.FullName)) $utf8) -replace "`r?`n", "`r`n").TrimEnd()
        if ($f.Name -cnotmatch 'Reforged\.ini\z' -or $ek -cmatch '[^\x00-\x7F]') { throw "cin ini-ek yalniz ASCII *Reforged.ini alir: $($f.Name)" }
        if ($yeniKayit.ContainsKey($y)) { $once2 = $latin1.GetString($isler[$y]) }
        else { $once2 = "; $ISARET  paket.ps1 uretti; ozgun: *.nw-yedek`r`n" + (Taban $y $latin1) }
        Birlesik $y ($once2.TrimEnd() + "`r`n`r`n" + $ek + "`r`n") $latin1
        $uniteEk++
    }
    foreach ($c in @(@('ini', 'Data/INI', '.ini'), @('doku', 'Art/Textures', '.tga'), @('model', 'Art/W3D', '.w3d'))) {
        $kok = (Get-Item -LiteralPath (Join-Path $unite $c[0])).FullName
        foreach ($f in Get-ChildItem -LiteralPath $kok -Recurse -File) {
            if ($f.Extension -cne $c[2] -or $f.Name -cnotmatch '^NW') { throw "unite\$($c[0]) yalniz NW*$($c[2]) alir: $($f.Name)" }
            Yeni "$($c[1])/$($f.FullName.Substring($kok.Length + 1).Replace('\', '/'))" $f.FullName
        }
    }
    $once += $yeniKayit.Count - $uniteOnce
}

# --- Turkiye'nin dort birimi ve Hava Ussu: yerli\ini-ek\<ad>, unite'den sonra ayni dosyalarin sonuna eklenir
if ($yerliKur) {
    $yerliEk = 0; $yerliOnce = $yeniKayit.Count
    foreach ($f in Get-ChildItem -LiteralPath (Join-Path $yerli 'ini-ek') -File) {
        if ($f.Name -cnotmatch 'Reforged\.ini\z' -or $f.Name -ceq 'CampaignReforged.ini') { throw "yerli ini-ek yalniz *Reforged.ini alir: $($f.Name)" }
        $y = "Data/INI/$($f.Name)"
        $ek = ((Coz ([System.IO.File]::ReadAllBytes($f.FullName)) $utf8) -replace "`r?`n", "`r`n").TrimEnd()
        if ($ek -cmatch '[^\x00-\x7F]') { throw "ini-ek ASCII olmali: $($f.Name)" }
        if ($yeniKayit.ContainsKey($y)) { $once2 = $latin1.GetString($isler[$y]) }
        else { $once2 = "; $ISARET  paket.ps1 uretti; ozgun: *.nw-yedek`r`n" + (Taban $y $latin1) }
        Birlesik $y ($once2.TrimEnd() + "`r`n`r`n" + $ek + "`r`n") $latin1
        $yerliEk++
    }
    foreach ($c in @(@('ini', 'Data/INI', '.ini'), @('doku', 'Art/Textures', '.tga'), @('model', 'Art/W3D', '.w3d'))) {
        $kok = (Get-Item -LiteralPath (Join-Path $yerli $c[0])).FullName
        foreach ($f in Get-ChildItem -LiteralPath $kok -Recurse -File) {
            if ($f.Extension -cne $c[2] -or $f.Name -cnotmatch '^NW') { throw "yerli\$($c[0]) yalniz NW*$($c[2]) alir: $($f.Name)" }
            Yeni "$($c[1])/$($f.FullName.Substring($kok.Length + 1).Replace('\', '/'))" $f.FullName
        }
    }
    $once += $yeniKayit.Count - $yerliOnce
}

# --- Turkiye'nin tam ordusu: ordu\ini-ek\<ad>, yerli'den sonra ayni dosyalarin sonuna eklenir
if ($orduKur) {
    $orduEk = 0; $orduOnce = $yeniKayit.Count
    foreach ($f in Get-ChildItem -LiteralPath (Join-Path $ordu 'ini-ek') -File) {
        if ($f.Name -cnotmatch 'Reforged\.ini\z' -or $f.Name -ceq 'CampaignReforged.ini') { throw "ordu ini-ek yalniz *Reforged.ini alir: $($f.Name)" }
        $y = "Data/INI/$($f.Name)"
        $ek = ((Coz ([System.IO.File]::ReadAllBytes($f.FullName)) $utf8) -replace "`r?`n", "`r`n").TrimEnd()
        if ($ek -cmatch '[^\x00-\x7F]') { throw "ini-ek ASCII olmali: $($f.Name)" }
        if ($yeniKayit.ContainsKey($y)) { $once2 = $latin1.GetString($isler[$y]) }
        else { $once2 = "; $ISARET  paket.ps1 uretti; ozgun: *.nw-yedek`r`n" + (Taban $y $latin1) }
        Birlesik $y ($once2.TrimEnd() + "`r`n`r`n" + $ek + "`r`n") $latin1
        $orduEk++
    }
    foreach ($c in @(@('ini', 'Data/INI', '.ini'), @('doku', 'Art/Textures', '.tga'), @('model', 'Art/W3D', '.w3d'))) {
        $kok = (Get-Item -LiteralPath (Join-Path $ordu $c[0])).FullName
        foreach ($f in Get-ChildItem -LiteralPath $kok -Recurse -File) {
            if ($f.Extension -cne $c[2] -or $f.Name -cnotmatch '^NW') { throw "ordu\$($c[0]) yalniz NW*$($c[2]) alir: $($f.Name)" }
            Yeni "$($c[1])/$($f.FullName.Substring($kok.Length + 1).Replace('\', '/'))" $f.FullName
        }
    }
    $once += $yeniKayit.Count - $orduOnce
}

# --- taarruz katmani (santraller, dronlar, bombardiman ussu, SR-72): unite\taarruz\ini-ek\<ad>. Taban katmanlardan sonra eklenir: ABD nesnelerinin modul
#     etiketlerini degistirir, onceki katmanlar (Turkiye, ordu) o nesneleri eski etiketleriyle kopyalar
# --- gla katmani (Technical Stinger, hurda gelistirmeleri): unite\gla\ini-ek\<ad>, taarruz'dan sonra
if ($uniteKur) {
    # cin2: Cin'in ikinci katmani (Yesil Enerji, H-6, Helix, yeni yukseltmeler); cin katmaninin son halinden turetildi, ondan sonra gelir
    foreach ($katman in @('taarruz', 'gla', 'cin2')) {
        foreach ($f in Get-ChildItem -LiteralPath (Join-Path $unite "$katman/ini-ek") -File) {
            $y = "Data/INI/$($f.Name)"
            $ek = ((Coz ([System.IO.File]::ReadAllBytes($f.FullName)) $utf8) -replace "`r?`n", "`r`n").TrimEnd()
            if ($f.Name -cnotmatch 'Reforged\.ini\z' -or $ek -cmatch '[^\x00-\x7F]') { throw "$katman ini-ek yalniz ASCII *Reforged.ini alir: $($f.Name)" }
            $yeniMi = -not $yeniKayit.ContainsKey($y)
            if ($yeniMi) { $once2 = "; $ISARET  paket.ps1 uretti; ozgun: *.nw-yedek`r`n" + (Taban $y $latin1) } else { $once2 = $latin1.GetString($isler[$y]) }
            Birlesik $y ($once2.TrimEnd() + "`r`n`r`n" + $ek + "`r`n") $latin1
            if ($yeniMi) { $once++ }
            $uniteEk++
        }
    }
    foreach ($k in $v2Katman) {
        foreach ($f in Get-ChildItem -LiteralPath (Join-Path $unite "$k/ini-ek") -File) {
            $y = "Data/INI/$($f.Name)"
            $ek = ((Coz ([System.IO.File]::ReadAllBytes($f.FullName)) $utf8) -replace "`r?`n", "`r`n").TrimEnd()
            if ($f.Name -cnotmatch 'Reforged\.ini\z' -or $ek -cmatch '[^\x00-\x7F]') { throw "$k ini-ek yalniz ASCII *Reforged.ini alir: $($f.Name)" }
            $yeniMi = -not $yeniKayit.ContainsKey($y)
            if ($yeniMi) { $once2 = "; $ISARET  paket.ps1 uretti; ozgun: *.nw-yedek`r`n" + (Taban $y $latin1) } else { $once2 = $latin1.GetString($isler[$y]) }
            Birlesik $y ($once2.TrimEnd() + "`r`n`r`n" + $ek + "`r`n") $latin1
            if ($yeniMi) { $once++ }
            $uniteEk++
        }
    }
}

# --- denge: oteki katmanlarin son halinin ustune (once bedel, sonra fiyat)
foreach ($k in $dengeKatman) {
    foreach ($f in Get-ChildItem -LiteralPath (Join-Path $denge "$k/ini-ek") -File) {
        $y = "Data/INI/$($f.Name)"
        $ek = ((Coz ([System.IO.File]::ReadAllBytes($f.FullName)) $utf8) -replace "`r?`n", "`r`n").TrimEnd()
        if ($f.Name -cnotmatch 'Reforged\.ini\z' -or $ek -cmatch '[^\x00-\x7F]') { throw "denge ini-ek yalniz ASCII *Reforged.ini alir: $($f.Name)" }
        if ($yeniKayit.ContainsKey($y)) { $once2 = $latin1.GetString($isler[$y]) }
        else { $once2 = "; $ISARET  paket.ps1 uretti; ozgun: *.nw-yedek`r`n" + (Taban $y $latin1); $once++ }
        Birlesik $y ($once2.TrimEnd() + "`r`n`r`n" + $ek + "`r`n") $latin1
    }
}

# --- gelistirme merkezi (-Bilim): bilim\<katman>\ini-ek\<ad>; butun katmanlardan SONRA gelir (sayilar son halden turetildi)
# Bilim puanini taniyan motorda bilim adami kredi yerine puan uretir, merkezin yukseltmeleri ayni sayida puanla alinir;
# tanimayanda (resmi Reforged) alanlar yuklemeyi durduracagi icin katman kredili kalir.
$puanli = $Bilim -and $latin1.GetString((Bayt 'generals.exe')).Contains('ResearchAmount')
if ($Bilim) {
    foreach ($k in @('ortak', 'abd', 'cin', 'gla') + @(if ($turkiyeKur) { 'turkiye' }) + @(if ($yerliKur) { 'yerli' }) + @(if ($orduKur) { 'ordu' })) {
        foreach ($f in Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot "bilim/$k/ini-ek") -File) {
            $y = "Data/INI/$($f.Name)"; $p = $f.FullName
            # radar katmani kurulmadiysa (motor tanimiyor) onun yukseltmelerini anmayan karsilik
            if ($uniteKur -and -not $radarli) { $p2 = Join-Path $PSScriptRoot "bilim/motorsuz/$k/ini-ek/$($f.Name)"; if ([System.IO.File]::Exists($p2)) { $p = $p2 } }
            # sayilari birim degisikliklerine bagli dosyalarin -UniteHaric karsiligi
            if (-not $uniteKur) { $p2 = Join-Path $PSScriptRoot "bilim/unitesiz/$k/ini-ek/$($f.Name)"; if ([System.IO.File]::Exists($p2)) { $p = $p2 } }
            $ek = ((Coz ([System.IO.File]::ReadAllBytes($p)) $utf8) -replace "`r?`n", "`r`n").TrimEnd()
            if ($f.Name -cnotmatch 'Reforged\.ini\z' -or $ek -cmatch '[^\x00-\x7F]') { throw "bilim eki ASCII *Reforged.ini olmali: $($f.FullName)" }
            if ($puanli -and $f.Name -ceq 'UpgradeReforged.ini') { $ek = $ek -creplace '(?m)^([ \t]*)BuildCost([ \t]*=[ \t]*[1-9])', '${1}ResearchCost$2' }
            if ($puanli) { $ek = $ek -creplace '(?m)^([ \t]*)RegularCashAmount\b', '${1}ResearchAmount' }
            if ($yeniKayit.ContainsKey($y)) { $taban2 = $latin1.GetString($isler[$y]) }
            else { $taban2 = "; $ISARET  paket.ps1 uretti; ozgun: *.nw-yedek`r`n" + (Taban $y $latin1) }
            Birlesik $y ($taban2.TrimEnd() + "`r`n`r`n" + $ek + "`r`n") $latin1
        }
    }
}

# Bilgisayarin us listesine yeni yapi (bilim\gla\yz-us.txt, unite\v2-*\yz-us.txt): liste adi tekrarlaninca motor listeyi butunuyle
# degistirir (AI.cpp:75), bu yuzden oyuncunun kendi arsivindeki liste okunur, sonuna yapi eklenir. EA metni pakette tasinmaz.
$usSatir = New-Object 'System.Collections.Generic.SortedDictionary[string,object]' ([StringComparer]::Ordinal)
foreach ($p in @(if ($Bilim) { 'bilim/gla/yz-us.txt' }) + @($v2Katman | ForEach-Object { "unite/$_/yz-us.txt" })) {
    if (-not $p -or -not [System.IO.File]::Exists((Join-Path $PSScriptRoot $p))) { continue }
    foreach ($s in [System.IO.File]::ReadAllLines((Join-Path $PSScriptRoot $p))) {
        if ($s -cmatch '^\s*(#|$)') { continue }
        $t = $s.Trim() -split '\s+'
        if ($t.Count -ne 5) { throw "yz-us satiri 5 alan olmali ($p): $s" }
        if (-not $usSatir.ContainsKey($t[0])) { $usSatir[$t[0]] = New-Object System.Collections.Generic.List[object] }
        $usSatir[$t[0]].Add($t)
    }
}
if ($usSatir.Count) {
    $y = 'Data/INI/AIDataReforged.ini'; $us = OyunDosyasi 'Data/INI/Default/AIData.ini'; $ekUs = ''
    if ($us) { $us = $us -replace "`r?`n", "`n" }
    $vardi = $yeniKayit.ContainsKey($y); $var = if ($vardi) { $latin1.GetString($isler[$y]) } else { Taban $y $latin1 }
    foreach ($taraf in $usSatir.Keys) {
        if (-not $us -or [regex]::IsMatch($var, "^[ \t]*SkirmishBuildList[ \t]+$taraf[ \t]*\r?$", $rx)) { Write-Warning "Bilgisayarin us listesi degismedi (AIData.ini bulunamadi ya da liste baska yerde tanimli): $taraf"; continue }
        $m = [regex]::Match($us, "^[ \t]*SkirmishBuildList[ \t]+$taraf[ \t]*(?:;[^\n]*)?\n(?<ic>(?:[ \t]*(?:;[^\n]*)?\n|[ \t]*Structure\b[^\n]*\n(?:(?![ \t]*END\b)[^\n]*\n)*[ \t]*END\b[^\n]*\n)*)[ \t]*END\b", $rx)
        if (-not $m.Success -or $m.Groups['ic'].Value -notmatch 'CommandCenter') { Write-Warning "Beklenmedik bicim, us listesi degismedi: $taraf"; continue }
        $ic = [regex]::Replace($m.Groups['ic'].Value, '[ \t]*;[^\n]*', '').TrimEnd()
        $ekUs += "  SkirmishBuildList $taraf`n$ic`n"
        foreach ($t in $usSatir[$taraf]) { $ekUs += "    Structure $($t[1])`n      Location = X:$($t[2]).00 Y:$($t[3]).00`n      Rebuilds = 1`n      Angle = $($t[4]).00`n      InitiallyBuilt = No`n      AutomaticallyBuild = Yes`n    END`n" }
        $ekUs += "  END`n"
    }
    if ($ekUs) {
        if (-not $vardi) { $var = "; $ISARET  paket.ps1 uretti; ozgun: *.nw-yedek`r`n" + $var; $once++ }
        Birlesik $y ($var.TrimEnd() + "`r`n`r`n" + ("AIData`n${ekUs}End" -replace "`n", "`r`n") + "`r`n") $latin1
    } elseif (-not $vardi) { [void]$isler.Remove("$y.nw-yedek") }
}

# --- gorev sesleri: NW_*.wav -> Data\Audio\Speech\NW\<dil>\, olaylar SpeechReforged.ini sonuna (cok oyunculu denetim
#     toplamina girmez: GameAudio.cpp:278). Dili ses-dili.ps1 secer. Sesler pakette degildir: once NW\ses\<dil>, yoksa
#     <kok>\tools\ses-motoru\cikti\ses\<dil> (kok: NW'nin ya da reforged'in ust klasoru). Ses yoksa gorevler sessiz oynanir.
#     Ingilizce ses yalniz Ingilizce gorev metniyle (gorev-en.str) kurulur; o dilde wav yoksa motor sessiz gecer.
$sesSayi = 0; $sesBas = $yeniKayit.Count
$sesAd = New-Object 'System.Collections.Generic.SortedSet[string]' ([StringComparer]::Ordinal)
$sesKok = @((Join-Path $PSScriptRoot 'ses')); $ust = $PSScriptRoot
foreach ($n in 1, 2) {
    $ust = [System.IO.Path]::GetDirectoryName($ust); if (-not $ust) { break }
    $sesKok += [System.IO.Path]::Combine($ust, 'tools', 'ses-motoru', 'cikti', 'ses')
}
foreach ($d in @('tr') + @(if ($gorevEn) { 'en' })) {
    foreach ($k in $sesKok) {
        $k = Join-Path $k $d; $sesOnce = $sesSayi
        if (-not [System.IO.Directory]::Exists($k)) { continue }
        foreach ($f in Get-ChildItem -LiteralPath $k -File) {
            if ($f.Name -cnotmatch '\ANW_[A-Za-z0-9_]+\.wav\z') { continue }       # uretim klasorunde baska dosya olabilir
            $bas = New-Object byte[] 12; $a = [System.IO.File]::Open($f.FullName, 'Open', 'Read', 'ReadWrite')
            try { $n = $a.Read($bas, 0, 12) } finally { $a.Dispose() }
            if ($n -lt 12 -or $f.Length -le 44 -or $latin1.GetString($bas, 0, 4) -cne 'RIFF' -or $latin1.GetString($bas, 8, 4) -cne 'WAVE') { Write-Warning "Bozuk ses atlandi: $($f.FullName)"; continue }
            Yeni "Data/Audio/Speech/NW/$d/$($f.Name)" $f.FullName
            [void]$sesAd.Add($f.Name.Substring(0, $f.Name.Length - 4)); $sesSayi++
        }
        if ($sesSayi -gt $sesOnce) { break }
    }
}
if ($sesAd.Count) {
    $y = 'Data/INI/SpeechReforged.ini'
    $olay = @($sesAd | ForEach-Object { "DialogEvent     $_`r`n   Filename =   NW\tr\$_.wav`r`n   Type     =   ui everyone`r`nEnd`r`n" }) -join "`r`n"
    if ($yeniKayit.ContainsKey($y)) { $once2 = $latin1.GetString($isler[$y]) }
    else { $once2 = "; $ISARET  paket.ps1 uretti; ozgun: *.nw-yedek`r`n" + (Taban $y $latin1) }
    Birlesik $y ($once2.TrimEnd() + "`r`n`r`n" + $olay) $latin1
} else { Write-Warning "Gorev sesi bulunamadi, gorevler sessiz oynanir (aranan: $($sesKok -join ' ; '))" }

if ($turkiyeKur) { $once += $yeniKayit.Count - $sesBas }

# ==== MOTOR DENETIMI: butun katmanlar ==============================================================
# Motor tanimadigi INI alaninda yuklemede durur. Kurulacak INI'ler bu alanlardan birini kullaniyor ve generals.exe
# onu tanimiyorsa kurulum burada biter; bu satira kadar hedefe hicbir sey yazilmadi, eski kurulum oldugu gibi kalir.
$exe = $latin1.GetString((Bayt 'generals.exe')); $eksik = @()
foreach ($alan in 'UnitModifier', 'ModifierGroup', 'ModifierLevel', 'RequiresUpgrade', 'SalvageLevel', 'NextLevelButton') {
    if ($exe.Contains($alan)) { continue }
    foreach ($y in @($yeniKayit.Keys)) {
        if ($y -cnotmatch '\AData/INI/.*\.ini\z') { continue }
        if ([regex]::IsMatch($latin1.GetString($isler[$y]), "(?m)^[ \t]*$alan[ \t]*=")) { $eksik += $alan; break }
    }
}
if ($eksik.Count) {
    throw ("Bu generals.exe bu paket icin eski; kurulum durdu, hicbir dosya degismedi. Once oyunu DERLE.bat ile yeniden derleyin, sonra paketi yeniden kurun. (Motorun tanimadigi alanlar: " + ($eksik -join ', ') + ")")
}

# ==== eski surumun artiklari, bildirim, yazma =====================================================
foreach ($k in @($kurulu.Values)) { if (-not $yeniKayit.ContainsKey($k.yol)) { Birak $k } }
$eskiKlasorler = @($klasorler)
foreach ($y in $yeniKayit.Keys) {
    $u = $y
    while ($u.Contains('/')) {
        $u = $u.Substring(0, $u.LastIndexOf('/'))
        if ([System.IO.Directory]::Exists((Tam $u))) { break }
        if (-not $klasorler.Contains($u)) { $klasorler.Add($u) }
    }
}
$tutulan = @($klasorler | Where-Object { $d = "$_/"; @($yeniKayit.Keys | Where-Object { $_.StartsWith($d, [StringComparison]::OrdinalIgnoreCase) }).Count })
[string[]]$tutulan = $tutulan; [array]::Sort($tutulan, [StringComparer]::Ordinal)
[string[]]$sirali = @($yeniKayit.Keys); [array]::Sort($sirali, [StringComparer]::Ordinal)
$icerik = [ordered]@{ bicim = 1; surum = $surum; turkiye = [bool]$turkiyeKur; unite = [bool]$uniteKur; yerli = [bool]$yerliKur; ordu = [bool]$orduKur; denge = [bool]$dengeKur; bilim = [bool]$Bilim; yayin = [bool]$Yayin; klasorler = $tutulan; dosyalar = @($sirali | ForEach-Object { $yeniKayit[$_] }) }
$isler[$BILDIRIM] = Kodla (($icerik | ConvertTo-Json -Depth 4) + "`r`n") $utf8 $BILDIRIM
Uygula $isler
KlasorleriTopla $eskiKlasorler

if ($eskiSurum -and $eskiSurum -cne $surum) { Write-Host "Surum   : $eskiSurum -> $surum" } else { Write-Host "Surum   : $surum" }
Write-Host ("Harita  : {0}, hikaye karesi {1}" -f $haritalar.Count, $kareSayi)
if ($Yayin) { Write-Host 'Yayin   : dagitim kurulumu; Turkiye takimi ve deneme katmanlari yok' }
if ($uniteKur) { Write-Host ("Radar   : radara gorunmezlik {0}" -f $(if ($radarli) { 'KURULDU' } else { 'kurulmadi (bu generals.exe tanimiyor; nw-radar.patch ile derlenmeli)' })) }
if ($turkiyeKur) {
    Write-Host ("Turkiye : {0} INI eki, {1} yeni dosya; ag denetim toplami degisir, odadaki herkeste ayni paket gerekir" -f $ekSayi, ($yeniKayit.Count - $once - $ekSayi))
}
if ($uniteKur) { Write-Host ("Unite   : {0} INI eki; kapatmak icin -UniteHaric. Odadaki herkeste ayni secim gerekir" -f $uniteEk) }
if ($uniteKur) { Write-Host ("v2      : {0}" -f ($v2Katman -join ', ')) }
if ($yerliKur) { Write-Host ("Yerli   : {0} INI eki; TB2, Kizilelma, Firtina, Kasirga; kapatmak icin -YerliHaric" -f $yerliEk) }
if ($orduKur) { Write-Host ("Ordu    : {0} INI eki; M60T, ATAK, Tayfun ve general gucleri; kapatmak icin -OrduHaric" -f $orduEk) }
if ($dengeKur) { Write-Host ("Denge   : {0}; kapatmak icin -DengeHaric. Odadaki herkeste ayni secim gerekir" -f ($dengeKatman -join ' + ')) }
if ($Bilim) { Write-Host ('Bilim   : gelistirme merkezi denemesi ACIK ({0}); odadaki herkeste ayni secim gerekir' -f $(if ($puanli) { 'bilim puaniyla' } else { 'krediyle' })) }
Write-Host ("Metin   : Turkce {0}, ortak {1} etiket" -f $tr.Sayi, $or.Sayi)
if ($yaziSayi) { Write-Host ("Yazi    : {0} Language.ini ({1})" -f $yaziSayi, $YAZI) }
if ($sesSayi) {
    Write-Host ("Ses     : {0} kayit, {1} satir" -f $sesSayi, $sesAd.Count)
    & (Join-Path $PSScriptRoot 'ses-dili.ps1') -Hedef $Hedef
}
Write-Host $(if ($yeniSatir) { 'Senaryo : Tek Oyuncu > NEW WORLD > gorev 1' } else { 'Senaryo : Tek Oyuncu > ABD > GENERALS / NW > gorev 1' })
Write-Host 'Dil     : Options > Gameplay > Language = Turkish'
