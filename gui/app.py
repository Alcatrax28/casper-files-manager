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
from version import APP_ID, APP_NAME, OLD_ID, __version__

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
from .widgets import default, settings, work_dir

# PyInstaller extrait les données dans sys._MEIPASS
_ROOT = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent.parent))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} — v{__version__}")
        self.resize(1100, 720)

        self.backup_page, self.sort_page, self.push_page = BackupPage(), SortPage(), PushPage()
        pages = [
            ("F1", "Télécharger", self.backup_page),
            ("F2", "Doublons", DuplicatesPage()),
            ("F3", "Convertir", ConvertPage()),
            ("F4", "Renommer", RenamePage()),
            ("F5", "Trier", self.sort_page),
            ("F6", "Visages et animaux", FacesPage()),
            ("F7", "Albums", AlbumPage()),
            ("F8", "Envoyer au téléphone", self.push_page),
        ]

        prefs_menu = self.menuBar().addMenu("&Préférences")
        prefs_menu.addAction("&Emplacements par défaut…", self.edit_preferences)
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
        """Dossier de travail (fenêtres Parcourir…) et emplacements par défaut de F1, F5 et F8."""
        dlg = QDialog(self)
        dlg.setWindowTitle("Préférences")
        dlg.resize(650, 0)
        lay = QVBoxLayout(dlg)
        rows = {}
        for key, title, hint, value, on_phone in (
                ('work_dir', "Dossier de travail",
                 "Les fenêtres de choix de dossier (Parcourir…) s'ouvrent ici.", work_dir(), False),
                ('download_dir', "Téléchargement (F1)", "Destination sur le PC.",
                 default('download_dir'), False),
                ('sort_dir', "Sauvegardes (F5 Trier)", "Destination des photos et des vidéos.",
                 default('sort_dir'), False),
                ('push_dir', "Envoi au téléphone (F8)",
                 "Dossier sur le téléphone, relatif à son stockage (DCIM si vide).",
                 default('push_dir'), True)):
            edit = QLineEdit(value)
            edit.setPlaceholderText("Aucun : valeur d'origine du module")
            row = QHBoxLayout()
            row.addWidget(edit, 1)
            if not on_phone:
                row.addWidget(QPushButton("Parcourir…", clicked=lambda _=False, e=edit, t=title: e.setText(
                    QFileDialog.getExistingDirectory(dlg, t, e.text()) or e.text())))
            row.addWidget(QPushButton("Effacer", clicked=edit.clear))
            lay.addWidget(QLabel(f"<b>{title}</b><br>{hint}"))
            lay.addLayout(row)
            rows[key] = edit
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
                                   accepted=dlg.accept, rejected=dlg.reject)
        lay.addWidget(buttons)
        if dlg.exec() != QDialog.Accepted:
            return
        values = {k: e.text().strip() for k, e in rows.items()}
        for k in ('work_dir', 'download_dir', 'sort_dir'):
            if values[k]:
                values[k] = str(Path(values[k]).expanduser())
        bad = values['work_dir'] and not Path(values['work_dir']).is_dir()
        if bad:
            QMessageBox.warning(self, "Préférences", f"« {values['work_dir']} » n'est pas un dossier.")
            return
        for k, v in values.items():
            settings().setValue(k, v)
        # Pages déjà ouvertes : les champs prennent tout de suite les nouveaux emplacements
        if values['download_dir']:
            self.backup_page.dest.setText(values['download_dir'])
        if values['sort_dir']:
            self.sort_page.dst_photos[0].setText(values['sort_dir'])
            self.sort_page.dst_videos[0].setText(values['sort_dir'])
        self.push_page.target.setText(values['push_dir'] or 'DCIM')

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


def migrate_data():
    """
    Renommage du programme (v2.7.0) : préférences, base des visages et cache
    suivent le nouveau nom au premier lancement. Rien n'est écrasé.
    """
    home = Path.home()
    for var, default in (('XDG_CONFIG_HOME', home / '.config'),
                         ('XDG_DATA_HOME', home / '.local' / 'share'),
                         ('XDG_CACHE_HOME', home / '.cache')):
        base = Path(os.environ.get(var) or default)
        old, new = base / OLD_ID, base / APP_ID
        if old.is_dir() and not new.exists():
            try:
                old.rename(new)
            except OSError:
                pass    # autre disque, droits… : l'ancien dossier reste, rien n'est perdu


def main():
    migrate_data()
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
