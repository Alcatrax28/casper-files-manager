"""Briques partagées : tâche de fond annulable, panneau de progression animé, liste à cocher."""

import os
import threading
from pathlib import Path

from PySide6.QtCore import QSettings, QThread, Qt, QTimer, Signal
from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import (QFileDialog, QHBoxLayout, QLabel, QMessageBox, QProgressBar,
                               QPushButton, QTreeWidget, QTreeWidgetItem,
                               QVBoxLayout, QWidget)

from version import APP_ID

CONFIG_FILE = (Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config'))
               / APP_ID / 'settings.ini')


def settings():
    """Préférences de l'utilisateur (fichier INI dans ~/.config)."""
    return QSettings(str(CONFIG_FILE), QSettings.IniFormat)


def work_dir():
    """Dossier de travail par défaut (menu Préférences), '' s'il n'est pas choisi ou n'existe plus."""
    d = settings().value('work_dir', '') or ''
    return d if d and Path(d).is_dir() else ''


def default(key, fallback=''):
    """Emplacement par défaut choisi dans Préférences (download_dir, sort_dir, push_dir)."""
    return settings().value(key, '') or fallback


def pick_dir(parent, title, current=''):
    """Choix d'un dossier : la fenêtre s'ouvre dans le dossier de travail, sinon sur current."""
    return QFileDialog.getExistingDirectory(parent, title, work_dir() or current)


def mono():
    """Police à chasse fixe choisie dans le système : noms de fichiers lisibles et alignés."""
    return QFontDatabase.systemFont(QFontDatabase.FixedFont)


_CAT = [
    " /\\_/\\ \n( ^.^ )~ ",
    " /\\_/\\ \n( -.^ )  ",
    " /\\_/\\ \n( ^.^ )~~",
    " /\\_/\\ \n( ^.- )  ",
]


class Worker(QThread):
    """Exécute fn(progress=…, cancelled=…) hors du thread graphique."""
    # object et non int : un total en octets dépasse vite 2^31 (entier Qt 32 bits)
    progressed = Signal(str, object, object, str)
    succeeded = Signal(object)
    failed = Signal(str)

    def __init__(self, fn, *args, **kwargs):
        super().__init__()
        self._call = lambda: fn(*args, progress=self.progressed.emit,
                                cancelled=self._cancel.is_set, **kwargs)
        self._cancel = threading.Event()

    def cancel(self):
        self._cancel.set()

    def is_cancelled(self):
        return self._cancel.is_set()

    def run(self):
        try:
            self.succeeded.emit(self._call())
        except Exception as e:  # remonte à l'UI au lieu de tuer le thread en silence
            self.failed.emit(f"{type(e).__name__} : {e}")


class ProgressPanel(QWidget):
    """Chat animé + barre + fichier en cours + bouton Annuler, visible pendant une tâche."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._frame = 0
        self._worker = None
        self.cat = QLabel()
        self.cat.setFont(QFont("monospace"))
        self.label = QLabel()
        self.label.setStyleSheet("font-weight: bold")
        self.bar = QProgressBar()
        self.file = QLabel()
        self.file.setStyleSheet("color: palette(placeholder-text)")
        self.file.setFont(mono())
        self.cancel_btn = QPushButton("Annuler")
        self.cancel_btn.clicked.connect(self._on_cancel)

        top = QHBoxLayout()
        top.addWidget(self.cat)
        top.addWidget(self.label, 1)
        top.addWidget(self.cancel_btn)
        lay = QVBoxLayout(self)
        lay.addLayout(top)
        lay.addWidget(self.bar)
        lay.addWidget(self.file)

        self._timer = QTimer(self, interval=150, timeout=self._tick)
        self._tick()
        self.hide()

    @property
    def busy(self):
        return self._worker is not None

    def run(self, worker, on_done, disable=(), on_finished=None):
        """
        Lance worker : grise `disable` pendant la tâche, appelle on_done(résultat),
        affiche les erreurs, puis réactive et appelle on_finished().
        """
        self._worker = worker
        worker.progressed.connect(self._on_progress)
        worker.succeeded.connect(on_done)
        worker.failed.connect(lambda msg: QMessageBox.critical(self.window(), "Erreur", msg))
        # _finish d'abord : `busy` est déjà faux quand on_finished s'exécute
        worker.finished.connect(self._finish)
        worker.finished.connect(lambda: [w.setEnabled(True) for w in disable])
        if on_finished:
            worker.finished.connect(on_finished)
        for w in disable:
            w.setEnabled(False)
        self.label.setText("Préparation…")
        self.file.clear()
        self.bar.setRange(0, 0)   # indéterminé tant qu'aucun total n'est connu
        self.cancel_btn.setEnabled(True)
        self.cancel_btn.setText("Annuler")
        self._timer.start()
        self.show()
        worker.start()

    def _on_progress(self, label, i, total, name):
        """i : élément en cours (0…total-1) ou octets déjà traités ; total = 0 → indéterminé."""
        self.label.setText(label)
        if total:
            self.bar.setRange(0, 1000)
            self.bar.setValue(min(1000, (i + 1) * 1000 // total))
        else:
            self.bar.setRange(0, 0)
        self.file.setText(name)

    def _on_cancel(self):
        self._worker.cancel()
        self.cancel_btn.setEnabled(False)
        self.cancel_btn.setText("Annulation…")

    def _tick(self):
        self.cat.setText(_CAT[self._frame])
        self._frame = (self._frame + 1) % len(_CAT)

    def _finish(self):
        self._timer.stop()
        self.hide()
        self._worker = None


class CheckTree(QTreeWidget):
    """
    Liste plate à cases à cocher ; chaque ligne porte une donnée (Qt.UserRole).
    Les colonnes paths (noms de fichiers, dossiers) s'affichent en police à chasse fixe.
    """

    def __init__(self, headers, paths=()):
        super().__init__()
        self.setRootIsDecorated(False)
        self.setHeaderLabels(headers)
        self.paths, self.mono = paths, mono()

    def add(self, texts, data):
        it = QTreeWidgetItem(texts)
        it.setData(0, Qt.UserRole, data)
        it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
        it.setCheckState(0, Qt.Checked)
        for c in self.paths:
            it.setFont(c, self.mono)
        self.addTopLevelItem(it)
        return it

    def items(self):
        return [self.topLevelItem(i) for i in range(self.topLevelItemCount())]

    def checked(self):
        return [it.data(0, Qt.UserRole) for it in self.items() if it.checkState(0) == Qt.Checked]

    def set_all(self, state):
        """Coche / décoche tout, puis émet un seul itemChanged (pas un par ligne)."""
        self.blockSignals(True)
        for it in self.items():
            it.setCheckState(0, Qt.Checked if state else Qt.Unchecked)
        self.blockSignals(False)
        if self.topLevelItemCount():
            self.itemChanged.emit(self.topLevelItem(0), 0)
