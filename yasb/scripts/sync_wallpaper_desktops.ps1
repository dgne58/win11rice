<#
Keep every Windows 11 virtual desktop on the wallpaper selected by YASB.

Windows stores an optional wallpaper override on each virtual desktop. Update
those overrides directly so switching desktops does not restore an old image.
This deliberately avoids restarting Explorer, which causes a grey flash and
can open a File Explorer window.
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$ImagePath
)

$desktopRegistryPath = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\VirtualDesktops\Desktops'
$sharedWallpaperPath = 'HKCU:\Control Panel\Desktop'
$resolvedImagePath = (Resolve-Path -LiteralPath $ImagePath -ErrorAction Stop).Path

Set-ItemProperty -LiteralPath $sharedWallpaperPath -Name Wallpaper -Value $resolvedImagePath -ErrorAction Stop

if (Test-Path -LiteralPath $desktopRegistryPath) {
    Get-ChildItem -LiteralPath $desktopRegistryPath | ForEach-Object {
        New-ItemProperty `
            -LiteralPath $_.PSPath `
            -Name Wallpaper `
            -Value $resolvedImagePath `
            -PropertyType String `
            -Force `
            -ErrorAction Stop | Out-Null
    }
}
