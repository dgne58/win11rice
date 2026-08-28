# win11rice

Personal Windows 11 rice/dotfiles collection — configs backed up from the live system, organized similar to [Win11MonochromeV2](https://github.com/MrDLingters/Win11MonochromeV2).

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
└── btop4win/                 Resource monitor
```

## Programs & restore locations

| Folder | Program | Original location | Restore by copying to |
|---|---|---|---|
| `vencord/` | [Vencord](https://vencord.dev/) | `%APPDATA%\Vencord\` | `themes/*.css` → `%APPDATA%\Vencord\themes\`, `settings.json`/`quickCss.css` → `%APPDATA%\Vencord\settings\` |
| `nilesoft-shell/` | [Nilesoft Shell](https://nilesoft.org/) | `C:\Program Files\Nilesoft Shell\` | `shell.nss` and `imports\` → same path (or `%LOCALAPPDATA%\nilesoft\shell\` for per-user config) |
| `windhawk/` | [Windhawk](https://windhawk.eu/) | Mod settings live in the registry (`HKLM\SOFTWARE\Windhawk\Engine\Mods\<mod>\Settings`), not on disk | See **Windhawk notes** below |
| `yasb/` | [YASB](https://github.com/amnweb/yasb) | `%USERPROFILE%\.config\yasb\` | copy both files back to `%USERPROFILE%\.config\yasb\` |
| `terminal/` | Windows Terminal | `%LOCALAPPDATA%\Packages\Microsoft.WindowsTerminal_8wekyb3d8bbwe\LocalState\settings.json` | copy `settings.json` back to that path |
| `winfetch/` | [winfetch](https://github.com/lptstr/winfetch) | `%USERPROFILE%\.config\winfetch\config.ps1` | copy back to same path |
| `btop4win/` | [btop4win](https://github.com/aristocratos/btop4win) | `<btop4win install dir>\btop.conf` | copy back to the install directory |
| `wallpaper/` | — | was set from `Downloads\wallpaper_3840x2160(1).png` | set as desktop background |

## Windhawk notes

Windhawk mod *settings* aren't stored as files — they live in the registry under
`HKLM\SOFTWARE\Windhawk\Engine\Mods\<mod-name>\Settings`. This backup includes:

- `windhawk/userprofile.json` — the list of installed mods and versions (from `C:\ProgramData\Windhawk\userprofile.json`)
- `windhawk/ModsSource/*.wh.cpp` — the full mod source scripts (from `C:\ProgramData\Windhawk\ModsSource\`), which you re-add via Windhawk's "Explore mods" → paste custom mod source
- `windhawk/mods/*.settings.json` — an export of each mod's current settings values from the registry, for reference when re-configuring the mod's settings screen in the Windhawk app

Installed mods: `icon-resource-redirect`, `taskbar-dock-animation`, `taskbar-icon-size`, `windows-11-start-menu-styler` (theme: `TranslucentStartMenu`), `windows-11-taskbar-styler` (theme: `LiquidGlass2`).

## Notes

- Vencord theme in use: `system24-monochrome.theme.css`
- These are point-in-time snapshots pulled directly from the running system on 2026-08-28.
