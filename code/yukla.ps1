# Harvard Dataverse'dan tanlangan kunlarni yuklaydi (sub-dB RSS fayllarisiz), MD5 bilan tekshiradi.
# Ishlatish: powershell -File yukla.ps1 -Kunlar 0,1
param([int[]]$Kunlar = @(0, 1))

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$ids = 'X7AYXQ LFXTTU XYKQKM 8B9XUH NWBCOX FPAL1E FATPSG 663ZBN BIISSK 0NTCW4 4WXAPS 6PYP1T TUXIHV RB51U7 ESBCCX HFCNV8 ATX7SB WE0BMU H5MYRD 3JJMQR'.Split(' ')
$base = 'https://dataverse.harvard.edu/api'
$data = Join-Path $PSScriptRoot 'data'

foreach ($k in $Kunlar) {
    $dir = Join-Path $data ('day{0:d2}' -f $k)
    New-Item -ItemType Directory -Force $dir | Out-Null
    $meta = $null
    for ($q = 1; $q -le 240 -and -not $meta; $q++) {      # ulanish bo'lmasa, 1 daqiqadan kutib qayta urinadi (4 soatgacha)
        try { $meta = Invoke-RestMethod -UseBasicParsing "$base/datasets/:persistentId/?persistentId=doi:10.7910/DVN/$($ids[$k])" }
        catch { if ($q -eq 1) { '{0:HH:mm:ss} day{1:d2}: ulanish yo''q, kutilmoqda' -f (Get-Date), $k }; Start-Sleep -Seconds 60 }
    }
    if (-not $meta) { "day$k metama'lumoti olinmadi"; continue }
    $files = $meta.data.latestVersion.files | Where-Object { $_.dataFile.filename -notmatch '^subDB' } | Sort-Object { $_.dataFile.filesize }
    foreach ($f in $files) {
        $df = $f.dataFile
        $name = [IO.Path]::GetFileName($df.filename)
        $out = Join-Path $dir $name
        $ok = $false
        for ($i = 1; $i -le 240 -and -not $ok; $i++) {
            $size = 0
            if (Test-Path -LiteralPath $out) { $size = (Get-Item -LiteralPath $out).Length }
            if ($size -gt $df.filesize) { Remove-Item -LiteralPath $out; $size = 0 }
            if ($size -lt $df.filesize) {
                & curl.exe -L -s --fail --connect-timeout 30 --speed-limit 1000 --speed-time 60 -C - -o $out "$base/access/datafile/$($df.id)"
            }
            if ((Test-Path -LiteralPath $out) -and (Get-Item -LiteralPath $out).Length -eq $df.filesize) {
                $md5 = (Get-FileHash -LiteralPath $out -Algorithm MD5).Hash.ToLower()
                if ($md5 -eq $df.md5) { $ok = $true } else { Remove-Item -LiteralPath $out }
            }
            if (-not $ok) { Start-Sleep -Seconds $(if ($i -le 3) { 5 } else { 60 }) }
        }
        '{0:HH:mm:ss} day{1:d2} {2} {3:n1} MB {4}' -f (Get-Date), $k, $name, ($df.filesize / 1e6), $(if ($ok) { 'MD5 OK' } else { 'XATO' })
    }
}
'TUGADI'
