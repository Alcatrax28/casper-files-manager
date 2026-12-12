"""
F7 — Albums : photos où figurent les personnes ou animaux choisis, copiées ou déplacées
dans un dossier ; en option, visages choisis floutés (logique : core/albums.py).
"""

from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (QCheckBox, QHBoxLayout, QLabel, QLineEdit, QMessageBox,
                               QPushButton, QRadioButton, QSplitter, QTabWidget, QVBoxLayout,
                               QWidget)

from core import albums
from core import faces as fc

from .widgets import CheckTree, ProgressPanel, Worker, pick_dir

UNKNOWN = 'unknown'     # entrée « Visages inconnus » de la liste à flouter


def _fill(tree, entries, checked):
    """Remplit une liste à cocher [(textes, donnée)] en gardant les cases déjà cochées."""
    tree.blockSignals(True)
    tree.clear()
    for texts, tag in entries:
        it = tree.add(list(texts), tag)
        it.setCheckState(0, Qt.Checked if tag in checked else Qt.Unchecked)
    tree.blockSignals(False)


class AlbumPage(QWidget):
    def __init__(self):
        super().__init__()
        self.worker = None

        # ── Étiquettes : Personnes / Animaux ──
        self.people = CheckTree(["Personne", "Cadres"])
        self.animals = CheckTree(["Animal / espèce", "Cadres"])
        self.tabs = QTabWidget()
        self.tabs.addTab(self.people, "Personnes")
        self.tabs.addTab(self.animals, "Animaux")
        for tree in (self.people, self.animals):
            tree.itemChanged.connect(self._search)
        self.every = QRadioButton("Toutes les étiquettes cochées sur la photo")
        self.any = QRadioButton("Au moins une")
        self.every.setChecked(True)
        self.every.toggled.connect(self._search)
        left = QWidget()
        lv = QVBoxLayout(left)
        lv.setContentsMargins(0, 0, 0, 0)
        lv.addWidget(QLabel("Étiquettes (nommées dans F6) :"))
        lv.addWidget(self.tabs, 1)
        lv.addWidget(self.every)
        lv.addWidget(self.any)

        # ── Photos trouvées ──
        self.photos = CheckTree(["Photo", "Dossier"], paths=(0, 1))
        self.photos.itemChanged.connect(self._update_summary)
        self.photos.itemDoubleClicked.connect(
            lambda it, _c: QDesktopServices.openUrl(QUrl.fromLocalFile(str(it.data(0, Qt.UserRole)))))

        # ── Flou (option) ──
        self.blur = QCheckBox("Flouter les visages de :")
        self.blur.setToolTip("Option : les visages cochés ci-dessous sont rendus illisibles\n"
                             "dans l'album (et la position GPS retirée). Les originaux ne sont\n"
                             "jamais modifiés.")
        self.blur_list = CheckTree(["Visages à flouter"])
        self.blur.toggled.connect(self._update_summary)
        right = QWidget()
        rv = QVBoxLayout(right)
        rv.setContentsMargins(0, 0, 0, 0)
        rv.addWidget(self.blur)
        rv.addWidget(self.blur_list, 1)

        split = QSplitter()
        for w, stretch in ((left, 1), (self.photos, 2), (right, 1)):
            split.addWidget(w)
            split.setStretchFactor(split.count() - 1, stretch)

        # ── Destination ──
        self.copy = QRadioButton("Copier")
        self.move = QRadioButton("Déplacer")
        self.copy.setChecked(True)
        self.move.toggled.connect(self._update_summary)
        self.dest = QLineEdit(str(Path.home() / 'Images' / 'Albums'))
        browse = QPushButton("Parcourir…", clicked=self._browse)
        self.go_btn = QPushButton("Créer l'album", clicked=self._go)
        dest = QHBoxLayout()
        dest.addWidget(self.copy)
        dest.addWidget(self.move)
        dest.addWidget(QLabel("dans :"))
        dest.addWidget(self.dest, 1)
        dest.addWidget(browse)
        dest.addWidget(self.go_btn)

        self.progress = ProgressPanel()
        self.summary = QLabel()
        self.summary.setWordWrap(True)
        lay = QVBoxLayout(self)
        lay.addWidget(split, 1)
        lay.addWidget(self.summary)
        lay.addWidget(self.progress)
        lay.addLayout(dest)

    def showEvent(self, event):
        """Les noms ont pu changer dans F6 : listes rechargées à chaque affichage."""
        super().showEvent(event)
        if self.progress.busy:
            return
        conn = fc.connect()
        try:
            people = fc.people(conn, 'face')
            animals = fc.people(conn, 'animal')
            species = [(kind, label, conn.execute("SELECT COUNT(*) FROM faces WHERE kind = ? "
                                                  "AND ignored = 0", (kind,)).fetchone()[0])
                       for kind, label in fc.SPECIES.items()]
        finally:
            conn.close()
        _fill(self.people, [((name, str(ok + todo)), pid)            # catégories : pas d'album
                            for pid, name, ok, todo, _, is_cat in people if not is_cat],
              set(self.people.checked()))
        _fill(self.animals, [((name, str(ok + todo)), pid) for pid, name, ok, todo, *_ in animals]
              + [((label, str(n)), kind) for kind, label, n in species if n],
              set(self.animals.checked()))
        _fill(self.blur_list, [((name,), pid) for pid, name, *_ in people]   # catégories comprises
              + [(("Visages inconnus",), UNKNOWN)],
              set(self.blur_list.checked()))
        self._search()

    def _search(self):
        tags = self.people.checked() + self.animals.checked()
        conn = fc.connect()
        try:
            paths = fc.photos_with(conn, tags, every=self.every.isChecked())
        finally:
            conn.close()
        self.photos.blockSignals(True)
        self.photos.clear()
        for p in paths:
            self.photos.add([p.name, str(p.parent)], p)
        self.photos.blockSignals(False)
        self._update_summary()

    def _update_summary(self, *_):
        n, total = len(self.photos.checked()), self.photos.topLevelItemCount()
        self.blur_list.setEnabled(self.blur.isChecked() and not self.progress.busy)
        if not (self.people.topLevelItemCount() or self.animals.topLevelItemCount()):
            self.summary.setText("Aucune personne ni aucun animal : commencez par F6.")
        elif not (self.people.checked() or self.animals.checked()):
            self.summary.setText("Cochez une ou plusieurs étiquettes.")
        else:
            blur = self.blur.isChecked()
            how = ("Les photos sont déplacées" + (" dans « original », les versions floutées dans "
                                                  "« flou »." if blur else ".")
                   if self.move.isChecked() else
                   "Les photos sont copiées" + (", visages choisis floutés" if blur else "")
                   + " : les originaux ne bougent pas.")
            self.summary.setText(f"{n} photo(s) cochée(s) sur {total}. {how}")
        self.go_btn.setEnabled(n > 0 and not self.progress.busy)

    def _browse(self):
        d = pick_dir(self, "Dossier de l'album", self.dest.text())
        if d:
            self.dest.setText(d)

    def _go(self):
        dest = Path(self.dest.text()).expanduser()
        paths = self.photos.checked()
        move = self.move.isChecked()
        if move and QMessageBox.question(
                self, "Déplacer les photos",
                f"Déplacer {len(paths)} photo(s) dans « {dest} » ?\nElles quitteront leur dossier "
                "actuel (leurs visages et leurs noms les suivent).") != QMessageBox.Yes:
            return
        blur = None
        if self.blur.isChecked():
            targets = self.blur_list.checked()
            conn = fc.connect()
            try:
                blur = fc.blur_boxes(conn, paths, [t for t in targets if t != UNKNOWN],
                                     unknown=UNKNOWN in targets)
            finally:
                conn.close()
        self.worker = Worker(albums.make_album, paths, dest, move=move, blur=blur)
        self.progress.run(self.worker, lambda s: self._on_done(s, dest),
                          disable=(self.go_btn, self.tabs, self.photos, self.blur, self.blur_list,
                                   self.copy, self.move),
                          on_finished=self._update_summary)

    def _on_done(self, s, dest):
        if s['moved']:      # base des visages à jour avant de relire les listes
            conn = fc.connect()
            try:
                fc.moved(conn, s['moved'])
            finally:
                conn.close()
        verb = "déplacée(s)" if self.move.isChecked() else "copiée(s)"
        lines = [f"{s['done']} photo(s) {verb} dans {dest}."]
        if s['blurred']:
            lines.append(f"{s['blurred']} photo(s) floutée(s).")
        if s['identical']:
            lines.append(f"{s['identical']} déjà présente(s), ignorée(s).")
        if s['cancelled']:
            lines.append("Opération interrompue.")
        if s['errors']:
            lines.append(f"{len(s['errors'])} erreur(s) :")
            lines += [f"  {p.name} : {msg}" for p, msg in s['errors'][:10]]
        box = QMessageBox.warning if s['errors'] else QMessageBox.information
        box(self, "Album", "\n".join(lines))
        if s['moved']:
            self._search()      # les photos déplacées ont changé de dossier
