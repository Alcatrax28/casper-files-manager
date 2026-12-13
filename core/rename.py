"""
Logique de renommage en lot, sans interface.

  list_entries(folder, …)    → fichiers et/ou dossiers retenus par les filtres
  pipeline(steps, entries)   → fn(path, idx) → nouveau nom ou None
  plan(entries, transform)   → [(path, nouveau nom | None, conflit résolu ?)]
  apply(folder, plan)        → renomme + journal d'annulation (chaîné)
  undo(folder)               → restaure les noms d'origine

Une étape = dict {'type': clé de STEPS, 'on': bool, paramètres…}. Les étapes
s'appliquent dans l'ordre de la liste, chacune sur le résultat de la précédente :
« Préfixe IMG_ » puis « Numérotation au début » donne 001_IMG_nom.
"""

import fnmatch
import json
import os
import re
import subprocess
from datetime import datetime
from functools import lru_cache
from pathlib import Path

from .metadata import exif_datetime, video_datetime

UNDO_FILE = ".f4_undo.json"
VIDEO_EXT = {'.mp4', '.mov', '.avi', '.mkv', '.3gp', '.m4v', '.wmv', '.webm', '.flv'}

CASES = [("MAJUSCULES", str.upper), ("minuscules", str.lower),
         ("Titre", str.title), ("Phrase", str.capitalize)]
POSITIONS = ["Au début", "À la fin", "Remplace le nom"]
REMOVE_MODES = ["N premiers caractères", "N derniers caractères", "De la position X à Y",
                "Un motif", "Les chiffres", "Les symboles", "Les espaces"]
DATE_SOURCES = ["Prise de vue (sinon : non renommé)", "Prise de vue, sinon date du fichier",
                "Date de modification du fichier"]
PROPS = ["Largeur", "Hauteur", "Dimensions (LxH)", "Marque de l'appareil",
         "Modèle de l'appareil", "ISO", "Focale (mm)", "Durée de la vidéo (s)", "Taille (Ko)"]
EXT_MODES = ["Changer", "Supprimer", "minuscules", "MAJUSCULES"]


def _f(key, label, kind, default, extra=None, when=None):
    """Champ d'une étape. kind : text, lines, int (extra = bornes), choice (extra = libellés), bool.
    when = (clé, valeurs) : champ utile seulement si params[clé] est dans valeurs."""
    return {'key': key, 'label': label, 'kind': kind, 'default': default,
            'extra': extra, 'when': when}


_POS = lambda d=0: _f('pos', "Position", 'choice', d, POSITIONS)
_SEP = _f('sep', "Séparateur", 'text', '_')

STEPS = {
    'name': ("Nouveau nom", "Remplace le nom par un texte fixe (à compléter par une numérotation)",
             [_f('text', "Texte", 'text', '')]),
    'prefix': ("Préfixe", "Texte ajouté au début du nom", [_f('text', "Texte", 'text', '')]),
    'suffix': ("Suffixe", "Texte ajouté à la fin du nom (avant l'extension)",
               [_f('text', "Texte", 'text', '')]),
    'insert': ("Insérer", "Texte inséré à une position",
               [_f('text', "Texte", 'text', ''),
                _f('at', "Position (0 = début, -1 = fin)", 'int', 0, (-999, 999))]),
    'replace': ("Remplacer", "Texte simple ou expression régulière",
                [_f('find', "Rechercher", 'text', ''), _f('repl', "Remplacer par", 'text', ''),
                 _f('regex', "Expression régulière", 'bool', False),
                 _f('match_case', "Respecter la casse", 'bool', True)]),
    'remove': ("Supprimer", "Caractères, motif, chiffres, symboles ou espaces",
               [_f('mode', "Supprimer", 'choice', 0, REMOVE_MODES),
                _f('n', "N", 'int', 1, (0, 999), ('mode', (0, 1))),
                _f('x', "X (0 = premier caractère)", 'int', 0, (0, 999), ('mode', (2,))),
                _f('y', "Y (exclu)", 'int', 1, (0, 999), ('mode', (2,))),
                _f('motif', "Motif", 'text', '', None, ('mode', (3,))),
                _f('regex', "Expression régulière", 'bool', False, None, ('mode', (3,)))]),
    'case': ("Casse", "MAJUSCULES, minuscules, Titre, Phrase",
             [_f('case', "Casse", 'choice', 0, [c[0] for c in CASES])]),
    'number': ("Numérotation", "Numéro séquentiel, dans l'ordre du tableau",
               [_POS(), _SEP, _f('start', "Commencer à", 'int', 1, (0, 999999)),
                _f('step', "Pas", 'int', 1, (1, 1000)),
                _f('width', "Chiffres (0 = auto)", 'int', 0, (0, 12)),
                _f('per_folder', "Recommencer dans chaque dossier", 'bool', False)]),
    'date': ("Date", "Date de prise de vue (EXIF, vidéos) ou du fichier",
             [_f('source', "Source", 'choice', 0, DATE_SOURCES),
              _f('fmt', "Format (AAAA MM JJ hh mm ss)", 'text', 'AAAA-MM-JJ_hh-mm-ss'), _POS(), _SEP]),
    'parent': ("Dossier parent", "Nom du dossier qui contient le fichier", [_POS(), _SEP]),
    'prop': ("Propriété", "Dimensions, appareil, ISO, durée… lues dans le fichier",
             [_f('prop', "Propriété", 'choice', 0, PROPS), _POS(1), _SEP]),
    'list': ("Liste (presse-papiers)", "Une ligne par fichier, dans l'ordre du tableau",
             [_f('lines', "Lignes", 'lines', ''), _POS(2), _SEP]),
    'ext': ("Extension", "Changer, supprimer ou changer la casse de l'extension",
            [_f('mode', "Extension", 'choice', 0, EXT_MODES),
             _f('new', "Nouvelle extension", 'text', '.jpg', None, ('mode', (0,)))]),
    'imgvid': ("Prédéfini IMG/VID dates",
               "IMG/VIDAAAAmmJJHHMMSS (séparateurs optionnels) → IMG_AAAAmmJJ_HHMMSS (VID_ pour les vidéos)",
               []),
}

