"""Changelog (menu Aide) et bannière de mise à jour (F9), sans réseau."""

import os
import unittest
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QEventLoop, QTimer
from PySide6.QtWidgets import QApplication, QMessageBox

import updater
from core.changelog import ENTRIES
from gui import update_banner
from gui.app import MainWindow
from gui.changelog_page import to_html


def _wait(worker):
    loop = QEventLoop()
    worker.finished.connect(loop.quit)
    QTimer.singleShot(5000, loop.quit)
    if worker.isRunning():
        loop.exec()
    QApplication.processEvents()


class ChangelogTest(unittest.TestCase):
    def test_all_versions_rendered_and_escaped(self):
        html = to_html(ENTRIES + [("v9", "test", ["[F9]  <script>", "      a < b."])])
        for version, _, _ in ENTRIES:
            self.assertIn(f"<h2>{version} ", html)
        self.assertNotIn("<script>", html)
        self.assertIn("a &lt; b.", html)

    def test_wrapped_lines_are_joined(self):
        html = to_html([("v1", "t", ["[F1]  Titre", "      début de", "      phrase. Suite"])])
        self.assertIn("début de phrase.", html)


class InstallBinaryTest(unittest.TestCase):
    def test_release_without_sha256_refused_before_download(self):
        release = ("v9.9.9", "https://example.invalid/bin", 10, None, None)
        with mock.patch.object(updater, '_fetch_release', lambda: release), \
                mock.patch.object(updater.urllib.request, 'urlopen') as urlopen:
            with self.assertRaisesRegex(updater.UpdateError, "SHA-256"):
                updater.install_binary()
        urlopen.assert_not_called()


class FetchNotesTest(unittest.TestCase):
    def test_notes_of_every_newer_release_only(self):
        releases = [{'tag_name': 'v99.1.0', 'name': 'v99.1.0 — B', 'body': 'deux\n🤖 Generated with [Claude Code](x)'},
                    {'tag_name': 'v99.0.0', 'name': 'v99.0.0 — A', 'body': 'un'},
                    {'tag_name': 'v99.2.0', 'name': 'brouillon', 'body': '', 'draft': True},
                    {'tag_name': 'v1.0.0', 'name': 'vieille', 'body': 'ancienne'}]
        resp = mock.MagicMock()
        resp.__enter__.return_value.read.return_value = updater.json.dumps(releases).encode()
        with mock.patch.object(updater.urllib.request, 'urlopen', return_value=resp):
            tag, notes = updater._fetch_latest()
        self.assertEqual(tag, 'v99.1.0')
        self.assertLess(notes.index("v99.1.0 — B"), notes.index("v99.0.0 — A"))   # récente d'abord
        self.assertNotIn("ancienne", notes)
        self.assertNotIn("brouillon", notes)
        self.assertNotIn("Claude", notes)


class UpdateBannerTest(unittest.TestCase):
    def setUp(self):
        self.app = QApplication.instance() or QApplication([])
        self.win = MainWindow()
        self.banner = self.win.banner
        self.info = []
        self.asked = []
        self.answer = False                       # « Plus tard » au lancement
        patches = [
            mock.patch.object(updater, 'check', lambda: "v9.9.9"),
            mock.patch.object(updater, 'notes', lambda: "# v9.9.9\n\nNouveautés"),
            mock.patch.object(update_banner, 'ask',
                              lambda _w, latest, notes, mode: self.asked.append((latest, notes)) or self.answer),
            mock.patch.object(QMessageBox, 'information', lambda *a, **k: self.info.append(a[2])),
            mock.patch.object(QMessageBox, 'warning', lambda *a, **k: self.info.append(a[2])),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        self.banner.check()
        _wait(self.banner.worker)

    def test_popup_with_notes_then_later(self):
        self.assertEqual(self.asked, [("v9.9.9", "# v9.9.9\n\nNouveautés")])   # fenêtre au lancement
        self.assertFalse(self.banner.isHidden())                       # « Plus tard » : la bannière reste
        self.assertIn("v9.9.9", self.banner.text.text())
        self.assertFalse(self.banner.restart_requested)

    def test_manual_check_reports_result(self):
        for found, expected in (((True, None), "dernière version"), ((False, None), "injoignable")):
            with mock.patch.object(updater, 'check_now', lambda: found):
                self.banner.check(manual=True)
                _wait(self.banner.worker)
            self.assertIn(expected, self.info[-1])
        with mock.patch.object(updater, 'check_now', lambda: (True, "v9.9.10")):
            self.banner.check(manual=True)
            _wait(self.banner.worker)
        self.assertEqual(self.asked[-1][0], "v9.9.10")                # nouvelle : fenêtre de mise à jour

    def test_binary_install_restarts(self):
        def fake_install(progress):
            progress(50, 100)
            progress(100, 100)
            return "v9.9.9"
        self.answer = True
        with mock.patch.object(updater, 'install_mode', lambda: 'binary'), \
                mock.patch.object(updater, 'install_binary', fake_install):
            self.banner.install()
            _wait(self.banner.worker)
        self.assertTrue(self.banner.restart_requested)
        self.assertIn("v9.9.9 installée", self.info[-1])

    def test_failed_install_keeps_running(self):
        def broken(progress):
            raise updater.UpdateError("Empreinte SHA-256 invalide")
        self.answer = True
        with mock.patch.object(updater, 'install_mode', lambda: 'binary'), \
                mock.patch.object(updater, 'install_binary', broken):
            self.banner.install()
            _wait(self.banner.worker)
        self.assertFalse(self.banner.restart_requested)
        self.assertIn("SHA-256", self.info[-1])
        self.assertIn("reste installée", self.info[-1])

    def test_no_auto_install_possible_opens_download_page(self):
        self.answer = True
        with mock.patch.object(updater, 'install_mode', lambda: None), \
                mock.patch.object(update_banner.QDesktopServices, 'openUrl') as open_url:
            self.banner.install()
        self.assertEqual(open_url.call_args[0][0].toString(), updater.RELEASES_URL)
        self.assertFalse(self.banner.restart_requested)


if __name__ == '__main__':
    unittest.main()
