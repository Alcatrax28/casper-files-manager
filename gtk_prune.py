"""Exécuté par les fichiers .spec (PyInstaller), après Analysis : `a` est déjà défini."""

# Le thème GTK de Qt est inutile sous KDE (les dialogues natifs passent par
# xdg-desktop-portal) mais entraîne GTK, ICU 78, cairo… (~60 Mo). On le retire,
# avec les bibliothèques dont lui seul a besoin — calculé ici plutôt qu'en dur,
# car la liste dépend des paquets du système qui compile.
import os
from PyInstaller.depend.bindepend import get_imports

_GTK_THEME = 'PySide6/Qt/plugins/platformthemes/libqgtk3.so'
_src = {dest: src for dest, src, _ in a.binaries}
_by_name = {os.path.basename(dest): dest for dest in _src}


def _deps(dest):
    try:
        names = (os.path.basename(d[0]) for d in get_imports(_src[dest]))
        return {_by_name[n] for n in names if n in _by_name}
    except Exception:
        return set()


def _closure(roots):
    seen, todo = set(), list(roots)
    while todo:
        d = todo.pop()
        if d not in seen:
            seen.add(d)
            todo += _deps(d)
    return seen


if _GTK_THEME in _src:
    _others = [d for d in _src if d != _GTK_THEME and '/' in d]   # modules Python et plugins Qt
    _drop = _closure([_GTK_THEME]) - _closure(_others)
    a.binaries = [b for b in a.binaries if b[0] not in _drop]