_DATE_RE = re.compile(
    r'^(?:IMG|VID)[_-]?(\d{4})[_-]?(\d{2})[_-]?(\d{2})[_-]?(\d{2})[_-]?(\d{2})[_-]?(\d{2})(.*?)$',
    re.IGNORECASE,
)
_TOKENS = {'AAAA': '%Y', 'MM': '%m', 'JJ': '%d', 'hh': '%H', 'mm': '%M', 'ss': '%S'}


def _noop(*_):
    return False


def new_step(kind):
    """Étape de type kind avec ses valeurs par défaut."""
    return {'type': kind, 'on': True, **{f['key']: f['default'] for f in STEPS[kind][2]}}


def needs_metadata(steps):
    """Vrai si l'aperçu doit lire les fichiers (long : à faire en arrière-plan)."""
    return any(s.get('on', True) and s['type'] in ('date', 'prop') for s in steps)


# ─── Liste et filtres ────────────────────────────────────────────────────────

def list_entries(folder, recursive=False, files=True, dirs=False, mask='', regex='',
                 name_len=(0, 0), path_len=(0, 0)):
    """
    Entrées de folder retenues par les filtres, triées. mask : « *.jpg;*.heic » (casse
    ignorée), regex : cherchée dans le nom, *_len : (min, max), 0 = pas de limite.
    Éléments cachés (et contenu des dossiers cachés) exclus. Lève re.error.
    """
    folder = Path(folder)
    masks = [m.strip().lower() for m in re.split(r'[;,]', mask) if m.strip()]
    pat = re.compile(regex) if regex else None
    out = []
    for p in (folder.rglob('*') if recursive else folder.iterdir()):
        rel = p.relative_to(folder)
        if any(part.startswith('.') for part in rel.parts) or p.name == UNDO_FILE:
            continue
        is_dir = p.is_dir()
        if not (dirs if is_dir else files and p.is_file()):
            continue
        if masks and not is_dir and not any(fnmatch.fnmatchcase(p.name.lower(), m) for m in masks):
            continue
        if pat and not pat.search(p.name):
            continue
        if not all(lo <= n and (not hi or n <= hi)
                   for n, (lo, hi) in ((len(p.name), name_len), (len(str(p)), path_len))):
            continue
        out.append(p)
    return sorted(out)


# ─── Métadonnées (en cache : l'aperçu est recalculé à chaque frappe) ─────────

def _clean(value):
    """Une valeur lue dans un fichier ne doit pas créer de sous-dossier dans le nom."""
    return re.sub(r'[/\x00]+', '-', str(value)).strip()


@lru_cache(maxsize=8192)
def _shot_date(path, _mtime):
    return video_datetime(path) if path.suffix.lower() in VIDEO_EXT else exif_datetime(path)


