<#
Apply YASB's selected image to every Windows 11 virtual desktop.

Registry values alone are not enough: Explorer keeps a separate in-memory
wallpaper path for each virtual desktop and can write stale paths back later.
Use the shell's virtual-desktop COM API to update that state, then keep the
documented registry values aligned for persistence. Explorer is never restarted.
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$ImagePath
)

$desktopRegistryPath = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\VirtualDesktops\Desktops'
$sharedWallpaperPath = 'HKCU:\Control Panel\Desktop'
$resolvedImagePath = (Resolve-Path -LiteralPath $ImagePath -ErrorAction Stop).Path

if (-not ('VirtualDesktopWallpaper.Synchronizer' -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;

namespace VirtualDesktopWallpaper
{
    [ComImport]
    [Guid("6D5140C1-7436-11CE-8034-00AA006009FA")]
    [InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    internal interface IServiceProvider10
    {
        [return: MarshalAs(UnmanagedType.IUnknown)]
        object QueryService(ref Guid service, ref Guid riid);
    }

    [ComImport]
    [Guid("372E1D3B-38D3-42E4-A15B-8AB2B178F513")]
    [InterfaceType(ComInterfaceType.InterfaceIsIInspectable)]
    internal interface IApplicationView { }

    [ComImport]
    [Guid("3F07F4BE-B107-441A-AF0F-39D82529072C")]
    [InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    internal interface IVirtualDesktop { }

    [ComImport]
    [Guid("92CA9DCD-5622-4BBA-A805-5E9F541BD8C9")]
    [InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    internal interface IObjectArray { }

    // Windows 11 24H2 (build 26100+) interface layout.
    [ComImport]
    [Guid("53F5CA0B-158F-4124-900C-057158060B27")]
    [InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    internal interface IVirtualDesktopManagerInternal
    {
        int GetCount();
        void MoveViewToDesktop(IApplicationView view, IVirtualDesktop desktop);
        bool CanViewMoveDesktops(IApplicationView view);
        IVirtualDesktop GetCurrentDesktop();
        void GetDesktops(out IObjectArray desktops);
        [PreserveSig]
        int GetAdjacentDesktop(IVirtualDesktop from, int direction, out IVirtualDesktop desktop);
        void SwitchDesktop(IVirtualDesktop desktop);
        void SwitchDesktopAndMoveForegroundView(IVirtualDesktop desktop);
        IVirtualDesktop CreateDesktop();
        void MoveDesktop(IVirtualDesktop desktop, int index);
        void RemoveDesktop(IVirtualDesktop desktop, IVirtualDesktop fallback);
        IVirtualDesktop FindDesktop(ref Guid desktopId);
        void GetDesktopSwitchIncludeExcludeViews(
            IVirtualDesktop desktop,
            out IObjectArray includeViews,
            out IObjectArray excludeViews
        );
        void SetDesktopName(
            IVirtualDesktop desktop,
            [MarshalAs(UnmanagedType.HString)] string name
        );
        void SetDesktopWallpaper(
            IVirtualDesktop desktop,
            [MarshalAs(UnmanagedType.HString)] string path
        );
        void UpdateWallpaperPathForAllDesktops(
            [MarshalAs(UnmanagedType.HString)] string path
        );
    }

    public static class Synchronizer
    {
        private static readonly Guid ImmersiveShell =
            new Guid("C2F03A33-21F5-47FA-B4BB-156362A2F239");
        private static readonly Guid VirtualDesktopManagerService =
            new Guid("C5E0CDCA-7B6E-41B2-9FC4-D93975CC467B");

        public static void ApplyToAll(string path)
        {
            var shellType = Type.GetTypeFromCLSID(ImmersiveShell, true);
            var shell = (IServiceProvider10)Activator.CreateInstance(shellType);
            var service = VirtualDesktopManagerService;
            var interfaceId = typeof(IVirtualDesktopManagerInternal).GUID;
            var manager = (IVirtualDesktopManagerInternal)shell.QueryService(
                ref service,
                ref interfaceId
            );

            manager.UpdateWallpaperPathForAllDesktops(path);
        }
    }
}
'@ -ErrorAction Stop
}

# Keep persistent values consistent before notifying Explorer's live desktop
# manager. The COM call below is what updates every desktop without a restart.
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

$lastError = $null
for ($attempt = 1; $attempt -le 3; $attempt++) {
    try {
        [VirtualDesktopWallpaper.Synchronizer]::ApplyToAll($resolvedImagePath)
        $lastError = $null
        break
    }
    catch {
        $lastError = $_
        if ($attempt -lt 3) {
            Start-Sleep -Milliseconds 200
        }
    }
}

if ($null -ne $lastError) {
    throw $lastError
}
