"""python -m unittest discover tests"""

import json
import re
import tempfile
import unittest
from pathlib import Path

from core import rename as rn


class RenameTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def touch(self, *names):
        for n in names:
            (self.d / n).parent.mkdir(parents=True, exist_ok=True)
            (self.d / n).write_text(n)

    def names(self):
        return sorted(p.relative_to(self.d).as_posix() for p in rn.list_entries(self.d, True))

    def step(self, kind, **kw):
        return {**rn.new_step(kind), **kw}

    def t(self, *steps, entries=()):
        return rn.pipeline(list(steps), list(entries))

    def test_predefined(self):
        t = self.t(self.step('imgvid'))
        self.assertEqual(t(Path("IMG20240102030405.jpg"), 0), "IMG_20240102_030405.jpg")
        self.assertEqual(t(Path("img-2024-01-02-03-04-05x.mp4"), 0), "VID_20240102_030405x.mp4")
        self.assertEqual(t(Path("photo.jpg"), 0), "photo.jpg")           # inchangé

    def test_order_of_steps_decides_start_of_name(self):
        self.touch("a.jpg", "b.jpg")
        files = rn.list_entries(self.d)
        img, num = self.step('prefix', text="IMG_"), self.step('number', pos=0, sep="_")
        self.assertEqual([n for _, n, _ in rn.plan(files, self.t(img, num, entries=files))],
                         ["1_IMG_a.jpg", "2_IMG_b.jpg"])
        self.assertEqual([n for _, n, _ in rn.plan(files, self.t(num, img, entries=files))],
                         ["IMG_1_a.jpg", "IMG_2_b.jpg"])
        off = {**img, 'on': False}                                       # étape désactivée
        self.assertEqual(self.t(num, off, entries=files)(files[0], 0), "1_a.jpg")

    def test_text_steps(self):
        p = Path("Mon Fichier-2024 (1)!.JPG")
        cases = [
            (self.step('name', text="Vacances"), "Vacances.JPG"),
            (self.step('suffix', text="_v2"), "Mon Fichier-2024 (1)!_v2.JPG"),
            (self.step('insert', text="X", at=3), "MonX Fichier-2024 (1)!.JPG"),
            (self.step('replace', find="fichier", repl="doc", match_case=False), "Mon doc-2024 (1)!.JPG"),
            (self.step('replace', find="fichier", repl="doc"), "Mon Fichier-2024 (1)!.JPG"),
            (self.step('replace', find=r"(\d+)", repl=r"[\1]", regex=True), "Mon Fichier-[2024] ([1])!.JPG"),
            (self.step('remove', mode=4), "Mon Fichier- ()!.JPG"),
            (self.step('remove', mode=5), "Mon Fichier-2024 1.JPG"),
            (self.step('remove', mode=6), "MonFichier-2024(1)!.JPG"),
            (self.step('remove', mode=2, x=0, y=4), "Fichier-2024 (1)!.JPG"),
            (self.step('case', case=1), "mon fichier-2024 (1)!.JPG"),
            (self.step('ext', mode=2), "Mon Fichier-2024 (1)!.jpg"),
            (self.step('ext', mode=0, new="png"), "Mon Fichier-2024 (1)!.png"),
            (self.step('parent', pos=1, sep="_"), f"Mon Fichier-2024 (1)!_{p.parent.name}.JPG" if p.parent.name else "Mon Fichier-2024 (1)!.JPG"),
        ]
        for step, want in cases:
            self.assertEqual(self.t(step)(p, 0), want, step)

    def test_numbering_options_and_list(self):
        self.touch("x/a.jpg", "x/b.jpg", "y/c.jpg")
        files = rn.list_entries(self.d, recursive=True)
        num = self.step('number', pos=1, sep="-", start=10, step=5, width=3, per_folder=True)
        self.assertEqual([n for _, n, _ in rn.plan(files, self.t(num, entries=files))],
                         ["a-010.jpg", "b-015.jpg", "c-010.jpg"])
        lst = self.step('list', lines="Un\n\nTrois", pos=2)
        self.assertEqual([n for _, n, _ in rn.plan(files, self.t(lst, entries=files))],
                         ["Un.jpg", None, "Trois.jpg"])                  # ligne vide : inchangé
        par = self.step('parent', pos=0, sep="_")
        self.assertEqual(self.t(par)(files[2], 2), "y_c.jpg")

    def test_date_and_properties(self):
        from PIL import Image
        img = Image.new("RGB", (40, 30))
        exif = Image.Exif()
        exif[271], exif[272] = "Cam/Co", "Z9"
        exif.get_ifd(0x8769)[36867] = "2023:05:06 07:08:09"
        img.save(self.d / "p.jpg", exif=exif)
        self.touch("sans.jpg")
        p, q = self.d / "p.jpg", self.d / "sans.jpg"
        d = self.step('date', fmt="AAAAMMJJ_hhmmss", pos=2)
        self.assertEqual(self.t(d)(p, 0), "20230506_070809.jpg")
        self.assertIsNone(self.t(d)(q, 0))                                # pas de date : non renommé
        self.assertRegex(self.t({**d, 'source': 1})(q, 0), r"^\d{8}_\d{6}\.jpg$")
        dims = self.step('prop', prop=rn.PROPS.index("Dimensions (LxH)"), pos=1)
        cam = self.step('prop', prop=rn.PROPS.index("Marque de l'appareil"), pos=0, sep=" ")
        self.assertEqual(self.t(dims, cam)(p, 0), "Cam-Co p_40x30.jpg")    # « / » neutralisé
        self.assertEqual(self.t(cam)(q, 0), "sans.jpg")                   # propriété absente
        self.assertTrue(rn.needs_metadata([d]))
        self.assertFalse(rn.needs_metadata([{**d, 'on': False}]))

    def test_filters_and_folders(self):
        self.touch("a.jpg", "b.PNG", "longnom.jpg", ".cache/x.jpg", "sub/c.jpg")
        names = lambda **kw: [p.relative_to(self.d).as_posix() for p in rn.list_entries(self.d, **kw)]
        self.assertEqual(names(mask="*.jpg; *.png"), ["a.jpg", "b.PNG", "longnom.jpg"])
        self.assertEqual(names(name_len=(0, 5)), ["a.jpg", "b.PNG"])
        self.assertEqual(names(regex=r"^l"), ["longnom.jpg"])
        self.assertEqual(names(files=False, dirs=True, recursive=True), ["sub"])   # .cache caché
        with self.assertRaises(re.error):
            rn.list_entries(self.d, regex="(")

    def test_folder_and_content_renamed_then_undone(self):
        self.touch("dos/f.jpg")
        entries = rn.list_entries(self.d, recursive=True, dirs=True)
        t = self.t(self.step('prefix', text="N_"))
        ok, err, _ = rn.apply(self.d, rn.plan(entries, t))
        self.assertEqual((ok, err), (2, 0))
        self.assertEqual(self.names(), ["N_dos/N_f.jpg"])
        self.assertEqual(rn.undo(self.d)[:2], (2, 0))
        self.assertEqual(self.names(), ["dos/f.jpg"])

    @unittest.skipUnless(rn.has_exiftool(), "exiftool absent")
    def test_shot_date_shift_and_set(self):
        from datetime import datetime
        from PIL import Image
        from core.metadata import exif_datetime
        exif = Image.Exif()
        exif.get_ifd(0x8769)[36867] = "2023:05:06 07:08:09"
        p = self.d / "-p.jpg"                                    # nom qui ressemble à une option
        Image.new("RGB", (8, 8)).save(p, exif=exif)
        before = p.read_bytes()
        self.assertEqual(rn.set_shot_date([p], shift=-(86400 + 3600)), (1, 0, False))
        self.assertEqual(exif_datetime(p), datetime(2023, 5, 5, 6, 8, 9))
        self.assertEqual(rn.set_shot_date([p], value=datetime(2020, 1, 2, 3, 4, 5)), (1, 0, False))
        self.assertEqual(exif_datetime(p), datetime(2020, 1, 2, 3, 4, 5))
        self.assertEqual(sorted(x.name for x in self.d.iterdir()), ["-p.jpg"])   # pas de copie _original
        self.assertNotEqual(p.read_bytes(), before)
        txt = self.d / "t.txt"
        txt.write_text("x")
        self.assertEqual(rn.set_shot_date([txt], shift=60)[:2], (0, 1))

    def test_conflicts_per_folder_and_no_overwrite(self):
        self.touch("a/x.jpg", "a/y.jpg", "b/x.jpg", "b/z.jpg")
        files = rn.list_entries(self.d, True)
        t = self.t(self.step('replace', find="y", repl="x"))            # a/y → a/x (pris)
        p = {f.relative_to(self.d).as_posix(): (n, c) for f, n, c in rn.plan(files, t)}
        self.assertEqual(p["a/y.jpg"], ("x_01.jpg", True))
        t = self.t(self.step('replace', find="z", repl="q"))            # b/z → b/q (libre)
        p = {f.relative_to(self.d).as_posix(): (n, c) for f, n, c in rn.plan(files, t)}
        self.assertEqual(p["b/z.jpg"], ("q.jpg", False))

    def test_numbering_idempotent(self):
        self.touch("1_a.jpg")
        files = rn.list_entries(self.d)
        t = self.t(self.step('number'), entries=files)
        t2 = lambda p, i: "1_a.jpg"                                 # nom déjà correct
        self.assertEqual(rn.plan(files, t2)[0][1], None)
        self.assertEqual(rn.plan(files, t)[0][1], "1_1_a.jpg")

    def test_invalid_names_rejected(self):
        self.touch("ab.jpg")
        files = rn.list_entries(self.d)
        for t in (self.t(self.step('remove', mode=1, n=10)),           # nom vide → ".jpg"
                  self.t(self.step('replace', find="a", repl="x/"))):   # séparateur de dossier
            self.assertIsNone(rn.plan(files, t)[0][1])
        with self.assertRaises(re.error):
            self.t(self.step('replace', find="(", regex=True))

    def test_apply_and_chained_undo(self):
        self.touch("a.jpg", "sub/b.jpg")
        for step in (self.step('prefix', text='P_'), self.step('case', case=0)):
            files = rn.list_entries(self.d, True)
            ok, err, _ = rn.apply(self.d, rn.plan(files, self.t(step)))
            self.assertEqual((ok, err), (2, 0))
        self.assertEqual(self.names(), ["P_A.jpg", "sub/P_B.jpg"])
        ok, err, _ = rn.undo(self.d)
        self.assertEqual((ok, err), (2, 0))
        self.assertEqual(self.names(), ["a.jpg", "sub/b.jpg"])
        self.assertFalse(rn.has_undo(self.d))

    def test_undo_log_never_stuck(self):
        self.touch("a.jpg", "c.jpg")
        apply = lambda t: rn.apply(self.d, rn.plan(rn.list_entries(self.d), t))
        apply(self.t(self.step('prefix', text="b")))                  # a→ba, c→bc
        apply(self.t(self.step('remove', mode=0, n=1)))              # retour à a, c
        self.assertFalse(rn.has_undo(self.d))                     # rien à annuler
        apply(self.t(self.step('prefix', text="z")))                  # a→za, c→zc
        (self.d / "zc.jpg").unlink()                              # supprimé entre-temps
        ok, err, _ = rn.undo(self.d)
        self.assertEqual((ok, err), (1, 1))
        self.assertFalse(rn.has_undo(self.d))                     # entrée orpheline retirée

    def test_forged_undo_log_cannot_leave_folder(self):
        folder, outside = self.d / "photos", self.d / "dehors"
        folder.mkdir()
        outside.mkdir()
        (folder / "piege.jpg").write_text("x")
        (outside / "cible.txt").write_text("y")
        (folder / rn.UNDO_FILE).write_text(json.dumps({
            "piege.jpg": "../dehors/autostart.desktop",            # ancien nom avec chemin
            "../dehors/cible.txt": "renomme.txt",                  # fichier hors du dossier
        }), encoding='utf-8')
        ok, err, _ = rn.undo(folder)
        self.assertEqual((ok, err), (0, 2))
        self.assertEqual(sorted(p.name for p in outside.iterdir()), ["cible.txt"])
        self.assertTrue((folder / "piege.jpg").exists())
        self.assertFalse(rn.has_undo(folder))                     # faux journal effacé

    def test_apply_refuses_overwrite(self):
        self.touch("a.jpg")
        files = rn.list_entries(self.d)
        plan = rn.plan(files, self.t(self.step('prefix', text="z")))
        self.touch("za.jpg")                                       # apparu entre aperçu et application
        self.assertEqual(rn.apply(self.d, plan)[:2], (0, 1))
        self.assertEqual((self.d / "za.jpg").read_text(), "za.jpg")


if __name__ == '__main__':
    unittest.main()
