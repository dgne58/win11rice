<#
Apply the LiquidGlass2 alignment overrides, preserving other Windhawk settings.
Run from an administrator PowerShell. Use -WhatIf to preview without elevation.
#>
[CmdletBinding(SupportsShouldProcess)]
param()

$ErrorActionPreference = 'Stop'
$modPath = 'HKLM:\SOFTWARE\Windhawk\Engine\Mods\windows-11-taskbar-styler'
$settingsPath = "$modPath\Settings"
$saved = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'mods\windows-11-taskbar-styler.settings.json') -Raw | ConvertFrom-Json
$current = Get-ItemProperty -LiteralPath $settingsPath
if ($current.theme -ne 'LiquidGlass2') {
    throw 'These overrides require the LiquidGlass2 theme. No settings were changed.'
}
$overrides = @($saved.PSObject.Properties | Where-Object Name -Match '^controlStyles\[\d+\]\.')
foreach ($property in $current.PSObject.Properties) {
    if ($property.Name -match '^controlStyles\[\d+\]\.' -and $property.Value) {
        $desired = $saved.PSObject.Properties[$property.Name]
        if (-not $desired -or $desired.Value -ne $property.Value) {
            throw "Existing custom style '$($property.Name)' differs. Merge it in Windhawk before applying; no settings were changed."
        }
    }
}

if ($PSCmdlet.ShouldProcess($settingsPath, 'Back up settings and apply dock/tray alignment overrides')) {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($identity)
    if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
        throw 'Windows requires an administrator PowerShell to change these Windhawk settings.'
    }
    $backupFolder = Join-Path $env:LOCALAPPDATA 'Windhawk\ConfigBackups'
    New-Item -ItemType Directory -Path $backupFolder -Force | Out-Null
    $backupPath = Join-Path $backupFolder ('taskbar-alignment-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff') + '.reg')
    & reg.exe export 'HKLM\SOFTWARE\Windhawk\Engine\Mods\windows-11-taskbar-styler' $backupPath /y
    if ($LASTEXITCODE -ne 0) { throw 'Settings backup failed; no settings were changed.' }

    try {
        foreach ($property in $overrides) {
            New-ItemProperty -LiteralPath $settingsPath -Name $property.Name -Value ([string]$property.Value) -PropertyType String -Force | Out-Null
        }
        # This is the same notification field Windhawk's settings editor updates.
        $changedAt = [int]([DateTimeOffset]::UtcNow.ToUnixTimeSeconds() -band 0x7fffffff)
        New-ItemProperty -LiteralPath $modPath -Name SettingsChangeTime -Value $changedAt -PropertyType DWord -Force | Out-Null
    } catch {
        foreach ($property in $overrides) {
            $old = $current.PSObject.Properties[$property.Name]
            if ($old) {
                New-ItemProperty -LiteralPath $settingsPath -Name $property.Name -Value ([string]$old.Value) -PropertyType String -Force -ErrorAction Continue | Out-Null
            } else {
                Remove-ItemProperty -LiteralPath $settingsPath -Name $property.Name -ErrorAction SilentlyContinue
            }
        }
        throw
    }
    Write-Output "Alignment settings applied. Backup: $backupPath"
}
