"""Keep the middle five previews visible in YASB 2.0.7's native slide gallery."""

import ctypes
from ctypes import wintypes
from pathlib import Path

import yaml

VISIBLE_CARDS = 5
# Native Slide layout constants in YASB 2.0.7 (gallery.py).
SLIDE_STEP = 0.72
SLIDE_SHRINK = 0.26

user32 = ctypes.WinDLL("user32", use_last_error=True)
gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.GetDpiForWindow.argtypes = [wintypes.HWND]
user32.GetDpiForWindow.restype = wintypes.UINT
user32.SetWindowRgn.argtypes = [wintypes.HWND, wintypes.HRGN, wintypes.BOOL]
gdi32.CreateRectRgn.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int]
gdi32.CreateRectRgn.restype = wintypes.HRGN
gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]


def visible_half_width(card_width):
    """Place the clip in the gap between the second and third neighbours."""
    neighbours = (VISIBLE_CARDS - 1) // 2
    inner_edge = neighbours * SLIDE_STEP + 0.5 / (1 + neighbours * SLIDE_SHRINK)
    outer_edge = (neighbours + 1) * SLIDE_STEP - 0.5 / (1 + (neighbours + 1) * SLIDE_SHRINK)
    return card_width * (inner_edge + outer_edge) / 2


class GalleryLimit:
    def __init__(self, config_dir):
        self.config_path = Path(config_dir) / "config.yaml"
        self.config_stamp = None
        self.options = {}
        self.last_window = None

    def reset(self):
        self.last_window = None

    def apply(self, hwnd):
        stamp = self.config_path.stat().st_mtime_ns
        if stamp != self.config_stamp:
            config = yaml.safe_load(self.config_path.read_text(encoding="utf-8"))
            self.options = config["widgets"]["wallpapers"]["options"]["gallery"]
            self.config_stamp = stamp
        if self.options.get("type") != "slide":
            return
        rect = wintypes.RECT()
        if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            return
        width, height = rect.right - rect.left, rect.bottom - rect.top
        dpi = user32.GetDpiForWindow(hwnd) / 96
        if dpi <= 0:
            return
        card_width = self.options.get("image_width", 220)
        card_height = card_width * 16 // 9 if self.options.get("orientation") == "portrait" else card_width * 9 // 16
        half_width = visible_half_width(card_width) * dpi
        # Other YASB popups can have the same title. The native gallery is one
        # card high and spans the screen; never clip weather or other menus.
        if abs(height - card_height * dpi) > 3 or width <= 2 * half_width:
            return
        signature = (int(hwnd), width, height, dpi, stamp)
        if signature == self.last_window:
            return
        left, right = round(width / 2 - half_width), round(width / 2 + half_width)
        region = gdi32.CreateRectRgn(left, 0, right, height)
        if not region:
            raise ctypes.WinError(ctypes.get_last_error())
        if not user32.SetWindowRgn(hwnd, region, True):
            gdi32.DeleteObject(region)
            raise ctypes.WinError(ctypes.get_last_error())
        # Windows owns the region after SetWindowRgn succeeds. The gallery's
        # navigation, image selection, renderer, and transition stay native.
        self.last_window = signature
