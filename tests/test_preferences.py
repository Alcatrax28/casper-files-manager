"""Préférences : dossier de travail où s'ouvrent les fenêtres de choix de dossier."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QDialog, QFileDialog, QLineEdit

from gui import widgets
from gui.app import MainWindow


class WorkDirTest(unittest.TestCase):
    def setUp(self):
        self.app = QApplication.instance() or QApplication([])
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        p = mock.patch.object(widgets, 'CONFIG_FILE', self.root / "settings.ini")
        p.start()
        self.addCleanup(p.stop)
        self.starts = []
        p = mock.patch.object(QFileDialog, 'getExistingDirectory',
                              lambda _p, _t, start: self.starts.append(start) or "")
        p.start()
        self.addCleanup(p.stop)

    def test_dialogs_open_in_work_dir_once_set(self):
        widgets.pick_dir(None, "t", "/champ")
        self.assertEqual(self.starts[-1], "/champ")                    # pas de préférence

        win = MainWindow()
        with mock.patch.object(QDialog, 'exec', lambda d: (
                d.findChild(QLineEdit).setText(str(self.root)) or QDialog.Accepted)):
            win.edit_preferences()
        self.assertEqual(widgets.work_dir(), str(self.root))
        widgets.pick_dir(None, "t", "/champ")
        self.assertEqual(self.starts[-1], str(self.root))

        self.root.joinpath("disparu").mkdir()
        widgets.settings().setValue('work_dir', str(self.root / "disparu"))
        self.root.joinpath("disparu").rmdir()
        self.assertEqual(widgets.work_dir(), "")                       # dossier supprimé : ignoré

    def test_default_locations_fill_pages(self):
        win = MainWindow()
        self.assertEqual(win.push_page.target.text(), "DCIM")          # rien de choisi

        def fill(d):
            edits = d.findChildren(QLineEdit)
            for e, v in zip(edits, ["", str(self.root / "tel"), str(self.root / "tri"), "DCIM/Casper"]):
                e.setText(v)
            return QDialog.Accepted
        with mock.patch.object(QDialog, 'exec', fill):
            win.edit_preferences()
        self.assertEqual(win.backup_page.dest.text(), str(self.root / "tel"))
        self.assertEqual(win.sort_page.dst_videos[0].text(), str(self.root / "tri"))
        self.assertEqual(win.push_page.target.text(), "DCIM/Casper")
        win2 = MainWindow()                                             # au prochain lancement
        self.assertEqual((win2.backup_page.dest.text(), win2.sort_page.dst_photos[0].text(),
                          win2.push_page.target.text()),
                         (str(self.root / "tel"), str(self.root / "tri"), "DCIM/Casper"))


if __name__ == '__main__':
    unittest.main()
