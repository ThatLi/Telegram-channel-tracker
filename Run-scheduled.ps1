$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
Set-Location -LiteralPath $PSScriptRoot
$python = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
$dataPath = Join-Path $PSScriptRoot 'data'
if (-not (Test-Path -LiteralPath (Join-Path $dataPath 'config.json'))) { exit 1 }
& $python (Join-Path $PSScriptRoot 'tracker.py') sync *> (Join-Path $dataPath 'update.log')
exit $LASTEXITCODE
