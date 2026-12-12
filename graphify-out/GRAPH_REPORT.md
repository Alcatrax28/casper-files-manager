# Graph Report - Casper_Pictures_Saver  (2026-12-12)

## Corpus Check
- 39 files · ~25,453 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: .onnx 4, (none) 1, .spec 1)

## Summary
- 662 nodes · 1564 edges · 20 communities (12 shown, 8 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 119 edges (avg confidence: 0.87)
- Token cost: 145,919 input · 0 output

## Graph Freshness
- Built from commit: `e98cf79d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- CheckTree
- Dates et renommage
- RenamePage
- Téléchargement Android (cœur)
- Conversion (cœur)
- Mises à jour
- Tri par année et albums
- Documentation et dépendances
- Doublons
- faces.py
- BackupPage
- FacesPage
- Worker
- UpdateBannerTest
- Icône
- load_app
- SortPage
- UpdateBanner
- Worker
- ConvertPage

## God Nodes (most connected - your core abstractions)
1. `Worker` - 39 edges
2. `FacesPage` - 38 edges
3. `ProgressPanel` - 34 edges
4. `RenamePage` - 27 edges
5. `MainWindow` - 24 edges
6. `DuplicatesPage` - 22 edges
7. `pick_dir()` - 20 edges
8. `CheckTree` - 20 edges
9. `AlbumPage` - 18 edges
10. `FacesTest` - 18 edges

## Surprising Connections (you probably didn't know these)
- `UpdateBannerTest` --uses--> `MainWindow`  [INFERRED]
  tests/test_gui_update.py → gui/app.py
- `WorkDirTest` --uses--> `MainWindow`  [INFERRED]
  tests/test_preferences.py → gui/app.py
- `CloseTest` --uses--> `MainWindow`  [INFERRED]
  tests/test_gui_close.py → gui/app.py
- `FacesPagesTest` --uses--> `FacesPage`  [INFERRED]
  tests/test_gui_faces.py → gui/faces_page.py
- `broken()` --calls--> `UpdateError`  [EXTRACTED]
  tests/test_gui_update.py → updater.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Flux de sauvegarde Android** — readme_kde_connect, readme_sftp_dbus_mount, readme_content_comparison_md5, readme_incremental_index_cache, readme_kdeconnect_reconnect [EXTRACTED 1.00]
- **Modules GUI F1-F5** — readme_f1_android_download, readme_f2_duplicate_detection, readme_f3_conversion, readme_f4_batch_rename, readme_f5_sort_by_date [EXTRACTED 1.00]
- **Dépendances Python** — requirements_pyside6_essentials, requirements_pillow, requirements_imagehash, requirements_pillow_heif [EXTRACTED 1.00]

## Communities (20 total, 8 thin omitted)

### Community 1 - "Dates et renommage"
Cohesion: 0.10
Nodes (17): apply(), _exif(), has_undo(), list_files(), _load_log(), make_transform(), plan(), _predefined() (+9 more)

### Community 3 - "Téléchargement Android (cœur)"
Cohesion: 0.06
Nodes (16): backup(), BackupError, _converted(), _copy_hashing(), file_signature(), find_source(), _free_dest(), index() (+8 more)

### Community 4 - "Conversion (cœur)"
Cohesion: 0.06
Nodes (15): convert(), _convert_image(), _convert_video(), _duration_us(), is_video(), list_files(), missing_tool(), plan() (+7 more)

### Community 5 - "Mises à jour"
Cohesion: 0.07
Nodes (23): main(), _check(), _install(), FetchNotesTest, InstallBinaryTest, broken(), check(), check_async() (+15 more)

### Community 6 - "Tri par année et albums"
Cohesion: 0.08
Nodes (14): copy_album(), exif_datetime(), filename_datetime(), _plausible(), video_datetime(), analyse(), detect_year(), is_video() (+6 more)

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
Cohesion: 0.10
Nodes (6): delete_person(), photo_faces(), set_reference(), FacesPage, _pixmap(), FacesPagesTest

### Community 12 - "Worker"
Cohesion: 0.06
Nodes (10): ChangelogPage, to_html(), _trash(), mono(), pick_dir(), ProgressPanel, settings(), work_dir() (+2 more)

### Community 15 - "load_app"
Cohesion: 0.22
Nodes (3): load_app(), LoadAppTest, _missing()

### Community 17 - "UpdateBanner"
Cohesion: 0.19
Nodes (3): ask(), UpdateBanner, install_mode()

## Knowledge Gaps
- **10 isolated node(s):** `Casper the white cat mascot (blue eyes, pink ears/nose)`, `Casper Pictures Saver App Icon (white cat line drawing)`, `Dossier Erreur_tri`, `Changelog (Aide → Changelog)`, `Intégration bureau KDE (.desktop)` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 223 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Worker` connect `Worker` to `CheckTree`, `Dates et renommage`, `RenamePage`, `Conversion (cœur)`, `Tri par année et albums`, `Doublons`, `BackupPage`, `FacesPage`, `Worker`, `SortPage`, `UpdateBanner`, `ConvertPage`?**
  _High betweenness centrality (0.090) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `Worker` (e.g. with `AlbumPage` and `BackupPage`) actually correct?**
  _`Worker` has 8 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Casper the white cat mascot (blue eyes, pink ears/nose)`, `Casper Pictures Saver App Icon (white cat line drawing)`, `Dossier Erreur_tri` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Dates et renommage` be split into smaller, more focused modules?**
  _Cohesion score 0.10299003322259136 - nodes in this community are weakly interconnected._
- **Why does `FacesPage` connect `FacesPage` to `Dates et renommage`, `Worker`, `Worker`, `UpdateBanner`?**
  _High betweenness centrality (0.079) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `FacesPage` (e.g. with `MainWindow` and `ProgressPanel`) actually correct?**
  _`FacesPage` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `Téléchargement Android (cœur)` be split into smaller, more focused modules?**
  _Cohesion score 0.06386066763425254 - nodes in this community are weakly interconnected._