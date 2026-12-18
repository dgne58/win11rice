#Requires AutoHotkey v2.0
#SingleInstance Force
#NoTrayIcon

; The corresponding Ctrl+Alt+Shift+Fn bindings in config.yaml dispatch to
; the native widgets, preserving each widget's action and monitor selection.
; Each entry holds the public modifier mask and virtual key. F24 is also
; sent by the existing desktop wallpaper helper.
bindings := Map(13, [1, 0x48], 14, [1, 0x54], 15, [1, 0x42],
                16, [1, 0x4D], 17, [1, 0x4B], 18, [0, 0x87])
enabled := Map()
receiver := Gui("+ToolWindow")
OnMessage(0x0312, Dispatch) ; WM_HOTKEY

; Foreground events handle Alt+Tab immediately. The timer also catches an
; app entering fullscreen in place and widgets being reloaded or disabled.
callback := CallbackCreate(ForegroundChanged, , 7)
hook := DllCall("SetWinEventHook", "UInt", 3, "UInt", 3, "Ptr", 0,
    "Ptr", callback, "UInt", 0, "UInt", 0, "UInt", 0, "Ptr")
SetTimer Refresh, 100
Refresh()

ForegroundChanged(hook, event, hwnd, object, child, thread, time) {
    Refresh()
}

IsFullscreen() {
    hwnd := DllCall("GetForegroundWindow", "Ptr")
    if !hwnd
        return false
    try cls := WinGetClass("ahk_id " hwnd)
    catch
        return false
    if cls ~= "^(Progman|WorkerW|Shell_TrayWnd|Shell_SecondaryTrayWnd)$"
        return false
    ; Compare client bounds in physical screen pixels on the focused monitor.
    ; This excludes normal maximized windows with a title bar.
    previous := DllCall("SetThreadDpiAwarenessContext", "Ptr", -4, "Ptr")
    try {
        rect := Buffer(16, 0)
        if !DllCall("GetClientRect", "Ptr", hwnd, "Ptr", rect)
            return false
        if !DllCall("ClientToScreen", "Ptr", hwnd, "Ptr", rect)
            || !DllCall("ClientToScreen", "Ptr", hwnd, "Ptr", rect.Ptr + 8)
            return false
        monitor := DllCall("MonitorFromWindow", "Ptr", hwnd, "UInt", 2, "Ptr")
        info := Buffer(40, 0)
        NumPut("UInt", info.Size, info)
        if !DllCall("GetMonitorInfoW", "Ptr", monitor, "Ptr", info)
            return false
        return NumGet(rect, 0, "Int") <= NumGet(info, 4, "Int")
            && NumGet(rect, 4, "Int") <= NumGet(info, 8, "Int")
            && NumGet(rect, 8, "Int") >= NumGet(info, 12, "Int")
            && NumGet(rect, 12, "Int") >= NumGet(info, 16, "Int")
    } finally {
        if previous
            DllCall("SetThreadDpiAwarenessContext", "Ptr", previous)
    }
}

RelayIsRegistered(fn) {
    ; An inactive widget has no native relay. Leave its public key available.
    if DllCall("RegisterHotKey", "Ptr", A_ScriptHwnd, "Int", 0x5030, "UInt", 7, "UInt", 0x6F + fn) {
        DllCall("UnregisterHotKey", "Ptr", A_ScriptHwnd, "Int", 0x5030)
        return false
    }
    return A_LastError = 1409 ; ERROR_HOTKEY_ALREADY_REGISTERED
}

Refresh(*) {
    global bindings, enabled, receiver
    static available := Map(), checked := -2000
    Critical
    fullscreen := IsFullscreen()
    if !fullscreen && A_TickCount - checked >= 1000 {
        checked := A_TickCount
        running := ProcessExist("yasb.exe")
        for fn in bindings
            available[fn] := running && RelayIsRegistered(fn)
    }
    for fn, binding in bindings {
        want := !fullscreen && available.Get(fn, false)
        if enabled.Get(fn, false) = want
            continue
        if want {
            enabled[fn] := DllCall("RegisterHotKey", "Ptr", receiver.Hwnd, "Int", fn,
                "UInt", binding[1] | 0x4000, "UInt", binding[2]) ; MOD_NOREPEAT
        } else {
            DllCall("UnregisterHotKey", "Ptr", receiver.Hwnd, "Int", fn)
            enabled[fn] := false
        }
    }
}

Dispatch(fn, messageData, message, hwnd) {
    global receiver, enabled
    if hwnd = receiver.Hwnd && enabled.Get(fn, false) && !IsFullscreen()
        Send "^!+{F" fn "}"
}

; Also prevent a programmable keyboard from invoking a private relay directly
; while a fullscreen application has focus.
#HotIf IsFullscreen()
$^!+F13::
$^!+F14::
$^!+F15::
$^!+F16::
$^!+F17::
$^!+F18::return
#HotIf
