# Graph Report - Casper_Pictures_Saver  (2026-12-12)

## Corpus Check
- 43 files · ~29,149 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: .onnx 4, (none) 1, .spec 1)

## Summary
- 727 nodes · 1723 edges · 31 communities (19 shown, 12 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 113 edges (avg confidence: 0.86)
- Token cost: 145,919 input · 0 output

## Graph Freshness
- Built from commit: `e9504e32`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- BackupPage
- Dates et renommage
- RenamePage
- backup.py
- subprocess
- updater.py
- Tri par année et albums
- Documentation et dépendances
- Doublons
- faces.py
- backup
- FacesPage
- app.py
- ProgressPanel
- Icône
- test_signature.py
- .__init__
- Worker
- transfer
- test_gui_update.py
- PushPage
- install_git
- check
- FakeMount
- push.py
- test_gui_faces.py
- work_dir
- threading
- main
- InstallBinaryTest

## God Nodes (most connected - your core abstractions)
1. `FacesPage` - 36 edges
2. `Worker` - 34 edges
3. `ProgressPanel` - 28 edges
4. `MainWindow` - 24 edges
5. `RenamePage` - 24 edges
6. `pick_dir()` - 22 edges
7. `DuplicatesPage` - 20 edges
8. `FacesTest` - 19 edges
9. `name_faces()` - 19 edges
10. `CheckTree` - 18 edges

## Surprising Connections (you probably didn't know these)
- `UpdateBannerTest` --uses--> `MainWindow`  [INFERRED]
  tests/test_gui_update.py → gui/app.py
- `WorkDirTest` --uses--> `MainWindow`  [INFERRED]
  tests/test_preferences.py → gui/app.py
- `FacesPagesTest` --uses--> `AlbumPage`  [INFERRED]
  tests/test_gui_faces.py → gui/album_page.py
- `broken()` --calls--> `UpdateError`  [EXTRACTED]
  tests/test_gui_update.py → updater.py
- `CloseTest` --uses--> `MainWindow`  [INFERRED]
  tests/test_gui_close.py → gui/app.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Flux de sauvegarde Android** — readme_kde_connect, readme_sftp_dbus_mount, readme_content_comparison_md5, readme_incremental_index_cache, readme_kdeconnect_reconnect [EXTRACTED 1.00]
- **Modules GUI F1-F5** — readme_f1_android_download, readme_f2_duplicate_detection, readme_f3_conversion, readme_f4_batch_rename, readme_f5_sort_by_date [EXTRACTED 1.00]
- **Dépendances Python** — requirements_pyside6_essentials, requirements_pillow, requirements_imagehash, requirements_pillow_heif [EXTRACTED 1.00]

## Communities (31 total, 12 thin omitted)

### Community 1 - "Dates et renommage"
Cohesion: 0.11
Nodes (16): apply(), has_undo(), list_files(), _load_log(), make_transform(), plan(), _predefined(), _save_log() (+8 more)

### Community 2 - "RenamePage"
Cohesion: 0.06
Nodes (7): connect(), AlbumPage, _fill(), ConvertPage, RenamePage, SortPage, pick()

### Community 3 - "backup.py"
Cohesion: 0.18
Nodes (9): _converted(), _copy_hashing(), file_signature(), index(), on_chunk(), _load_cache(), _load_json(), _save_cache() (+1 more)

### Community 4 - "subprocess"
Cohesion: 0.05
Nodes (17): blur_image(), make_album(), convert(), _convert_image(), _convert_video(), _duration_us(), is_video(), list_files() (+9 more)

### Community 5 - "updater.py"
Cohesion: 0.20
Nodes (7): _download(), _fetch_release(), install_binary(), _load_cache(), notes(), _save_cache(), _unlink()

### Community 6 - "Tri par année et albums"
Cohesion: 0.09
Nodes (14): exif_datetime(), filename_datetime(), _plausible(), video_datetime(), _exif(), analyse(), detect_year(), is_video() (+6 more)

### Community 7 - "Documentation et dépendances"
Cohesion: 0.08
Nodes (25): Casper Pictures Saver, Détection de date (EXIF, nom, vidéo, mtime), Dossier Erreur_tri, F1 Téléchargement Android (KDE Connect), F2 Détection de doublons, F3 Conversion images/vidéos, F4 Renommage en lot, F5 Tri par date (+17 more)

### Community 8 - "Doublons"
Cohesion: 0.08
Nodes (16): delete(), find_duplicates(), fmt_date(), fmt_size(), fsize(), keep_best(), keep_newest(), keep_oldest() (+8 more)

### Community 9 - "faces.py"
Cohesion: 0.07
Nodes (30): _animal_models(), blur_boxes(), delete_all(), detect(), detect_animals(), faces(), groups(), _iou() (+22 more)

### Community 11 - "FacesPage"
Cohesion: 0.07
Nodes (10): delete_person(), ignore_faces(), photo_faces(), set_reference(), FacesPage, _pixmap(), FacesPagesTest, UpdateBannerTest (+2 more)

### Community 13 - "ProgressPanel"
Cohesion: 0.14
Nodes (3): CheckTree, mono(), ProgressPanel

### Community 15 - "test_signature.py"
Cohesion: 0.11
Nodes (6): load_app(), LoadAppTest, _missing(), keypair(), sign(), SignatureTest

### Community 17 - ".__init__"
Cohesion: 0.16
Nodes (4): ask(), _check(), UpdateBanner, install_mode()

### Community 20 - "test_gui_update.py"
Cohesion: 0.18
Nodes (3): ChangelogPage, to_html(), ChangelogTest

### Community 22 - "install_git"
Cohesion: 0.14
Nodes (6): _install(), _allowed_signers(), install_git(), _system_env(), UpdateError, verify_signature()

### Community 23 - "check"
Cohesion: 0.19
Nodes (7): FetchNotesTest, check(), check_now(), _fetch_and_cache(), _fetch_latest(), is_newer(), _parse_version()

### Community 25 - "push.py"
Cohesion: 0.23
Nodes (5): BackupError, _free_dest(), _copy(), push(), send()

### Community 26 - "test_gui_faces.py"
Cohesion: 0.26
Nodes (3): face_of(), fake_animals(), fake_detect()

### Community 27 - "work_dir"
Cohesion: 0.31
Nodes (3): settings(), work_dir(), WorkDirTest

## Knowledge Gaps
- **10 isolated node(s):** `Casper the white cat mascot (blue eyes, pink ears/nose)`, `Casper Pictures Saver App Icon (white cat line drawing)`, `Dossier Erreur_tri`, `Changelog (Aide → Changelog)`, `Intégration bureau KDE (.desktop)` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 247 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `FacesPage` connect `FacesPage` to `Dates et renommage`, `test_gui_faces.py`, `app.py`, `.__init__`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `FacesPage` (e.g. with `MainWindow` and `FacesPagesTest`) actually correct?**
  _`FacesPage` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Casper the white cat mascot (blue eyes, pink ears/nose)`, `Casper Pictures Saver App Icon (white cat line drawing)`, `Dossier Erreur_tri` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Dates et renommage` be split into smaller, more focused modules?**
  _Cohesion score 0.10975609756097561 - nodes in this community are weakly interconnected._
- **Why does `Worker` connect `Worker` to `BackupPage`, `Dates et renommage`, `RenamePage`, `subprocess`, `Tri par année et albums`, `Doublons`, `FacesPage`, `app.py`, `pathlib`, `.__init__`, `PushPage`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `MainWindow` (e.g. with `AlbumPage` and `BackupPage`) actually correct?**
  _`MainWindow` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Should `RenamePage` be split into smaller, more focused modules?**
  _Cohesion score 0.0633879781420765 - nodes in this community are weakly interconnected._