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

# Listagem no formato de indice de diretorio (o Kodi le os <a href> ao navegar por HTTP)
function New-IndexHtml {
    param([string]$Dir, [string]$Title, [string[]]$Entries)

    $items = ($Entries | Sort-Object | ForEach-Object { '    <li><a href="{0}">{0}</a></li>' -f $_ }) -join "`n"
    $html  = "<!DOCTYPE html>`n<html>`n<head><meta charset=`"utf-8`"><title>Index of $Title</title></head>`n" +
             "<body>`n<h1>Index of $Title</h1>`n<ul>`n$items`n</ul>`n</body>`n</html>`n"

    [System.IO.File]::WriteAllText((Join-Path $Dir 'index.html'), $html, (New-Object System.Text.UTF8Encoding($false)))
}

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

    New-IndexHtml -Dir $target -Title "/$id/" -Entries (Get-ChildItem -LiteralPath $target -File | Select-Object -ExpandProperty Name)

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

New-IndexHtml -Dir $OutDir -Title "/" -Entries (
    Get-ChildItem -LiteralPath $OutDir | Where-Object { $_.Name -ne 'index.html' } | Select-Object -ExpandProperty Name)

Write-Host ""
Write-Host ("addons.xml gerado com {0} addon(s) - md5 {1}" -f $addonDirs.Count, $md5)
