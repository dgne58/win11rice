#Requires AutoHotkey v2.0
#SingleInstance Off
#Include %A_ScriptDir%\wallpaper-toggle.ahk

; Run only on click; the resident wallpaper-state.py helper handles visibility.
if A_Args.Length && A_Args[1] = "toggle" {
    ToggleWallpaperGallery()
}
ExitApp
