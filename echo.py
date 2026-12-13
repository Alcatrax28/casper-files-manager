"""
Echo - renaming utility : le module F4 de Casper - Files Manager, seul.

Même code que F4 (core/rename.py, gui/rename_page.py) : une correction profite
aux deux programmes. Préférences à part (favoris, largeurs, dossier de départ).
Mise à jour comme Casper (updater.py, même dépôt, même clé de signature) : le
binaire echo-renaming-utility et sa .sig sont joints à chaque release de Casper.
"""

import os
import sys
from pathlib import Path

from PySide6.QtCore import QLibraryInfo, QLocale, Qt, QTranslator
from PySide6.QtGui import QIcon, QKeySequence, QShortcut
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QMainWindow, QVBoxLayout, QWidget

import updater
from gui import widgets
from version import __version__

ECHO_NAME = "Echo - renaming utility"
ECHO_ID = "echo-renaming-utility"
_ROOT = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))


WINDOWS = sys.platform == 'win32'


def main():
    env = os.environ.get
    config = env('XDG_CONFIG_HOME') or (WINDOWS and env('APPDATA')) or Path.home() / '.config'
    cache = env('XDG_CACHE_HOME') or (WINDOWS and env('LOCALAPPDATA')) or Path.home() / '.cache'
    widgets.CONFIG_FILE = Path(config) / ECHO_ID / 'settings.ini'
    updater.ASSET_NAME = ECHO_ID + ('.exe' if WINDOWS else '')
    updater._CACHE_FILE = Path(cache) / ECHO_ID / 'update_check.json'
    if WINDOWS:
        updater._unlink(updater.old_exe())   # ancienne version laissée par la mise à jour
    else:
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
    from gui.update_banner import UpdateBanner
    win = QMainWindow()
    win.setWindowTitle(f"{ECHO_NAME} — v{__version__}")
    win.resize(1200, 800)
    page = RenamePage()
    banner = UpdateBanner()
    QShortcut(QKeySequence("F9"), win, activated=banner.install)
    win.menuBar().addMenu("&Aide").addAction("&Vérifier les mises à jour",
                                              lambda: banner.check(manual=True))
    logo = QLabel(pixmap=icon.pixmap(64, 64))
    title = QLabel(f"<b style='font-size:16pt'>{ECHO_NAME}</b>")
    head = QHBoxLayout()
    head.addWidget(logo)
    head.addWidget(title, 1, Qt.AlignVCenter)
    central = QWidget()
    lay = QVBoxLayout(central)
    lay.addLayout(head)
    lay.addWidget(banner)
    lay.addWidget(page, 1)
    win.setCentralWidget(central)

    def close(event):   # comme Casper : la tâche en cours finit proprement (journal d'annulation)
        for worker in (page.worker, banner.worker):
            if worker is not None and worker.isRunning():
                worker.cancel()
                worker.wait()
        event.accept()
    win.closeEvent = close
    win.show()
    banner.check()
    code = app.exec()
    if banner.restart_requested:
        updater.restart()   # remplace le processus : ne revient pas
    return code


if __name__ == "__main__":
    sys.exit(main())
