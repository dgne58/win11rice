#Requires AutoHotkey v2.0
#SingleInstance Off

; The YASB custom widget runs this script in two modes:
;   no argument: print its icon while the desktop or gallery has focus
;   toggle:      forward the click to the hidden WallpapersWidget controller
if A_Args.Length && A_Args[1] = "toggle" {
    Send "{F24}"
    ExitApp
}

activeWindow := WinExist("A")
if activeWindow {
    activeClass := WinGetClass("ahk_id " activeWindow)
    activeTitle := WinGetTitle("ahk_id " activeWindow)
    activeProcess := WinGetProcessName("ahk_id " activeWindow)
    desktopActive := activeClass = "Progman" || activeClass = "WorkerW"
    galleryActive := activeProcess = "yasb.exe" && activeTitle != "YasbBar"

    if desktopActive || galleryActive {
        ; Font Awesome's simple picture/image glyph.
        FileAppend(Chr(0xF03E), "*", "UTF-8-RAW")
    }
}
