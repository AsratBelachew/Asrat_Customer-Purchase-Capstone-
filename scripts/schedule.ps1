$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$exe = (Resolve-Path "$root\.venv\Scripts\python.exe").Path
$action = New-ScheduledTaskAction -Execute $exe -Argument ('"' + $PSScriptRoot + '\run.py"') -WorkingDirectory $root
$trigger = New-ScheduledTaskTrigger -Daily -At 8am
Register-ScheduledTask -TaskName 'CustomerPurchaseCapstone' -Action $action -Trigger $trigger -Settings (New-ScheduledTaskSettingsSet -StartWhenAvailable)
