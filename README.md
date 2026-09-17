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
| `yasb/` | [YASB](https://github.com/amnweb/yasb) | `%USERPROFILE%\.config\yasb\` | copy `config.yaml`, `styles.css`, and `scripts/` back to `%USERPROFILE%\.config\yasb\` |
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

## Notes

- Vencord theme in use: `system24-monochrome.theme.css`
- The YASB wallpaper gallery requires YASB 2.0.7+ and AutoHotkey v2.
- `Win+W` opens the wallpaper gallery only when the desktop has focus. Use arrow keys, WASD, the mouse wheel, horizontal wheel buttons, or a two-finger touchpad scroll to navigate; press Enter to apply a wallpaper.
- These are point-in-time snapshots pulled directly from the running system on 2026-08-28.