@lru_cache(maxsize=8192)
def _props(path, _mtime):
    out = {}
    try:
        out["Taille (Ko)"] = round(path.stat().st_size / 1024)
    except OSError:
        pass
    if path.suffix.lower() in VIDEO_EXT:
        try:
            r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                                '-show_entries', 'stream=width,height:format=duration',
                                '-of', 'json', str(path)], capture_output=True, text=True, timeout=30)
            info = json.loads(r.stdout or '{}')
            s = (info.get('streams') or [{}])[0]
            w, h = s.get('width'), s.get('height')
            dur = info.get('format', {}).get('duration')
            if dur:
                out["Durée de la vidéo (s)"] = round(float(dur))
        except (OSError, ValueError, subprocess.TimeoutExpired):
            return out
    else:
        try:
            from PIL import Image
            try:
                from pillow_heif import register_heif_opener
                register_heif_opener()
            except ImportError:
                pass
            with Image.open(path) as img:
                w, h = img.size
                exif = img.getexif()
            if exif.get(274) in (5, 6, 7, 8):      # photo prise de côté : affichée tournée
                w, h = h, w
            sub = exif.get_ifd(0x8769)
            for key, val in (("Marque de l'appareil", exif.get(271)),
                             ("Modèle de l'appareil", exif.get(272)),
                             ("ISO", sub.get(34855)), ("Focale (mm)", sub.get(37386))):
                if isinstance(val, tuple):
                    val = val[0]
                if val not in (None, ''):
                    out[key] = round(float(val)) if key == "Focale (mm)" else val
        except Exception:
            return out
    if w and h:
        out.update({"Largeur": w, "Hauteur": h, "Dimensions (LxH)": f"{w}x{h}"})
    return out


def _mtime(path):
    try:
        return path.stat().st_mtime
    except OSError:
        return 0


# ─── Étapes ──────────────────────────────────────────────────────────────────

def _place(stem, value, pos, sep):
    value = _clean(value)
    if not value:
        return stem
    if pos == 2 or not stem:
        return value
    return value + sep + stem if pos == 0 else stem + sep + value


def _build(s, entries):
    """fn(stem, ext, path, idx) → (stem, ext), ou None : l'entrée ne sera pas renommée."""
    t = s['type']
    if t == 'name':
        return lambda st, ext, p, i: (s['text'], ext)
    if t == 'prefix':
        return lambda st, ext, p, i: (s['text'] + st, ext)
    if t == 'suffix':
        return lambda st, ext, p, i: (st + s['text'], ext)
    if t == 'insert':
        def insert(st, ext, p, i):
            at, text = s['at'], s['text']
            if at == -1 or at >= len(st):
                return st + text, ext
            if at <= -len(st):
                return text + st, ext
            return st[:at] + text + st[at:], ext
        return insert
    if t == 'replace':
        if not s['find']:
            return lambda st, ext, p, i: (st, ext)
        flags = 0 if s['match_case'] else re.IGNORECASE
        pat = re.compile(s['find'] if s['regex'] else re.escape(s['find']), flags)
        repl = s['repl'] if s['regex'] else s['repl'].replace('\\', '\\\\')
        return lambda st, ext, p, i: (pat.sub(repl, st), ext)
    if t == 'remove':
        m = s['mode']
        if m == 3:
            if not s['motif']:
                return lambda st, ext, p, i: (st, ext)
            pat = re.compile(s['motif'] if s['regex'] else re.escape(s['motif']))
        else:
            pat = {4: re.compile(r'\d'), 5: re.compile(r'[^\w\s-]'), 6: re.compile(r'\s')}.get(m)
        cut = {0: lambda st: st[s['n']:],
               1: lambda st: st[:-s['n']] if s['n'] > 0 else st,
               2: lambda st: st[:s['x']] + st[s['y']:]}.get(m, lambda st: pat.sub('', st))
        return lambda st, ext, p, i: (cut(st), ext)
    if t == 'case':
        fn = CASES[s['case']][1]
        return lambda st, ext, p, i: (fn(st), ext)
    if t == 'number':
        in_folder, seen = {}, {}
        for p in entries:
            in_folder[p] = seen[p.parent] = seen.get(p.parent, -1) + 1
        last = s['start'] + s['step'] * max(len(entries) - 1, 0)
        width = s['width'] or len(str(last))

        def number(st, ext, p, i):
            k = in_folder.get(p, i) if s['per_folder'] else i
            return _place(st, str(s['start'] + s['step'] * k).zfill(width), s['pos'], s['sep']), ext
        return number
    if t == 'date':
        fmt = re.sub('|'.join(_TOKENS), lambda m: _TOKENS[m.group()], s['fmt'].replace('%', '%%'))

        def date(st, ext, p, i):
            dt = None if s['source'] == 2 or p.is_dir() else _shot_date(p, _mtime(p))
            if dt is None and s['source'] in (1, 2):
                dt = datetime.fromtimestamp(_mtime(p))
            return None if dt is None else (_place(st, dt.strftime(fmt), s['pos'], s['sep']), ext)
        return date
    if t == 'parent':
        return lambda st, ext, p, i: (_place(st, p.parent.name, s['pos'], s['sep']), ext)
    if t == 'prop':
        key = PROPS[s['prop']]

        def prop(st, ext, p, i):
            val = None if p.is_dir() else _props(p, _mtime(p)).get(key)
            return (st, ext) if val is None else (_place(st, val, s['pos'], s['sep']), ext)
        return prop
    if t == 'list':
        lines = [ln.strip() for ln in s['lines'].splitlines()]

        def from_list(st, ext, p, i):
            val = lines[i] if i < len(lines) else ''
            return (_place(st, val, s['pos'], s['sep']), ext) if val else (st, ext)
        return from_list
    if t == 'ext':
        m, new = s['mode'], s['new']
        if m == 0:
            new = new if not new or new.startswith('.') else '.' + new
            return lambda st, ext, p, i: (st, new if ext or not p.is_dir() else ext)
        fn = {1: lambda e: '', 2: str.lower, 3: str.upper}[m]
        return lambda st, ext, p, i: (st, fn(ext))
    if t == 'imgvid':
        def imgvid(st, ext, p, i):
            mt = _DATE_RE.match(st)
            if not mt:
                return st, ext
            Y, mo, D, H, Mi, S, rest = mt.groups()
            prefix = "VID" if ext.lower() in VIDEO_EXT else "IMG"
            return f"{prefix}_{Y}{mo}{D}_{H}{Mi}{S}{rest}", ext
        return imgvid
    raise ValueError(t)


