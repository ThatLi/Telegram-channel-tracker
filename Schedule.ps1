param([ValidateSet('enable','disable')][string]$Action = 'enable', [switch]$ValidateOnly)
$ErrorActionPreference = 'Stop'
$dataPath = Join-Path $PSScriptRoot 'data'
$hash = [System.Security.Cryptography.SHA256]::Create()
try {
    $suffix = ([BitConverter]::ToString($hash.ComputeHash([Text.Encoding]::UTF8.GetBytes($PSScriptRoot)))).Replace('-','').Substring(0,10)
} finally { $hash.Dispose() }
$taskName = "TelegramOpportunityTracker-$suffix"
if ($Action -eq 'disable') {
    if (-not $ValidateOnly) {
        Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue
        Write-Host 'Automatic updates disabled. Your archive is kept.'
    }
    return
}
if (-not $ValidateOnly -and -not (Test-Path -LiteralPath (Join-Path $dataPath 'config.json'))) {
    throw 'Complete 1 - Set up.cmd before enabling automatic updates.'
}
$powershell = Join-Path $env:SystemRoot 'System32/WindowsPowerShell/v1.0/powershell.exe'
$script = Join-Path $PSScriptRoot 'Run-scheduled.ps1'
$arguments = '-NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy Bypass -File "' + $script + '"'
$job = New-ScheduledTaskAction -Execute $powershell -Argument $arguments -WorkingDirectory $PSScriptRoot
$currentUser = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$principal = New-ScheduledTaskPrincipal -UserId $currentUser -LogonType Interactive -RunLevel Limited
$triggers = @(
    (New-ScheduledTaskTrigger -AtLogOn -User $currentUser),
    (New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(2) -RepetitionInterval (New-TimeSpan -Minutes 30))
)
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 25)
$task = New-ScheduledTask -Action $job -Trigger $triggers -Settings $settings -Principal $principal -Description 'Collect your selected Telegram channel and organise message text using SoCLaaS. Runs while this Windows user is signed in.'
if ($ValidateOnly) {
    Write-Output $task
    return
}
Register-ScheduledTask -TaskName $taskName -InputObject $task -Force | Out-Null
Write-Host 'Automatic updates enabled: every 30 minutes while you are signed in, and when you sign in.'
Write-Host 'Open 2 - Open tracker.cmd whenever you want to review opportunities.'
