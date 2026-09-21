; Send a message to the existing helper instead of launching a gallery process.
ToggleWallpaperGallery() {
    previous := A_DetectHiddenWindows
    DetectHiddenWindows True
    try {
        hwnd := WinExist("Win11Rice Wallpaper Gallery ahk_exe pythonw.exe")
        if !hwnd {
            pythonw := EnvGet("LOCALAPPDATA") "\Programs\Python\Python314\pythonw.exe"
            Run '"' pythonw '" "' A_ScriptDir '\wallpaper-state.py"', A_ScriptDir, "Hide"
            hwnd := WinWait("Win11Rice Wallpaper Gallery ahk_exe pythonw.exe", , 3)
        }
        if hwnd {
            DllCall("AllowSetForegroundWindow", "UInt", WinGetPID("ahk_id " hwnd))
            PostMessage 0x8042, 0, 0, , "ahk_id " hwnd
        }
    } finally {
        DetectHiddenWindows previous
    }
}
