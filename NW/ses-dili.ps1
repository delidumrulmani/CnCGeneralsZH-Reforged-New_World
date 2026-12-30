#Requires -Version 5.1
<#
  NW gorev seslerini oyunun METIN diline baglar. Motor sesi kurulum dilinden secer (AudioEventRTS.cpp:835),
  metin dili (Options.ini: TextLanguage) sesi etkilemez; bu yuzden SpeechReforged.ini icindeki NW\tr\ | NW\en\ yolu degistirilir.
  Dil secenegi oyunda zaten yeniden baslatma ister: betik oyundan once calisinca metin ve ses hep ayni dildedir.
    powershell -ExecutionPolicy Bypass -File NW\ses-dili.ps1 -Hedef <Run>              Options.ini'ye gore
    ... -Dil tr|en                                                                     elle
  Ses paketi kurulu degilse hicbir sey yapmaz.
#>
param([Parameter(Mandatory = $true)][string]$Hedef, [ValidateSet('otomatik', 'tr', 'en')][string]$Dil = 'otomatik', [switch]$Sessiz)
$ErrorActionPreference = 'Stop'
$latin1 = [System.Text.Encoding]::GetEncoding(28591)
$utf8   = New-Object System.Text.UTF8Encoding($false)
$YOL = 'Data/INI/SpeechReforged.ini'
$Hedef = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Hedef)
$ini  = [System.IO.Path]::Combine($Hedef, 'Data', 'INI', 'SpeechReforged.ini')
$bild = [System.IO.Path]::Combine($Hedef, 'nw-paket.json')
if (-not [System.IO.File]::Exists($ini) -or -not [System.IO.File]::Exists($bild)) { return }
# paket.ps1 ile ayni kural: yazilacak yolun hicbir halkasi baglanti olamaz, yazma baska klasore (Steam) gidebilir
if ("$Hedef\".ToLowerInvariant() -cmatch '[\\/]steamapps[\\/]+common[\\/]') { throw "Steam kurulumu salt okunurdur: $Hedef" }
foreach ($y in $Hedef, [System.IO.Path]::Combine($Hedef, 'Data'), [System.IO.Path]::Combine($Hedef, 'Data', 'INI'), $ini, $bild) {
    if ([int](New-Object System.IO.FileInfo($y)).Attributes -band [int][System.IO.FileAttributes]::ReparsePoint) { throw "Baglanti var, yazilmadi: $y" }
}
$metin = $latin1.GetString([System.IO.File]::ReadAllBytes($ini))
$desen = '(?m)^([ \t]*Filename[ \t]*=[ \t]*NW\\)(?:tr|en)(?=\\NW_)'
if (-not [regex]::IsMatch($metin, $desen)) { return }

# motorun okudugu klasor (EarlyOptions.h findUserDataDirectory): ortam degiskeni, yoksa Belgeler\<kayit defterindeki ad>
function SecenekDosyasi {
    if ($env:ZH_USER_DATA_DIR) { return [System.IO.Path]::Combine($env:ZH_USER_DATA_DIR, 'Options.ini') }
    $ad = 'Command and Conquer Generals Zero Hour Data'
    foreach ($k in 'HKCU:\SOFTWARE', 'HKLM:\SOFTWARE', 'HKLM:\SOFTWARE\WOW6432Node') {
        $v = Get-ItemProperty -LiteralPath "$k\Electronic Arts\EA Games\Command and Conquer Generals Zero Hour" -Name UserDataLeafName -ErrorAction SilentlyContinue
        if ($v -and $v.UserDataLeafName) { $ad = $v.UserDataLeafName; break }
    }
    foreach ($kok in [Environment]::GetFolderPath('MyDocuments'), $env:LOCALAPPDATA) {
        if (-not $kok) { continue }
        $f = [System.IO.Path]::Combine($kok, $ad, 'Options.ini')
        if ([System.IO.File]::Exists($f)) { return $f }
    }
}
$Dil = $Dil.ToLowerInvariant()
if ($Dil -ceq 'otomatik') {
    $Dil = 'en'                                   # secenek yoksa motor da Ingilizce baslar (GlobalData.cpp:1083)
    $f = SecenekDosyasi
    if ($f -and [System.IO.File]::Exists($f)) {
        $son = [regex]::Matches($latin1.GetString([System.IO.File]::ReadAllBytes($f)), '(?m)^[ \t]*TextLanguage[ \t]*=[ \t]*(\w+)')
        if ($son.Count -and $son[$son.Count - 1].Groups[1].Value -ceq '1') { $Dil = 'tr' }      # TEXT_LANGUAGE_TURKISH = 1
    }
}
$yeni = [regex]::Replace($metin, $desen, ('${1}' + $Dil))
if ($yeni -cne $metin) {
    # bildirimdeki ozet de degisir: yoksa paket.ps1 dosyayi elle degistirilmis sayar
    $b = $latin1.GetBytes($yeni)
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try { $ozet = ([System.BitConverter]::ToString($sha.ComputeHash($b))).Replace('-', '').ToLowerInvariant() } finally { $sha.Dispose() }
    $j = $utf8.GetString([System.IO.File]::ReadAllBytes($bild))
    $jd = '("yol":\s*"' + [regex]::Escape($YOL) + '",\s*"tur":\s*"\w+",\s*"sha256":\s*")[0-9a-f]{64}'
    if ([regex]::Matches($j, $jd).Count -ne 1) { throw "Beklenmedik bildirim: $bild" }
    $j = [regex]::Replace($j, $jd, ('${1}' + $ozet))
    foreach ($c in @(@($ini, $b), @($bild, $utf8.GetBytes($j)))) {
        [System.IO.File]::WriteAllBytes("$($c[0]).nw-gecici", $c[1])
        [System.IO.File]::Replace("$($c[0]).nw-gecici", $c[0], [NullString]::Value)
    }
}
if (-not $Sessiz) { Write-Host "Ses     : gorev sesleri $Dil" }
