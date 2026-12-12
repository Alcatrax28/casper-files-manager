"""F8 : envoi vers le téléphone, simulé par un dossier."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from core import push
from tests.test_backup import FakeMount


class PushTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.a, self.b, self.phone = root / "a", root / "b", root / "phone"
        for d in (self.a, self.b):
            d.mkdir()
        (self.a / "x.jpg").write_bytes(b"x" * 10)
        (self.a / "y.mp4").write_bytes(b"y" * 20)
        (self.b / "x.jpg").write_bytes(b"autre x")      # même nom, autre contenu

    def tearDown(self):
        self.tmp.cleanup()

    def test_send_twice_no_duplicates(self):
        files = [self.a / "x.jpg", self.a / "y.mp4", self.b / "x.jpg"]
        target = self.phone / "Pictures/Casper"
        s = push.send(files, target)
        self.assertEqual((s['sent'], s['skipped'], s['errors']), (3, 0, []))
        self.assertEqual(sorted(p.name for p in target.iterdir()), ["x.jpg", "x_1.jpg", "y.mp4"])
        s = push.send(files[:2], target)                 # relance : rien ne repart
        self.assertEqual((s['sent'], s['skipped']), (0, 2))

    def test_connection_drop_retries_then_stops(self):
        mount = FakeMount(self.phone)
        real, calls = push._copy, []

        def flaky(src, tmp, cancelled, on_chunk):
            calls.append(src)
            if len(calls) == 1:
                mount.alive = False
                raise OSError(107, "Transport endpoint is not connected")
            real(src, tmp, cancelled, on_chunk)

        with mock.patch.object(push, '_copy', flaky):
            s = push.send([self.a / "x.jpg"], self.phone / "P", mount)
        self.assertEqual((s['sent'], mount.remounts, s['conn_lost']), (1, 1, False))
        self.assertEqual([p.name for p in (self.phone / "P").iterdir()], ["x.jpg"])  # pas de reste

    def test_page_several_folders_and_select_all(self):
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance() or QApplication([])
        from gui import push_page
        page = push_page.PushPage()
        page._searched = True
        for d in (self.a, self.b):
            with mock.patch.object(push_page, 'pick_dir', lambda *a, d=d: str(d)):
                page._add_folder()
        self.assertEqual(len(page.files.checked()), 3)
        page.all.setChecked(False)
        self.assertEqual(page.files.checked(), [])
        page.all.setChecked(True)
        page.folders.setCurrentRow(1)
        page._remove_folder()
        self.assertEqual(sorted(p.name for p in page.files.checked()), ["x.jpg", "y.mp4"])
        page.device.addItem("Tel", "id")
        page._update()
        self.assertTrue(page.send_btn.isEnabled())


if __name__ == '__main__':
    unittest.main()
