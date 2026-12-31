# Refait seulement les versions à colorier : python scripts/coloriages.py [scene…]
import glob, os, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage as nd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "planches")

def contours(a, f, nuit=False):
    """Les traits fins restent ; une masse noire (cheveux, chat, chaudron) devient un contour à remplir.
    nuit : le ciel est sombre et uni, on souligne aussi ce qui s'y détache."""
    g = np.asarray(Image.fromarray(a).convert("L")).astype(float); r = max(1, round(3.2 * f))
    y, x = np.ogrid[-r:r + 1, -r:r + 1]; rond = x * x + y * y <= r * r
    clair = nd.grey_closing(g, footprint=rond); trait = clair - g                        # traits fins et foncés
    noir = nd.binary_opening((g < 62) & (np.ptp(a.astype(int), axis=2) < 62), structure=rond)   # masses noires, pas le bleu de la nuit
    noir = nd.binary_dilation(noir, structure=rond) & (g < 80)
    if nuit:
        ciel = nd.binary_opening((g < 75) & (np.ptp(a.astype(int), axis=2) >= 62), structure=rond); l, _ = nd.label(ciel); noir |= (np.bincount(l.ravel()) > 40000 * f * f)[l] & ciel
    ep = max(1, round(1.1 * f)); lisere = noir & ~nd.binary_erosion(noir, iterations=ep, border_value=1)
    t = np.clip((trait - 34) / 62, 0, 1); t = np.maximum(t, nd.gaussian_filter(lisere.astype(float), .55) * 1.25)
    m = t > .35; l, _ = nd.label(m, np.ones((3, 3))); nb = np.bincount(l.ravel()); nb[0] = 0   # poussières
    t[(l > 0) & (nb[l] < (14 if f < 1.5 else 7))] = 0
    return Image.fromarray((255 * (1 - np.clip(t, 0, 1))).astype("uint8"))

def colorie(n, a, f):
    """Écrit la version à colorier ; un dessin au trait déjà fait (sources/coloriages) passe devant."""
    s, c = os.path.join(D, "..", "sources", "coloriages", n + ".png"), os.path.join(D, n + "-colorier.webp")
    if os.path.exists(s): Image.open(s).convert("L").save(c, lossless=True, method=4)
    else: contours(a, f, "espace" in n).save(c, quality=80, method=4)

def refait(n):
    im = Image.open(os.path.join(D, n + ".webp")).convert("RGB"); colorie(n, np.asarray(im), im.width / 1664); return n

if __name__ == "__main__":
    noms = sys.argv[1:] or sorted(os.path.basename(p)[:-14] for p in glob.glob(os.path.join(D, "*-colorier.webp")))
    with ThreadPoolExecutor(3) as file: print(*file.map(refait, noms))
