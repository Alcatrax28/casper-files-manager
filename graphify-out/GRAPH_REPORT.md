# Graph Report - Casper_Pictures_Saver  (2026-12-12)

## Corpus Check
- 40 files · ~27,683 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: .onnx 4, (none) 1, .spec 1)

## Summary
- 693 nodes · 1637 edges · 20 communities (13 shown, 7 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 112 edges (avg confidence: 0.87)
- Token cost: 145,919 input · 0 output

## Graph Freshness
- Built from commit: `83685329`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- BackupPage
- Dates et renommage
- RenamePage
- Téléchargement Android (cœur)
- subprocess
- updater.py
- Tri par année et albums
- Documentation et dépendances
- Doublons
- faces.py
- DeviceMount
- FacesPage
- Worker
- CheckTree
- Icône
- SortPage
- AlbumPage
- .__init__
- Worker
- _wait

## God Nodes (most connected - your core abstractions)
1. `FacesPage` - 37 edges
2. `Worker` - 37 edges
3. `ProgressPanel` - 32 edges
4. `RenamePage` - 27 edges
5. `MainWindow` - 23 edges
6. `DuplicatesPage` - 22 edges
7. `pick_dir()` - 20 edges
8. `name_faces()` - 19 edges
9. `FacesTest` - 19 edges
10. `CheckTree` - 19 edges

## Surprising Connections (you probably didn't know these)
- `FacesPagesTest` --uses--> `AlbumPage`  [INFERRED]
  tests/test_gui_faces.py → gui/album_page.py
- `broken()` --calls--> `UpdateError`  [EXTRACTED]
  tests/test_gui_update.py → updater.py
- `CloseTest` --uses--> `MainWindow`  [INFERRED]
  tests/test_gui_close.py → gui/app.py
- `WorkDirTest` --uses--> `MainWindow`  [INFERRED]
  tests/test_preferences.py → gui/app.py
- `main()` --calls--> `restart()`  [EXTRACTED]
  gui/app.py → updater.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Flux de sauvegarde Android** — readme_kde_connect, readme_sftp_dbus_mount, readme_content_comparison_md5, readme_incremental_index_cache, readme_kdeconnect_reconnect [EXTRACTED 1.00]
- **Modules GUI F1-F5** — readme_f1_android_download, readme_f2_duplicate_detection, readme_f3_conversion, readme_f4_batch_rename, readme_f5_sort_by_date [EXTRACTED 1.00]
- **Dépendances Python** — requirements_pyside6_essentials, requirements_pillow, requirements_imagehash, requirements_pillow_heif [EXTRACTED 1.00]

## Communities (20 total, 7 thin omitted)

### Community 1 - "Dates et renommage"
Cohesion: 0.12
Nodes (15): apply(), _exif(), has_undo(), list_files(), _load_log(), make_transform(), plan(), _predefined() (+7 more)

### Community 3 - "Téléchargement Android (cœur)"
Cohesion: 0.06
Nodes (16): backup(), BackupError, _converted(), _copy_hashing(), file_signature(), find_source(), _free_dest(), index() (+8 more)

### Community 4 - "subprocess"
Cohesion: 0.05
Nodes (18): convert(), _convert_image(), _convert_video(), _duration_us(), is_video(), list_files(), missing_tool(), plan() (+10 more)

### Community 5 - "updater.py"
Cohesion: 0.06
Nodes (25): _check(), _install(), FetchNotesTest, InstallBinaryTest, _allowed_signers(), check(), check_async(), _run() (+17 more)

### Community 6 - "Tri par année et albums"
Cohesion: 0.08
Nodes (15): blur_image(), make_album(), exif_datetime(), filename_datetime(), _plausible(), video_datetime(), analyse(), detect_year() (+7 more)

### Community 7 - "Documentation et dépendances"
Cohesion: 0.08
Nodes (25): Casper Pictures Saver, Détection de date (EXIF, nom, vidéo, mtime), Dossier Erreur_tri, F1 Téléchargement Android (KDE Connect), F2 Détection de doublons, F3 Conversion images/vidéos, F4 Renommage en lot, F5 Tri par date (+17 more)

### Community 8 - "Doublons"
Cohesion: 0.08
Nodes (16): delete(), find_duplicates(), fmt_date(), fmt_size(), fsize(), keep_best(), keep_newest(), keep_oldest() (+8 more)

### Community 9 - "faces.py"
Cohesion: 0.05
Nodes (34): _animal_models(), blur_boxes(), connect(), delete_all(), detect(), detect_animals(), faces(), groups() (+26 more)

### Community 10 - "DeviceMount"
Cohesion: 0.15
Nodes (3): DeviceMount, _lazy_unmount(), list_devices()

### Community 11 - "FacesPage"
Cohesion: 0.10
Nodes (7): delete_person(), people(), photo_faces(), set_reference(), FacesPage, _pixmap(), FacesPagesTest

### Community 12 - "Worker"
Cohesion: 0.05
Nodes (13): main(), MainWindow, ChangelogPage, to_html(), _trash(), mono(), pick_dir(), ProgressPanel (+5 more)

### Community 17 - ".__init__"
Cohesion: 0.18
Nodes (3): ask(), UpdateBanner, install_mode()

### Community 22 - "_wait"
Cohesion: 0.27
Nodes (3): UpdateBannerTest, broken(), _wait()

## Knowledge Gaps
- **10 isolated node(s):** `Casper the white cat mascot (blue eyes, pink ears/nose)`, `Casper Pictures Saver App Icon (white cat line drawing)`, `Dossier Erreur_tri`, `Changelog (Aide → Changelog)`, `Intégration bureau KDE (.desktop)` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 233 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Worker` connect `Worker` to `BackupPage`, `Dates et renommage`, `RenamePage`, `subprocess`, `Doublons`, `faces.py`, `FacesPage`, `Worker`, `CheckTree`, `SortPage`, `.__init__`?**
  _High betweenness centrality (0.082) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `FacesPage` (e.g. with `MainWindow` and `ProgressPanel`) actually correct?**
  _`FacesPage` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Casper the white cat mascot (blue eyes, pink ears/nose)`, `Casper Pictures Saver App Icon (white cat line drawing)`, `Dossier Erreur_tri` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Dates et renommage` be split into smaller, more focused modules?**
  _Cohesion score 0.12375533428165007 - nodes in this community are weakly interconnected._
- **Why does `FacesPage` connect `FacesPage` to `.__init__`, `Worker`, `Worker`?**
  _High betweenness centrality (0.074) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `Worker` (e.g. with `BackupPage` and `ConvertPage`) actually correct?**
  _`Worker` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `Téléchargement Android (cœur)` be split into smaller, more focused modules?**
  _Cohesion score 0.06386066763425254 - nodes in this community are weakly interconnected._