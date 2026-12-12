# Graph Report - Casper_Pictures_Saver  (2026-12-12)

## Corpus Check
- 40 files · ~26,471 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: .onnx 4, (none) 1, .spec 1)

## Summary
- 684 nodes · 1613 edges · 24 communities (18 shown, 6 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 116 edges (avg confidence: 0.87)
- Token cost: 145,919 input · 0 output

## Graph Freshness
- Built from commit: `69b449e2`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- subprocess
- Dates et renommage
- RenamePage
- Téléchargement Android (cœur)
- convert
- updater.py
- Tri par année et albums
- Documentation et dépendances
- Doublons
- faces.py
- DeviceMount
- FacesPage
- Worker
- check
- Icône
- load_app
- convert.py
- .__init__
- SignatureTest
- .install
- install_git
- UpdateError
- threading

## God Nodes (most connected - your core abstractions)
1. `FacesPage` - 38 edges
2. `Worker` - 38 edges
3. `ProgressPanel` - 33 edges
4. `RenamePage` - 27 edges
5. `MainWindow` - 23 edges
6. `DuplicatesPage` - 22 edges
7. `CheckTree` - 20 edges
8. `pick_dir()` - 20 edges
9. `AlbumPage` - 18 edges
10. `FacesTest` - 18 edges

## Surprising Connections (you probably didn't know these)
- `_install()` --calls--> `install_binary()`  [EXTRACTED]
  gui/update_banner.py → updater.py
- `broken()` --calls--> `UpdateError`  [EXTRACTED]
  tests/test_gui_update.py → updater.py
- `main()` --calls--> `restart()`  [EXTRACTED]
  gui/app.py → updater.py
- `CloseTest` --uses--> `MainWindow`  [INFERRED]
  tests/test_gui_close.py → gui/app.py
- `WorkDirTest` --uses--> `MainWindow`  [INFERRED]
  tests/test_preferences.py → gui/app.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Flux de sauvegarde Android** — readme_kde_connect, readme_sftp_dbus_mount, readme_content_comparison_md5, readme_incremental_index_cache, readme_kdeconnect_reconnect [EXTRACTED 1.00]
- **Modules GUI F1-F5** — readme_f1_android_download, readme_f2_duplicate_detection, readme_f3_conversion, readme_f4_batch_rename, readme_f5_sort_by_date [EXTRACTED 1.00]
- **Dépendances Python** — requirements_pyside6_essentials, requirements_pillow, requirements_imagehash, requirements_pillow_heif [EXTRACTED 1.00]

## Communities (24 total, 6 thin omitted)

### Community 0 - "subprocess"
Cohesion: 0.17
Nodes (6): _lazy_unmount(), list_devices(), ping_device(), keypair(), sign(), verify_signature()

### Community 1 - "Dates et renommage"
Cohesion: 0.08
Nodes (21): exif_datetime(), filename_datetime(), _plausible(), video_datetime(), apply(), _exif(), has_undo(), list_files() (+13 more)

### Community 2 - "RenamePage"
Cohesion: 0.07
Nodes (7): is_video(), AlbumPage, ConvertPage, RenamePage, SortPage, pick(), CheckTree

### Community 3 - "Téléchargement Android (cœur)"
Cohesion: 0.06
Nodes (16): backup(), BackupError, _converted(), _copy_hashing(), file_signature(), find_source(), _free_dest(), index() (+8 more)

### Community 4 - "convert"
Cohesion: 0.13
Nodes (6): convert(), _convert_image(), list_files(), plan(), ImageTest, VideoTest

### Community 5 - "updater.py"
Cohesion: 0.16
Nodes (6): InstallBinaryTest, _download(), install_binary(), restart(), _system_env(), _unlink()

### Community 6 - "Tri par année et albums"
Cohesion: 0.12
Nodes (7): copy_album(), analyse(), list_media(), _size(), _target(), transfer(), SortTest

### Community 7 - "Documentation et dépendances"
Cohesion: 0.08
Nodes (25): Casper Pictures Saver, Détection de date (EXIF, nom, vidéo, mtime), Dossier Erreur_tri, F1 Téléchargement Android (KDE Connect), F2 Détection de doublons, F3 Conversion images/vidéos, F4 Renommage en lot, F5 Tri par date (+17 more)

### Community 8 - "Doublons"
Cohesion: 0.08
Nodes (16): delete(), find_duplicates(), fmt_date(), fmt_size(), fsize(), keep_best(), keep_newest(), keep_oldest() (+8 more)

### Community 9 - "faces.py"
Cohesion: 0.06
Nodes (33): _animal_models(), connect(), delete_all(), detect(), detect_animals(), faces(), groups(), ignore_faces() (+25 more)

### Community 11 - "FacesPage"
Cohesion: 0.08
Nodes (8): delete_person(), photo_faces(), set_reference(), FacesPage, _pixmap(), FacesPagesTest, UpdateBannerTest, _wait()

### Community 12 - "Worker"
Cohesion: 0.05
Nodes (16): main(), MainWindow, BackupPage, pick(), ChangelogPage, to_html(), _trash(), mono() (+8 more)

### Community 13 - "check"
Cohesion: 0.19
Nodes (9): _check(), FetchNotesTest, check(), check_now(), _fetch_and_cache(), _fetch_latest(), is_newer(), _parse_version() (+1 more)

### Community 15 - "load_app"
Cohesion: 0.22
Nodes (3): load_app(), LoadAppTest, _missing()

### Community 16 - "convert.py"
Cohesion: 0.23
Nodes (5): _convert_video(), _duration_us(), is_video(), missing_tool(), source_ext()

### Community 20 - ".install"
Cohesion: 0.22
Nodes (4): ask(), install_mode(), _load_cache(), notes()

### Community 21 - "install_git"
Cohesion: 0.25
Nodes (3): _install(), _allowed_signers(), install_git()

### Community 22 - "UpdateError"
Cohesion: 0.33
Nodes (3): broken(), _fetch_release(), UpdateError

## Knowledge Gaps
- **10 isolated node(s):** `Casper the white cat mascot (blue eyes, pink ears/nose)`, `Casper Pictures Saver App Icon (white cat line drawing)`, `Dossier Erreur_tri`, `Changelog (Aide → Changelog)`, `Intégration bureau KDE (.desktop)` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 229 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **6 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Worker` connect `Worker` to `Dates et renommage`, `RenamePage`, `Tri par année et albums`, `Doublons`, `FacesPage`, `convert.py`, `.__init__`, `.install`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `FacesPage` (e.g. with `MainWindow` and `ProgressPanel`) actually correct?**
  _`FacesPage` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Casper the white cat mascot (blue eyes, pink ears/nose)`, `Casper Pictures Saver App Icon (white cat line drawing)`, `Dossier Erreur_tri` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Dates et renommage` be split into smaller, more focused modules?**
  _Cohesion score 0.07792207792207792 - nodes in this community are weakly interconnected._
- **Why does `FacesPage` connect `FacesPage` to `.__init__`, `Worker`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `Worker` (e.g. with `AlbumPage` and `BackupPage`) actually correct?**
  _`Worker` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `RenamePage` be split into smaller, more focused modules?**
  _Cohesion score 0.06830601092896176 - nodes in this community are weakly interconnected._