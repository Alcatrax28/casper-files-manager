# Casper - Files Manager

*Anciennement Casper Pictures Saver (jusqu'à la v2.6.1) : au premier lancement de la v2.7.0, préférences, base des visages et cache passent automatiquement au nouveau nom.*

Application de bureau (Qt / PySide6) pour sauvegarder, trier et gérer ses photos et vidéos sous Linux.

## Fonctionnalités

Chaque module est une page de la fenêtre, accessible à la souris ou par sa touche. L'historique des versions est dans le menu **Aide → Changelog**. **Préférences → Emplacements par défaut…** : dossier de travail (toutes les fenêtres Parcourir… s'y ouvrent), destination du téléchargement (F1), des sauvegardes triées (F5) et dossier d'envoi sur le téléphone (F8, `DCIM` par défaut) (réglages gardés dans `~/.config/casper-files-manager/settings.ini`).

| Touche | Module | Description |
|--------|--------|-------------|
| F1 | Télécharger | Transfert sans fil depuis un téléphone Android via KDE Connect |
| F2 | Doublons | Doublons exacts et images similaires (pHash), revue avant suppression |
| F3 | Convertir | Images (JPG/PNG/WebP) et vidéos (MP4/WebM), métadonnées conservées |
| F4 | Renommer | Chaîne d'étapes ordonnée, aperçu en direct, filtres, favoris, annulation |
| F5 | Trier | Classement des photos/vidéos par année, destinations séparées |
| F6 | Visages et animaux | Reconnaissance des visages, chats et chiens, 100 % locale : regroupement, noms, images de référence |
| F7 | Albums | Copie ou déplacement des photos où figurent les personnes, animaux ou espèces choisis, visages floutés en option |
| F8 | Envoyer au téléphone | Copie de photos et vidéos d'un ou plusieurs dossiers du PC vers le téléphone |

