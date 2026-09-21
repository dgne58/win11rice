"""A transparent wallpaper carousel hosted by the existing resident helper."""

import ctypes
from ctypes import wintypes
import logging
import math
import os
from pathlib import Path
import subprocess
import sys
import threading

# Reuse YASB's installed Qt runtime; no second Qt installation is needed.
QT_LIB = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "YASB" / "lib"
_dll_handles = [
    os.add_dll_directory(str(path))
    for path in (QT_LIB.parent, QT_LIB / "PyQt6" / "Qt6" / "bin") if path.is_dir()
]
sys.path.insert(0, str(QT_LIB))

from PyQt6.QtCore import QEvent, QEasingCurve, QPointF, QRectF, QSize, Qt, QTimer, QVariantAnimation, pyqtSignal
from PyQt6.QtGui import QColor, QCursor, QImage, QImageReader, QPainter, QPen, QPixmap
from PyQt6.QtWidgets import QApplication, QWidget
import yaml

TITLE = "Win11Rice Wallpaper Gallery"
TOGGLE_MESSAGE = 0x8042
CONFIG_DIR = Path(__file__).resolve().parent.parent
IMAGE_TYPES = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


class WallpaperGallery(QWidget):
    applied = pyqtSignal(str)
    resumed = pyqtSignal()

    def __init__(self, current_wallpaper):
        super().__init__()
        self.current_wallpaper = current_wallpaper
        self.setWindowTitle(TITLE)
        self.setWindowFlags(Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)
        self.paths = []
        self.pixmaps = {}
        self.offset = 0.0
        self.target = 0
        self.hovered = None
        self.card_height = 396.0
        self.card_width = self.card_height * 0.36
        self.applying = False
        self.error = ""
        self.wheel_remainder = 0
        self.animation = QVariantAnimation(self)
        self.animation.setDuration(240)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animation.valueChanged.connect(self._animate)
        self.applied.connect(self._applied)
        self.winId()  # Create the hidden HWND for hotkey and resume messages.

    def nativeEvent(self, event_type, message):
        msg = wintypes.MSG.from_address(int(message))
        if msg.message == TOGGLE_MESSAGE:
            QTimer.singleShot(0, self.toggle)
            return True, 0
        if msg.message == 0x0218 and msg.wParam in (7, 18):
            self.resumed.emit()
        return False, 0

    def read_collection(self):
        config = yaml.safe_load((CONFIG_DIR / "config.yaml").read_text(encoding="utf-8"))
        folders = config["widgets"]["wallpapers"]["options"]["image_path"]
        if isinstance(folders, str):
            folders = [folders]
        self.paths = sorted({
            path for folder in folders for path in Path(folder).expanduser().rglob("*")
            if path.is_file() and path.suffix.lower() in IMAGE_TYPES
        }, key=lambda path: str(path).casefold())
        self.error = "" if self.paths else "No wallpapers found"

    def prepare(self, area):
        self.read_collection()
        self.card_height = min(420.0, area.height() * 0.367)
        self.card_width = self.card_height * 0.36
        height = math.ceil(self.card_height + 48)
        self.setGeometry(area.x(), area.y() + (area.height() - height) // 2, area.width(), height)
        current = self.current_wallpaper()
        self.target = self.paths.index(current) if current in self.paths else len(self.paths) // 2
        self.offset = float(self.target)
        self.hovered = None
        self.wheel_remainder = 0
        dpr = self.devicePixelRatioF()
        wanted = set()
        for path in self.paths:
            key = (path, path.stat().st_mtime_ns, int(self.card_height * dpr))
            wanted.add(key)
            if key in self.pixmaps:
                continue
            reader = QImageReader(str(path))
            reader.setAutoTransform(True)
            size = reader.size()
            if not size.isValid():
                logging.warning("Unable to read wallpaper thumbnail: %s", path)
                continue
            reader.setScaledSize(size.scaled(
                QSize(round(self.card_width * dpr), round(self.card_height * dpr)),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
            ))
            image = reader.read()
            if not image.isNull():
                pixmap = QPixmap.fromImage(image)
                pixmap.setDevicePixelRatio(dpr)
                self.pixmaps[key] = pixmap
        self.pixmaps = {key: value for key, value in self.pixmaps.items() if key in wanted}
        self.by_path = {key[0]: value for key, value in self.pixmaps.items()}

    def toggle(self):
        if self.isVisible():
            self.hide()
            return
        try:
            screen = QApplication.screenAt(QCursor.pos()) or QApplication.primaryScreen()
            self.prepare(screen.geometry())
            self.show()
            self.raise_()
            self.activateWindow()
            self.setFocus()
        except Exception:
            logging.exception("Unable to open wallpaper gallery")

    def placements(self):
        count = len(self.paths)
        if not count:
            return []
        distances = sorted(
            (index, ((index - self.offset + count / 2) % count) - count / 2)
            for index in range(count)
        )
        distances.sort(key=lambda pair: pair[1])
        reach = max(1.0, min(9.0, (count - 1) / 2))
        scales = [0.40 + 0.60 * (1 + math.cos(math.pi * min(abs(d) / reach, 1))) / 2 for _, d in distances]
        widths = [self.card_width * scale for scale in scales]
        gap = 10.0
        centres = [widths[0] / 2]
        for before, after in zip(widths, widths[1:]):
            centres.append(centres[-1] + before / 2 + gap + after / 2)
        anchor = centres[min(range(count), key=lambda i: abs(distances[i][1]))]
        for position in range(count - 1):
            left, right = distances[position][1], distances[position + 1][1]
            if left <= 0 <= right:
                share = -left / (right - left)
                anchor = centres[position] * (1 - share) + centres[position + 1] * share
                break
        return [
            (index, QRectF(
                self.width() / 2 + centre - anchor - width / 2,
                (self.height() - self.card_height * scale) / 2,
                width, self.card_height * scale,
            ))
            for (index, _), centre, width, scale in zip(distances, centres, widths, scales)
        ]

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 1))
        for index, rect in self.placements():
            pixmap = self.by_path.get(self.paths[index])
            painter.save()
            painter.setClipRect(rect)
            if pixmap is not None:
                source = QRectF(pixmap.rect())
                desired = rect.width() / rect.height()
                if source.width() / source.height() > desired:
                    width = source.height() * desired
                    source.setLeft((source.width() - width) / 2)
                    source.setWidth(width)
                else:
                    height = source.width() / desired
                    source.setTop((source.height() - height) / 2)
                    source.setHeight(height)
                painter.drawPixmap(rect, pixmap, source)
            else:
                painter.fillRect(rect, QColor(50, 50, 50, 210))
            painter.restore()
            if index == self.hovered or (self.applying and index == self.target % len(self.paths)):
                painter.setPen(QPen(QColor(245, 245, 245, 220), 1.5))
                painter.drawRect(rect.adjusted(.75, .75, -.75, -.75))
        if self.error:
            bounds = QRectF(self.width() / 2 - 220, self.height() / 2 - 24, 440, 48)
            painter.fillRect(bounds, QColor(24, 24, 24, 235))
            painter.setPen(QColor("white"))
            painter.drawText(bounds, Qt.AlignmentFlag.AlignCenter, self.error)

    def _animate(self, value):
        self.offset = float(value)
        self.update()

    def navigate(self, step):
        if not self.paths or self.applying:
            return
        self.animation.stop()
        self.target += step
        self.animation.setStartValue(self.offset)
        self.animation.setEndValue(float(self.target))
        self.animation.start()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Left, Qt.Key.Key_A, Qt.Key.Key_W):
            self.navigate(-1)
        elif event.key() in (Qt.Key.Key_Right, Qt.Key.Key_D, Qt.Key.Key_S):
            self.navigate(1)
        elif event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if self.paths:
                self.apply(self.target % len(self.paths))
        elif event.key() == Qt.Key.Key_Escape:
            self.hide()
        else:
            super().keyPressEvent(event)

    def wheelEvent(self, event):
        delta = event.angleDelta()
        amount = delta.y() or delta.x()
        self.wheel_remainder += amount
        steps = int(self.wheel_remainder / 120)
        if steps:
            self.wheel_remainder -= steps * 120
            self.navigate(-steps)
        event.accept()

    def index_at(self, position):
        return next((index for index, rect in self.placements() if rect.contains(position)), None)

    def mouseMoveEvent(self, event):
        self.hovered = self.index_at(event.position())
        self.setCursor(Qt.CursorShape.PointingHandCursor if self.hovered is not None else Qt.CursorShape.ArrowCursor)
        self.update()

    def leaveEvent(self, event):
        self.hovered = None
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.BackButton:
            self.navigate(-1)
        elif event.button() == Qt.MouseButton.ForwardButton:
            self.navigate(1)
        elif self.index_at(event.position()) is None:
            self.hide()

    def mouseDoubleClickEvent(self, event):
        index = self.index_at(event.position())
        if event.button() == Qt.MouseButton.LeftButton and index is not None:
            self.apply(index)

    def apply(self, index):
        if self.applying:
            return
        self.applying = True
        path = self.paths[index]
        self.error = ""
        self.update()

        def run():
            try:
                result = subprocess.run([
                    "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                    str(CONFIG_DIR / "scripts" / "sync_wallpaper_desktops.ps1"), "-ImagePath", str(path),
                ], capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW, timeout=30)
                if result.returncode:
                    raise RuntimeError(result.stderr.decode(errors="replace"))
                self.applied.emit("")
            except Exception:
                logging.exception("Unable to apply wallpaper")
                self.applied.emit("Could not apply this wallpaper. Try again.")
        threading.Thread(target=run, daemon=True).start()

    def _applied(self, error):
        self.applying = False
        self.error = error
        if not error:
            self.hide()
        else:
            self.update()

    def changeEvent(self, event):
        if event.type() == QEvent.Type.ActivationChange and self.isVisible() and not self.isActiveWindow():
            self.hide()
        super().changeEvent(event)

    def closeEvent(self, event):
        event.ignore()
        self.hide()


def run_service(update_state, current_wallpaper):
    app = QApplication(sys.argv[:1])
    app.setQuitOnLastWindowClosed(False)
    gallery = WallpaperGallery(current_wallpaper)
    timer = QTimer(gallery)
    timer.timeout.connect(update_state)
    timer.start(300)
    update_state()
    from local_context import LocalContext
    context = LocalContext(CONFIG_DIR, gallery)
    gallery.resumed.connect(context.on_resume)
    QTimer.singleShot(5000, context.refresh)
    app.exec()
