"""Signature des releases : binaire (ssh-keygen -Y) et tag git signé, avec des clés jetables."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import updater


def keypair(folder, name):
    key = Path(folder) / name
    subprocess.run(['ssh-keygen', '-q', '-t', 'ed25519', '-N', '', '-C', name, '-f', str(key)],
                   check=True)
    return key, (key.with_suffix('.pub')).read_text().strip()


def sign(key, path):
    subprocess.run(['ssh-keygen', '-q', '-Y', 'sign', '-f', str(key), '-n', updater.SIGNER, str(path)],
                   check=True, capture_output=True)
    return Path(str(path) + '.sig').read_bytes()


class SignatureTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.key, pub = keypair(self.root, 'maintainer')
        self.thief, _ = keypair(self.root, 'thief')
        p = mock.patch.object(updater, 'PUBLIC_KEY', pub)
        p.start()
        self.addCleanup(p.stop)

    def release(self, content, signer):
        """Release servie en file:// : (tag, url, taille, sha, url de signature)."""
        import hashlib
        rel = self.root / 'release'
        rel.mkdir(exist_ok=True)
        binary = rel / 'casper-pictures-saver'
        binary.write_bytes(content)
        sign(signer, binary)
        return ('v9.9.9', binary.as_uri(), len(content), hashlib.sha256(content).hexdigest(),
                Path(str(binary) + '.sig').as_uri())

    def install(self, release):
        exe = self.root / 'installed'
        exe.write_bytes(b'ancienne version')
        with mock.patch.object(updater, '_fetch_release', lambda: release), \
                mock.patch.object(updater, '_save_cache', lambda _d: None), \
                mock.patch.object(sys, 'executable', str(exe)):
            try:
                return updater.install_binary(), exe.read_bytes()
            except updater.UpdateError as e:
                return str(e), exe.read_bytes()

    def test_binary_signed_by_maintainer_installed(self):
        self.assertEqual(self.install(self.release(b'nouvelle', self.key)), ('v9.9.9', b'nouvelle'))

    def test_windows_running_exe_renamed_then_replaced(self):
        with mock.patch.object(sys, 'platform', 'win32'):
            self.assertEqual(self.install(self.release(b'nouvelle', self.key)), ('v9.9.9', b'nouvelle'))
        self.assertEqual((self.root / 'installed.old').read_bytes(), b'ancienne version')

    def test_binary_signed_by_someone_else_refused(self):
        msg, content = self.install(self.release(b'piegee', self.thief))   # compte GitHub volé
        self.assertIn("Signature invalide", msg)
        self.assertEqual(content, b'ancienne version')
        self.assertEqual([p.name for p in self.root.glob('.installed*')], [])   # rien qui traîne

    def test_tampered_binary_refused(self):
        tag, url, size, sha, sig = self.release(b'nouvelle', self.key)
        (self.root / 'release' / 'casper-pictures-saver').write_bytes(b'NOUVELLE')                         # même taille, autre contenu
        import hashlib
        msg, content = self.install((tag, url, size, hashlib.sha256(b'NOUVELLE').hexdigest(), sig))
        self.assertIn("Signature invalide", msg)
        self.assertEqual(content, b'ancienne version')

    def test_unsigned_release_refused_before_download(self):
        tag, url, size, sha, _ = self.release(b'nouvelle', self.key)
        msg, content = self.install((tag, url, size, sha, None))
        self.assertIn("non signée", msg)
        self.assertEqual(content, b'ancienne version')

    def test_git_update_only_to_signed_tag(self):
        def git(cwd, *args):
            return subprocess.run(['git', '-C', str(cwd), '-c', 'user.name=t', '-c', 'user.email=t@t',
                                   '-c', 'gpg.format=ssh', *args], check=True, capture_output=True)
        origin, clone = self.root / 'origin', self.root / 'clone'
        git(self.root, 'init', '-q', '-b', 'master', str(origin))
        (origin / 'f.txt').write_text('1')
        git(origin, 'add', '.')
        git(origin, 'commit', '-qm', '1')
        git(self.root, 'clone', '-q', str(origin), str(clone))
        for n, key in ((2, self.thief), (3, self.key)):
            (origin / 'f.txt').write_text(str(n))
            git(origin, 'commit', '-qam', str(n))
            git(origin, '-c', f'user.signingkey={key}', 'tag', '-s', f'v{n}', '-m', f'v{n}')
        with mock.patch.object(updater, 'SOURCE_DIR', clone), \
                mock.patch.object(updater, '_save_cache', lambda _d: None):
            with self.assertRaisesRegex(updater.UpdateError, "pas signé"):
                updater.install_git('v2')                              # tag signé par un autre
            self.assertEqual((clone / 'f.txt').read_text(), '1')
            updater.install_git('v3')
            self.assertEqual((clone / 'f.txt').read_text(), '3')


if __name__ == '__main__':
    unittest.main()
