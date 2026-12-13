"""F4 : chaîne d'étapes ordonnée, favoris, filtres, renommage depuis la page."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QInputDialog, QMessageBox

from core import rename as rn
from gui import widgets


def _wait(worker):
    while worker.isRunning() or not worker.isFinished():
        QApplication.processEvents()
    QApplication.processEvents()


class RenamePageTest(unittest.TestCase):
    def setUp(self):
        self.app = QApplication.instance() or QApplication([])
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        p = mock.patch.object(widgets, 'CONFIG_FILE', self.d / "settings.ini")
        p.start()
        self.addCleanup(p.stop)
        self.lib = self.d / "photos"
        (self.lib / "sous").mkdir(parents=True)
        for n in ("a.jpg", "b.jpg", "notes.txt", "sous/c.jpg"):
            (self.lib / n).write_text(n)
        from gui.rename_page import RenamePage
        self.page = RenamePage()
        self.page._goto(str(self.lib))

    def new_names(self):
        return [it.text(1) for it in self.page._rows()]

    def test_steps_order_favorites_filters_and_apply(self):
        pg = self.page
        pg.mask.setText("*.jpg")
        pg._load()
        pg._add_step({**rn.new_step('prefix'), 'text': "IMG_"})
        pg._add_step(rn.new_step('number'))
        pg._refresh()
        self.assertEqual(self.new_names(), ["1_IMG_a.jpg", "2_IMG_b.jpg"])     # notes.txt filtré
        pg._move(-1)                                                          # numéro avant le préfixe
        pg._refresh()
        self.assertEqual(self.new_names(), ["IMG_1_a.jpg", "IMG_2_b.jpg"])
        pg.step_list.item(0).setCheckState(Qt.Unchecked)                               # numérotation désactivée
        pg._refresh()
        self.assertEqual(self.new_names(), ["IMG_a.jpg", "IMG_b.jpg"])

        with mock.patch.object(QInputDialog, 'getText', lambda *a, **k: ("Photos", True)):
            pg._save_favorite()
        pg.step_list.clear()
        pg.steps.clear()
        pg._refresh()
        self.assertEqual(self.new_names(), ["—", "—"])
        pg.favorites.setCurrentText("Photos")
        pg._load_favorite()
        pg._refresh()
        self.assertEqual(self.new_names(), ["IMG_a.jpg", "IMG_b.jpg"])

        pg.recursive.setChecked(True)
        pg._load()
        self.assertEqual(len(pg._rows()), 3)
        with mock.patch.object(QMessageBox, 'question', lambda *a, **k: QMessageBox.Yes), \
                mock.patch.object(QMessageBox, 'information'):
            pg._apply()
            _wait(pg.worker)
        self.assertEqual(sorted(p.relative_to(self.lib).as_posix() for p in self.lib.rglob('*.jpg')),
                         ["IMG_a.jpg", "IMG_b.jpg", "sous/IMG_c.jpg"])
        self.assertTrue(rn.has_undo(self.lib))

    def test_column_and_splitter_sizes_remembered(self):
        from gui.rename_page import RenamePage
        pg = self.page
        pg.resize(1200, 800)
        pg.show()
        QApplication.processEvents()
        pg.table.setColumnWidth(0, 123)                      # → sectionResized → sauvegarde
        top = pg._layout['f4/top']
        top.setSizes([400, 800])
        top.splitterMoved.emit(400, 1)
        sizes = top.sizes()
        pg.close()
        again = RenamePage()
        again.resize(1200, 800)
        again.show()
        QApplication.processEvents()
        self.assertEqual(again.table.columnWidth(0), 123)
        self.assertEqual(again._layout['f4/top'].sizes(), sizes)
        again.close()


if __name__ == '__main__':
    unittest.main()
