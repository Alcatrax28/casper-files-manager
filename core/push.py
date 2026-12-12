"""
Envoi de photos / vidéos du PC vers le téléphone (l'inverse de F1), via le montage
SFTP de KDE Connect.

  push(device_id, files, folder) : monte, copie dans <stockage>/<folder>, démonte.

Un fichier de même nom et de même taille déjà sur le téléphone est ignoré :
relancer l'envoi ne crée pas de doublons. Chaque fichier est écrit sous un nom
temporaire caché puis renommé : une coupure ne laisse pas de fichier tronqué.
"""

import shutil
from pathlib import Path

from . import kdeconnect
from .backup import PART_SUFFIX, BackupError, _free_dest

_CHUNK = 1024 * 1024


def _noop(*_):
    return False


def _copy(src, tmp, cancelled, on_chunk):
    with open(src, 'rb') as fi, open(tmp, 'wb') as fo:
        while chunk := fi.read(_CHUNK):
            if cancelled():     # une vidéo de plusieurs Go en Wi-Fi : ne pas attendre la fin
                raise InterruptedError("annulé")
            fo.write(chunk)
            on_chunk(len(chunk))
    try:
        shutil.copystat(src, tmp)       # date de prise de vue conservée pour la galerie
    except OSError:
        pass


def send(files, target, mount=None, progress=_noop, cancelled=_noop):
    """
    Copie files à plat dans target. Si la liaison SFTP tombe, remonte le téléphone
    et retente le fichier ; si c'est impossible, s'arrête.
    Retourne {'sent', 'skipped', 'errors', 'cancelled', 'conn_lost', 'target'}.
    """
    target = Path(target)
    stats = {'sent': 0, 'skipped': 0, 'errors': [], 'cancelled': False,
             'conn_lost': False, 'target': str(target)}
    target.mkdir(parents=True, exist_ok=True)
    for leftover in target.glob(f".*{PART_SUFFIX}"):   # restes d'un envoi interrompu
        leftover.unlink(missing_ok=True)
    sizes = []
    for f in files:
        try:
            sizes.append(f.stat().st_size)
        except OSError:
            sizes.append(0)     # l'erreur sortira à la copie
    total, done = sum(sizes), 0
    for src, size in zip(files, sizes):
        if cancelled():
            stats['cancelled'] = True
            break
        progress("Envoi vers le téléphone…", done, total, src.name)
        for attempt in range(2):
            tmp = target / f".{src.name}{PART_SUFFIX}"
            got = 0

            def on_chunk(n, _name=src.name):
                nonlocal got
                got += n
                progress("Envoi vers le téléphone…", done + got, total, _name)

            try:
                # shortcut: même nom + même taille = déjà envoyé (pas de MD5 : il faudrait
                # relire le téléphone en Wi-Fi) ; un fichier renommé repartirait en double.
                same = target / src.name
                if same.exists() and same.stat().st_size == size:
                    stats['skipped'] += 1
                    break
                _copy(src, tmp, cancelled, on_chunk)
                tmp.rename(_free_dest(target, src.name))
                stats['sent'] += 1
                break
            except (OSError, InterruptedError) as e:
                try:
                    tmp.unlink(missing_ok=True)
                except OSError:
                    pass    # liaison tombée : nettoyé au prochain envoi (restes .casper-part)
                if cancelled():
                    stats['cancelled'] = True
                    break
                if attempt == 0 and mount is not None and not mount.is_alive():
                    progress("Connexion perdue — attente du téléphone (5 min max)…",
                             done, total, src.name)
                    old_mp = mount.mount_point
                    if mount.remount(should_abort=cancelled):
                        if mount.mount_point != old_mp and target.is_relative_to(old_mp):
                            target = mount.mount_point / target.relative_to(old_mp)
                        continue
                    stats['conn_lost'] = True
                stats['errors'].append((src.name, getattr(e, 'strerror', None) or str(e)))
                break
        done += size
        if stats['cancelled'] or stats['conn_lost']:
            break
    return stats


def push(device_id, files, folder, progress=_noop, cancelled=_noop):
    """Monte le téléphone, envoie files dans <premier stockage>/<folder>, démonte."""
    progress("Connexion au téléphone (montage SFTP)…", 0, 0, "")
    with kdeconnect.DeviceMount(device_id) as dm:
        if dm is None:
            raise BackupError("Impossible de monter le téléphone.\nVérifiez que le module "
                              "« Accès aux fichiers » est activé dans KDE Connect sur le téléphone.")
        root = dm.storage_roots()[0]
        return send(files, root / folder.strip('/'), dm, progress, cancelled)
