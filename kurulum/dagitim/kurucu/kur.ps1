#Requires -Version 5.1
<#
  NewWorld kurucusu. Oyuncu KUR.bat ve KALDIR.bat ile calistirir.
    kur.ps1 [-Kaynak <Reforged klasoru>] [-Hedef <kurulacak klasor>] [-Onar] [-Sessiz] [-FarkiKabulEt] [-KisayolYok]
    kur.ps1 -Kaldir -Hedef <kurulu klasor>
  Duzen: <Hedef>\oyun (oyun kopyasi), <Hedef>\veri (ayar ve kayitlar), <Hedef>\araclar, OYNA.bat, KALDIR.bat
  Ozgun oyun yalniz okunur. Yalniz .big dosyalari sabit baglanir; onlara hicbir zaman yazilmaz, gerisi gercek kopyadir.
  Var olan bir ada asla yerinde yazilmaz: yeni dosya yanina yazilir, eski ad silinir, yenisi tasinir.
  Cikis: 0 tamam, 1 hata, 2 Reforged eksik ya da baska surum, 3 oyun bulunamadi, 4 yer yok, 5 vazgecildi
#>
param(
    [string]$Kaynak,
    [string]$Hedef,
    [switch]$Kaldir,
    [switch]$Onar,
    [switch]$Sessiz,
    [switch]$FarkiKabulEt,
    [switch]$KisayolYok
)
$ErrorActionPreference = 'Stop'
$AD       = 'ZeroHour-NewWorld'
$KISAYOL  = 'Zero Hour NewWorld.lnk'
$BILDIRIM = 'newworld-kurulum.json'
$TAMAM    = 'kurulum-tamam.txt'
$GUNLUK   = 'kurulum-gunlugu.txt'
$YOKSAY   = [StringComparison]::OrdinalIgnoreCase
$utf8     = New-Object System.Text.UTF8Encoding($false)
$bolu     = [string][System.IO.Path]::DirectorySeparatorChar
$windowsMu = $bolu -ceq '\'
$script:cikis = 1

# ==== konusma =====================================================================================
function Soyle([string]$tr, [string]$en, [string]$renk = 'Gray') {
    Write-Host $tr -ForegroundColor $renk
    if ($en) { Write-Host "  $en" -ForegroundColor DarkGray }
}
function Dur([int]$kod, [string]$tr, [string]$en) {
    Write-Host ''
    Write-Host $tr -ForegroundColor Yellow
    Write-Host ''
    Write-Host $en -ForegroundColor Yellow
    $script:cikis = $kod
    throw 'NW-DUR'
}
function Sor([string]$soru, [string]$varsayilan) {
    if ($Sessiz) { return $varsayilan }
    $c = [string](Read-Host $soru)
    if ($c.Trim()) { return $c.Trim() } else { return $varsayilan }
}
function KlasorSec([string]$baslik) {
    if ($Sessiz) { return $null }
    try {
        Add-Type -AssemblyName System.Windows.Forms
        $p = New-Object System.Windows.Forms.FolderBrowserDialog
        $p.Description = $baslik; $p.ShowNewFolderButton = $true
        $o = New-Object System.Windows.Forms.Form; $o.TopMost = $true          # pencere konsolun arkasinda kalmasin
        if ($p.ShowDialog($o) -eq [System.Windows.Forms.DialogResult]::OK) { return $p.SelectedPath }
        return $null
    } catch { return (Sor "$baslik`n> " '') }
}
function Boyut([double]$b) { if ($b -ge 1GB) { '{0:0.0} GB' -f ($b / 1GB) } else { '{0:0} MB' -f [Math]::Ceiling($b / 1MB) } }

