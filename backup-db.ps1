param(
    [int]$KeepLast = 14,
    [string]$ExtraDest = ""
)

$src = Join-Path $env:LOCALAPPDATA "TECNI-MOTOR\tecnimotor.db"
if (-not (Test-Path -LiteralPath $src)) {
    throw "No se encontro tecnimotor.db en $src"
}

$backupRoot = "C:\Users\MZELAYA\Desktop\PROYECTO-TECNIMOTOR\backups"
$stamp      = Get-Date -Format "yyyy-MM-dd_HH-mm-ss"
$dstDir     = Join-Path $backupRoot $stamp

New-Item -ItemType Directory -Path $dstDir -Force | Out-Null
Copy-Item -Path "$env:LOCALAPPDATA\TECNI-MOTOR\tecnimotor.db*" -Destination $dstDir -Force

# Limpiar respaldos viejos conservando los últimos $KeepLast
Get-ChildItem -Path $backupRoot -Directory |
    Sort-Object Name -Descending |
    Select-Object -Skip $KeepLast |
    Remove-Item -Recurse -Force

# Copia espejo opcional a USB o carpeta sincronizada (ej. -ExtraDest "E:\TECNI-MOTOR-BACKUPS")
if ($ExtraDest -and (Test-Path -LiteralPath $ExtraDest)) {
    $mirrorDir = Join-Path $ExtraDest $stamp
    New-Item -ItemType Directory -Path $mirrorDir -Force | Out-Null
    Copy-Item -LiteralPath "$dstDir\*" -Destination $mirrorDir -Force
}

