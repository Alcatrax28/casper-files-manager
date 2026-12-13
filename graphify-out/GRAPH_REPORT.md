# Graph Report - Casper_Pictures_Saver  (2026-12-13)

## Corpus Check
- 46 files · ~33,842 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: .onnx 4, .spec 2, (none) 1)

## Summary
- 804 nodes · 1946 edges · 34 communities (25 shown, 9 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 125 edges (avg confidence: 0.86)
- Token cost: 145,919 input · 0 output

## Graph Freshness
- Built from commit: `c99d9f3e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- DeviceMount
- rename.py
- RenamePage
- backup.py
- convert
- check
- sort.py
- Documentation et dépendances
- Doublons
- faces.py
- backup
- FacesPage
- app.py
- PushPage
- Icône
- Worker
- test_gui_update.py
- .__init__
- transfer
- MainWindow
- load_app
- updater.py
- SignatureTest
- FakeMount
- push.py
- backup.py
- ProgressPanel
- install_binary
- convert.py
- subprocess
- .install
- install_git
- gtk_prune.py

## God Nodes (most connected - your core abstractions)
1. `RenamePage` - 43 edges
2. `Worker` - 40 edges
3. `FacesPage` - 35 edges
4. `ProgressPanel` - 32 edges
5. `RenameTest` - 22 edges
6. `pick_dir()` - 20 edges
7. `PushPage` - 19 edges
8. `DuplicatesPage` - 19 edges
9. `FacesTest` - 19 edges
10. `name_faces()` - 19 edges

## Surprising Connections (you probably didn't know these)
- `FacesPagesTest` --uses--> `AlbumPage`  [INFERRED]
  tests/test_gui_faces.py → gui/album_page.py
- `UpdateBannerTest` --uses--> `MainWindow`  [INFERRED]
  tests/test_gui_update.py → gui/app.py
- `CloseTest` --uses--> `Worker`  [INFERRED]
  tests/test_gui_close.py → gui/widgets.py
- `broken()` --calls--> `UpdateError`  [EXTRACTED]
  tests/test_gui_update.py → updater.py
- `FacesPagesTest` --uses--> `FacesPage`  [INFERRED]
  tests/test_gui_faces.py → gui/faces_page.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Flux de sauvegarde Android** — readme_kde_connect, readme_sftp_dbus_mount, readme_content_comparison_md5, readme_incremental_index_cache, readme_kdeconnect_reconnect [EXTRACTED 1.00]
- **Modules GUI F1-F5** — readme_f1_android_download, readme_f2_duplicate_detection, readme_f3_conversion, readme_f4_batch_rename, readme_f5_sort_by_date [EXTRACTED 1.00]
- **Dépendances Python** — requirements_pyside6_essentials, requirements_pillow, requirements_imagehash, requirements_pillow_heif [EXTRACTED 1.00]

## Communities (34 total, 9 thin omitted)

### Community 0 - "DeviceMount"
Cohesion: 0.17
Nodes (3): DeviceMount, _lazy_unmount(), list_devices()

### Community 1 - "rename.py"
Cohesion: 0.05
Nodes (32): exif_datetime(), filename_datetime(), _plausible(), video_datetime(), apply(), _build(), date(), from_list() (+24 more)

### Community 2 - "RenamePage"
Cohesion: 0.07
Nodes (10): has_exiftool(), new_step(), main(), Item, RenamePage, changed(), _summary(), settings() (+2 more)

### Community 3 - "backup.py"
Cohesion: 0.21
Nodes (8): _converted(), file_signature(), index(), on_chunk(), _load_cache(), _load_json(), _save_cache(), to_jpg()

### Community 4 - "convert"
Cohesion: 0.14
Nodes (5): convert(), _convert_image(), plan(), ImageTest, VideoTest

### Community 5 - "check"
Cohesion: 0.18
Nodes (9): _check(), FetchNotesTest, check(), _run(), check_now(), _fetch_and_cache(), _fetch_latest(), is_newer() (+1 more)

### Community 6 - "sort.py"
Cohesion: 0.11
Nodes (8): blur_image(), make_album(), analyse(), list_media(), _size(), _target(), transfer(), SortTest

### Community 7 - "Documentation et dépendances"
Cohesion: 0.08
Nodes (25): Casper Pictures Saver, Détection de date (EXIF, nom, vidéo, mtime), Dossier Erreur_tri, F1 Téléchargement Android (KDE Connect), F2 Détection de doublons, F3 Conversion images/vidéos, F4 Renommage en lot, F5 Tri par date (+17 more)

### Community 8 - "Doublons"
Cohesion: 0.08
Nodes (16): delete(), find_duplicates(), fmt_date(), fmt_size(), fsize(), keep_best(), keep_newest(), keep_oldest() (+8 more)

### Community 9 - "faces.py"
Cohesion: 0.06
Nodes (32): _animal_models(), delete_all(), detect(), detect_animals(), faces(), groups(), ignore_faces(), _iou() (+24 more)

### Community 11 - "FacesPage"
Cohesion: 0.08
Nodes (9): delete_person(), photo_faces(), set_reference(), FacesPage, _pixmap(), FacesPagesTest, UpdateBannerTest, broken() (+1 more)

### Community 13 - "PushPage"
Cohesion: 0.06
Nodes (10): blur_boxes(), connect(), moved(), AlbumPage, _fill(), ConvertPage, PushPage, SortPage (+2 more)

### Community 15 - "Worker"
Cohesion: 0.12
Nodes (5): BackupPage, pick(), _trash(), pick_dir(), Worker

### Community 17 - "test_gui_update.py"
Cohesion: 0.18
Nodes (3): ChangelogPage, to_html(), ChangelogTest

### Community 19 - "transfer"
Cohesion: 0.15
Nodes (3): _copy_hashing(), transfer(), BackupTest

### Community 20 - "MainWindow"
Cohesion: 0.16
Nodes (6): main(), MainWindow, migrate_data(), CloseTest, MigrateTest, WorkDirTest

### Community 21 - "load_app"
Cohesion: 0.22
Nodes (3): load_app(), LoadAppTest, _missing()

### Community 22 - "updater.py"
Cohesion: 0.19
Nodes (5): check_async(), _load_cache(), notes(), restart(), _save_cache()

### Community 23 - "SignatureTest"
Cohesion: 0.23
Nodes (3): keypair(), sign(), SignatureTest

### Community 25 - "push.py"
Cohesion: 0.23
Nodes (5): BackupError, _free_dest(), _copy(), push(), send()

### Community 28 - "install_binary"
Cohesion: 0.18
Nodes (6): InstallBinaryTest, _download(), _fetch_release(), install_binary(), _unlink(), UpdateError

### Community 29 - "convert.py"
Cohesion: 0.25
Nodes (4): is_video(), list_files(), missing_tool(), source_ext()

### Community 30 - "subprocess"
Cohesion: 0.24
Nodes (3): _convert_video(), _duration_us(), ping_device()

### Community 31 - ".install"
Cohesion: 0.22
Nodes (3): ask(), _install(), install_mode()

### Community 32 - "install_git"
Cohesion: 0.22
Nodes (4): _allowed_signers(), install_git(), _system_env(), verify_signature()

## Knowledge Gaps
- **10 isolated node(s):** `Casper the white cat mascot (blue eyes, pink ears/nose)`, `Casper Pictures Saver App Icon (white cat line drawing)`, `Dossier Erreur_tri`, `Changelog (Aide → Changelog)`, `Intégration bureau KDE (.desktop)` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 271 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Worker` connect `Worker` to `rename.py`, `RenamePage`, `sort.py`, `Doublons`, `FacesPage`, `app.py`, `PushPage`, `pathlib`, `.__init__`, `MainWindow`, `backup.py`, `convert.py`, `.install`?**
  _High betweenness centrality (0.074) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `RenamePage` (e.g. with `MainWindow` and `ProgressPanel`) actually correct?**
  _`RenamePage` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Casper the white cat mascot (blue eyes, pink ears/nose)`, `Casper Pictures Saver App Icon (white cat line drawing)`, `Dossier Erreur_tri` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `rename.py` be split into smaller, more focused modules?**
  _Cohesion score 0.054075235109717866 - nodes in this community are weakly interconnected._
- **Why does `RenamePage` connect `RenamePage` to `app.py`, `Worker`, `pathlib`, `.__init__`, `MainWindow`, `ProgressPanel`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Worker` (e.g. with `BackupPage` and `PushPage`) actually correct?**
  _`Worker` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `RenamePage` be split into smaller, more focused modules?**
  _Cohesion score 0.07337662337662337 - nodes in this community are weakly interconnected._