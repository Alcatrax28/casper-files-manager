"""
Vérification de mise à jour — dernière release GitHub.

- Requête à l'API GitHub (`/releases`), en tâche de fond : ne bloque jamais
  le démarrage de l'application. Les notes de toutes les versions plus
  récentes que la version courante sont gardées pour la fenêtre de mise à jour.
- Résultat mis en cache (~/.cache/casper-files-manager/update_check.json)
  et réutilisé pendant 24h pour éviter une requête réseau à chaque lancement.
- Échec silencieux (pas de réseau, timeout, rate-limit GitHub…) : l'appli
  continue normalement, simplement sans bannière de mise à jour.

Installation (déclenchée par l'utilisateur, F9 dans le menu) :
- binaire PyInstaller : téléchargement de l'asset de la release à côté de
  l'exécutable, vérification taille + SHA-256 (empreinte publiée par GitHub)
  et SIGNATURE, puis remplacement atomique (os.replace) ;
- lancement depuis les sources (dépôt git) : le tag de la release doit être
  signé, puis `git merge --ff-only <tag>`.
Dans les deux cas, restart() relance ensuite le programme à jour.

Signature : la SHA-256 vient du même GitHub que le binaire, elle ne prouve
que l'intégrité. La signature (clé SSH ed25519 du mainteneur, jamais publiée)
prouve l'origine : un compte GitHub volé ne suffit pas à pousser une mise à
jour. Vérifiée par `ssh-keygen -Y verify` (OpenSSH) avec PUBLIC_KEY ci-dessous ;
sans signature valide, rien n'est installé.
"""

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

from version import APP_ID, OLD_ID, __version__

REPO         = f"Alcatrax28/{APP_ID}"
API_URL      = f"https://api.github.com/repos/{REPO}/releases/latest"
LIST_URL     = f"https://api.github.com/repos/{REPO}/releases?per_page=30"
RELEASES_URL = f"https://github.com/{REPO}/releases/latest"

_CACHE_TTL = 24 * 3600   # délai minimal entre deux requêtes réseau
_TIMEOUT   = 3           # secondes — court, on est dans un thread de fond
_DL_TIMEOUT = 30         # secondes sans données avant abandon du téléchargement
_DL_CHUNK   = 256 * 1024
ASSET_NAME  = APP_ID   # nom du binaire attaché aux releases
SOURCE_DIR  = Path(__file__).resolve().parent
SIG_SUFFIX  = '.sig'
# Identifiant de signature : inchangé au renommage, les versions installées le vérifient
SIGNER      = OLD_ID
# Clé publique des releases ; la clé privée reste sur le PC du mainteneur.
PUBLIC_KEY  = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIDR1wiTMDh/J9FK+oDxxInCVn5jZGaEnLv8v8thAJLhK"

_CACHE_FILE = (
    Path(os.environ.get('XDG_CACHE_HOME', Path.home() / '.cache'))
    / APP_ID / 'update_check.json'
)


def _parse_version(v):
    """'v1.4.0' / '1.4.0' → (1, 4, 0). Tuple vide si illisible."""
    return tuple(int(n) for n in re.findall(r'\d+', v or ''))


def is_newer(latest, current=__version__):
    return _parse_version(latest) > _parse_version(current)


def _load_cache():
    try:
        return json.loads(_CACHE_FILE.read_text(encoding='utf-8'))
    except Exception:
        return {}


def _save_cache(data):
    try:
        _CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        _CACHE_FILE.write_text(json.dumps(data), encoding='utf-8')
    except Exception:
        pass


