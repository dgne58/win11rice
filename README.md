# win11rice

Personal Windows 11 rice/dotfiles collection — theme files backed up from the live system, organized similar to [Win11MonochromeV2](https://github.com/MrDLingters/Win11MonochromeV2). Only the visual/theme piece of each tool is kept, not full app settings.

## Structure

```
win11rice/
├── wallpaper/            Desktop wallpaper
├── vencord/               Discord client mod (Vencord)
├── nilesoft-shell/        Right-click context menu customizer
├── windhawk/               Windows customization mod loader
├── yasb/                   Yet Another Status Bar
├── terminal/                Windows Terminal
├── winfetch/                System info fetch tool
├── btop4win/                 Resource monitor
└── flow-launcher/            Application launcher
```

## Programs & restore locations

| Folder | Program | Original location | Restore by copying to |
|---|---|---|---|
| `vencord/` | [Vencord](https://vencord.dev/) | `%APPDATA%\Vencord\themes\` | `themes/*.css` → same path |
| `nilesoft-shell/` | [Nilesoft Shell](https://nilesoft.org/) | `C:\Program Files\Nilesoft Shell\imports\theme.nss` | `theme.nss` → `imports\theme.nss` (same path, or `%LOCALAPPDATA%\nilesoft\shell\imports\` for per-user config) |
| `windhawk/` | [Windhawk](https://windhawk.eu/) | Mod settings live in the registry (`HKLM\SOFTWARE\Windhawk\Engine\Mods\<mod>\Settings`), not on disk | See **Windhawk notes** below |
| `yasb/` | [YASB](https://github.com/amnweb/yasb) | `%USERPROFILE%\.config\yasb\` | copy `config.yaml`, `styles.css`, `wallpaper-state.css`, and `scripts/` back to `%USERPROFILE%\.config\yasb\` |
| `terminal/` | Windows Terminal | `%LOCALAPPDATA%\Packages\Microsoft.WindowsTerminal_8wekyb3d8bbwe\LocalState\settings.json` | copy `settings.json` back to that path |
| `winfetch/` | [winfetch](https://github.com/lptstr/winfetch) | `%USERPROFILE%\.config\winfetch\config.ps1` | copy back to same path |
| `btop4win/` | [btop4win](https://github.com/aristocratos/btop4win) | `<btop4win install dir>\btop.conf` | copy back to the install directory |
| `flow-launcher/` | [Flow Launcher](https://www.flowlauncher.com/) | `%APPDATA%\FlowLauncher\Themes\` | `Themes/*.xaml` → same path, then select it under Settings → Themes |
| `wallpaper/` | — | was set from `Downloads\wallpaper_3840x2160(1).png` | set as desktop background |

## Windhawk notes

Windhawk mod *settings* aren't stored as files — they live in the registry under
`HKLM\SOFTWARE\Windhawk\Engine\Mods\<mod-name>\Settings`. This backup includes:

- `windhawk/mods/*.settings.json` — an export of each mod's current settings values from the registry, for reference when re-configuring the mod's settings screen in the Windhawk app (re-install the mods themselves from the Windhawk store — mod source isn't kept here)

Installed mods: `icon-resource-redirect`, `taskbar-dock-animation`, `taskbar-icon-size`, `windows-11-start-menu-styler` (theme: `TranslucentStartMenu`), `windows-11-taskbar-styler` (theme: `LiquidGlass2`).

The saved LiquidGlass2 settings include alignment overrides for the compact 40-pixel taskbar: equal dock padding, a tray height matching the dock, and styling for Windows 11 25H2's `StackPanel` tray container as well as the older `Grid`. These overrides are prepared but have not yet been applied or visually verified on the live desktop because the current session cannot write Windhawk's administrator-owned registry settings. From an administrator PowerShell in this folder, run `& .\windhawk\apply-taskbar-alignment.ps1`. The script backs up the current settings, preserves other options, and notifies Windhawk to reload. Use `-WhatIf` for a read-only preview. Tray container compatibility follows the [upstream LiquidGlass2 theme](https://github.com/ramensoftware/windows-11-taskbar-styling-guide/blob/main/Themes/LiquidGlass2/README.md).

## Notes

- Vencord theme in use: `system24-monochrome.theme.css`
- The wallpaper switcher uses YASB's original built-in slide gallery, with portrait previews and the diamond transition. Applying a wallpaper uses `sync_wallpaper_desktops.ps1` for all desktops. The separate background helper requires Python 3.14 with Pillow and PyYAML and reuses YASB's installed Qt runtime for startup/resume notifications.
- `wallpaper-hotkeys.ahk` starts one windowless Python 3.14 helper (`Pillow` required). It picks the wallpaper's most prominent hue for the top-left workspace/Pomodoro accent and maintains the desktop-only wallpaper button through `wallpaper-state.css`. Nearly black samples get a lightness boost that preserves their hue; other colors stay unchanged. Monochrome wallpapers use a visible foreground shade instead of black. No repeating AutoHotkey launches are needed; leave this CSS import in `styles.css` and copy the generated CSS along with the other YASB files when restoring.
- `Win+W` opens the wallpaper gallery only when the desktop has focus. Use arrow keys, WASD, the mouse wheel, horizontal wheel buttons, or a two-finger touchpad scroll to navigate; press Enter to apply a wallpaper.
- The desktop button and `Win+W` toggle the native gallery through its F24 binding. Press Enter to apply a wallpaper or Escape to close the gallery.
- The helper clips the native slide gallery to its middle five previews (selected wallpaper plus two on either side), without removing images from the collection. Scrolling and wallpaper transitions remain native. The clip uses YASB 2.0.7's slide geometry and follows the configured thumbnail width and display scale.
- Windows location and weather are refreshed once when the helper starts and once after waking from sleep/hibernation (after an 8-second network grace period). Wi-Fi, satellite, cellular, and the user's Windows default location are accepted; IP-based, unknown, and obfuscated results are rejected. If location services are disabled or no reliable fix is available, weather uses the saved location. No IP geolocation service is called. Open-Meteo resolves the timezone from the coordinates and applies it to YASB's clock; Windows' timezone is not changed. The clock/date continue updating normally. Location and its source/status are cached in the live `local-context.json`; weather uses YASB's existing cache. Offline refreshes retain the last known settings.
- These are point-in-time snapshots pulled directly from the running system on 2026-08-28.
