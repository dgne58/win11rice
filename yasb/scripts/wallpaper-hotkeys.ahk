#Requires AutoHotkey v2.0
#SingleInstance Force
#Include %A_ScriptDir%\wallpaper-toggle.ahk

; One resident, windowless helper handles the wallpaper accent and desktop-only
; button. Its named mutex prevents duplicates when this hotkey script reloads.
pythonw := EnvGet("LOCALAPPDATA") "\Programs\Python\Python314\pythonw.exe"
Run '"' pythonw '" "' A_ScriptDir '\wallpaper-state.py"', A_ScriptDir, "Hide"

IsDesktopActive() {
    return WinActive("ahk_class Progman") || WinActive("ahk_class WorkerW")
}

IsWallpaperGalleryActive() {
    hwnd := WinActive("ahk_exe yasb.exe")
    return hwnd && WinGetTitle("ahk_id " hwnd) != "YasbBar"
}

EnsureYasbBarsVisibleOnDesktop() {
    if !IsDesktopActive()
        return

    ; Windows 11 occasionally sweeps Qt tool windows away during Show Desktop,
    ; even when YASB is registered as an app-bar. Restore every YASB bar without
    ; moving it or stealing focus.
    for hwnd in WinGetList("YasbBar ahk_exe yasb.exe") {
        DllCall("ShowWindow", "Ptr", hwnd, "Int", 4) ; SW_SHOWNOACTIVATE
        DllCall(
            "SetWindowPos",
            "Ptr", hwnd,
            "Ptr", -1, ; HWND_TOPMOST
            "Int", 0,
            "Int", 0,
            "Int", 0,
            "Int", 0,
            "UInt", 0x0013 ; SWP_NOSIZE | SWP_NOMOVE | SWP_NOACTIVATE
        )
    }
}

EnsureYasbBarsVisibleOnDesktopLate() {
    EnsureYasbBarsVisibleOnDesktop()
}

CanToggleWallpaperGallery() {
    return IsDesktopActive() || IsWallpaperGalleryActive()
}

; Open only from the desktop, but allow the same shortcut to close the gallery.
#HotIf CanToggleWallpaperGallery()
#w::{
    KeyWait "w", "L"
    KeyWait "LWin", "L"
    KeyWait "RWin", "L"
    if CanToggleWallpaperGallery()
        ToggleWallpaperGallery()
}

; Add one-dimensional WASD navigation to the gallery's native arrow controls.
; Horizontal mouse-wheel events also cover two-finger horizontal touchpad swipes
; when the touchpad driver exposes them as standard Windows wheel events.
#HotIf IsWallpaperGalleryActive()
w::Send "{Left}"
a::Send "{Left}"
s::Send "{Right}"
d::Send "{Right}"
WheelLeft::Send "{Left}"
WheelRight::Send "{Right}"
XButton1::Send "{Left}"
XButton2::Send "{Right}"

#HotIf

; Let Windows handle Show Desktop, then repair the occasional YASB visibility
; race. Two checks cover both the immediate and delayed shell transitions.
~#d::{
    SetTimer EnsureYasbBarsVisibleOnDesktop, -120
    SetTimer EnsureYasbBarsVisibleOnDesktopLate, -500
}
