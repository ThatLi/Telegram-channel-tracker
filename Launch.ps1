param([ValidateSet('setup','sync','open','enable','disable')][string]$Action = 'setup')
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$env:PYTHONUTF8 = '1'
$python = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
try {
    if ($Action -in @('enable','disable')) {
        & (Join-Path $PSScriptRoot 'Schedule.ps1') -Action $Action
        exit 0
    }
    if (-not (Test-Path -LiteralPath $python)) {
        Write-Host 'Preparing the local runtime...'
        & python -m venv (Join-Path $PSScriptRoot '.venv')
        if ($LASTEXITCODE -ne 0) { throw 'Python setup failed. Check that Python is installed.' }
    }
    & $python -c "import importlib.util,sys; found=importlib.util.find_spec('telethon'); sys.exit(0 if found and __import__('telethon').__version__ == '1.45.0' else 1)"
    if ($LASTEXITCODE -ne 0) {
        Write-Host 'Installing the Telegram connection library in this folder...'
        & $python -m ensurepip --upgrade
        if ($LASTEXITCODE -ne 0) { throw 'Could not prepare the package installer.' }
        & $python -m pip install --disable-pip-version-check --no-input -r (Join-Path $PSScriptRoot 'requirements.txt')
        if ($LASTEXITCODE -ne 0) { throw 'Could not install the Telegram connection library. Check your connection.' }
    }
    & $python (Join-Path $PSScriptRoot 'tracker.py') $Action
    if ($LASTEXITCODE -ne 0) { throw 'The operation did not finish. Read the message above and retry.' }
    if ($Action -eq 'setup') {
        & (Join-Path $PSScriptRoot 'Schedule.ps1') -Action enable
    }
} catch {
    Write-Host ''
    Write-Host $_.Exception.Message -ForegroundColor Yellow
    Write-Host 'Your saved posts are kept. See START HERE.txt for help.'
    exit 1
}
