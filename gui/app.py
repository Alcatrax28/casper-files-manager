"""Fenêtre principale : barre latérale des modules + pages empilées."""

import os
import sys
from pathlib import Path

from PySide6.QtCore import QLibraryInfo, QLocale, Qt, QTranslator
from PySide6.QtGui import QIcon, QKeySequence, QShortcut
from PySide6.QtWidgets import (QApplication, QDialog, QDialogButtonBox, QFileDialog,
                               QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
                               QMainWindow, QMessageBox, QPushButton, QStackedWidget, QVBoxLayout, QWidget)

import updater
from version import APP_NAME, __version__

from .album_page import AlbumPage
from .backup_page import BackupPage
from .changelog_page import ChangelogPage
from .convert_page import ConvertPage
from .duplicates_page import DuplicatesPage
from .faces_page import FacesPage
from .push_page import PushPage
from .rename_page import RenamePage
from .sort_page import SortPage
from .update_banner import UpdateBanner
from .widgets import settings, work_dir

# PyInstaller extrait les données dans sys._MEIPASS
_ROOT = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent.parent))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} — v{__version__}")
        self.resize(1100, 720)

        pages = [
            ("F1", "Télécharger", BackupPage()),
            ("F2", "Doublons", DuplicatesPage()),
            ("F3", "Convertir", ConvertPage()),
            ("F4", "Renommer", RenamePage()),
            ("F5", "Trier", SortPage()),
            ("F6", "Visages et animaux", FacesPage()),
            ("F7", "Albums", AlbumPage()),
            ("F8", "Envoyer au téléphone", PushPage()),
        ]

        prefs_menu = self.menuBar().addMenu("&Préférences")
        prefs_menu.addAction("&Dossier de travail par défaut…", self.edit_preferences)
        help_menu = self.menuBar().addMenu("&Aide")
        help_menu.addAction("&Changelog", self.show_changelog)
        help_menu.addAction("&Vérifier les mises à jour", lambda: self.banner.check(manual=True))

        self.nav = QListWidget()
        self.nav.setFixedWidth(210)
        self.stack = QStackedWidget()
        for i, (key, label, page) in enumerate(pages):
            self.nav.addItem(QListWidgetItem(f"{key}   {label}"))
            self.stack.addWidget(page)
            # Raccourcis F1…F8
            QShortcut(QKeySequence(key), self, activated=lambda i=i: self.nav.setCurrentRow(i))
        self.nav.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.nav.setCurrentRow(0)

        logo = QLabel()
        logo.setPixmap(QIcon(str(_ROOT / 'icon.png')).pixmap(96, 96))
        logo.setAlignment(Qt.AlignCenter)
        side = QVBoxLayout()
        side.addWidget(logo)
        side.addWidget(self.nav, 1)

        self.banner = UpdateBanner()
        QShortcut(QKeySequence("F9"), self, activated=self.banner.install)
        right = QVBoxLayout()
        right.addWidget(self.banner)
        right.addWidget(self.stack, 1)

        central = QWidget()
        lay = QHBoxLayout(central)
        lay.addLayout(side)
        lay.addLayout(right, 1)
        self.setCentralWidget(central)

    def edit_preferences(self):
        """Dossier de travail : là où s'ouvrent toutes les fenêtres de choix de dossier."""
        dlg = QDialog(self)
        dlg.setWindowTitle("Préférences")
        dlg.resize(600, 0)
        edit = QLineEdit(work_dir())
        edit.setPlaceholderText("Aucun : chaque fenêtre s'ouvre sur le dossier du champ")
        browse = QPushButton("Parcourir…", clicked=lambda: edit.setText(
            QFileDialog.getExistingDirectory(dlg, "Dossier de travail", edit.text()) or edit.text()))
        clear = QPushButton("Effacer", clicked=edit.clear)
        row = QHBoxLayout()
        row.addWidget(edit, 1)
        row.addWidget(browse)
        row.addWidget(clear)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
                                   accepted=dlg.accept, rejected=dlg.reject)
        lay = QVBoxLayout(dlg)
        lay.addWidget(QLabel("<b>Dossier de travail par défaut</b><br>Les fenêtres de choix de "
                             "dossier (Parcourir…) s'ouvrent dans ce dossier."))
        lay.addLayout(row)
        lay.addWidget(buttons)
        if dlg.exec() != QDialog.Accepted:
            return
        d = edit.text().strip()
        if d and not Path(d).expanduser().is_dir():
            QMessageBox.warning(self, "Préférences", f"« {d} » n'est pas un dossier.")
            return
        settings().setValue('work_dir', str(Path(d).expanduser()) if d else '')

    def show_changelog(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Changelog")
        dlg.resize(800, 600)
        buttons = QDialogButtonBox(QDialogButtonBox.Close, rejected=dlg.reject)
        lay = QVBoxLayout(dlg)
        lay.addWidget(ChangelogPage())
        lay.addWidget(buttons)
        dlg.exec()

    def closeEvent(self, event):
        # Un QThread détruit en cours d'exécution fait avorter le processus :
        # on arrête proprement la tâche (après le fichier en cours) pour que
        # ses écritures finales — journal d'annulation du renommage — aient lieu.
        holders = [self.stack.widget(i) for i in range(self.stack.count())] + [self.banner]
        for holder in holders:
            worker = getattr(holder, 'worker', None)
            if worker is not None and worker.isRunning():
                worker.cancel()
                worker.wait()
        event.accept()


def main():
    # Qt embarqué par PySide6 ne charge pas l'intégration Plasma du système :
    # le portail XDG fournit les fenêtres de dialogue natives (KDE), en français.
    os.environ.setdefault('QT_QPA_PLATFORMTHEME', 'xdgdesktopportal')
    app = QApplication(sys.argv)
    # Boutons et textes standard de Qt (Oui/Non, Annuler…) dans la langue du système
    translator = QTranslator(app)
    if translator.load(QLocale.system(), 'qtbase', '_',
                       QLibraryInfo.path(QLibraryInfo.TranslationsPath)):
        app.installTranslator(translator)
    app.setApplicationName(APP_NAME)
    app.setWindowIcon(QIcon(str(_ROOT / 'icon.png')))
    win = MainWindow()
    win.show()
    win.banner.check()   # ici et pas dans MainWindow : les tests n'appellent pas GitHub
    code = app.exec()
    if win.banner.restart_requested:
        updater.restart()   # remplace le processus : ne revient pas
    return code
