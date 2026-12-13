"""
F4 — Renommage en lot : dossiers à gauche, fichiers et nouveaux noms à droite,
chaîne d'étapes ordonnée en bas (logique : core/rename.py).
"""

import json
import re
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QDateTime, QDir, Qt, QTimer
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QCheckBox, QComboBox,
                               QDateTimeEdit, QDialog, QDialogButtonBox, QFileSystemModel,
                               QFormLayout, QGroupBox, QHBoxLayout, QInputDialog, QLabel,
                               QLineEdit, QListWidget, QListWidgetItem, QMenu, QMessageBox,
                               QPlainTextEdit, QPushButton, QRadioButton, QSpinBox, QSplitter,
                               QToolButton, QTreeView, QTreeWidget, QTreeWidgetItem,
                               QVBoxLayout, QWidget)

from core import rename as rn

from .widgets import ProgressPanel, Worker, mono, settings, work_dir

PATH = Qt.UserRole
KEY = Qt.UserRole + 1        # valeur de tri d'une colonne (taille en octets, date…)
GREY = QBrush(QColor(128, 128, 128))
ORANGE = QBrush(QColor(210, 120, 0))
FAVORITES = 'rename_favorites'


class Item(QTreeWidgetItem):
    """Ligne du tableau : tri par la valeur KEY si elle existe (taille, date), sinon par le texte."""

    def __lt__(self, other):
        col = self.treeWidget().sortColumn()
        a, b = self.data(col, KEY), other.data(col, KEY)
        if a is not None and b is not None:
            return a < b
        return self.text(col).lower() < other.text(col).lower()


def _summary(step):
    """Libellé d'une étape dans la liste : « Préfixe : IMG_ »."""
    label, _, fields = rn.STEPS[step['type']]
    for f in fields:
        v = step.get(f['key'])
        if f['kind'] == 'text' and v:
            return f"{label} : {v}"
        if f['kind'] == 'choice':
            return f"{label} : {f['extra'][v]}"
    return label