def _fetch_latest():
    """
    Interroge l'API GitHub. Retourne (tag de la dernière release, notes des
    versions plus récentes que la courante, en Markdown) ou None en cas d'échec.
    """
    req = urllib.request.Request(
        LIST_URL,
        headers={
            'Accept': 'application/vnd.github+json',
            'User-Agent': f'{APP_ID}/{__version__}',
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=_TIMEOUT) as resp:
            releases = json.loads(resp.read().decode('utf-8'))
    except Exception:
        return None
    releases = sorted((r for r in releases if isinstance(r, dict) and r.get('tag_name')
                       and not r.get('draft') and not r.get('prerelease')),
                      key=lambda r: _parse_version(r['tag_name']), reverse=True)
    if not releases:
        return None
    notes = "\n\n".join(
        f"# {r.get('name') or r['tag_name']}\n\n" + "\n".join(
            line for line in (r.get('body') or '').splitlines()
            if 'Generated with [Claude Code]' not in line)
        for r in releases if is_newer(r['tag_name']))
    return releases[0]['tag_name'], notes


def _fetch_and_cache():
    found = _fetch_latest()
    if found is not None:
        _save_cache({'checked_at': time.time(), 'latest': found[0], 'notes': found[1]})
    return found


def notes():
    """Notes (Markdown) des versions plus récentes, de la dernière vérification."""
    return _load_cache().get('notes', '')


def check_now():
    """
    Vérification demandée par l'utilisateur, toujours en ligne.
    Retourne (GitHub joint ?, tag plus récent ou None).
    """
    found = _fetch_and_cache()
    if found is None:
        return False, None
    return True, found[0] if is_newer(found[0]) else None


def check(force=False):
    """
    Retourne le tag de la dernière release si elle est plus récente que la
    version courante, sinon None. Ne lève jamais d'exception.

    Utilise le cache local (valable 24h) sauf si force=True. Si le réseau
    échoue, retombe sur le dernier résultat connu en cache (le cas échéant).
    """
    cache = _load_cache()
    now   = time.time()

    if not force and now - cache.get('checked_at', 0) < _CACHE_TTL:
        latest = cache.get('latest')
    else:
        found = _fetch_and_cache()
        latest = found[0] if found else cache.get('latest')   # sinon dernier résultat connu

    return latest if latest and is_newer(latest) else None


def check_async(callback):
    """
    Lance check() dans un thread daemon et appelle callback(latest_or_None)
    à la fin (depuis ce thread — le code appelant doit être sans état partagé
    non protégé, ou simplement stocker le résultat pour lecture au prochain
    rafraîchissement d'écran).
    """
    def _run():
        latest = None
        try:
            latest = check()
        except Exception:
            pass
        callback(latest)
    threading.Thread(target=_run, daemon=True).start()


# ─── Installation ─────────────────────────────────────────────────────────────

class UpdateError(Exception):
    """Échec d'installation, avec un message lisible pour l'utilisateur."""


def install_mode():
    """
    'binary'  : exécutable PyInstaller remplaçable sur place ;
    'git'     : lancé depuis un dépôt git (sources) ;
    None      : mise à jour automatique impossible (dossier non inscriptible…).
    """
    if getattr(sys, 'frozen', False):
        exe = Path(sys.executable)
        return 'binary' if os.access(exe.parent, os.W_OK) else None
    if (SOURCE_DIR / '.git').exists():
        return 'git'
    return None


def _allowed_signers(folder):
    """Fichier allowed_signers d'OpenSSH : seule PUBLIC_KEY peut signer (binaire et tags git)."""
    f = Path(folder) / 'allowed_signers'
    f.write_text(f'{SIGNER} namespaces="{SIGNER},git" {PUBLIC_KEY}\n', encoding='utf-8')
    return f


def _system_env():
    """
    Environnement pour un programme du système : le binaire PyInstaller pointe
    LD_LIBRARY_PATH vers ses propres bibliothèques (OpenSSL…), que ssh-keygen ne doit pas charger.
    """
    env = dict(os.environ)
    if 'LD_LIBRARY_PATH_ORIG' in env:
        env['LD_LIBRARY_PATH'] = env['LD_LIBRARY_PATH_ORIG']
    elif getattr(sys, 'frozen', False):
        env.pop('LD_LIBRARY_PATH', None)
    return env


def verify_signature(path, signature):
    """Lève UpdateError si signature (octets) n'est pas une signature de path par PUBLIC_KEY."""
    with tempfile.TemporaryDirectory() as d:
        sig = Path(d) / 'file.sig'
        sig.write_bytes(signature)
        try:
            with open(path, 'rb') as data:
                r = subprocess.run(['ssh-keygen', '-Y', 'verify', '-f', str(_allowed_signers(d)),
                                    '-I', SIGNER, '-n', SIGNER, '-s', str(sig)],
                                   stdin=data, capture_output=True, timeout=60, env=_system_env())
        except FileNotFoundError:
            raise UpdateError("ssh-keygen (OpenSSH) est introuvable : impossible de vérifier "
                              "la signature — mise à jour refusée.")
        except subprocess.TimeoutExpired:
            raise UpdateError("Vérification de la signature trop longue — mise à jour refusée.")
    if r.returncode != 0:
        raise UpdateError("Signature invalide : ce fichier ne vient pas du mainteneur — "
                          "mise à jour refusée.")


def _download(url, limit=64 * 1024):
    req = urllib.request.Request(url, headers={'User-Agent': f'{APP_ID}/{__version__}'})
    with urllib.request.urlopen(req, timeout=_DL_TIMEOUT) as resp:
        return resp.read(limit)


def _fetch_release():
    """Infos de la dernière release : (tag, url, taille, sha256 ou None, url de la signature ou None)."""
    req = urllib.request.Request(
        API_URL,
        headers={
            'Accept': 'application/vnd.github+json',
            'User-Agent': f'{APP_ID}/{__version__}',
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
    except Exception as e:
        raise UpdateError(f"GitHub injoignable : {e}")
    assets = {a.get('name'): a for a in data.get('assets', [])}
    if asset := assets.get(ASSET_NAME):
        digest = asset.get('digest') or ''
        sha = digest[7:] if digest.startswith('sha256:') else None
        sig = assets.get(ASSET_NAME + SIG_SUFFIX, {}).get('browser_download_url')
        return (data.get('tag_name'), asset['browser_download_url'], asset['size'], sha, sig)
    raise UpdateError(f"Aucun binaire « {ASSET_NAME} » dans la release "
                      f"{data.get('tag_name')}.")


def install_binary(progress=None):
    """
    Télécharge le binaire de la dernière release et remplace l'exécutable
    courant. progress(reçus, total) est appelé pendant le téléchargement.
    Retourne le tag installé. Lève UpdateError en cas d'échec — l'exécutable
    en place n'est alors jamais modifié.
    """
    tag, url, size, sha, sig_url = _fetch_release()
    if not sha:   # sans empreinte, rien ne garantit que le fichier reçu est le bon
        raise UpdateError("Empreinte SHA-256 absente de la release — mise à jour refusée.")
    if not sig_url:
        raise UpdateError("Release non signée — mise à jour refusée.")
    exe = Path(sys.executable).resolve()
    tmp = exe.with_name(f".{exe.name}.update")
    h   = hashlib.sha256()
    got = 0
    try:
        req = urllib.request.Request(
            url, headers={'User-Agent': f'{APP_ID}/{__version__}'})
        with urllib.request.urlopen(req, timeout=_DL_TIMEOUT) as resp, \
                open(tmp, 'wb') as out:
            while chunk := resp.read(_DL_CHUNK):
                out.write(chunk)
                h.update(chunk)
                got += len(chunk)
                if progress:
                    progress(got, size)
        if got != size:
            raise UpdateError(f"Téléchargement incomplet ({got}/{size} octets).")
        if sha and h.hexdigest() != sha:
            raise UpdateError("Empreinte SHA-256 invalide — fichier corrompu.")
        verify_signature(tmp, _download(sig_url))
        os.chmod(tmp, 0o755)
        if sys.platform == 'win32':   # un .exe lancé ne peut pas être remplacé, mais renommé
            old = old_exe()
            _unlink(old)
            os.replace(exe, old)
            try:
                os.replace(tmp, exe)
            except OSError:
                os.replace(old, exe)   # l'exécutable en place revient
                raise
        else:
            os.replace(tmp, exe)
        _save_cache({})   # force une nouvelle vérification au redémarrage
    except UpdateError:
        _unlink(tmp)
        raise
    except Exception as e:
        _unlink(tmp)
        raise UpdateError(f"Échec du téléchargement : {e}")
    return tag


def install_git(tag=None):
    """
    Met à jour les sources jusqu'au tag de la dernière release, seulement s'il est
    signé par PUBLIC_KEY (`git verify-tag`), puis `git merge --ff-only`.
    Retourne la sortie git. Refuse si des modifications locales non commitées existent.
    """
    def git(*args):
        return subprocess.run(['git', '-C', str(SOURCE_DIR), *args],
                              capture_output=True, text=True, timeout=120)
    try:
        if git('status', '--porcelain', '--untracked-files=no').stdout.strip():
            raise UpdateError("Modifications locales non commitées — "
                              "mise à jour annulée (commitez ou annulez-les).")
        tag = tag or (_fetch_latest() or (None,))[0]
        if not tag:
            raise UpdateError("GitHub injoignable : dernière release inconnue.")
        r = git('fetch', '--tags', 'origin')
        if r.returncode != 0:
            raise UpdateError("git fetch a échoué (réseau ?).")
        with tempfile.TemporaryDirectory() as d:
            r = git('-c', f'gpg.ssh.allowedSignersFile={_allowed_signers(d)}', 'verify-tag', tag)
        if r.returncode != 0:
            raise UpdateError(f"Le tag {tag} n'est pas signé par le mainteneur — "
                              "mise à jour refusée.")
        r = git('merge', '--ff-only', tag)
    except FileNotFoundError:
        raise UpdateError("git est introuvable.")
    except subprocess.TimeoutExpired:
        raise UpdateError("git a expiré (réseau ?).")
    if r.returncode != 0:
        raise UpdateError((r.stderr or r.stdout).strip().splitlines()[-1]
                          if (r.stderr or r.stdout).strip() else "git merge a échoué.")
    _save_cache({})   # force une nouvelle vérification au redémarrage
    return r.stdout.strip()


def old_exe():
    """Windows : l'ancien .exe, renommé à l'installation, supprimé au lancement suivant."""
    exe = Path(sys.executable).resolve()
    return exe.with_name(exe.name + '.old')


def restart():
    """Remplace le processus courant par la version fraîchement installée."""
    args = [sys.executable, *sys.argv[1:]]
    if getattr(sys, 'frozen', False):
        # Le binaire onefile doit ré-extraire son archive (la nouvelle) au
        # lieu de réutiliser celle du processus courant.
        os.environ['PYINSTALLER_RESET_ENVIRONMENT'] = '1'
    else:
        args = [sys.executable, *sys.argv]
    if sys.platform == 'win32':   # execv de Windows ne protège pas les espaces des chemins
        subprocess.Popen(args)
        sys.exit(0)
    os.execv(sys.executable, args)


def _unlink(path):
    try:
        path.unlink()
    except OSError:
        pass
