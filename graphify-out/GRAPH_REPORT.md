# Graph Report - Casper_Pictures_Saver  (2026-12-13)

## Corpus Check
- 44 files · ~33,386 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: .onnx 4, (none) 1, .spec 1)

## Summary
- 795 nodes · 1926 edges · 29 communities (21 shown, 8 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 124 edges (avg confidence: 0.86)
- Token cost: 145,919 input · 0 output

## Graph Freshness
- Built from commit: `eb8799a6`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- DeviceMount
- rename.py
- RenamePage
- backup.py
- subprocess
- updater.py
- sort.py
- Documentation et dépendances
- Doublons
- faces.py
- backup
- FacesPage
- app.py
- AlbumPage
- Icône
- Worker
- test_gui_update.py
- .__init__
- transfer
- MainWindow
- PushPage
- CheckTree
- SignatureTest
- FakeMount
- push.py
- SortPage
- ProgressPanel
- main

## God Nodes (most connected - your core abstractions)
1. `RenamePage` - 41 edges
2. `Worker` - 40 edges
3. `FacesPage` - 35 edges
4. `ProgressPanel` - 32 edges
5. `RenameTest` - 22 edges
6. `pick_dir()` - 20 edges
7. `name_faces()` - 19 edges
8. `PushPage` - 19 edges
9. `DuplicatesPage` - 19 edges
10. `FacesTest` - 19 edges

## Surprising Connections (you probably didn't know these)
- `UpdateBannerTest` --uses--> `MainWindow`  [INFERRED]
  tests/test_gui_update.py → gui/app.py
- `CloseTest` --uses--> `Worker`  [INFERRED]
  tests/test_gui_close.py → gui/widgets.py
- `broken()` --calls--> `UpdateError`  [EXTRACTED]
  tests/test_gui_update.py → updater.py
- `FacesPagesTest` --uses--> `AlbumPage`  [INFERRED]
  tests/test_gui_faces.py → gui/album_page.py
- `CloseTest` --uses--> `MainWindow`  [INFERRED]
  tests/test_gui_close.py → gui/app.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Flux de sauvegarde Android** — readme_kde_connect, readme_sftp_dbus_mount, readme_content_comparison_md5, readme_incremental_index_cache, readme_kdeconnect_reconnect [EXTRACTED 1.00]
- **Modules GUI F1-F5** — readme_f1_android_download, readme_f2_duplicate_detection, readme_f3_conversion, readme_f4_batch_rename, readme_f5_sort_by_date [EXTRACTED 1.00]
- **Dépendances Python** — requirements_pyside6_essentials, requirements_pillow, requirements_imagehash, requirements_pillow_heif [EXTRACTED 1.00]

## Communities (29 total, 8 thin omitted)

### Community 0 - "DeviceMount"
Cohesion: 0.17
Nodes (3): DeviceMount, _lazy_unmount(), list_devices()

### Community 1 - "rename.py"
Cohesion: 0.07
Nodes (25): apply(), _build(), date(), from_list(), number(), prop(), _clean(), _f() (+17 more)

### Community 2 - "RenamePage"
Cohesion: 0.08
Nodes (7): has_exiftool(), Item, RenamePage, changed(), _summary(), RenamePageTest, _wait()

### Community 3 - "backup.py"
Cohesion: 0.21
Nodes (8): _converted(), file_signature(), index(), on_chunk(), _load_cache(), _load_json(), _save_cache(), to_jpg()

### Community 4 - "subprocess"
Cohesion: 0.07
Nodes (15): convert(), _convert_image(), _convert_video(), _duration_us(), is_video(), list_files(), missing_tool(), plan() (+7 more)

### Community 5 - "updater.py"
Cohesion: 0.06
Nodes (25): _check(), _install(), FetchNotesTest, InstallBinaryTest, _allowed_signers(), check(), check_async(), _run() (+17 more)

### Community 6 - "sort.py"
Cohesion: 0.07
Nodes (16): blur_image(), make_album(), exif_datetime(), filename_datetime(), _plausible(), video_datetime(), _shot_date(), analyse() (+8 more)

### Community 7 - "Documentation et dépendances"
Cohesion: 0.08
Nodes (25): Casper Pictures Saver, Détection de date (EXIF, nom, vidéo, mtime), Dossier Erreur_tri, F1 Téléchargement Android (KDE Connect), F2 Détection de doublons, F3 Conversion images/vidéos, F4 Renommage en lot, F5 Tri par date (+17 more)

### Community 8 - "Doublons"
Cohesion: 0.08
Nodes (16): delete(), find_duplicates(), fmt_date(), fmt_size(), fsize(), keep_best(), keep_newest(), keep_oldest() (+8 more)

### Community 9 - "faces.py"
Cohesion: 0.06
Nodes (31): _animal_models(), delete_all(), detect(), detect_animals(), faces(), groups(), _iou(), is_category() (+23 more)

### Community 11 - "FacesPage"
Cohesion: 0.07
Nodes (10): delete_person(), ignore_faces(), photo_faces(), set_reference(), FacesPage, _pixmap(), FacesPagesTest, UpdateBannerTest (+2 more)

### Community 12 - "app.py"
Cohesion: 0.15
Nodes (6): _trash(), default(), mono(), pick_dir(), settings(), work_dir()

### Community 13 - "AlbumPage"
Cohesion: 0.15
Nodes (5): blur_boxes(), connect(), moved(), AlbumPage, _fill()

### Community 15 - "Worker"
Cohesion: 0.15
Nodes (3): BackupPage, pick(), Worker

### Community 17 - "test_gui_update.py"
Cohesion: 0.17
Nodes (3): ChangelogPage, to_html(), ChangelogTest

### Community 18 - ".__init__"
Cohesion: 0.15
Nodes (3): ask(), UpdateBanner, install_mode()

### Community 19 - "transfer"
Cohesion: 0.15
Nodes (3): _copy_hashing(), transfer(), BackupTest

### Community 20 - "MainWindow"
Cohesion: 0.22
Nodes (3): MainWindow, CloseTest, WorkDirTest

### Community 23 - "SignatureTest"
Cohesion: 0.26
Nodes (3): keypair(), sign(), SignatureTest

### Community 25 - "push.py"
Cohesion: 0.23
Nodes (5): BackupError, _free_dest(), _copy(), push(), send()

### Community 28 - "main"
Cohesion: 0.40
Nodes (3): main(), migrate_data(), MigrateTest

## Knowledge Gaps
- **10 isolated node(s):** `Casper the white cat mascot (blue eyes, pink ears/nose)`, `Casper Pictures Saver App Icon (white cat line drawing)`, `Dossier Erreur_tri`, `Changelog (Aide → Changelog)`, `Intégration bureau KDE (.desktop)` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 267 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Worker` connect `Worker` to `rename.py`, `RenamePage`, `subprocess`, `sort.py`, `Doublons`, `FacesPage`, `app.py`, `AlbumPage`, `.__init__`, `MainWindow`, `PushPage`, `SortPage`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `RenamePage` (e.g. with `MainWindow` and `ProgressPanel`) actually correct?**
  _`RenamePage` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Casper the white cat mascot (blue eyes, pink ears/nose)`, `Casper Pictures Saver App Icon (white cat line drawing)`, `Dossier Erreur_tri` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `rename.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07281772953414745 - nodes in this community are weakly interconnected._
- **Why does `RenamePage` connect `RenamePage` to `app.py`, `Worker`, `pathlib`, `.__init__`, `MainWindow`, `ProgressPanel`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Worker` (e.g. with `BackupPage` and `PushPage`) actually correct?**
  _`Worker` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `RenamePage` be split into smaller, more focused modules?**
  _Cohesion score 0.08244897959183674 - nodes in this community are weakly interconnected._