Partout : choix des dossiers par les fenêtres natives du bureau (en français), listes à cases à cocher, opérations longues en tâche de fond avec barre de progression (calculée sur les octets traités : une vidéo de 2 Go pèse son poids), chat animé et bouton **Annuler** (le fichier en cours est abandonné proprement, rien de partiel n'est laissé).

**Mise à jour** : au lancement, la dernière [release GitHub](https://github.com/Alcatrax28/casper-files-manager/releases) est vérifiée en tâche de fond (résultat mis en cache 24 h, silencieux hors ligne). Si une version plus récente existe, une fenêtre présente ses nouveautés (celles de toutes les versions manquées) : **Installer maintenant** télécharge le binaire et vérifie son empreinte SHA-256 et sa **signature**, ou, si le programme tourne depuis les sources, avance jusqu'au tag de la release après avoir vérifié sa signature (`git verify-tag`), puis redémarre ; **Plus tard** laisse une bannière (**Installer**, ou **F9**, à tout moment). **Aide → Vérifier les mises à jour** relance la vérification sans redémarrer le programme. En cas d'échec, la version en place reste intacte.

**Signature des releases** : la SHA-256 vient du même GitHub que le binaire et ne prouve que l'intégrité. Chaque release est en plus signée avec une clé SSH ed25519 qui ne quitte pas le PC du mainteneur ; sa clé publique est intégrée au programme (`updater.PUBLIC_KEY`). Un compte GitHub volé ne suffit donc pas à pousser une mise à jour piégée : sans signature valide, rien n'est installé. La vérification utilise `ssh-keygen` (OpenSSH).

### F1 — Téléchargement depuis Android (KDE Connect)

- Liste des téléphones joignables, montage SFTP (D-Bus / qdbus6), dossier `DCIM/Camera` trouvé automatiquement
- Choix : photos, vidéos, ou les deux
- Comparaison par **contenu** (taille + MD5 complet) avec la destination — relancer une sauvegarde ne recopie jamais rien — et, en option, avec un dossier de comparaison (votre photothèque)
- Cache d'indexation incrémental : seuls les fichiers nouveaux ou modifiés sont re-hachés
- Option **Convertir les images en JPG** : à la fin du téléchargement, les images copiées qui ne sont pas en JPG (HEIC, PNG, WebP…) sont converties comme dans F3 (qualité 95, métadonnées conservées) ; l'original va à la corbeille et n'est jamais retéléchargé
- Coupure de KDE Connect en cours de route : le téléphone est attendu (5 min) puis remonté, le transfert reprend

### F2 — Détection de doublons

- **Passe 1** : doublons exacts (images + vidéos), pré-cochés. Rapide : seuls les fichiers de même taille sont comparés, d'abord sur leurs 64 premiers Ko, et seuls ceux qui restent identiques sont lus en entier (MD5)
- **Passe 2** : empreinte perceptuelle pHash (images, distance de Hamming ≤ 4), jamais pré-cochés ; décodage réduit et parallèle
- Sélection rapide : recommandée (plus grand / nom le plus court / plus ancien), garder le plus ancien, garder le plus récent
- Aperçu de l'image, double-clic pour ouvrir
- Suppression vers la **corbeille** par défaut ; alerte si tous les fichiers d'un groupe sont cochés
- Les liens symboliques sont ignorés

### F3 — Conversion

**Images** (Pillow) : JPG, PNG, GIF, BMP, WebP, HEIC/HEIF, TIFF → JPG (qualité 95), PNG (sans perte), WebP (qualité 90).
**Vidéos** (ffmpeg) : MP4, MOV, AVI, MKV, 3GP, M4V, WMV, FLV, WebM → MP4 H.264, MP4 H.265, WebM VP9.

- EXIF, profil couleur et date de modification conservés
- Progression à l'intérieur de chaque vidéo ; Annuler interrompt ffmpeg immédiatement
- Originaux conservés par défaut, sinon mis à la corbeille (jamais si la conversion a échoué)

### F4 — Renommage en lot

Tout se fait dans la page : arborescence des dossiers à gauche, fichiers et **nouveaux noms en direct** à droite (tri par colonne : nom, taille, date, dossier ; l'ordre affiché est celui de la numérotation).

**Chaîne d'étapes** : on ajoute autant d'étapes que voulu (même plusieurs du même type), on les active / désactive et on les **réordonne** (↑ ↓ ou glisser). Elles s'appliquent de haut en bas, chacune sur le résultat de la précédente : « Préfixe IMG_ » puis « Numérotation au début » donne `001_IMG_nom`, l'ordre inverse `IMG_001_nom`.

Étapes : nouveau nom, préfixe, suffixe, insertion, remplacer (texte ou regex, casse au choix), supprimer (caractères, positions, motif, chiffres, symboles, espaces), casse, numérotation (début, pas, chiffres, par dossier), date de prise de vue ou du fichier (format `AAAA-MM-JJ_hh-mm-ss` libre), dossier parent, propriété du fichier (dimensions, appareil, ISO, focale, durée vidéo, taille), liste collée du presse-papiers (une ligne par fichier), extension, prédéfini IMG/VID.

- **Favoris** : chaînes d'étapes enregistrées (dans les préférences) et rechargées en un clic
- **Filtres** : fichiers et/ou dossiers, sous-dossiers, masque `*.jpg; *.heic`, regex, longueur du nom et du chemin
- **Date de prise de vue…** : décaler (appareil mal réglé, fuseau horaire) ou fixer la date EXIF / vidéo des fichiers cochés, sans réencoder (nécessite `exiftool`)
- Jamais d'écrasement, conflits signalés et suffixés, noms invalides refusés
- Journal d'annulation par dossier (« Annuler le dernier renommage »), dossiers renommés compris

### Echo - renaming utility

F4 existe aussi en programme à part, **Echo - renaming utility** (binaire `echo-renaming-utility`, ~85 Mo au lieu de ~240 : sans la reconnaissance des visages). Même code que F4 — une correction profite aux deux — avec ses propres préférences (`~/.config/echo-renaming-utility/`). Depuis les sources : `venv/bin/python echo.py` ; compilation : `venv/bin/pyinstaller echo-renaming-utility.spec --clean`. Mise à jour comme Casper (menu Aide, F9), signée, depuis les mêmes releases.

### F5 — Tri par date

- Date lue dans l'EXIF, le nom du fichier (`IMG_`, `VID_`, `PXL_`, `Screenshot_`, `AAAAMMJJ`…), les métadonnées vidéo, sinon la date de modification (signalée en orange)
- Aperçu triable : année, origine de la date, destination
- Destinations séparées photos / vidéos, sous-dossiers `<destination>/<année>/`
- Copie (la source n'est jamais modifiée) ou déplacement (fichiers sans date → `Erreur_tri/`)
- Un fichier déjà présent à l'identique est ignoré : relancer un tri ne crée pas de copies `_1`

### F6 — Visages et animaux

Tout se passe sur votre ordinateur : aucune photo ni aucun visage n'est envoyé en ligne.

- Détection (YuNet) et reconnaissance (SFace) par OpenCV ; seules les photos nouvelles ou modifiées sont analysées
- Les visages inconnus sont regroupés par ressemblance : **Nommer…** un groupe crée la personne
- **Image de référence** (★) : les photos ajoutées plus tard sont comparées aux références et proposées (?) à la bonne personne ; **Valider** ou **Pas cette personne**
- **Chercher d'autres photos** : après avoir trié quelques visages d'une personne, tous ses visages validés (pas seulement ses références) servent à lui proposer les inconnus qui lui ressemblent
- Nommer une partie d'un groupe laisse sur ce groupe : on enchaîne le tri. Les visages peuvent aussi être glissés de la grille sur une personne ou une catégorie
- La photo s'affiche avec le nom de chaque personne sur son visage (vert : validé, orange : proposé)
- Une photo renommée (F4) ou déplacée (F5) garde ses noms
- **Personnes / Animaux** : les chats et les chiens (YOLOX) sont regroupés par individu (DINOv2) ; nommez-les (« Echo ») comme une personne, avec les mêmes boutons. Un nom désigne soit une personne, soit un animal
- Les photos analysées avant l'arrivée des animaux sont relues une seule fois pour eux, sans toucher aux visages déjà nommés
- Données dans `~/.local/share/casper-files-manager/faces.db` ; **Effacer toutes les données…** les supprime

### F7 — Albums

- Cocher des personnes, des animaux nommés ou une espèce (Chats, Chiens) : photos où ils figurent tous, ou au moins l'un
- Onglets **Personnes** et **Animaux** (animaux nommés et espèces)
- **Copier** (les originaux ne bougent pas) ou **Déplacer** (visages et noms suivent la photo) ; relancer ne crée pas de doublons
- Option **Flouter les visages de :** (décochée par défaut) — personnes, catégories ou visages inconnus choisis, rendus illisibles et position GPS retirée. En copie, l'album reçoit les versions floutées ; en déplacement, il contient `original/` et `flou/`. Seuls les visages détectés par F6 sont floutés

### F8 — Envoyer au téléphone

- L'inverse de F1 : photos et vidéos du PC copiées sur le téléphone via KDE Connect (module « Accès aux fichiers »)
- **Ajouter un dossier…** autant de fois que voulu ; les fichiers de tous les dossiers sont listés, **Tout sélectionner** coche ou décoche tout
- Dossier d'arrivée sur le téléphone au choix (`DCIM` par défaut, là où la galerie cherche les photos) ; un fichier de même nom et même taille déjà présent est ignoré, relancer ne crée pas de doublons

## Installation

### Binaire précompilé (recommandé)

Télécharger le binaire depuis les [releases](https://github.com/Alcatrax28/casper-files-manager/releases) :

```bash
chmod +x casper-files-manager
./casper-files-manager
```

### Depuis les sources

```bash
git clone https://github.com/Alcatrax28/casper-files-manager.git
cd casper-files-manager
python3 -m venv venv
venv/bin/pip install -r requirements.txt
./run.sh
```

Si une mise à jour apporte une nouvelle dépendance (c'est le cas de PySide6 en venant de la v1.6.0), elle est installée automatiquement depuis `requirements.txt` au lancement suivant.

### Compiler soi-même

```bash
venv/bin/pip install pyinstaller
venv/bin/pyinstaller casper-files-manager.spec --clean
./dist/casper-files-manager
```

### Publier une release signée (mainteneur)

La clé privée `~/.ssh/casper-release` (protégée par une phrase de passe) ne quitte jamais le PC ; sa clé publique est `updater.PUBLIC_KEY`. Le binaire et le tag doivent être signés, sinon les versions installées refusent la mise à jour :

```bash
venv/bin/pyinstaller echo-renaming-utility.spec --clean --noconfirm --workpath build/echo
ssh-keygen -Y sign -f ~/.ssh/casper-release -n casper-pictures-saver dist/casper-files-manager dist/echo-renaming-utility
git -c gpg.format=ssh -c user.signingkey=~/.ssh/casper-release tag -s vX.Y.Z -m "vX.Y.Z"
git push origin vX.Y.Z
cp dist/casper-files-manager dist/casper-pictures-saver
cp dist/casper-files-manager.sig dist/casper-pictures-saver.sig
gh release create vX.Y.Z dist/casper-files-manager dist/casper-files-manager.sig \
    dist/casper-pictures-saver dist/casper-pictures-saver.sig \
    dist/echo-renaming-utility dist/echo-renaming-utility.sig --notes-file notes.md --latest
```

L'identifiant de signature reste `casper-pictures-saver` (ancien nom du programme, jusqu'à la v2.6.1) : les versions installées le vérifient. Pour la même raison, le binaire est aussi joint sous son ancien nom : une version antérieure à la v2.7.0 ne cherche que celui-là.

Echo se met à jour depuis les mêmes releases (même version que Casper) : chaque release doit aussi contenir `echo-renaming-utility` et sa `.sig`, sinon Echo signale « Aucun binaire » à l'installation.

### Tests

```bash
venv/bin/python -m unittest discover tests
```

## Prérequis

- Linux ; KDE Plasma 6 recommandé (F1, fenêtres de dialogue natives)
- `kdeconnect-cli` et `qdbus6` installés, KDE Connect apparié sur le téléphone Android (F1)
- [ffmpeg](https://ffmpeg.org/) pour la conversion vidéo (F3) et la date des vidéos (F5) — `sudo pacman -S ffmpeg` ou `sudo apt install ffmpeg`
- Depuis les sources : Python 3 récent (testé avec 3.14) et les paquets de `requirements.txt` (PySide6, Pillow, imagehash, pillow-heif, OpenCV)

Modèles inclus dans `models/` : [YuNet](https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet) (licence MIT), [SFace](https://github.com/opencv/opencv_zoo/tree/main/models/face_recognition_sface), [YOLOX](https://github.com/opencv/opencv_zoo/tree/main/models/object_detection_yolox) et [DINOv2 small](https://huggingface.co/onnx-community/dinov2-small) (licence Apache 2.0).

## Intégration bureau (KDE)

Pour ajouter l'application au lanceur :

```bash
# Copier l'icône
cp icon.png ~/.local/share/icons/hicolor/256x256/apps/casper-files-manager.png

# Créer le .desktop
cat > ~/.local/share/applications/casper-files-manager.desktop << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Casper - Files Manager
GenericName=Gestionnaire de photos
Comment=Sauvegarde, tri et gestion de photos via Android/KDE Connect
Exec=/chemin/vers/dist/casper-files-manager
Icon=casper-files-manager
Terminal=false
Categories=Utility;Graphics;
EOF
```
