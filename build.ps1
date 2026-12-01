# build.ps1 - Gera o repositorio Kodi (docs/) a partir das pastas de addon na raiz.
#
# Uso:
#   powershell -ExecutionPolicy Bypass -File .\build.ps1
#
# Saida (docs/):
#   addons.xml
#   addons.xml.md5
#   <addon-id>/<addon-id>-<versao>.zip
#   <addon-id>/icon.png
#   <addon-id>/fanart.jpg

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem

$Root   = $PSScriptRoot
$OutDir = Join-Path $Root 'docs'
$Assets = @('icon.png', 'fanart.jpg')

function New-AddonZip {
    param([string]$SourceDir, [string]$ZipPath)

    $SourceDir = (Resolve-Path -LiteralPath $SourceDir).Path.TrimEnd('\')
    $Prefix    = Split-Path $SourceDir -Leaf

    if (Test-Path -LiteralPath $ZipPath) { Remove-Item -LiteralPath $ZipPath -Force }

    $zip = [System.IO.Compression.ZipFile]::Open($ZipPath, 'Create')
    try {
        Get-ChildItem -LiteralPath $SourceDir -Recurse -File | ForEach-Object {
            $rel   = $_.FullName.Substring($SourceDir.Length + 1).Replace('\', '/')
            $entry = "$Prefix/$rel"
            [void][System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile(
                $zip, $_.FullName, $entry, [System.IO.Compression.CompressionLevel]::Optimal)
        }
    }
    finally { $zip.Dispose() }
}

if (Test-Path -LiteralPath $OutDir) { Remove-Item -LiteralPath $OutDir -Recurse -Force }
New-Item -ItemType Directory -Path $OutDir -Force | Out-Null

$addonDirs = Get-ChildItem -LiteralPath $Root -Directory |
    Where-Object { $_.Name -match '^(plugin|repository|script|skin|resource|service)\.' } |
    Sort-Object Name

if (-not $addonDirs) { throw "Nenhuma pasta de addon encontrada em $Root" }

$blocks = @()
foreach ($dir in $addonDirs) {
    $addonXmlPath = Join-Path $dir.FullName 'addon.xml'
    if (-not (Test-Path -LiteralPath $addonXmlPath)) { continue }

    [xml]$xml = Get-Content -LiteralPath $addonXmlPath -Raw -Encoding UTF8
    $id      = $xml.addon.id
    $version = $xml.addon.version

    $target = Join-Path $OutDir $id
    New-Item -ItemType Directory -Path $target -Force | Out-Null

    $zipName = "$id-$version.zip"
    New-AddonZip -SourceDir $dir.FullName -ZipPath (Join-Path $target $zipName)

    foreach ($asset in $Assets) {
        $p = Join-Path $dir.FullName $asset
        if (Test-Path -LiteralPath $p) { Copy-Item -LiteralPath $p -Destination $target -Force }
    }

    $body = (Get-Content -LiteralPath $addonXmlPath -Raw -Encoding UTF8) -replace '(?s)^\s*<\?xml[^>]*\?>', ''
    $blocks += $body.Trim()
    Write-Host ("  + {0} {1}  ->  {2}/{3}" -f $id, $version, $id, $zipName)
}

$header = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
$addonsXml = $header + "`n<addons>`n" + ($blocks -join "`n") + "`n</addons>`n"

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$addonsPath = Join-Path $OutDir 'addons.xml'
[System.IO.File]::WriteAllText($addonsPath, $addonsXml, $utf8NoBom)

$md5 = (Get-FileHash -LiteralPath $addonsPath -Algorithm MD5).Hash.ToLower()
[System.IO.File]::WriteAllText((Join-Path $OutDir 'addons.xml.md5'), $md5, $utf8NoBom)

Write-Host ""
Write-Host ("addons.xml gerado com {0} addon(s) - md5 {1}" -f $addonDirs.Count, $md5)
