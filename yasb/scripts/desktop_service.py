"""Hidden event loop for wallpaper state and startup/resume location refresh."""

from ctypes import wintypes
import os
from pathlib import Path
import sys

# Reuse YASB's Qt runtime for timers and Windows power notifications.
QT_LIB = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "YASB" / "lib"
_dll_handles = [
    os.add_dll_directory(str(path))
    for path in (QT_LIB.parent, QT_LIB / "PyQt6" / "Qt6" / "bin") if path.is_dir()
]
sys.path.insert(0, str(QT_LIB))

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import QApplication, QWidget

CONFIG_DIR = Path(__file__).resolve().parent.parent


class ResumeWindow(QWidget):
    resumed = pyqtSignal()
    time_changed = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Win11Rice Desktop Service")
        self.setWindowFlags(Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint)
        self.winId()  # Hidden top-level HWND receives Windows power broadcasts.

    def nativeEvent(self, event_type, message):
        msg = wintypes.MSG.from_address(int(message))
        if msg.message == 0x0218 and msg.wParam in (7, 18):
            self.resumed.emit()
        elif msg.message in (0x001E, 0x001A):  # WM_TIMECHANGE, WM_SETTINGCHANGE
            self.time_changed.emit()
        return False, 0


def run_service(update_state):
    app = QApplication(sys.argv[:1])
    app.setQuitOnLastWindowClosed(False)
    window = ResumeWindow()
    timer = QTimer(window)
    timer.timeout.connect(update_state)
    timer.start(300)
    update_state()
    from local_context import LocalContext
    context = LocalContext(CONFIG_DIR, window)
    window.resumed.connect(context.on_resume)
    window.time_changed.connect(context.on_time_change)
    QTimer.singleShot(5000, context.refresh)
    app.exec()
