"""F8 — Envoi de photos / vidéos d'un ou plusieurs dossiers du PC vers le téléphone."""

from html import escape
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QCheckBox, QComboBox, QHBoxLayout, QLabel, QLineEdit,
                               QListWidget, QPushButton, QSplitter, QVBoxLayout, QWidget)

from core import backup as bk
from core import kdeconnect, push

from .widgets import CheckTree, ProgressPanel, Worker, default, mono, pick_dir

MEDIA = bk.PHOTO_EXT | bk.VIDEO_EXT


class PushPage(QWidget):
    def __init__(self):
        super().__init__()
        self.worker = None
        self._searched = False

        # ── Téléphone ──
        self.device = QComboBox()
        self.device.setMinimumWidth(260)
        self.refresh_btn = QPushButton("Actualiser", clicked=self._refresh)
        self.device_status = QLabel()
        dev = QHBoxLayout()
        dev.addWidget(QLabel("Téléphone :"))
        dev.addWidget(self.device)
        dev.addWidget(self.refresh_btn)
        dev.addWidget(self.device_status, 1)

        # ── Dossiers du PC ──
        self.folders = QListWidget()
        self.folders.setFont(mono())
        add = QPushButton("Ajouter un dossier…", clicked=self._add_folder)
        self.remove_btn = QPushButton("Retirer", clicked=self._remove_folder)
        btns = QHBoxLayout()
        btns.addWidget(add)
        btns.addWidget(self.remove_btn)
        left = QWidget()
        lv = QVBoxLayout(left)
        lv.setContentsMargins(0, 0, 0, 0)
        lv.addWidget(QLabel("Dossiers à envoyer :"))
        lv.addWidget(self.folders, 1)
        lv.addLayout(btns)

        # ── Fichiers ──
        self.all = QCheckBox("Tout sélectionner")
        self.all.setChecked(True)
        self.all.toggled.connect(lambda on: self.files.set_all(on))
        self.files = CheckTree(["Fichier", "Dossier"], paths=(0, 1))
        self.files.itemChanged.connect(self._update)
        right = QWidget()
        rv = QVBoxLayout(right)
        rv.setContentsMargins(0, 0, 0, 0)
        rv.addWidget(self.all)
        rv.addWidget(self.files, 1)

        split = QSplitter()
        split.addWidget(left)
        split.addWidget(right)
        split.setStretchFactor(1, 2)

        # ── Destination ──
        self.target = QLineEdit(default('push_dir', 'DCIM'))   # DCIM : lu par la galerie
        self.send_btn = QPushButton("Envoyer", clicked=self._send)
        dest = QHBoxLayout()
        dest.addWidget(QLabel("Dossier sur le téléphone :"))
        dest.addWidget(self.target, 1)
        dest.addWidget(self.send_btn)

        self.progress = ProgressPanel()
        self.summary = QLabel()
        self.report = QLabel()
        self.report.setWordWrap(True)
        lay = QVBoxLayout(self)
        lay.addLayout(dev)
        lay.addWidget(split, 1)
        lay.addWidget(self.summary)
        lay.addWidget(self.progress)
        lay.addWidget(self.report)
        lay.addLayout(dest)
        self._update()

    def showEvent(self, event):
        if not self._searched:      # kdeconnect-cli interrogé à la première ouverture
            self._searched = True
            self._refresh()
        super().showEvent(event)

    # ── Téléphone ────────────────────────────────────────────────────────────

    def _run(self, worker, on_done):
        self.worker = worker
        self.progress.run(worker, on_done,
                          disable=(self.refresh_btn, self.device, self.folders, self.remove_btn,
                                   self.all, self.files, self.target, self.send_btn),
                          on_finished=self._update)

    def _refresh(self):
        self.device_status.setText("Recherche…")
        self._run(Worker(lambda progress, cancelled: kdeconnect.list_devices()), self._on_devices)

    def _on_devices(self, devices):
        self.device.clear()
        if devices is None:
            self.device_status.setText("⚠ kdeconnect-cli est introuvable : installez KDE Connect.")
        elif not devices:
            self.device_status.setText("Aucun téléphone joignable : ouvrez KDE Connect sur le "
                                       "téléphone, puis « Actualiser ».")
        else:
            for d in devices:
                self.device.addItem(d['name'], d['id'])
            self.device_status.setText(f"{len(devices)} appareil(s) joignable(s).")

    # ── Dossiers et fichiers ─────────────────────────────────────────────────

    def _add_folder(self):
        d = pick_dir(self, "Dossier à envoyer")
        if d and not self.folders.findItems(d, Qt.MatchExactly):
            self.folders.addItem(d)
            self._list_files()

    def _remove_folder(self):
        for it in self.folders.selectedItems():
            self.folders.takeItem(self.folders.row(it))
        self._list_files()

    def _list_files(self):
        """Médias de chaque dossier (sans sous-dossiers), cochés selon « Tout sélectionner »."""
        self.files.blockSignals(True)
        self.files.clear()
        for i in range(self.folders.count()):
            folder = Path(self.folders.item(i).text())
            try:
                entries = sorted(folder.iterdir())
            except OSError:
                entries = []     # dossier supprimé ou démonté entre-temps
            for p in entries:
                if p.suffix.lower() in MEDIA and not p.name.startswith('.') and p.is_file():
                    self.files.add([p.name, str(folder)], p).setCheckState(
                        0, Qt.Checked if self.all.isChecked() else Qt.Unchecked)
        self.files.blockSignals(False)
        self._update()

    def _update(self, *_):
        n, total = len(self.files.checked()), self.files.topLevelItemCount()
        self.summary.setText(f"{n} fichier(s) coché(s) sur {total}." if self.folders.count()
                             else "Ajoutez un ou plusieurs dossiers.")
        self.send_btn.setEnabled(n > 0 and self.device.count() > 0 and not self.progress.busy)

    # ── Envoi ────────────────────────────────────────────────────────────────

    def _send(self):
        self.report.clear()
        self._run(Worker(push.push, self.device.currentData(), self.files.checked(),
                         self.target.text()), self._on_done)

    def _on_done(self, s):
        lines = [f"<b>Envoi vers {escape(self.device.currentText())}</b> — "
                 f"dossier : {escape(s['target'])}",
                 f"✔ {s['sent']} fichier(s) envoyé(s)",
                 f"↷ {s['skipped']} déjà sur le téléphone, ignoré(s)"]
        if s['cancelled']:
            lines.append("⚠ Annulé — le fichier en cours a été abandonné.")
        if s['conn_lost']:
            lines.append("⚠ Connexion au téléphone perdue et non rétablie après 5 min. "
                         "Relancez : ce qui est déjà envoyé sera ignoré.")
        if s['errors']:
            lines.append(f"✗ {len(s['errors'])} erreur(s) :")
            lines += [f"&nbsp;&nbsp;• {escape(name)} : {escape(err)}" for name, err in s['errors'][:10]]
        self.report.setText("<br>".join(lines))