def pipeline(steps, entries):
    """
    Enchaîne les étapes actives dans l'ordre. Lève re.error si une expression
    régulière est invalide. entries : la liste (dans l'ordre du tableau) qui sera
    passée à plan(), pour la numérotation et la liste.
    """
    fns = [_build(s, entries) for s in steps if s.get('on', True)]

    def transform(path, idx):
        if path.is_dir():
            stem, ext = path.name, ''
        else:
            stem, ext = path.stem, path.suffix
        for fn in fns:
            r = fn(stem, ext, path, idx)
            if r is None:
                return None
            stem, ext = r
        return stem + ext
    return transform


# ─── Plan (aperçu exact de ce qui sera appliqué) ─────────────────────────────

def _valid(name):
    return bool(name) and '/' not in name and name not in ('.', '..') \
        and bool(Path(name).stem) and not name.startswith('.')


def _taken(path, candidate, claimed):
    if candidate in claimed:
        return True
    target = path.parent / candidate
    # samefile : un renommage qui ne change que la casse sur un disque
    # insensible à la casse (FAT/exFAT) ne doit pas compter comme conflit.
    return target.exists() and not target.samefile(path)


def plan(files, transform, progress=_noop, cancelled=_noop):
    """Liste de (path, nouveau nom ou None si inchangé/invalide, conflit résolu ?)."""
    claimed = {}   # dossier → noms déjà attribués dans ce lot
    out = []
    for idx, path in enumerate(files):
        if cancelled():
            break
        progress("Calcul de l'aperçu…", idx, len(files), path.name)
        new = transform(path, idx)
        if new is None or new == path.name or not _valid(new):
            out.append((path, None, False))
            continue
        taken = claimed.setdefault(path.parent, set())
        stem, ext = (new, '') if path.is_dir() else (Path(new).stem, Path(new).suffix)
        final, k = new, 1
        while _taken(path, final, taken):
            final = f"{stem}_{k:02d}{ext}"
            k += 1
        taken.add(final)
        out.append((path, final, final != new))
    return out


# ─── Application et annulation ───────────────────────────────────────────────

def _load_log(folder):
    try:
        return json.loads((Path(folder) / UNDO_FILE).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def _save_log(folder, log):
    path = Path(folder) / UNDO_FILE
    if log:
        path.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding='utf-8')
    else:
        path.unlink(missing_ok=True)


