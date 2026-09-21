"""Keep YASB's wallpaper accent and desktop launcher current without process polling.

Started once by wallpaper-hotkeys.ahk using pythonw. Requires Pillow. Only the
small imported stylesheet is rewritten, and only when its contents change.
"""

import argparse
import colorsys
import ctypes
from ctypes import wintypes
import hashlib
import logging
import os
from pathlib import Path
import time
import winreg

from gallery_limit import GalleryLimit

CONFIG_DIR = Path(__file__).resolve().parent.parent
STATE_PATH = CONFIG_DIR / "wallpaper-state.css"
DEFAULT_ACCENT = "#b5bdad"
GALLERY_LIMIT = GalleryLimit(CONFIG_DIR)

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
user32.GetForegroundWindow.restype = wintypes.HWND
user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.QueryFullProcessImageNameW.argtypes = [
    wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)
]
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
kernel32.CreateMutexW.restype = wintypes.HANDLE


def desktop_or_gallery_active():
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        GALLERY_LIMIT.reset()
        return False
    window_class = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(hwnd, window_class, len(window_class))
    if window_class.value in {"Progman", "WorkerW"}:
        GALLERY_LIMIT.reset()
        return True
    # Only Qt windows can be the YASB gallery. Avoid opening a process handle
    # on every poll while ordinary applications have focus.
    if not window_class.value.startswith("Qt"):
        GALLERY_LIMIT.reset()
        return False
    title = ctypes.create_unicode_buffer(512)
    user32.GetWindowTextW(hwnd, title, len(title))
    if title.value == "YasbBar":
        GALLERY_LIMIT.reset()
        return False
    process_id = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(process_id))
    process = kernel32.OpenProcess(0x1000, False, process_id.value)
    if not process:
        return False
    try:
        executable = ctypes.create_unicode_buffer(32768)
        length = wintypes.DWORD(len(executable))
        is_yasb = bool(
            kernel32.QueryFullProcessImageNameW(process, 0, executable, ctypes.byref(length))
            and Path(executable.value).name.lower() == "yasb.exe"
        )
        if is_yasb and title.value.lower() == "yasb":
            GALLERY_LIMIT.apply(hwnd)
        else:
            GALLERY_LIMIT.reset()
        return is_yasb
    finally:
        kernel32.CloseHandle(process)


def current_wallpaper():
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop") as key:
        value = winreg.QueryValueEx(key, "WallPaper")[0]
    return Path(value) if value else None


