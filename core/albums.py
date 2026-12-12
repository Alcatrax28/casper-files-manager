"""
Album à thème : les photos choisies, copiées ou déplacées dans un dossier,
avec en option les visages choisis floutés (anonymisation).

  sans flou (défaut)   : dest/
  copie + flou         : dest/ reçoit les photos floutées (les originaux ne bougent pas)
  déplacement + flou   : dest/original/ (les photos déplacées) et dest/flou/
"""

import io
import shutil
import tempfile
from pathlib import Path

from .sort import _size, _target


def _noop(*_):
    return False


def blur_image(path, boxes):
    """
    JPEG (octets) de la photo redressée, chaque cadre (x, y, w, h) rendu illisible :
    réduit à quelques pixels puis flouté (rien à « déflouter »). Position GPS retirée.
    """
    from PIL import Image, ImageFilter, ImageOps
    try:
        from pillow_heif import register_heif_opener
        register_heif_opener()
    except ImportError:
        pass
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im)        # les cadres sont dans la photo redressée
        exif = im.getexif()
        exif.pop(0x8825, None)                  # bloc GPS : une photo anonymisée ne dit pas où
        im = im.convert('RGB')
    for x, y, w, h in boxes:
        m = int(0.2 * max(w, h))
        box = (max(0, x - m), max(0, y - m), min(im.width, x + w + m), min(im.height, y + h + m))
        if box[2] <= box[0] or box[3] <= box[1]:
            continue
        region = im.crop(box)
        tiny = region.resize((max(1, region.width // 16), max(1, region.height // 16)), Image.BOX)
        region = tiny.resize(region.size, Image.BICUBIC).filter(
            ImageFilter.GaussianBlur(max(2, max(w, h) // 12)))
        im.paste(region, box)
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=95, exif=exif.tobytes())
    return buf.getvalue()


def make_album(paths, dest, move=False, blur=None, progress=_noop, cancelled=_noop):
    """
    paths à plat dans l'album. blur : {chemin: [cadres à flouter]} ou None (pas de flou).
    Une photo déjà présente à l'identique est ignorée (en déplacement, l'original reste
    alors en place) : relancer un album ne crée pas de doublons _1.
    Retourne {'done', 'identical', 'blurred', 'moved': [(avant, après)], 'errors', 'cancelled'}.
    """
    dest = Path(dest)
    originals = dest / 'original' if move and blur is not None else dest
    blurred = dest / 'flou' if move and blur is not None else dest
    for d in {originals, blurred}:
        d.mkdir(parents=True, exist_ok=True)
    stats = {'done': 0, 'identical': 0, 'blurred': 0, 'moved': [], 'errors': [], 'cancelled': False}
    sizes = [_size(p) for p in paths]
    total, done = sum(sizes), 0     # progression en octets
    verb = "Déplacement" if move else "Copie"
    with tempfile.TemporaryDirectory(dir=blurred, prefix='.album-') as tmp:
        for src, size in zip(paths, sizes):
            if cancelled():
                stats['cancelled'] = True
                break
            progress(f"{verb} dans l'album…", done, total, src.name)
            done += size
            dst = None
            try:
                photo = src
                if move:
                    dst = _target(originals, src)
                    if dst is None:
                        stats['identical'] += 1
                        continue
                    shutil.move(src, dst)
                    stats['moved'].append((src, dst))
                    photo, dst = dst, None
                boxes = blur.get(src) if blur is not None else None
                if boxes:
                    out = Path(tmp) / f"{src.stem}.jpg"
                    out.write_bytes(blur_image(photo, boxes))
                    shutil.copystat(photo, out)          # date de modification (tri F5)
                    dst = _target(blurred, out)
                    if dst is None:
                        stats['identical'] += 1
                    else:
                        shutil.move(out, dst)
                        stats['blurred'] += 1
                    out.unlink(missing_ok=True)
                elif blur is not None or not move:       # sans visage à flouter : telle quelle
                    dst = _target(blurred, photo)
                    if dst is None:
                        if not move:
                            stats['identical'] += 1
                            continue
                    else:
                        shutil.copy2(photo, dst)
                stats['done'] += 1
            except Exception as e:      # photo illisible, disque plein… : on note et on continue
                if dst is not None and not move:
                    dst.unlink(missing_ok=True)   # pas de copie tronquée qui passerait pour bonne
                stats['errors'].append((src, getattr(e, 'strerror', None) or str(e)))
    return stats