def apply(folder, plan_, progress=_noop, cancelled=_noop):
    """Retourne (renommés, erreurs, annulé)."""
    folder = Path(folder)
    log = _load_log(folder)
    # Les plus profonds d'abord : renommer un dossier avant son contenu casserait les chemins
    todo = sorted(((p, n) for p, n, _ in plan_ if n), key=lambda t: -len(t[0].parts))
    ok = errors = 0
    was_cancelled = False
    for i, (path, new_name) in enumerate(todo):
        if cancelled():
            was_cancelled = True
            break
        progress("Renommage en cours…", i, len(todo), path.name)
        new_path = path.parent / new_name
        # rename() écrase sans prévenir sous Linux : on revérifie au dernier moment
        if new_path.exists() and not new_path.samefile(path):
            errors += 1
            continue
        try:
            path.rename(new_path)
        except OSError:
            errors += 1
            continue
        ok += 1
        # Chaînage : un fichier déjà renommé garde son nom d'origine dans le journal
        original = log.pop(str(path.relative_to(folder)), path.name)
        if original != new_name:   # revenu à son nom d'origine : plus rien à annuler
            log[str(new_path.relative_to(folder))] = original
    if ok:
        _save_log(folder, log)
    return ok, errors, was_cancelled


def has_undo(folder):
    return bool(_load_log(folder))


def undo(folder, progress=_noop, cancelled=_noop):
    """Retourne (restaurés, erreurs, annulé). Garde au journal les entrées dont le nom d'origine est pris."""
    folder = Path(folder)
    log = _load_log(folder)
    ok = errors = 0
    # Du plus récent au plus ancien : un dossier renommé après son contenu est restauré
    # d'abord, et les chemins notés pour son contenu redeviennent valides.
    for i, (rel_new, old_name) in enumerate(reversed(list(log.items()))):
        if cancelled():
            break
        progress("Restauration des noms…", i, len(log), rel_new)
        new_path = folder / rel_new
        old_path = new_path.parent / old_name
        # Le journal vient du dossier : un faux journal (archive, dossier partagé)
        # ne doit jamais faire sortir un fichier du dossier.
        if not (isinstance(old_name, str) and _valid(old_name)
                and new_path.resolve().is_relative_to(folder.resolve())):
            del log[rel_new]
            errors += 1
            continue
        if not new_path.exists():
            del log[rel_new]   # fichier supprimé ou déplacé depuis : rien à restaurer
            errors += 1
            continue
        if not old_path.exists():
            try:
                new_path.rename(old_path)
                del log[rel_new]
                ok += 1
                continue
            except OSError:
                pass
        errors += 1   # nom d'origine repris par un autre fichier : on garde l'entrée
    try:
        _save_log(folder, log)
    except OSError:
        pass
    return ok, errors, bool(log) and cancelled()


# ─── Date de prise de vue (exiftool) ─────────────────────────────────────────

def has_exiftool():
    from shutil import which
    return which('exiftool') is not None


def set_shot_date(paths, shift=None, value=None, progress=_noop, cancelled=_noop):
    """
    Décale (shift = secondes, +/-) ou fixe (value = datetime) la date de prise de vue
    (toutes les dates EXIF / QuickTime) avec exiftool, sans réencoder les fichiers.
    Retourne (modifiés, erreurs, annulé).
    """
    if value is not None:
        arg = [f"-AllDates={value:%Y:%m:%d %H:%M:%S}"]
    else:
        s = abs(int(shift))
        arg = [f"-AllDates{'+' if shift >= 0 else '-'}=0:0:{s // 86400} "
               f"{s % 86400 // 3600}:{s % 3600 // 60}:{s % 60}"]
    env = dict(os.environ)    # binaire figé : perl ne doit pas charger nos bibliothèques
    if 'LD_LIBRARY_PATH_ORIG' in env:
        env['LD_LIBRARY_PATH'] = env['LD_LIBRARY_PATH_ORIG']
    else:
        env.pop('LD_LIBRARY_PATH', None)
    ok = errors = 0
    batch = 20      # un lancement de perl par lot : progression visible, pas d'attente par fichier
    for i in range(0, len(paths), batch):
        if cancelled():
            return ok, errors, True
        chunk = paths[i:i + batch]
        progress("Modification de la date de prise de vue…", i, len(paths), chunk[0].name)
        try:
            # chemins absolus : un nom commençant par « - » n'est jamais pris pour une option
            r = subprocess.run(['exiftool', '-overwrite_original', '-P', *arg,
                                *(str(c.resolve()) for c in chunk)],
                               capture_output=True, text=True, timeout=600, env=env)
            done = re.search(r'(\d+) image files? updated', r.stdout)
            n = int(done.group(1)) if done else 0
        except (OSError, subprocess.TimeoutExpired):
            n = 0
        ok += n
        errors += len(chunk) - n
        _shot_date.cache_clear()
    return ok, errors, False