def relative_luminance(rgb):
    channels = [channel / 255 for channel in rgb]
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels]
    return sum(v * weight for v, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def lift_near_black(rgb):
    # Rescue only nearly black samples, leaving established accents (including
    # the dragon wallpaper's deep red) unchanged. This is deliberately not a
    # blanket contrast adjustment for every wallpaper color.
    if relative_luminance(rgb) >= 0.04:
        return rgb
    hue, lightness, saturation = colorsys.rgb_to_hls(*(v / 255 for v in rgb))
    low, high = lightness, 1.0
    for _ in range(16):
        middle = (low + high) / 2
        candidate = tuple(round(v * 255) for v in colorsys.hls_to_rgb(hue, middle, saturation))
        if relative_luminance(candidate) < 0.18:
            low = middle
        else:
            high = middle
    # Change lightness while keeping the selected hue and saturation.
    return tuple(round(v * 255) for v in colorsys.hls_to_rgb(hue, high, saturation))


def wallpaper_accent(image_path):
    from PIL import Image, ImageOps

    with Image.open(image_path) as original:
        image = ImageOps.exif_transpose(original).convert("RGB")
        # Sample existing pixels so thin colored details do not blend into
        # their dark surroundings during downscaling.
        image.thumbnail((256, 256), resample=Image.Resampling.NEAREST)
        quantized = image.quantize(colors=24)
    palette = quantized.getpalette()
    hue_groups = {}
    for count, index in quantized.getcolors():
        rgb = tuple(palette[index * 3:index * 3 + 3])
        hue, saturation, _ = colorsys.rgb_to_hsv(*(v / 255 for v in rgb))
        chroma = max(rgb) - min(rgb)
        if saturation >= 0.20 and chroma >= 24:
            # Combine shades of the same hue, including reds across 0/360.
            group = int(hue * 24 + 0.5) % 24
            hue_groups.setdefault(group, []).append((count, chroma, rgb))
    if hue_groups:
        # Prominence combines coverage and color strength. Neutral background
        # pixels must not overwhelm the wallpaper's visible accent color.
        prominent = max(
            hue_groups.values(),
            key=lambda group: sum(count * chroma ** 2 for count, chroma, _ in group),
        )
        rgb = max(prominent, key=lambda color: color[0] * color[1])[2]
    else:
        # In monochrome images, use a visible foreground shade (e.g. stars)
        # instead of the black background. Ignore isolated bright outliers.
        colors = quantized.getcolors()
        minimum_coverage = quantized.width * quantized.height * 0.001
        visible_colors = [
            (count, index) for count, index in colors
            if count >= minimum_coverage
            and relative_luminance(palette[index * 3:index * 3 + 3]) >= 0.18
        ]
        if visible_colors:
            _, index = max(
                visible_colors,
                key=lambda color: color[0] * relative_luminance(palette[color[1] * 3:color[1] * 3 + 3]),
            )
        else:
            _, index = max(colors)
        rgb = tuple(palette[index * 3:index * 3 + 3])

    rgb = lift_near_black(rgb)
    return "#" + "".join(f"{v:02x}" for v in rgb)


def write_state(accent, visible, target=STATE_PATH):
    content = (
        "/* Generated by scripts/wallpaper-state.py. Updated only when state changes. */\n"
        f":root {{\n    --wallpaper-accent: {accent};\n}}\n"
    )
    if not visible:
        content += (
            ".custom-widget.desktop-wallpaper-widget {\n"
            "    min-width: 0;\n    max-width: 0;\n    max-height: 0;\n"
            "    padding: 0;\n    margin: 0;\n    border: none;\n}\n"
        )
    if target.exists() and target.read_text(encoding="utf-8") == content:
        return False
    temporary = target.with_suffix(".tmp")
    temporary.write_text(content, encoding="utf-8")
    os.replace(temporary, target)
    # YASB 2.0.7 watches modified events, not atomic rename events.
    os.utime(target, None)
    return True


def watch():
    identity = hashlib.sha256(str(CONFIG_DIR).lower().encode()).hexdigest()[:16]
    mutex = kernel32.CreateMutexW(None, False, "Local\\YasbWallpaperState-" + identity)
    if not mutex:
        raise ctypes.WinError(ctypes.get_last_error())
    if ctypes.get_last_error() == 183:  # ERROR_ALREADY_EXISTS
        kernel32.CloseHandle(mutex)
        return
    accent = DEFAULT_ACCENT
    last_image = None
    last_state = None
    last_error = None
    next_wallpaper_check = 0

    def update_state():
        nonlocal accent, last_image, last_state, last_error, next_wallpaper_check
        try:
            if time.monotonic() >= next_wallpaper_check:
                next_wallpaper_check = time.monotonic() + 2
                path = current_wallpaper()
                signature = (str(path), path.stat().st_mtime_ns) if path else None
                if signature != last_image:
                    accent = wallpaper_accent(path) if path else DEFAULT_ACCENT
                    last_image = signature
            state = (accent, desktop_or_gallery_active())
            if state != last_state or not STATE_PATH.exists():
                write_state(*state)
                last_state = state
            last_error = None
        except Exception as error:
            if str(error) != last_error:
                logging.exception("Unable to update wallpaper state")
                last_error = str(error)

    try:
        from desktop_service import run_service
        run_service(update_state)
    finally:
        kernel32.CloseHandle(mutex)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--once", action="store_true", help="Update once and print the accent")
    args = parser.parse_args()
    logging.basicConfig(filename=CONFIG_DIR / "wallpaper-state.log", level=logging.WARNING)
    if args.once:
        wallpaper = current_wallpaper()
        accent = wallpaper_accent(wallpaper) if wallpaper else DEFAULT_ACCENT
        write_state(accent, desktop_or_gallery_active())
        print(accent)
    else:
        watch()
