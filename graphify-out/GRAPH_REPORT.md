# Graph Report - Casper_Pictures_Saver  (2026-12-12)

## Corpus Check
- 43 files · ~29,416 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: .onnx 4, (none) 1, .spec 1)

## Summary
- 731 nodes · 1741 edges · 20 communities (15 shown, 5 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 118 edges (avg confidence: 0.86)
- Token cost: 145,919 input · 0 output

## Graph Freshness
- Built from commit: `8ead895a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- DeviceMount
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
- Icône
- pathlib
- transfer
- MainWindow
- PushPage
- FakeMount
- push.py

## God Nodes (most connected - your core abstractions)
1. `Worker` - 37 edges
2. `FacesPage` - 35 edges
3. `ProgressPanel` - 31 edges
4. `RenamePage` - 23 edges
5. `pick_dir()` - 22 edges
6. `MainWindow` - 20 edges
7. `PushPage` - 20 edges
8. `CheckTree` - 20 edges
9. `DuplicatesPage` - 19 edges
10. `FacesTest` - 19 edges

## Surprising Connections (you probably didn't know these)
- `broken()` --calls--> `UpdateError`  [EXTRACTED]
  tests/test_gui_update.py → updater.py
- `CloseTest` --uses--> `MainWindow`  [INFERRED]
  tests/test_gui_close.py → gui/app.py
- `UpdateBannerTest` --uses--> `MainWindow`  [INFERRED]
  tests/test_gui_update.py → gui/app.py
- `WorkDirTest` --uses--> `MainWindow`  [INFERRED]
  tests/test_preferences.py → gui/app.py
- `FacesPagesTest` --uses--> `FacesPage`  [INFERRED]
  tests/test_gui_faces.py → gui/faces_page.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Flux de sauvegarde Android** — readme_kde_connect, readme_sftp_dbus_mount, readme_content_comparison_md5, readme_incremental_index_cache, readme_kdeconnect_reconnect [EXTRACTED 1.00]
- **Modules GUI F1-F5** — readme_f1_android_download, readme_f2_duplicate_detection, readme_f3_conversion, readme_f4_batch_rename, readme_f5_sort_by_date [EXTRACTED 1.00]
- **Dépendances Python** — requirements_pyside6_essentials, requirements_pillow, requirements_imagehash, requirements_pillow_heif [EXTRACTED 1.00]

## Communities (20 total, 5 thin omitted)

### Community 0 - "DeviceMount"
Cohesion: 0.17
Nodes (3): DeviceMount, _lazy_unmount(), list_devices()

### Community 1 - "Dates et renommage"
Cohesion: 0.11
Nodes (15): exif_datetime(), apply(), _exif(), has_undo(), list_files(), _load_log(), make_transform(), plan() (+7 more)

### Community 3 - "backup.py"
Cohesion: 0.21
Nodes (8): _converted(), file_signature(), index(), on_chunk(), _load_cache(), _load_json(), _save_cache(), to_jpg()

### Community 4 - "subprocess"
Cohesion: 0.05
Nodes (18): convert(), _convert_image(), _convert_video(), _duration_us(), is_video(), list_files(), missing_tool(), plan() (+10 more)

### Community 5 - "updater.py"
Cohesion: 0.05
Nodes (27): ask(), _check(), _install(), UpdateBanner, FetchNotesTest, InstallBinaryTest, _allowed_signers(), check() (+19 more)

### Community 6 - "Tri par année et albums"
Cohesion: 0.13
Nodes (7): analyse(), detect_year(), is_video(), list_media(), transfer(), SortTest, VideoDateTest

### Community 7 - "Documentation et dépendances"
Cohesion: 0.08
Nodes (25): Casper Pictures Saver, Détection de date (EXIF, nom, vidéo, mtime), Dossier Erreur_tri, F1 Téléchargement Android (KDE Connect), F2 Détection de doublons, F3 Conversion images/vidéos, F4 Renommage en lot, F5 Tri par date (+17 more)

### Community 8 - "Doublons"
Cohesion: 0.07
Nodes (17): delete(), find_duplicates(), fmt_date(), fmt_size(), fsize(), keep_best(), keep_newest(), keep_oldest() (+9 more)

### Community 9 - "faces.py"
Cohesion: 0.06
Nodes (31): _animal_models(), blur_boxes(), delete_all(), detect(), detect_animals(), faces(), groups(), ignore_faces() (+23 more)

### Community 11 - "FacesPage"
Cohesion: 0.07
Nodes (9): connect(), delete_person(), photo_faces(), set_reference(), AlbumPage, _fill(), FacesPage, _pixmap() (+1 more)

### Community 12 - "app.py"
Cohesion: 0.06
Nodes (13): BackupPage, pick(), _trash(), SortPage, pick(), CheckTree, default(), mono() (+5 more)

### Community 16 - "pathlib"
Cohesion: 0.06
Nodes (13): blur_image(), make_album(), filename_datetime(), _plausible(), video_datetime(), _size(), _target(), to_html() (+5 more)

### Community 19 - "transfer"
Cohesion: 0.15
Nodes (3): _copy_hashing(), transfer(), BackupTest

### Community 20 - "MainWindow"
Cohesion: 0.10
Nodes (9): main(), MainWindow, ChangelogPage, CloseTest, UpdateBannerTest, broken(), _wait(), WorkDirTest (+1 more)

### Community 25 - "push.py"
Cohesion: 0.23
Nodes (5): BackupError, _free_dest(), _copy(), push(), send()

## Knowledge Gaps
- **10 isolated node(s):** `Casper the white cat mascot (blue eyes, pink ears/nose)`, `Casper Pictures Saver App Icon (white cat line drawing)`, `Dossier Erreur_tri`, `Changelog (Aide → Changelog)`, `Intégration bureau KDE (.desktop)` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 249 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Worker` connect `app.py` to `RenamePage`, `subprocess`, `updater.py`, `Tri par année et albums`, `Doublons`, `FacesPage`, `pathlib`, `MainWindow`, `PushPage`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Worker` (e.g. with `BackupPage` and `PushPage`) actually correct?**
  _`Worker` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Casper the white cat mascot (blue eyes, pink ears/nose)`, `Casper Pictures Saver App Icon (white cat line drawing)`, `Dossier Erreur_tri` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Dates et renommage` be split into smaller, more focused modules?**
  _Cohesion score 0.11470985155195682 - nodes in this community are weakly interconnected._
- **Why does `FacesPage` connect `FacesPage` to `pathlib`, `app.py`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `ProgressPanel` (e.g. with `BackupPage` and `PushPage`) actually correct?**
  _`ProgressPanel` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `subprocess` be split into smaller, more focused modules?**
  _Cohesion score 0.052083333333333336 - nodes in this community are weakly interconnected._