# Graph Report - Casper_Pictures_Saver  (2026-12-13)

## Corpus Check
- 47 files · ~34,260 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: .onnx 4, .spec 2, (none) 1)

## Summary
- 828 nodes · 1981 edges · 34 communities (26 shown, 8 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 126 edges (avg confidence: 0.86)
- Token cost: 145,919 input · 0 output

## Graph Freshness
- Built from commit: `98a95ea3`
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
- CheckTree
- Icône
- BackupPage
- steps
- PushPage
- AlbumPage
- transfer
- albums.py
- test_signature.py
- updater.py
- Worker
- FakeMount
- push.py
- main
- ConvertPage
- install_binary
- subprocess
- sort.py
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
- `CloseTest` --uses--> `MainWindow`  [INFERRED]
  tests/test_gui_close.py → gui/app.py
- `main()` --calls--> `RenamePage`  [EXTRACTED]
  echo.py → gui/rename_page.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Flux de sauvegarde Android** — readme_kde_connect, readme_sftp_dbus_mount, readme_content_comparison_md5, readme_incremental_index_cache, readme_kdeconnect_reconnect [EXTRACTED 1.00]
- **Modules GUI F1-F5** — readme_f1_android_download, readme_f2_duplicate_detection, readme_f3_conversion, readme_f4_batch_rename, readme_f5_sort_by_date [EXTRACTED 1.00]
- **Dépendances Python** — requirements_pyside6_essentials, requirements_pillow, requirements_imagehash, requirements_pillow_heif [EXTRACTED 1.00]

## Communities (34 total, 8 thin omitted)

### Community 0 - "DeviceMount"
Cohesion: 0.17
Nodes (3): DeviceMount, _lazy_unmount(), list_devices()

### Community 1 - "rename.py"
Cohesion: 0.07
Nodes (26): apply(), _build(), date(), from_list(), number(), prop(), _clean(), _f() (+18 more)

### Community 2 - "RenamePage"
Cohesion: 0.08
Nodes (8): new_step(), Item, RenamePage, changed(), _summary(), settings(), RenamePageTest, _wait()

### Community 3 - "backup.py"
Cohesion: 0.21
Nodes (8): _converted(), file_signature(), index(), on_chunk(), _load_cache(), _load_json(), _save_cache(), to_jpg()

### Community 4 - "convert"
Cohesion: 0.15
Nodes (4): list_files(), plan(), ImageTest, VideoTest

### Community 5 - "check"
Cohesion: 0.20
Nodes (8): _check(), FetchNotesTest, check(), check_now(), _fetch_and_cache(), _fetch_latest(), is_newer(), _parse_version()

### Community 6 - "sort.py"
Cohesion: 0.24
Nodes (4): analyse(), list_media(), transfer(), SortTest

### Community 7 - "Documentation et dépendances"
Cohesion: 0.08
Nodes (25): Casper Pictures Saver, Détection de date (EXIF, nom, vidéo, mtime), Dossier Erreur_tri, F1 Téléchargement Android (KDE Connect), F2 Détection de doublons, F3 Conversion images/vidéos, F4 Renommage en lot, F5 Tri par date (+17 more)

### Community 8 - "Doublons"
Cohesion: 0.08
Nodes (16): delete(), find_duplicates(), fmt_date(), fmt_size(), fsize(), keep_best(), keep_newest(), keep_oldest() (+8 more)

### Community 9 - "faces.py"
Cohesion: 0.06
Nodes (33): _animal_models(), blur_boxes(), delete_all(), detect(), detect_animals(), faces(), groups(), _iou() (+25 more)

### Community 11 - "FacesPage"
Cohesion: 0.08
Nodes (9): delete_person(), ignore_faces(), photo_faces(), set_reference(), FacesPage, _pixmap(), FacesPagesTest, UpdateBannerTest (+1 more)

### Community 12 - "app.py"
Cohesion: 0.05
Nodes (14): main(), MainWindow, migrate_data(), ChangelogPage, to_html(), _trash(), default(), mono() (+6 more)

### Community 13 - "CheckTree"
Cohesion: 0.18
Nodes (3): SortPage, pick(), CheckTree

### Community 16 - "steps"
Cohesion: 0.10
Nodes (20): runs-on, steps, QT_QPA_PLATFORM, jobs, build, name, on, push (+12 more)

### Community 18 - "AlbumPage"
Cohesion: 0.23
Nodes (3): connect(), AlbumPage, _fill()

### Community 19 - "transfer"
Cohesion: 0.15
Nodes (3): _copy_hashing(), transfer(), BackupTest

### Community 20 - "albums.py"
Cohesion: 0.23
Nodes (4): blur_image(), make_album(), _size(), _target()

### Community 21 - "test_signature.py"
Cohesion: 0.11
Nodes (6): load_app(), LoadAppTest, _missing(), keypair(), sign(), SignatureTest

### Community 22 - "updater.py"
Cohesion: 0.18
Nodes (5): check_async(), _run(), _load_cache(), notes(), _system_env()

### Community 25 - "push.py"
Cohesion: 0.23
Nodes (5): BackupError, _free_dest(), _copy(), push(), send()

### Community 26 - "main"
Cohesion: 0.29
Nodes (4): main(), old_exe(), restart(), _unlink()

### Community 28 - "install_binary"
Cohesion: 0.18
Nodes (6): InstallBinaryTest, broken(), _download(), _fetch_release(), install_binary(), UpdateError

### Community 29 - "subprocess"
Cohesion: 0.13
Nodes (9): convert(), _convert_image(), _convert_video(), _duration_us(), is_video(), missing_tool(), source_ext(), ping_device() (+1 more)

### Community 30 - "sort.py"
Cohesion: 0.14
Nodes (8): exif_datetime(), filename_datetime(), _plausible(), video_datetime(), _shot_date(), detect_year(), is_video(), VideoDateTest

### Community 31 - ".install"
Cohesion: 0.14
Nodes (4): ask(), _install(), UpdateBanner, install_mode()

### Community 32 - "install_git"
Cohesion: 0.33
Nodes (3): _allowed_signers(), install_git(), _save_cache()

## Knowledge Gaps
- **10 isolated node(s):** `Casper the white cat mascot (blue eyes, pink ears/nose)`, `Casper Pictures Saver App Icon (white cat line drawing)`, `Dossier Erreur_tri`, `Changelog (Aide → Changelog)`, `Intégration bureau KDE (.desktop)` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 285 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Worker` connect `Worker` to `rename.py`, `RenamePage`, `Doublons`, `FacesPage`, `app.py`, `CheckTree`, `BackupPage`, `PushPage`, `AlbumPage`, `subprocess`, `.install`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `RenamePage` (e.g. with `MainWindow` and `ProgressPanel`) actually correct?**
  _`RenamePage` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Casper the white cat mascot (blue eyes, pink ears/nose)`, `Casper Pictures Saver App Icon (white cat line drawing)`, `Dossier Erreur_tri` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `rename.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07039337474120083 - nodes in this community are weakly interconnected._
- **Why does `RenamePage` connect `RenamePage` to `rename.py`, `app.py`, `Worker`, `main`, `.install`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Worker` (e.g. with `BackupPage` and `PushPage`) actually correct?**
  _`Worker` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `RenamePage` be split into smaller, more focused modules?**
  _Cohesion score 0.08144796380090498 - nodes in this community are weakly interconnected._