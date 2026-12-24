param(
  [switch]$Clean
)
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$dest = Join-Path $env:USERPROFILE '.gemini\config\plugins\neon-crew'

if ($Clean -and (Test-Path -LiteralPath $dest)) {
  Remove-Item -LiteralPath $dest -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $dest | Out-Null

foreach ($f in @('plugin.json', 'README.md', 'LICENSE')) {
  Copy-Item (Join-Path $repoRoot $f) (Join-Path $dest $f) -Force
}
Copy-Item (Join-Path $repoRoot 'assets') (Join-Path $dest 'assets') -Recurse -Force
Copy-Item (Join-Path $repoRoot 'skills') (Join-Path $dest 'skills') -Recurse -Force

Write-Host "Installed neon-crew to $dest"
Write-Host "Skills:"
Get-ChildItem (Join-Path $dest 'skills') -Directory -Name | ForEach-Object { Write-Host "  /$_" }
Write-Host "Fully quit and restart Antigravity so the plugin and slash commands appear globally."