# ==== dosya islemleri =============================================================================
function Yol([string]$kok, [string]$goreli) { [System.IO.Path]::Combine($kok, $goreli.Replace('/', $bolu)) }
function Goreli([string]$kok, [string]$tam) { $tam.Substring($kok.Length + 1).Replace('\', '/') }
function Kume { return ,(New-Object 'System.Collections.Generic.HashSet[string]' ([StringComparer]::OrdinalIgnoreCase)) }
function Duzle([string]$p) {
    $t = [System.IO.Path]::GetFullPath($p)
    $k = [System.IO.Path]::GetPathRoot($t)
    if ($t.Length -gt $k.Length) { $t = $t.TrimEnd('\', '/') }
    return $t
}
function Ozet([string]$p) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    $a = New-Object System.IO.FileStream($p, 'Open', 'Read', 'ReadWrite', 1048576)
    try { [System.BitConverter]::ToString($sha.ComputeHash($a)).Replace('-', '').ToLowerInvariant() } finally { $a.Dispose(); $sha.Dispose() }
}
function BaglantiMi([string]$p) {
    $n = [int](New-Object System.IO.FileInfo($p)).Attributes            # yoksa -1
    return ($n -ne -1 -and ($n -band [int][System.IO.FileAttributes]::ReparsePoint))
}
function IcindeMi([string]$p, [string]$kok) { ($p.TrimEnd('\', '/') + $bolu).StartsWith($kok.TrimEnd('\', '/') + $bolu, $YOKSAY) }
# Sabit bagli dosyada yalniz bu ad gider. "Salt okunur" isareti iki adda ortaktir: silmek icin kaldirilirsa ozgune geri konur.
function Sil([string]$t, [string]$ozgun) {
    if (-not [System.IO.File]::Exists($t)) { return }
    $o = [System.IO.File]::GetAttributes($t)
    $salt = [bool]($o -band [System.IO.FileAttributes]::ReadOnly)
    if ($salt) { [System.IO.File]::SetAttributes($t, ($o -band (-bnot [System.IO.FileAttributes]::ReadOnly))) }
    try { [System.IO.File]::Delete($t) }
    finally { if ($salt -and $ozgun -and [System.IO.File]::Exists($ozgun)) { [System.IO.File]::SetAttributes($ozgun, $o) } }
}
function KlasorAc([string]$t) { [void][System.IO.Directory]::CreateDirectory([System.IO.Path]::GetDirectoryName($t)) }
function Kopyala([string]$k, [string]$t) {
    KlasorAc $t; $g = "$t.nw-gecici"; Sil $g
    [System.IO.File]::Copy($k, $g)
    [System.IO.File]::SetAttributes($g, [System.IO.FileAttributes]::Normal)
    if ((New-Object System.IO.FileInfo($g)).Length -ne (New-Object System.IO.FileInfo($k)).Length) { throw "Kopya eksik / incomplete copy: $t" }
    Sil $t; [System.IO.File]::Move($g, $t)
}
function MetinYaz([string]$t, [string]$metin) {
    KlasorAc $t; $g = "$t.nw-gecici"; Sil $g
    [System.IO.File]::WriteAllText($g, $metin, $utf8)
    Sil $t; [System.IO.File]::Move($g, $t)
}
function Bagla([string]$k, [string]$t) {
    KlasorAc $t; Sil $t
    [void](New-Item -ItemType HardLink -Path $t -Value $k)
    $f = New-Object System.IO.FileInfo($t)
    if (-not $f.Exists -or $f.Length -ne (New-Object System.IO.FileInfo($k)).Length) { throw "Baglanamadi / link failed: $t" }
}
function BagOlurMu([string]$k, [string]$klasor) {
    $t = Join-Path $klasor '.nw-bag-denemesi'
    try { Bagla $k $t; return $true } catch { return $false } finally { try { Sil $t $k } catch { } }
}
function BosKlasorleriSil([string]$kok) {
    if (-not [System.IO.Directory]::Exists($kok) -or (BaglantiMi $kok)) { return }
    foreach ($d in [System.IO.Directory]::GetDirectories($kok)) { BosKlasorleriSil $d }
    if ([System.IO.Directory]::GetFileSystemEntries($kok).Length -eq 0) { [System.IO.Directory]::Delete($kok) }
}
# Bildirimdeki yollar hedefin disina cikamaz
function YolDenetle([string]$y) {
    if (-not $y -or $y -match '[:\\]' -or $y.StartsWith('/', [StringComparison]::Ordinal) -or $y -match '(^|/)\.\.?(/|$)') { throw "Kurulum bildiriminde beklenmedik yol: $y" }
}
function IcBaglantiDenetle([string]$d) {
    if (BaglantiMi $d) { Dur 1 "Klasör bir bağlantı (junction); güvenlik için durduruldu: $d" "The folder is a junction; stopped to be safe: $d" }
    if (-not [System.IO.Directory]::Exists($d)) { return }
    foreach ($k in [System.IO.Directory]::GetDirectories($d)) { IcBaglantiDenetle $k }
}
function OyunAcikMi {
    if (@(Get-Process -Name 'generals' -ErrorAction SilentlyContinue).Count) {
        Dur 1 'Zero Hour açık. Oyunu kapatıp yeniden deneyin.' 'Zero Hour is running. Close it and try again.'
    }
}

# ==== kurulu kopyanin dosyalari ===================================================================
function BildirimOku([string]$kok) {
    $p = Join-Path $kok $BILDIRIM
    if (-not [System.IO.File]::Exists($p)) { return $null }
    $j = [System.IO.File]::ReadAllText($p, $utf8) | ConvertFrom-Json
    if ($j.bicim -ne 1) { throw "Kurulum bildirimi daha yeni bir surumden: $p" }
    foreach ($d in @($j.dosyalar)) { YolDenetle ([string]$d.yol) }
    return $j
}
# <Hedef>\oyun icinde bizim olan her yol -> baglanan ozgun dosya ('' = gercek kopya)
function Bizimkiler([string]$oyun, $bildirim) {
    $s = [System.Collections.Generic.Dictionary[string, string]]::new([StringComparer]::OrdinalIgnoreCase)
    if ($bildirim) { foreach ($d in @($bildirim.dosyalar)) { $s[[string]$d.yol] = [string]$d.bag } }
    $ek = @()
    $p = Join-Path $oyun 'nw-paket.json'
    if ([System.IO.File]::Exists($p)) { $ek += @(([System.IO.File]::ReadAllText($p, $utf8) | ConvertFrom-Json).dosyalar | ForEach-Object { [string]$_.yol }) }
    foreach ($g in 'nw-paket.islem', 'nw-paket.biten') {                 # yarida kalmis paket kurulumunun gunlugu
        $p = Join-Path $oyun $g
        if ([System.IO.File]::Exists($p)) { foreach ($x in [System.IO.File]::ReadAllLines($p, $utf8)) { if ($x -cmatch '^[VY] (.+)$') { $ek += $Matches[1] } } }
        $ek += $g
    }
    foreach ($y in $ek) { YolDenetle $y; if (-not $s.ContainsKey($y)) { $s[$y] = '' } }
    foreach ($y in @($s.Keys)) { foreach ($u in '.nw-yedek', '.nw-gecici', '.nw-geri', '.nw-degisik') { $s["$y$u"] = '' } }
    foreach ($y in 'nw-paket.json', 'dx11shaders.cache', '.nw-bag-denemesi') { $s[$y] = '' }
    return ,$s
}

# ==== kisayol =====================================================================================
function KisayolYolu { [System.IO.Path]::Combine([Environment]::GetFolderPath('DesktopDirectory'), $KISAYOL) }
function KisayolBizimMi($kabuk, [string]$lnk, [string]$kok) {
    $h = [string]$kabuk.CreateShortcut($lnk).TargetPath
    return ($h -and (IcindeMi $h $kok))
}
function KisayolKur([string]$kok) {
    if ($KisayolYok -or -not $windowsMu) { return }
    try {
        $lnk = KisayolYolu; $k = New-Object -ComObject WScript.Shell
        if ([System.IO.File]::Exists($lnk) -and -not (KisayolBizimMi $k $lnk $kok) -and [System.IO.File]::Exists([string]$k.CreateShortcut($lnk).TargetPath)) {
            Soyle "Masaüstünde aynı adlı başka bir kısayol var, değiştirilmedi. Oyunu buradan açın: $(Join-Path $kok 'OYNA.bat')" 'Another shortcut with this name exists and was left alone.' 'Yellow'
            return
        }
        $s = $k.CreateShortcut($lnk)
        $s.TargetPath = Join-Path $kok 'OYNA.bat'; $s.WorkingDirectory = $kok
        $s.IconLocation = [System.IO.Path]::Combine($kok, 'oyun', 'generals.exe') + ',0'
        $s.Save()
    } catch { Soyle "Kısayol oluşturulamadı. Oyunu buradan açın: $(Join-Path $kok 'OYNA.bat')" 'Could not create the shortcut; start OYNA.bat instead.' 'Yellow' }
}
function KisayolSil([string]$kok) {
    if (-not $windowsMu) { return }
    try {
        $lnk = KisayolYolu
        if ([System.IO.File]::Exists($lnk) -and (KisayolBizimMi (New-Object -ComObject WScript.Shell) $lnk $kok)) { [System.IO.File]::Delete($lnk) }
    } catch { Soyle 'Masaüstü kısayolu silinemedi; elle silebilirsiniz.' 'Could not remove the desktop shortcut.' 'Yellow' }
}

# ==== son kurulumun yeri ==========================================================================
function YerelVeri { if ($env:LOCALAPPDATA) { $env:LOCALAPPDATA } else { [Environment]::GetFolderPath('LocalApplicationData') } }
function IzDosyasi { [System.IO.Path]::Combine((YerelVeri), 'ZeroHourNewWorld', 'kurulum-yeri.txt') }
function IzOku {
    $p = IzDosyasi
    if (-not [System.IO.File]::Exists($p)) { return $null }
    $y = [System.IO.File]::ReadAllText($p, $utf8).Trim()
    if ($y -and [System.IO.File]::Exists((Join-Path $y $BILDIRIM))) { return $y }
    return $null
}

# ==== KALDIRMA ====================================================================================
function Kaldirma {
    if (-not $Hedef) { $script:Hedef = IzOku }
    if (-not $Hedef) { Dur 3 'Kurulu bir NewWorld bulunamadı.' 'No NewWorld installation was found.' }
    $kok = Duzle $Hedef; $oyun = Join-Path $kok 'oyun'
    $b = BildirimOku $kok
    if (-not $b) { Dur 3 "Bu klasörü NewWorld kurucusu kurmamış; hiçbir şey silinmedi: $kok" "This folder was not created by the NewWorld installer; nothing was deleted: $kok" }
    OyunAcikMi
    IcBaglantiDenetle $oyun; IcBaglantiDenetle (Join-Path $kok 'araclar')
    Soyle "NewWorld kaldırılacak: $kok" 'NewWorld will be removed. Your original game is not touched.' 'White'
    if ((Sor 'Devam edilsin mi? / Continue? [E/h]' 'e') -notmatch '^(e|y)') { Dur 5 'Vazgeçildi, hiçbir şey silinmedi.' 'Cancelled, nothing was deleted.' }

    $s = Bizimkiler $oyun $b
    Sil (Join-Path $kok $TAMAM)
    foreach ($y in @($s.Keys)) { Sil (Yol $oyun $y) $s[$y] }
    BosKlasorleriSil $oyun
    foreach ($y in @($b.kokDosyalari)) { YolDenetle ([string]$y); if ([string]$y -cne 'KALDIR.bat') { Sil (Yol $kok $y) } }
    BosKlasorleriSil (Join-Path $kok 'araclar')
    KisayolSil $kok
    $iz = IzDosyasi
    if ([System.IO.File]::Exists($iz) -and [System.IO.File]::ReadAllText($iz, $utf8).Trim() -eq $kok) { [System.IO.File]::Delete($iz); BosKlasorleriSil ([System.IO.Path]::GetDirectoryName($iz)) }
    Sil (Join-Path $kok $GUNLUK)
    Sil (Join-Path $kok $BILDIRIM)
    # calisan KALDIR.bat kendini son satirinda siler

    Soyle 'NewWorld kaldırıldı. Özgün oyununuz olduğu gibi duruyor.' 'NewWorld was removed. Your original game is unchanged.' 'Green'
    $veri = Join-Path $kok 'veri'
    if ([System.IO.Directory]::Exists($veri)) { Soyle "Kayıtlarınız ve ayarlarınız duruyor; istemiyorsanız elle silin: $veri" 'Your saves and settings were kept; delete that folder yourself if you do not want them.' }
    if ([System.IO.Directory]::Exists($oyun)) { Soyle "Kurucunun koymadığı dosyalar bırakıldı: $oyun" 'Files the installer did not create were left there.' 'Yellow' }
}

# ==== OYUNU BULMA =================================================================================
function KayitOku([string]$anahtar, [string]$ad) {
    try { return [string](Get-ItemProperty -LiteralPath $anahtar -Name $ad -ErrorAction Stop).$ad } catch { return '' }
}
# libraryfolders.vdf: "path"  "D:\\Oyun"  (eski bicim: "1"  "D:\\Oyun")
function VdfYollari([string]$metin) {
    foreach ($m in [regex]::Matches($metin, '(?m)^\s*"(?:path|\d+)"\s+"((?:[^"\\]|\\.)+)"')) {
        $y = [regex]::Replace($m.Groups[1].Value, '\\(.)', '$1')
        if ($y -match '^([A-Za-z]:|\\\\|/)') { $y }
    }
}
function SteamAdaylari([string[]]$kokler) {
    $kut = Kume
    foreach ($s in $kokler) {
        if (-not $s) { continue }
        $s = $s.Replace('/', $bolu)
        [void]$kut.Add($s)
        foreach ($v in @([System.IO.Path]::Combine($s, 'steamapps', 'libraryfolders.vdf'), [System.IO.Path]::Combine($s, 'config', 'libraryfolders.vdf'))) {
            if ([System.IO.File]::Exists($v)) { foreach ($y in @(VdfYollari ([System.IO.File]::ReadAllText($v, $utf8)))) { [void]$kut.Add($y) } }
        }
    }
    foreach ($k in $kut) {
        $o = [System.IO.Path]::Combine($k, 'steamapps', 'common')
        if ([System.IO.Directory]::Exists($o)) { foreach ($d in [System.IO.Directory]::GetDirectories($o)) { if ([System.IO.Path]::GetFileName($d) -match 'Zero.?Hour|Generals') { $d } } }
    }
}
# Resmi baslaticinin ayar dosyalari (Electron). Bicimi belgelenmemis: icindeki var olan klasor yollari aday sayilir
function JsonYollari([string]$metin) {
    foreach ($m in [regex]::Matches($metin, '"((?:[A-Za-z]:(?:\\\\|/)|/)(?:[^"\\]|\\.)+)"')) {
        $y = $null; try { $y = [string]("{`"y`":$($m.Value)}" | ConvertFrom-Json).y } catch { continue }
        if ($y -match '\.exe$') { $y = [System.IO.Path]::GetDirectoryName($y) }
        $y
    }
}
function BaslaticiAdaylari([string]$uygulamaVerisi) {
    if (-not $uygulamaVerisi -or -not [System.IO.Directory]::Exists($uygulamaVerisi)) { return }
    foreach ($d in [System.IO.Directory]::GetDirectories($uygulamaVerisi)) {
        if ([System.IO.Path]::GetFileName($d) -notmatch 'zhreforged|zero.?hour.?reforged') { continue }
        foreach ($f in [System.IO.Directory]::GetFiles($d, '*.json')) {
            if ((New-Object System.IO.FileInfo($f)).Length -gt 1MB) { continue }
            try { JsonYollari ([System.IO.File]::ReadAllText($f, $utf8)) } catch { }
        }
    }
}
function KayitAdaylari {
    if (-not $windowsMu) { return }
    foreach ($h in 'HKCU:\SOFTWARE', 'HKLM:\SOFTWARE', 'HKLM:\SOFTWARE\WOW6432Node') {
        KayitOku "$h\Electronic Arts\EA Games\Command and Conquer Generals Zero Hour" 'InstallPath'
        KayitOku "$h\EA Games\Command and Conquer Generals Zero Hour" 'Install Dir'
        foreach ($k in @(Get-ChildItem -Path "$h\Microsoft\Windows\CurrentVersion\Uninstall" -ErrorAction SilentlyContinue)) {
            try { if ([string]$k.GetValue('DisplayName') -match 'Generals|Zero Hour') { [string]$k.GetValue('InstallLocation') } } catch { }
        }
    }
}
function Adaylar {
    $steam = @()
    if ($windowsMu) {
        $steam = @((KayitOku 'HKCU:\SOFTWARE\Valve\Steam' 'SteamPath'), (KayitOku 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam' 'InstallPath'), (KayitOku 'HKLM:\SOFTWARE\Valve\Steam' 'InstallPath'))
        if (${env:ProgramFiles(x86)}) { $steam += Join-Path ${env:ProgramFiles(x86)} 'Steam' }
    }
    $ham = @(BaslaticiAdaylari $env:APPDATA) + @(SteamAdaylari $steam) + @(KayitAdaylari)
    $gorulen = Kume
    foreach ($y in $ham) {
        if (-not $y) { continue }
        try { $y = Duzle $y.Trim('"') } catch { continue }
        if (-not [System.IO.Directory]::Exists($y)) { continue }
        # EA App iki oyunu tek klasorun altina koyar
        foreach ($d in @($y) + @(try { [System.IO.Directory]::GetDirectories($y) | Where-Object { [System.IO.Path]::GetFileName($_) -match 'Zero.?Hour' } } catch { })) {
            if ($gorulen.Add($d)) { $d }
        }
    }
}
# 0 oyun degil, 1 Zero Hour var Reforged yok, 2 baska Reforged surumu, 3 aranan surum
function Derece([string]$d) {
    if (-not [System.IO.File]::Exists((Join-Path $d 'INIZH.big'))) { return 0 }
    if ([System.IO.File]::Exists((Join-Path $d 'nw-paket.json'))) { return 0 }          # NewWorld kopyasi kaynak olamaz
    $e = Join-Path $d 'generals.exe'
    if (-not [System.IO.File]::Exists($e) -or -not [System.IO.File]::Exists((Yol $d 'Data/INI/CampaignReforged.ini'))) { return 1 }
    if ((Ozet $e) -ceq $Paket.resmiExe) { return 3 }
    return 2
}
function GeneralsKlasoru([string]$d) {
    if ([System.IO.File]::Exists((Join-Path $d 'Textures.big'))) { return $d }
    $ust = [System.IO.Path]::GetDirectoryName($d); $a = @((Join-Path $d 'ZH_Generals'))
    if ($windowsMu) {
        foreach ($h in 'HKCU:\SOFTWARE', 'HKLM:\SOFTWARE', 'HKLM:\SOFTWARE\WOW6432Node') {
            $y = KayitOku "$h\Electronic Arts\EA Games\Generals" 'InstallPath'
            if ($y) { $a += $y; $a += Join-Path $y 'Command & Conquer(tm) Generals' }
        }
    }
    foreach ($n in 'Command & Conquer Generals', 'Command & Conquer(tm) Generals', 'Command and Conquer Generals') { $a += Join-Path $ust $n }
    foreach ($y in $a) { if ([System.IO.File]::Exists((Join-Path $y 'Textures.big'))) { return (Duzle $y) } }
    return $null
}

# ==== HEDEF =======================================================================================
# Uygunsa $null, degilse @(tr, en)
function HedefSorunu([string]$h, [string]$kaynak) {
    if ($h.Length -gt 120) { return @('Klasör yolu çok uzun; daha kısa bir yer seçin.', 'The folder path is too long; choose a shorter one.') }
    if ($h -match '(^|[\\/])steamapps([\\/]|$)') { return @('Steam klasörünün içine kurulmaz; başka bir yer seçin.', 'NewWorld is not installed inside the Steam folder; choose another place.') }
    foreach ($k in $env:ProgramFiles, ${env:ProgramFiles(x86)}, $env:ProgramW6432, $env:SystemRoot) {
        if ($k -and (IcindeMi $h $k)) { return @('Program Files ve Windows klasörlerine kurulmaz (yönetici izni ister); başka bir yer seçin.', 'Program Files and Windows folders need administrator rights; choose another place.') }
    }
    if ((IcindeMi $h $kaynak) -or (IcindeMi $kaynak $h)) { return @('Özgün oyunun içine ya da onu içeren klasöre kurulmaz.', 'Choose a folder outside the original game.') }
    # oyun yollari Windows'un ANSI kod sayfasiyla okur
    $ansi = [System.Text.Encoding]::Default
    if ($ansi.GetString($ansi.GetBytes($h)) -cne $h) { return @('Yolda bu Windows dilinde oyunun okuyamayacağı harfler var; başka bir yer seçin.', 'The path has letters the game cannot read under this Windows language; choose another place.') }
    if (BaglantiMi $h) { return @('Bu klasör bir bağlantı (junction); gerçek bir klasör seçin.', 'This folder is a junction; choose a real folder.') }
    $u = $h
    while ($u) {
        if ([System.IO.Directory]::Exists($u) -and (BaglantiMi $u)) {
            foreach ($t in @((Get-Item -LiteralPath $u -Force).Target)) { if ("$t" -match '(^|[\\/])steamapps([\\/]|$)') { return @('Bu yol Steam klasörüne bağlanıyor; başka bir yer seçin.', 'This path leads into the Steam folder; choose another place.') } }
        }
        $u = [System.IO.Path]::GetDirectoryName($u)
    }
    if ([System.IO.File]::Exists($h)) { return @('Bu adda bir dosya var.', 'A file with this name exists.') }
    if ([System.IO.Directory]::Exists($h) -and -not [System.IO.File]::Exists((Join-Path $h $BILDIRIM))) {
        if (@([System.IO.Directory]::GetFileSystemEntries($h) | Where-Object { [System.IO.Path]::GetFileName($_) -ine 'veri' }).Count) { return @('Klasör boş değil ve NewWorld kurulumu değil.', 'The folder is not empty and is not a NewWorld installation.') }
    }
    # yazma denemesi; actigi klasorleri geri alir
    $acilan = @(); $u = $h
    while ($u -and -not [System.IO.Directory]::Exists($u)) { $acilan += $u; $u = [System.IO.Path]::GetDirectoryName($u) }
    $olur = $false
    try {
        [void][System.IO.Directory]::CreateDirectory($h)
        $d = Join-Path $h '.nw-yazma-denemesi'; [System.IO.File]::WriteAllText($d, 'x'); [System.IO.File]::Delete($d); $olur = $true
    } catch { }
    foreach ($y in $acilan) { try { [System.IO.Directory]::Delete($y) } catch { } }
    if (-not $olur) { return @('Bu klasöre yazılamıyor; başka bir yer seçin.', 'This folder is not writable; choose another place.') }
    return $null
}
# Once oyunun yani, sonra ayni surucude yazilabilir bir yer (sabit bag icin), en son kullanici klasoru
function HedefOner([string]$kaynak) {
    $a = @()
    $m = [regex]::Match($kaynak, '^(.*?)[\\/]steamapps[\\/]common[\\/]', 'IgnoreCase')
    if ($m.Success) { $u = [System.IO.Path]::GetDirectoryName($m.Groups[1].Value) } else { $u = [System.IO.Path]::GetDirectoryName($kaynak) }
    if ($u) { $a += Join-Path $u $AD }
    $yerel = Join-Path (YerelVeri) $AD; $kok = [System.IO.Path]::GetPathRoot($kaynak)
    if ([System.IO.Path]::GetPathRoot($yerel) -eq $kok) { $a += $yerel }
    $a += Join-Path $kok $AD
    $a += $yerel
    foreach ($h in $a) { if (-not (HedefSorunu $h $kaynak)) { return $h } }
    return $yerel
}

# ==== KURMA =======================================================================================
function PaketDenetle {
    foreach ($d in @($Paket.dosyalar)) {
        $t = Yol $PSScriptRoot ([string]$d.yol)
        if ([System.IO.File]::Exists($t) -and (Ozet $t) -ceq $d.sha256) { continue }
        if ([string]$d.yol -ceq 'motor/generals.exe') {
            Dur 1 'Paketteki generals.exe yok ya da değişmiş. Virüs programınız imzasız olduğu için ayırmış olabilir. Zip dosyasını yeniden açın; yine olmazsa virüs programının kayıtlarına bakın.' 'generals.exe is missing or changed in this package. Your antivirus may have quarantined it because it is unsigned. Extract the zip again, then check the antivirus log.'
        }
        Dur 1 "Paket eksik ya da bozuk: $($d.yol). Zip dosyasını boş bir klasöre yeniden, bütünüyle çıkarın." "The package is incomplete or damaged: $($d.yol). Extract the whole zip again into an empty folder."
    }
}
function ReforgedAnlat([int]$derece, [string]$nerede) {
    $v = $Paket.taban
    if ($derece -eq 1) {
        Dur 2 @"
Zero Hour bulundu ama Reforged kurulu değil: $nerede
  1. https://zerohour.gg adresinden resmi Reforged başlatıcısını indirin.
  2. Başlatıcıda oyunu kurun (Install) ve bitmesini bekleyin.
  3. KUR.bat'ı yeniden çalıştırın.
"@ @"
Zero Hour was found, but Reforged is not installed: $nerede
  1. Download the official Reforged launcher from https://zerohour.gg
  2. Press Install in the launcher and wait until it finishes.
  3. Run KUR.bat again.
"@
    }
    Dur 2 @"
Kurulu Reforged, bu paketin istediği $v sürümü değil: $nerede
  - Reforged eskiyse: resmi başlatıcıyı açın, güncelleyin, KUR.bat'ı yeniden çalıştırın.
  - Reforged daha yeniyse: NewWorld'ün o sürüme uygun yeni paketini indirin.
"@ @"
The installed Reforged is not $v, which this package needs: $nerede
  - If yours is older: open the official launcher, update, then run KUR.bat again.
  - If yours is newer: download the NewWorld package made for that version.
"@
}
function KaynakBul {
    if ($Kaynak) {
        $d = Duzle $Kaynak; $n = Derece $d
        if ($n -eq 0) { Dur 3 "Bu klasörde Zero Hour yok: $d" "No Zero Hour in this folder: $d" }
        return @($d, $n)
    }
    Soyle 'Oyun aranıyor...' 'Looking for the game...'
    $en = $null; $enN = 0
    foreach ($d in @(Adaylar)) { $n = Derece $d; if ($n -gt $enN) { $en = $d; $enN = $n }; if ($n -eq 3) { break } }
    while (-not $en) {
        Soyle 'Zero Hour kendiliğinden bulunamadı. Açılan pencerede Reforged kurulu oyun klasörünü seçin (içinde generals.exe ve INIZH.big olur).' 'Zero Hour was not found automatically. Pick the Reforged game folder in the window (it holds generals.exe and INIZH.big).' 'White'
        $d = KlasorSec 'Zero Hour (Reforged): generals.exe + INIZH.big'
        if (-not $d) { Dur 3 'Oyun klasörü seçilmedi. Zero Hour ve Reforged kuruluysa KUR.bat''ı yeniden çalıştırıp klasörü seçin.' 'No game folder was chosen. If Zero Hour and Reforged are installed, run KUR.bat again and pick the folder.' }
        $d = Duzle $d; $n = Derece $d
        if ($n) { $en = $d; $enN = $n } else { Soyle "Burada Zero Hour yok: $d" 'No Zero Hour there.' 'Yellow' }
    }
    return @($en, $enN)
}
# Resmi kurulumun gevsek dosyalari: hepsi olmali ve yayimlandigi gibi olmali
function KaynakDenetle([string]$k, [bool]$ayniSurum) {
    Soyle 'Reforged dosyaları denetleniyor...' 'Checking the Reforged files...'
    $eksik = @(); $farkli = @()
    if (-not $Paket.tamVeri) {
        foreach ($d in @($Paket.gevsek)) {
            $t = Yol $k ([string]$d.yol)
            if (-not [System.IO.File]::Exists($t)) { if ($d.gerekli) { $eksik += [string]$d.yol }; continue }
            if ((Ozet $t) -cne $d.sha256) { $farkli += [string]$d.yol }
        }
    } else { foreach ($d in @($Paket.gevsek)) { if ($d.yol -match '\.dll$' -and $d.gerekli -and -not [System.IO.File]::Exists((Yol $k $d.yol))) { $eksik += [string]$d.yol } } }
    # baska surumde (yalniz tamVeri) arsiv adi ve boyu degisebilir
    if (-not $ayniSurum -and -not [System.IO.Directory]::GetFiles($k, 'Reforged*.big').Length) { $eksik += 'Reforged*.big' }
    foreach ($d in $(if ($ayniSurum) { @($Paket.arsiv) })) {
        $f = New-Object System.IO.FileInfo((Yol $k ([string]$d.yol)))
        if (-not $f.Exists) { $eksik += [string]$d.yol } elseif ($f.Length -ne [long]$d.boy) { $farkli += [string]$d.yol }
    }
    if ($eksik.Count) {
        $l = ($eksik | Select-Object -First 10) -join ', '
        Dur 2 "Reforged kurulumunda $($eksik.Count) dosya eksik: $l`nResmi başlatıcıyı açıp kurulumu tamamlayın (Install), sonra KUR.bat'ı yeniden çalıştırın." "$($eksik.Count) Reforged files are missing: $l`nOpen the official launcher, let it finish the install, then run KUR.bat again."
    }
    if ($farkli.Count) {
        Soyle "Reforged'ın $($farkli.Count) dosyası değiştirilmiş: $(($farkli | Select-Object -First 10) -join ', ')" "$($farkli.Count) Reforged files were modified. Other players' copies will differ from yours." 'Yellow'
        if (-not $FarkiKabulEt -and (Sor 'Önerilen: başlatıcıyla onarın. Yine de kurulsun mu? / Install anyway? [e/H]' 'h') -notmatch '^(e|y)') {
            Dur 2 "Durduruldu. Resmi başlatıcıyı açıp kurulumu onarın (Install), sonra KUR.bat'ı yeniden çalıştırın." 'Stopped. Repair the install with the official launcher, then run KUR.bat again.'
        }
    }
}
function PlanKur([string]$k, [string]$gen) {
    $plan = New-Object System.Collections.Generic.List[object]; $var = Kume
    $ekle = { param($yol, $kay, $tur) if ($var.Add($yol)) { $plan.Add([pscustomobject]@{ yol = $yol; kaynak = $kay; boy = (New-Object System.IO.FileInfo($kay)).Length; tur = $tur; bag = '' }) } }
    $motor = Kume; foreach ($d in @($Paket.dosyalar)) { if ($d.yol -clike 'motor/*') { [void]$motor.Add($d.yol.Substring(6)) } }
    foreach ($d in @($Paket.gevsek)) {
        $y = [string]$d.yol; $t = Yol $k $y
        if ($motor.Contains($y) -or -not [System.IO.File]::Exists($t)) { continue }
        if ($Paket.tamVeri -and $y -notmatch '\.dll$' -and (Ozet $t) -cne $d.sha256) { continue }      # paketin tasimadigi dosya yalniz bilinen haliyle alinir
        & $ekle $y $t 'gevsek'
    }
    $v = Yol $k 'Data'
    foreach ($f in @(Get-ChildItem -LiteralPath $v -Recurse -File -Filter '*.bik')) { if ($f.Extension -ieq '.bik') { & $ekle (Goreli $k $f.FullName) $f.FullName 'video' } }
    $tanidik = Kume; foreach ($d in @($Paket.arsiv) + @($Paket.oyunArsivi)) { [void]$tanidik.Add([string]$d.yol) }
    $yabanci = @()
    $yerler = @(, @($k, '')); if ($gen -ne $k) { $yerler += , @($gen, 'ZH_Generals/') }
    foreach ($c in $yerler) {
        foreach ($f in @(Get-ChildItem -LiteralPath $c[0] -File -Filter '*.big')) {
            if ($f.Extension -ine '.big') { continue }
            $y = $c[1] + $f.Name; & $ekle $y $f.FullName 'arsiv'
            if (-not $tanidik.Contains($y) -and $f.Name -notmatch '(English|German|French|Spanish|Italian|Korean|Chinese|Polish|Brazilian|Russian|Turkish)(ZH)?\.big$') { $yabanci += $y }
        }
    }
    if ($yabanci.Count) { Soyle "Tanınmayan arşivler de kopyaya girecek (başka bir mod olabilir; çok oyunculuda uyuşmazlık yapabilir): $($yabanci -join ', ')" 'Unknown archives will be included; they may belong to another mod and break multiplayer.' 'Yellow' }
    return ,$plan
}
function AyniMi($p, [string]$t) {
    $f = New-Object System.IO.FileInfo($t); $k = New-Object System.IO.FileInfo($p.kaynak)
    return ($f.Exists -and $f.Length -eq $k.Length -and [Math]::Abs(($f.LastWriteTimeUtc - $k.LastWriteTimeUtc).TotalSeconds) -le 2)
}
function Kurma {
    $script:Paket = [System.IO.File]::ReadAllText((Join-Path $PSScriptRoot 'paket.json'), $utf8) | ConvertFrom-Json
    Write-Host "NewWorld $($Paket.surum)  (Reforged $($Paket.taban))" -ForegroundColor White
    Soyle 'Özgün oyununuz değiştirilmez; yanına ayrı bir kopya kurulur.' 'Your original game is not changed; a separate copy is installed.'
    PaketDenetle
    OyunAcikMi
    $kaynak, $derece = KaynakBul
    if ($derece -eq 1 -or ($derece -eq 2 -and -not $Paket.tamVeri)) { ReforgedAnlat $derece $kaynak }
    if ($derece -eq 2) { Soyle "Reforged sürümü $($Paket.taban) değil; paket kendi oyun verisini kullanacak." 'Your Reforged is another version; this package brings its own game data.' 'Yellow' }
    KaynakDenetle $kaynak ($derece -eq 3)
    $gen = GeneralsKlasoru $kaynak
    if (-not $gen) { Dur 3 "İlk Generals oyununun arşivleri (Textures.big) bulunamadı. Zero Hour onlarsız çalışmaz: Generals'ı da kurun ya da .big dosyalarını oyun klasöründeki ZH_Generals klasörüne koyun." "The original Generals archives (Textures.big) were not found. Zero Hour needs them: install Generals too, or put its .big files into ZH_Generals inside the game folder." }
    $plan = PlanKur $kaynak $gen

    # --- nereye
    $eski = IzOku
    if ($Hedef) { $h = Duzle $Hedef } elseif ($eski) { $h = Duzle $eski } else { $h = HedefOner $kaynak }
    $elle = [bool]$Hedef
    while ($true) {
        $sorun = HedefSorunu $h $kaynak; $kod = 1
        if (-not $sorun) {
            $oyun = Join-Path $h 'oyun'
            IcBaglantiDenetle $oyun
            $acildi = -not [System.IO.Directory]::Exists($h)
            [void][System.IO.Directory]::CreateDirectory($h)
            $bagZ = BagOlurMu ([System.IO.Path]::Combine($kaynak, 'INIZH.big')) $h
            $bagG = $(if ($gen -eq $kaynak) { $bagZ } else { BagOlurMu (Join-Path $gen 'Textures.big') $h })
            $gerek = 300MB; $baglanan = 0
            foreach ($d in @($Paket.dosyalar)) { $gerek += 2 * [long]$d.boy }
            foreach ($d in $plan) {
                $d.bag = ''
                if ($d.tur -ceq 'arsiv' -and $(if ($d.yol -clike 'ZH_Generals/*' -and $gen -ne $kaynak) { $bagG } else { $bagZ })) { $d.bag = $d.kaynak; $baglanan += $d.boy }
                elseif ($d.tur -cne 'gevsek' -and -not $Onar -and (AyniMi $d (Yol $oyun $d.yol))) { }
                else { $gerek += $d.boy }
            }
            # yeniden kurarken silinecek gercek kopyalar yer acar
            $eskiler = Bizimkiler $oyun (BildirimOku $h); $kalacak = Kume
            foreach ($d in $plan) { if (-not $Onar -and $d.tur -cne 'gevsek') { [void]$kalacak.Add($d.yol) } }
            foreach ($y in $eskiler.Keys) { if (-not $eskiler[$y] -and -not $kalacak.Contains($y)) { $f = New-Object System.IO.FileInfo((Yol $oyun $y)); if ($f.Exists) { $gerek -= $f.Length } } }
            if ($gerek -lt 300MB) { $gerek = 300MB }
            $surucu = $null; try { $surucu = New-Object System.IO.DriveInfo($h) } catch { }
            $bos = $(if ($surucu) { $surucu.AvailableFreeSpace } else { [long]::MaxValue })
            if ($acildi) { try { [System.IO.Directory]::Delete($h) } catch { } }
            if ($bos -lt $gerek) {
                $kod = 4
                $sorun = @("Yer yetmiyor: $h`n  Gereken $(Boyut $gerek), boş $(Boyut $bos).", "Not enough space: $h`n  Needed $(Boyut $gerek), free $(Boyut $bos).")
                if (-not $bagZ) { $sorun[0] += "`n  Oyunla aynı sürücüde bir klasör seçerseniz çok daha az yer gerekir."; $sorun[1] += "`n  A folder on the same drive as the game needs far less space." }
            } elseif ($surucu -and $surucu.DriveFormat -match '^(FAT32|msdos|vfat)$' -and @($plan | Where-Object { -not $_.bag -and $_.boy -ge 4GB }).Count) {
                $kod = 4; $sorun = @('Bu sürücü FAT32; 4 GB üstü oyun dosyalarını tutamaz. NTFS bir sürücü seçin.', 'This drive is FAT32 and cannot hold files over 4 GB. Choose an NTFS drive.')
            }
        }
        if ($sorun) {
            if ($Sessiz) { Dur $kod $sorun[0] $sorun[1] }
            Soyle $sorun[0] $sorun[1] 'Yellow'; $c = 'k'
        } else {
            Write-Host ''
            Soyle "Kaynak oyun : $kaynak" 'original game (only read)' 'White'
            Soyle "Kurulacak yer: $h" $(if ([System.IO.File]::Exists((Join-Path $h $BILDIRIM))) { 'existing NewWorld copy: update / repair' } else { 'install folder' }) 'White'
            Soyle "Gereken yer : $(Boyut $gerek)$(if ($baglanan) { "  (ayrıca $(Boyut $baglanan) özgün oyunla ortak, yer kaplamaz)" })" $(if ($baglanan) { 'space needed; the large archives are shared with the original' } else { 'space needed; the archives are copied' }) 'White'
            $c = Sor '[Enter] kur / install    [K] başka klasör / other folder    [V] vazgeç / cancel' 'e'
        }
        if ($c -match '^v|^c') { Dur 5 'Vazgeçildi, hiçbir şey kurulmadı.' 'Cancelled, nothing was installed.' }
        if ($c -notmatch '^(k|o)$') { break }
        $s = KlasorSec 'NewWorld'
        if (-not $s) { Dur 5 'Klasör seçilmedi, hiçbir şey kurulmadı.' 'No folder chosen, nothing was installed.' }
        $h = Duzle $s
        if ([System.IO.Directory]::Exists($h) -and -not [System.IO.File]::Exists((Join-Path $h $BILDIRIM)) -and [System.IO.Directory]::GetFileSystemEntries($h).Length) { $h = Join-Path $h $AD }
    }

    # --- eski kurulum: arsiv ve videolar kalir, geri kalan her sey bastan yazilir (guncelleme = onarma)
    $b = BildirimOku $h
    $bizim = Bizimkiler $oyun $b
    [void][System.IO.Directory]::CreateDirectory($oyun)
    Sil (Join-Path $h $TAMAM)
    $kokDosya = @('OYNA.bat', 'KALDIR.bat', 'OKUBENI.txt', 'LICENSE.md', 'NOTICE.md', 'VARLIKLAR.md', 'KAYNAK.txt', 'araclar/kur.ps1', 'araclar/ses-dili.ps1')
    $motorD = @($Paket.dosyalar | Where-Object { $_.yol -clike 'motor/*' })
    $yeni = [System.Collections.Generic.Dictionary[string, string]]::new([StringComparer]::OrdinalIgnoreCase)
    foreach ($d in $plan) { $yeni[$d.yol] = $d.bag }
    foreach ($d in $motorD) { $yeni[$d.yol.Substring(6)] = '' }
    # bildirim once yazilir ve eskisini de kapsar: is yarida kalirsa kaldirma ve yeniden kurma yine her seyi bilir
    $yaz = {
        param([string]$durum, $liste)
        $j = [ordered]@{ bicim = 1; surum = $Paket.surum; taban = $Paket.taban; durum = $durum; kaynak = $kaynak; kokDosyalari = $kokDosya
            dosyalar = @($liste.Keys | Sort-Object | ForEach-Object { [ordered]@{ yol = $_; bag = $liste[$_] } }) }
        MetinYaz (Join-Path $h $BILDIRIM) ($j | ConvertTo-Json -Depth 4)
    }
    $hepsi = [System.Collections.Generic.Dictionary[string, string]]::new([StringComparer]::OrdinalIgnoreCase)
    if ($b) { foreach ($d in @($b.dosyalar)) { $hepsi[[string]$d.yol] = [string]$d.bag } }
    foreach ($y in $yeni.Keys) { $hepsi[$y] = $yeni[$y] }
    & $yaz 'yarim' $hepsi
    $iz = IzDosyasi; KlasorAc $iz; [System.IO.File]::WriteAllText($iz, $h, $utf8)

    $kalan = Kume
    foreach ($d in $plan) { if ($d.tur -cne 'gevsek' -and -not $Onar -and $bizim.ContainsKey($d.yol) -and $bizim[$d.yol] -ceq $d.bag -and (AyniMi $d (Yol $oyun $d.yol))) { [void]$kalan.Add($d.yol) } }
    foreach ($y in @($bizim.Keys)) { if (-not $kalan.Contains($y)) { Sil (Yol $oyun $y) $bizim[$y] } }
    BosKlasorleriSil $oyun; [void][System.IO.Directory]::CreateDirectory($oyun)

    # Oyuncunun kendi koydugu ayni adli dosya ezilmez, adi degisir
    $yer = { param([string]$y) $t = Yol $oyun $y; if ([System.IO.File]::Exists($t)) { $n = 0; do { $n++; $e = "$t.sizin$n" } while ([System.IO.File]::Exists($e)); [System.IO.File]::Move($t, $e) }; $t }
    Soyle 'Dosyalar yerleştiriliyor...' 'Placing files...'
    $i = 0
    foreach ($d in $plan) {
        $i++
        if ($kalan.Contains($d.yol)) { continue }
        $t = & $yer $d.yol
        if ($d.bag) { Bagla $d.kaynak $t }
        else { if ($d.boy -ge 100MB) { Write-Host "  $($d.yol)  $(Boyut $d.boy)  ($i/$($plan.Count))" -ForegroundColor DarkGray }; Kopyala $d.kaynak $t }
    }
    foreach ($d in $motorD) { Kopyala (Yol $PSScriptRoot $d.yol) (& $yer $d.yol.Substring(6)) }

    Soyle 'NewWorld paketi kuruluyor (birkaç dakika sürebilir)...' 'Installing the NewWorld pack (may take a few minutes)...'
    $betik = Yol $PSScriptRoot 'NW/paket.ps1'; $prm = @{ Hedef = $oyun }
    if ($Paket.yayin) { $prm['Yayin'] = $true }
    $gun = Join-Path $h $GUNLUK
    try { & $betik @prm 3>&1 6>&1 | ForEach-Object { "$_" } | Out-File -LiteralPath $gun -Encoding utf8 }
    catch {
        $n = $_.Exception.Message; "HATA: $n" | Out-File -LiteralPath $gun -Encoding utf8 -Append
        Dur 1 "NewWorld paketi kurulamadı: $n`nÖzgün oyununuz değişmedi. Bu dosyayı bize iletin: $gun" "The NewWorld pack could not be installed; your original game is unchanged. Please send us this file: $gun"
    }

    # --- kok dosyalari
    $pk = [System.IO.Path]::GetDirectoryName($PSScriptRoot)
    foreach ($y in 'OKUBENI.txt', 'LICENSE.md', 'NOTICE.md', 'VARLIKLAR.md', 'KAYNAK.txt') { Kopyala (Join-Path $pk $y) (Join-Path $h $y) }
    foreach ($y in 'OYNA.bat', 'KALDIR.bat') { Kopyala ([System.IO.Path]::Combine($PSScriptRoot, 'kok', $y)) (Join-Path $h $y) }
    Kopyala (Join-Path $PSScriptRoot 'kur.ps1') (Yol $h 'araclar/kur.ps1')
    Kopyala (Yol $PSScriptRoot 'NW/ses-dili.ps1') (Yol $h 'araclar/ses-dili.ps1')
    $veri = Join-Path $h 'veri'; [void][System.IO.Directory]::CreateDirectory($veri)
    if (-not [System.IO.File]::Exists((Join-Path $veri 'Options.ini'))) {
        $veriAdi = 'Command and Conquer Generals Zero Hour Data'
        foreach ($a in 'HKCU:\SOFTWARE', 'HKLM:\SOFTWARE', 'HKLM:\SOFTWARE\WOW6432Node') { $x = KayitOku "$a\Electronic Arts\EA Games\Command and Conquer Generals Zero Hour" 'UserDataLeafName'; if ($x) { $veriAdi = $x; break } }
        foreach ($a in [Environment]::GetFolderPath('MyDocuments'), (YerelVeri)) {
            if (-not $a) { continue }
            $o = [System.IO.Path]::Combine($a, $veriAdi, 'Options.ini')
            if ([System.IO.File]::Exists($o)) { Kopyala $o (Join-Path $veri 'Options.ini'); break }
        }
    }

    # --- son denetim: bizim exe yerinde mi (virus programi ayirabilir)
    $x = Join-Path $oyun 'generals.exe'; $xo = @($motorD | Where-Object { $_.yol -ceq 'motor/generals.exe' })[0].sha256
    if (-not [System.IO.File]::Exists($x) -or (Ozet $x) -cne $xo) { Dur 1 'generals.exe yazıldıktan sonra kayboldu ya da değişti; virüs programınız ayırmış olabilir.' 'generals.exe disappeared after it was written; your antivirus may have quarantined it.' }
    & $yaz 'tamam' $yeni
    MetinYaz (Join-Path $h $TAMAM) "NewWorld $($Paket.surum)`r`n"
    KisayolKur $h
    Write-Host ''
    Soyle "Kurulum bitti. Masaüstündeki `"Zero Hour NewWorld`" kısayolu ya da $(Join-Path $h 'OYNA.bat') ile oynayın." 'Done. Play with the "Zero Hour NewWorld" desktop shortcut or OYNA.bat.' 'Green'
}

try {
    if ($Kaldir) { Kaldirma } else { Kurma }
    exit 0
} catch {
    if ($_.Exception.Message -cne 'NW-DUR') {
        Write-Host ''
        Write-Host "HATA / ERROR: $($_.Exception.Message)" -ForegroundColor Red
        Write-Host "  $($_.InvocationInfo.PositionMessage)" -ForegroundColor DarkGray
        Soyle 'Özgün oyununuz değişmedi. KUR.bat yeniden çalıştırılınca kaldığı yerden onarır.' 'Your original game is unchanged. Running KUR.bat again repairs the copy.' 'Yellow'
    }
    exit $script:cikis
}
