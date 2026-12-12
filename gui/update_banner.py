"""
F9 — Mise à jour : fenêtre avec les nouveautés (Installer maintenant / Plus tard),
bannière qui reste tant qu'elle n'est pas installée, vérification à la demande
(menu Aide). Logique : updater.py.
"""

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QFrame, QHBoxLayout, QLabel,
                               QMessageBox, QPushButton, QTextBrowser, QVBoxLayout)

import updater
from version import __version__

from .widgets import ProgressPanel, Worker


def _check(manual, progress, cancelled):
    return updater.check_now() if manual else updater.check()


def ask(parent, latest, notes, mode):
    """Fenêtre « mise à jour disponible » avec les nouveautés. True : installer maintenant."""
    dlg = QDialog(parent)
    dlg.setWindowTitle("Mise à jour disponible")
    dlg.resize(700, 520)
    if mode == 'binary':
        how = ("Le binaire sera téléchargé depuis GitHub, vérifié (SHA-256 et signature du "
               "mainteneur), puis le programme redémarrera.")
    elif mode == 'git':
        how = ("Les sources seront mises à jour jusqu'au tag de la release, s'il est signé par "
               "le mainteneur, puis le programme redémarrera.")
    else:
        how = ("Installation automatique impossible ici (dossier du programme non inscriptible, "
               "ou lancement hors binaire / dépôt git) : téléchargez-la depuis GitHub.")
    head = QLabel(f"<b>Nouvelle version : v{__version__} → {latest}</b><br>{how}")
    head.setWordWrap(True)
    body = QTextBrowser()
    body.setOpenExternalLinks(True)
    body.setMarkdown(notes or "*Pas de notes de version.*")
    buttons = QDialogButtonBox()
    buttons.addButton("Installer maintenant" if mode else "Ouvrir la page de téléchargement",
                      QDialogButtonBox.AcceptRole)
    buttons.addButton("Plus tard", QDialogButtonBox.RejectRole)
    buttons.accepted.connect(dlg.accept)
    buttons.rejected.connect(dlg.reject)
    lay = QVBoxLayout(dlg)
    lay.addWidget(head)
    lay.addWidget(QLabel("Nouveautés :"))
    lay.addWidget(body, 1)
    lay.addWidget(buttons)
    return dlg.exec() == QDialog.Accepted


def _install(mode, tag, progress, cancelled):
    """Retourne (True, tag installé) ou (False, message) — jamais d'exception."""
    try:
        if mode == 'binary':
            def on_bytes(got, total):
                if cancelled():   # install_binary nettoie son fichier temporaire
                    raise InterruptedError("annulé")
                progress("Téléchargement…", got - 1, total,
                         f"{got / 1e6:.1f} / {total / 1e6:.1f} Mo")
            return True, updater.install_binary(on_bytes)
        progress("Mise à jour des sources (tag signé)…", 0, 0, "")
        updater.install_git(tag)
        return True, None
    except updater.UpdateError as e:
        return False, "Téléchargement annulé." if cancelled() else str(e)


class UpdateBanner(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.worker = None
        self.latest = None
        self.restart_requested = False
        self.setStyleSheet("UpdateBanner { background: #f5c518; border-radius: 4px; }"
                           "UpdateBanner QLabel { color: black; }")
        self.text = QLabel()
        self.install_btn = QPushButton("Installer  (F9)", clicked=self.install)
        row = QHBoxLayout()
        row.addWidget(self.text, 1)
        row.addWidget(self.install_btn)
        self.progress = ProgressPanel()
        lay = QVBoxLayout(self)
        lay.addLayout(row)
        lay.addWidget(self.progress)
        self.hide()

    def check(self, manual=False):
        """
        Vérification en tâche de fond. Au lancement : cache 24 h, silencieuse hors
        ligne. manual (menu Aide) : toujours en ligne, et le résultat est toujours dit.
        """
        if self.worker and self.worker.isRunning():
            return
        self.worker = Worker(_check, manual)
        self._result = None
        self.worker.succeeded.connect(lambda r: setattr(self, '_result', r))
        # Traité une fois le fil terminé : install() refuse tant qu'une tâche tourne
        self.worker.finished.connect(lambda: self._on_checked(self._result, manual))
        self.worker.start()

    def _on_checked(self, result, manual=False):
        ok, latest = (result or (False, None)) if manual else (True, result)
        if latest:
            self.latest = latest
            self.text.setText(f"<b>Mise à jour disponible :</b> v{__version__} → {latest}")
            self.show()
            self.install()
        elif not manual:
            pass
        elif not ok:
            QMessageBox.warning(self, "Mise à jour", "GitHub est injoignable : vérification "
                                "impossible pour le moment (connexion Internet ?).")
        else:
            QMessageBox.information(self, "Mise à jour",
                                    f"Vous utilisez la dernière version (v{__version__}).")

    def install(self):
        """Montre les nouveautés ; installe si l'utilisateur le choisit (sinon : plus tard)."""
        if not self.latest or (self.worker and self.worker.isRunning()):
            return
        mode = updater.install_mode()
        if not ask(self.window(), self.latest, updater.notes(), mode):
            return   # la bannière reste : Installer (F9) à tout moment
        if mode is None:
            QDesktopServices.openUrl(QUrl(updater.RELEASES_URL))
            return
        self.worker = Worker(_install, mode, self.latest)
        self.progress.run(self.worker, self._on_installed, disable=(self.install_btn,))

    def _on_installed(self, result):
        ok, info = result
        if not ok:
            QMessageBox.warning(self, "Mise à jour échouée",
                                f"{info}\n\nLa version actuelle reste installée et fonctionnelle.")
            return
        QMessageBox.information(self, "Mise à jour installée",
                                f"{info or self.latest} installée.\nLe programme va redémarrer.")
        self.restart_requested = True
        self.window().close()
