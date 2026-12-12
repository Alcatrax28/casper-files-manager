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


if __name__ == '__main__':
    unittest.main()
