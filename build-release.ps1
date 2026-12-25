param(
  [string]$Version = "1.0.0",
  [string]$GhUser  = "MZelayaa3",
  [string]$Repo    = "tecnimotor-updates",
  [string]$Notes   = "Release inicial TECNI-MOTOR"
)
$ErrorActionPreference = "Stop"
$rel  = Split-Path -Parent $MyInvocation.MyCommand.Path
$dist = Join-Path $rel "dist"
$upd  = Join-Path $rel "updates"
New-Item -ItemType Directory -Path $dist, $upd -Force | Out-Null

$iscc = "C:\Program Files\Inno Setup 7\ISCC.exe"
& $iscc "/DMyAppVersion=$Version" (Join-Path $rel "TECNI-MOTOR.iss")

$exe  = Join-Path $dist "TECNI-MOTOR-Setup.exe"
$hash = (Get-FileHash $exe -Algorithm SHA256).Hash.ToLower()

$meta = [ordered]@{
  version = $Version
  url     = "https://github.com/$GhUser/$Repo/releases/download/v$Version/TECNI-MOTOR-Setup.exe"
  sha256  = $hash
  notes   = $Notes
}
$jsonPath = Join-Path $upd "version.json"; [System.IO.File]::WriteAllText($jsonPath, ($meta | ConvertTo-Json), (New-Object System.Text.UTF8Encoding $false))
"Instalador: $exe"
"SHA-256:    $hash"
"JSON listo: $(Join-Path $upd 'version.json')"