class RenamePage(QWidget):
    def __init__(self):
        super().__init__()
        self.worker = None
        self.root = None
        self.plan = []
        self.steps = {}           # id → étape ; l'ordre est celui de la liste
        self._next_id = 0
        self._read = set()        # entrées dont les métadonnées sont déjà en cache

        # ── Dossiers ──
        self.path = QLineEdit()
        self.path.setFont(mono())
        self.path.returnPressed.connect(lambda: self._goto(self.path.text()))
        self.fs = QFileSystemModel(self)
        self.fs.setFilter(QDir.AllDirs | QDir.NoDotAndDotDot)
        self.fs.setRootPath('/')
        self.dirs = QTreeView()
        self.dirs.setModel(self.fs)
        for c in (1, 2, 3):
            self.dirs.hideColumn(c)
        self.dirs.setHeaderHidden(True)
        self.dirs.selectionModel().currentChanged.connect(
            lambda idx, _old: self._open(Path(self.fs.filePath(idx))))
        left = QWidget()
        lv = QVBoxLayout(left)
        lv.setContentsMargins(0, 0, 0, 0)
        lv.addWidget(self.path)
        lv.addWidget(self.dirs, 1)

        # ── Fichiers ──
        self.table = QTreeWidget()
        self.table.setRootIsDecorated(False)
        self.table.setHeaderLabels(["Nom", "Nouveau nom", "Taille", "Modifié", "Dossier"])
        self.table.setSortingEnabled(True)
        self.table.sortByColumn(0, Qt.AscendingOrder)
        self.table.header().sortIndicatorChanged.connect(lambda *_: self._schedule())
        self.table.itemChanged.connect(lambda *_: self._schedule())
        self.table.setColumnWidth(0, 300)
        self.table.setColumnWidth(1, 300)
        files_box = QWidget()
        fv = QVBoxLayout(files_box)
        fv.setContentsMargins(0, 0, 0, 0)
        fv.addWidget(self.table, 1)
        checks = QHBoxLayout()
        checks.addWidget(QPushButton("Tout cocher", clicked=lambda: self._check_all(True)))
        checks.addWidget(QPushButton("Tout décocher", clicked=lambda: self._check_all(False)))
        self.summary = QLabel()
        checks.addWidget(self.summary, 1)
        fv.addLayout(checks)

        top = QSplitter()
        top.addWidget(left)
        top.addWidget(files_box)
        top.setStretchFactor(1, 3)

        # ── Étapes ──
        self.step_list = QListWidget()
        self.step_list.setDragDropMode(QAbstractItemView.InternalMove)
        self.step_list.model().rowsMoved.connect(lambda *_: self._schedule())
        self.step_list.itemChanged.connect(self._step_toggled)
        self.step_list.currentItemChanged.connect(lambda *_: self._edit_step())
        add = QToolButton(text="Ajouter ▾", popupMode=QToolButton.InstantPopup)
        menu = QMenu(add)
        for kind, (label, desc, _) in rn.STEPS.items():
            menu.addAction(label, lambda k=kind: self._add_step(rn.new_step(k))).setToolTip(desc)
        menu.setToolTipsVisible(True)
        add.setMenu(menu)
        up = QPushButton("↑", clicked=lambda: self._move(-1))
        down = QPushButton("↓", clicked=lambda: self._move(1))
        remove = QPushButton("Retirer", clicked=self._remove_step)
        for b in (up, down):
            b.setFixedWidth(32)
        sb = QHBoxLayout()
        for w in (add, up, down, remove):
            sb.addWidget(w)
        sb.addStretch()
        self.favorites = QComboBox()
        self.favorites.activated.connect(self._load_favorite)
        fb = QHBoxLayout()
        fb.addWidget(QLabel("Favoris :"))
        fb.addWidget(self.favorites, 1)
        fb.addWidget(QPushButton("Enregistrer…", clicked=self._save_favorite))
        fb.addWidget(QPushButton("Supprimer", clicked=self._delete_favorite))
        self.steps_box = steps_box = QGroupBox("Étapes — appliquées de haut en bas (glisser pour réordonner)")
        sv = QVBoxLayout(steps_box)
        sv.addWidget(self.step_list, 1)
        sv.addLayout(sb)
        sv.addLayout(fb)

        self.params_box = QGroupBox("Réglages de l'étape")
        self.params = QFormLayout(self.params_box)
        self.error = QLabel()
        self.error.setStyleSheet("color: #c0392b")
        self.error.setWordWrap(True)

        # ── Filtres ──
        self.mask = QLineEdit()
        self.mask.setPlaceholderText("*.jpg; *.heic   (vide = tout)")
        self.regex = QLineEdit()
        self.regex.setPlaceholderText("expression régulière cherchée dans le nom")
        self.files_on = QCheckBox("Fichiers", checked=True)
        self.dirs_on = QCheckBox("Dossiers")
        self.recursive = QCheckBox("Sous-dossiers")
        self.name_len = (self._spin(0, 999, 0), self._spin(0, 999, 0))
        self.path_len = (self._spin(0, 9999, 0), self._spin(0, 9999, 0))
        self.filters = filt = QGroupBox("Filtres")
        ff = QFormLayout(filt)
        ff.addRow("Masque :", self.mask)
        ff.addRow("Regex :", self.regex)
        kinds = QHBoxLayout()
        for w in (self.files_on, self.dirs_on, self.recursive):
            kinds.addWidget(w)
        ff.addRow("", kinds)
        for label, (lo, hi) in (("Longueur du nom :", self.name_len),
                                ("Longueur du chemin :", self.path_len)):
            row = QHBoxLayout()
            row.addWidget(QLabel("min"))
            row.addWidget(lo)
            row.addWidget(QLabel("max (0 = sans)"))
            row.addWidget(hi)
            ff.addRow(label, row)
        for w in (self.mask, self.regex):
            w.textChanged.connect(self._schedule_load)
        for w in (self.files_on, self.dirs_on, self.recursive):
            w.toggled.connect(self._schedule_load)
        for w in (*self.name_len, *self.path_len):
            w.valueChanged.connect(self._schedule_load)

        # ── Actions ──
        self.date_btn = QPushButton("Date de prise de vue…", clicked=self._shot_date)
        if not rn.has_exiftool():
            self.date_btn.setEnabled(False)
            self.date_btn.setToolTip("Nécessite exiftool (paquet perl-image-exiftool).")
        self.undo_btn = QPushButton("Annuler le dernier renommage", clicked=self._undo)
        self.apply_btn = QPushButton("Renommer", clicked=self._apply)
        self.apply_btn.setDefault(True)
        actions = QVBoxLayout()
        actions.addWidget(filt)
        actions.addStretch()
        actions.addWidget(self.date_btn)
        actions.addWidget(self.undo_btn)
        actions.addWidget(self.apply_btn)

        bottom = QHBoxLayout()
        bottom.addWidget(steps_box, 3)
        pv = QVBoxLayout()
        pv.addWidget(self.params_box)
        pv.addWidget(self.error)
        pv.addStretch()
        bottom.addLayout(pv, 3)
        bottom.addLayout(actions, 3)
        bottom_w = QWidget()
        bottom_w.setLayout(bottom)

        split = QSplitter(Qt.Vertical)
        split.addWidget(top)
        split.addWidget(bottom_w)
        split.setStretchFactor(0, 3)
        split.setStretchFactor(1, 2)

        self.progress = ProgressPanel()
        lay = QVBoxLayout(self)
        lay.addWidget(split, 1)
        lay.addWidget(self.progress)

        # Aperçu recalculé 250 ms après la dernière frappe ; liste rechargée de même
        self.timer = QTimer(self, singleShot=True, interval=250, timeout=self._refresh)
        self.load_timer = QTimer(self, singleShot=True, interval=250, timeout=self._load)
        self._fill_favorites()
        self._edit_step()
        self._goto(work_dir() or str(Path.home() / 'Images'))

        # Largeurs choisies à la souris (séparateurs, colonnes) : gardées pour la prochaine fois
        self._layout = {'f4/top': top, 'f4/split': split, 'f4/columns': self.table.header()}
        prefs = settings()
        for key, w in self._layout.items():
            if state := prefs.value(key):
                w.restoreState(state)
        self.table.setSortingEnabled(True)   # restoreState peut changer la colonne de tri
        top.splitterMoved.connect(self._save_layout)
        split.splitterMoved.connect(self._save_layout)
        self.table.header().sectionResized.connect(self._save_layout)
        self.table.header().sortIndicatorChanged.connect(self._save_layout)

    def _save_layout(self, *_):
        prefs = settings()
        for key, w in self._layout.items():
            prefs.setValue(key, w.saveState())

    @staticmethod
    def _spin(lo, hi, val):
        s = QSpinBox()
        s.setRange(lo, hi)
        s.setValue(val)
        return s

    # ── Dossiers et fichiers ─────────────────────────────────────────────────

    def _goto(self, folder):
        folder = Path(folder).expanduser()
        if not folder.is_dir():
            return
        idx = self.fs.index(str(folder))
        self.dirs.setCurrentIndex(idx)       # → _open via currentChanged
        self.dirs.scrollTo(idx)
        self._open(folder)

    def _open(self, folder):
        if folder == self.root or self.progress.busy:
            return
        self.root = folder
        self.path.setText(str(folder))
        self._load()

    def _schedule_load(self, *_):
        if not self.progress.busy:
            self.load_timer.start()

    def _load(self):
        if self.root is None:
            return
        self.error.clear()
        try:
            entries = rn.list_entries(
                self.root, self.recursive.isChecked(), self.files_on.isChecked(),
                self.dirs_on.isChecked(), self.mask.text(), self.regex.text(),
                tuple(s.value() for s in self.name_len), tuple(s.value() for s in self.path_len))
        except re.error as e:
            self.error.setText(f"Filtre regex invalide : {e}")
            return
        except OSError as e:
            self.error.setText(f"Dossier illisible : {e}")
            entries = []
        self.table.blockSignals(True)
        self.table.setSortingEnabled(False)
        self.table.clear()
        f = mono()
        for p in entries:
            try:
                st = p.stat()
            except OSError:
                continue
            is_dir = p.is_dir()
            it = Item([p.name + ("/" if is_dir else ""), "",
                       "" if is_dir else f"{st.st_size / 1024:,.0f} Ko".replace(",", " "),
                       datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M"),
                       str(p.parent.relative_to(self.root)) if p.parent != self.root else ""])
            it.setData(0, PATH, p)
            it.setData(2, KEY, -1 if is_dir else st.st_size)
            it.setData(3, KEY, st.st_mtime)
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
            it.setCheckState(0, Qt.Checked)
            for c in (0, 1, 4):
                it.setFont(c, f)
            self.table.addTopLevelItem(it)
        self.table.setSortingEnabled(True)
        self.table.blockSignals(False)
        self._refresh()

    def _rows(self):
        return [self.table.topLevelItem(i) for i in range(self.table.topLevelItemCount())]

    def _check_all(self, on):
        self.table.blockSignals(True)
        for it in self._rows():
            it.setCheckState(0, Qt.Checked if on else Qt.Unchecked)
        self.table.blockSignals(False)
        self._refresh()

    def _checked(self):
        """Entrées cochées dans l'ordre affiché (tri du tableau = ordre de numérotation)."""
        return [it.data(0, PATH) for it in self._rows() if it.checkState(0) == Qt.Checked]

    # ── Étapes ───────────────────────────────────────────────────────────────

    def _ordered_steps(self):
        return [self.steps[self.step_list.item(i).data(Qt.UserRole)]
                for i in range(self.step_list.count())]

    def _add_step(self, step, select=True):
        sid, self._next_id = self._next_id, self._next_id + 1
        self.steps[sid] = step
        it = QListWidgetItem(_summary(step))
        it.setData(Qt.UserRole, sid)
        it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
        it.setCheckState(Qt.Checked if step.get('on', True) else Qt.Unchecked)
        self.step_list.addItem(it)
        if select:
            self.step_list.setCurrentItem(it)
        self._schedule()

    def _step_toggled(self, it):
        self.steps[it.data(Qt.UserRole)]['on'] = it.checkState() == Qt.Checked
        self._schedule()

    def _move(self, delta):
        row = self.step_list.currentRow()
        if row < 0 or not 0 <= row + delta < self.step_list.count():
            return
        it = self.step_list.takeItem(row)
        self.step_list.insertItem(row + delta, it)
        self.step_list.setCurrentItem(it)
        self._schedule()

    def _remove_step(self):
        it = self.step_list.currentItem()
        if it:
            del self.steps[it.data(Qt.UserRole)]
            self.step_list.takeItem(self.step_list.row(it))
            self._schedule()

    def _edit_step(self):
        """Formulaire de l'étape sélectionnée, construit d'après sa description (rn.STEPS)."""
        while self.params.rowCount():
            self.params.removeRow(0)
        it = self.step_list.currentItem()
        if it is None:
            self.params_box.setTitle("Réglages de l'étape")
            self.params.addRow(QLabel("Ajoutez une étape avec « Ajouter ▾ »."))
            return
        step = self.steps[it.data(Qt.UserRole)]
        label, desc, fields = rn.STEPS[step['type']]
        self.params_box.setTitle(label)
        hint = QLabel(desc)
        hint.setWordWrap(True)
        hint.setStyleSheet("color: palette(placeholder-text)")
        self.params.addRow(hint)
        widgets = {}

        def changed(key, value):
            step[key] = value
            it.setText(_summary(step))
            for k, (w, f) in widgets.items():
                if f['when']:
                    self.params.setRowVisible(w, step[f['when'][0]] in f['when'][1])
            self._schedule()

        for f in fields:
            k, v = f['key'], step[f['key']]
            if f['kind'] == 'text':
                w = QLineEdit(v)
                w.textChanged.connect(lambda t, k=k: changed(k, t))
            elif f['kind'] == 'int':
                w = self._spin(*f['extra'], v)
                w.valueChanged.connect(lambda n, k=k: changed(k, n))
            elif f['kind'] == 'choice':
                w = QComboBox()
                w.addItems(f['extra'])
                w.setCurrentIndex(v)
                w.currentIndexChanged.connect(lambda n, k=k: changed(k, n))
            elif f['kind'] == 'bool':
                w = QCheckBox(f['label'], checked=v)
                w.toggled.connect(lambda b, k=k: changed(k, b))
            else:   # lines
                edit = QPlainTextEdit(v)
                edit.setFont(mono())
                edit.textChanged.connect(lambda e=edit, k=k: changed(k, e.toPlainText()))
                paste = QPushButton("Coller le presse-papiers", clicked=lambda _=False, e=edit:
                                    e.setPlainText(QApplication.clipboard().text()))
                w = QWidget()
                box = QVBoxLayout(w)
                box.setContentsMargins(0, 0, 0, 0)
                box.addWidget(edit)
                box.addWidget(paste)
            self.params.addRow("" if f['kind'] == 'bool' else f['label'], w)
            widgets[k] = (w, f)
        if fields:      # visibilité initiale des champs conditionnels
            changed(fields[0]['key'], step[fields[0]['key']])

    # ── Favoris (préférences) ────────────────────────────────────────────────

    def _favorites(self):
        try:
            return json.loads(settings().value(FAVORITES, '{}') or '{}')
        except ValueError:
            return {}

    def _fill_favorites(self):
        self.favorites.clear()
        self.favorites.addItem("—")
        self.favorites.addItems(sorted(self._favorites()))

    def _save_favorite(self):
        name, ok = QInputDialog.getText(self, "Favori", "Nom de cette chaîne d'étapes :",
                                        text=self.favorites.currentText().strip("—"))
        if ok and name.strip():
            favs = self._favorites()
            favs[name.strip()] = self._ordered_steps()
            settings().setValue(FAVORITES, json.dumps(favs, ensure_ascii=False))
            self._fill_favorites()
            self.favorites.setCurrentText(name.strip())

    def _delete_favorite(self):
        favs = self._favorites()
        if favs.pop(self.favorites.currentText(), None) is not None:
            settings().setValue(FAVORITES, json.dumps(favs, ensure_ascii=False))
            self._fill_favorites()

    def _load_favorite(self, _=None):
        steps = self._favorites().get(self.favorites.currentText())
        if steps is None:
            return
        self.step_list.clear()
        self.steps.clear()
        for s in steps:
            if s.get('type') in rn.STEPS:   # complété des réglages apparus depuis
                self._add_step({**rn.new_step(s['type']), **s}, select=False)
        self.step_list.setCurrentRow(0)

    # ── Aperçu ───────────────────────────────────────────────────────────────

    def _schedule(self):
        if not self.progress.busy:
            self.timer.start()

    def _refresh(self):
        self.undo_btn.setEnabled(not self.progress.busy and self.root is not None
                                 and rn.has_undo(self.root))
        checked, steps = self._checked(), self._ordered_steps()
        self.error.clear()
        try:
            transform = rn.pipeline(steps, checked)
        except re.error as e:
            self.error.setText(f"Expression régulière invalide : {e}")
            self._on_plan([])
            return
        if rn.needs_metadata(steps) and not self._read.issuperset(checked):
            # Première lecture des dates / propriétés : peut être long → en arrière-plan.
            # Ensuite le cache répond tout de suite, la saisie n'est plus interrompue.
            self._read.update(checked)
            self._start(Worker(rn.plan, checked, transform), self._on_plan)
        else:
            self._on_plan(rn.plan(checked, transform))

    def _on_plan(self, plan):
        self.plan = plan
        by_path = {p: (new, conflict) for p, new, conflict in plan}
        self.table.blockSignals(True)
        for it in self._rows():
            new, conflict = by_path.get(it.data(0, PATH), (None, False))
            it.setText(1, f"{new}   (nom déjà pris → suffixe ajouté)" if conflict else (new or "—"))
            it.setForeground(1, ORANGE if conflict else GREY if not new else QBrush())
            it.setForeground(0, QBrush() if new else GREY)
        self.table.blockSignals(False)
        n = sum(1 for _, new, _ in plan if new)
        self.summary.setText(f"{n} renommage(s) / {self.table.topLevelItemCount()} élément(s)")
        self.apply_btn.setEnabled(bool(n) and not self.progress.busy)

    # ── Application ──────────────────────────────────────────────────────────

    def _start(self, worker, on_done):
        self.worker = worker
        self.progress.run(worker, on_done,
                          disable=(self.apply_btn, self.undo_btn, self.date_btn, self.table,
                                   self.dirs, self.path, self.steps_box, self.params_box,
                                   self.filters),
                          on_finished=self._done)

    def _done(self):
        self.undo_btn.setEnabled(self.root is not None and rn.has_undo(self.root))
        self.date_btn.setEnabled(rn.has_exiftool())
        n = sum(1 for _, new, _ in self.plan if new)
        self.apply_btn.setEnabled(bool(n))

    def _apply(self):
        n = sum(1 for _, new, _ in self.plan if new)
        if QMessageBox.question(self, "Confirmer", f"Renommer {n} élément(s) ?\n\n"
                                "Annulable ensuite avec « Annuler le dernier renommage ».") \
                != QMessageBox.Yes:
            return
        self._start(Worker(rn.apply, self.root, self.plan), lambda r: self._report(r, "renommé(s)"))

    def _undo(self):
        if QMessageBox.question(self, "Annuler le renommage",
                                "Restaurer les noms d'origine de ce dossier ?") == QMessageBox.Yes:
            self._start(Worker(rn.undo, self.root), lambda r: self._report(r, "restauré(s)"))

    def _report(self, result, verb):
        ok, errors, cancelled = result
        lines = [f"{ok} élément(s) {verb}."]
        if errors:
            lines.append(f"{errors} erreur(s) (fichier absent ou nom déjà pris).")
        if cancelled:
            lines.append("Opération annulée en cours de route.")
        QMessageBox.information(self, "Terminé", "\n".join(lines))
        QTimer.singleShot(0, self._load)   # recharge les noms à jour

    # ── Date de prise de vue ─────────────────────────────────────────────────

    def _shot_date(self):
        files = [p for p in self._checked() if p.is_file()]
        if not files:
            return
        dlg = QDialog(self)
        dlg.setWindowTitle("Date de prise de vue")
        shift = QRadioButton("Décaler de :", checked=True)
        days, hours, minutes = (self._spin(-3650, 3650, 0), self._spin(-23, 23, 0),
                                self._spin(-59, 59, 0))
        fixed = QRadioButton("Fixer à :")
        when = QDateTimeEdit(QDateTime.currentDateTime())
        when.setDisplayFormat("yyyy-MM-dd HH:mm:ss")
        when.setCalendarPopup(True)
        row = QHBoxLayout()
        for w, unit in ((days, "jours"), (hours, "heures"), (minutes, "minutes")):
            row.addWidget(w)
            row.addWidget(QLabel(unit))
        form = QFormLayout()
        form.addRow(QLabel(f"{len(files)} fichier(s) coché(s). Toutes les dates EXIF / vidéo sont "
                           "modifiées, sans réencoder (exiftool).\nPour corriger un appareil mal "
                           "réglé (fuseau horaire, heure d'été) : décaler."))
        form.addRow(shift, row)
        form.addRow(fixed, when)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
                                   accepted=dlg.accept, rejected=dlg.reject)
        form.addRow(buttons)
        dlg.setLayout(form)
        if dlg.exec() != QDialog.Accepted:
            return
        if shift.isChecked():
            secs = days.value() * 86400 + hours.value() * 3600 + minutes.value() * 60
            if not secs:
                return
            kw, what = {'shift': secs}, "décaler la date de prise de vue"
        else:
            value = when.dateTime().toPython()
            kw, what = {'value': value}, f"fixer la date de prise de vue au {value:%Y-%m-%d %H:%M:%S}"
        if QMessageBox.question(self, "Confirmer", f"{what.capitalize()} de {len(files)} fichier(s) ?"
                                "\n\nLes fichiers sont modifiés sur place.") != QMessageBox.Yes:
            return

        def done(r):
            ok, errors, cancelled = r
            lines = [f"{ok} fichier(s) modifié(s)."]
            if errors:
                lines.append(f"{errors} fichier(s) non modifié(s) (format sans EXIF ?).")
            if cancelled:
                lines.append("Opération annulée en cours de route.")
            QMessageBox.information(self, "Date de prise de vue", "\n".join(lines))
            QTimer.singleShot(0, self._refresh)
        self._start(Worker(rn.set_shot_date, files, **kw), done)
