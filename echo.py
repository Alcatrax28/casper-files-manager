"""
Echo - renaming utility : le module F4 de Casper - Files Manager, seul.

Même code que F4 (core/rename.py, gui/rename_page.py) : une correction profite
aux deux programmes. Préférences à part (favoris, largeurs, dossier de départ).
"""

import os
import sys
from pathlib import Path

from PySide6.QtCore import QLibraryInfo, QLocale, Qt, QTranslator
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QMainWindow, QVBoxLayout, QWidget

from gui import widgets
from version import __version__

ECHO_NAME = "Echo - renaming utility"
ECHO_ID = "echo-renaming-utility"
_ROOT = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))


def main():
    widgets.CONFIG_FILE = (Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config')
                           / ECHO_ID / 'settings.ini')
    os.environ.setdefault('QT_QPA_PLATFORMTHEME', 'xdgdesktopportal')   # dialogues natives (KDE)
    app = QApplication(sys.argv)
    translator = QTranslator(app)
    if translator.load(QLocale.system(), 'qtbase', '_',
                       QLibraryInfo.path(QLibraryInfo.TranslationsPath)):
        app.installTranslator(translator)
    app.setApplicationName(ECHO_NAME)
    icon = QIcon(str(_ROOT / 'echo.png'))
    app.setWindowIcon(icon)
    from gui.rename_page import RenamePage     # après CONFIG_FILE : la page lit ses préférences
    win = QMainWindow()
    win.setWindowTitle(f"{ECHO_NAME} — v{__version__}")
    win.resize(1200, 800)
    page = RenamePage()
    logo = QLabel(pixmap=icon.pixmap(64, 64))
    title = QLabel(f"<b style='font-size:16pt'>{ECHO_NAME}</b>")
    head = QHBoxLayout()
    head.addWidget(logo)
    head.addWidget(title, 1, Qt.AlignVCenter)
    central = QWidget()
    lay = QVBoxLayout(central)
    lay.addLayout(head)
    lay.addWidget(page, 1)
    win.setCentralWidget(central)

    def close(event):   # comme Casper : la tâche en cours finit proprement (journal d'annulation)
        if page.worker is not None and page.worker.isRunning():
            page.worker.cancel()
            page.worker.wait()
        event.accept()
    win.closeEvent = close
    win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
