# Détoure les poses de Soso et de Jojo, une par dessin sur fond blanc, et les range dans sources/poses/ pour fabriquer.py.
# Usage : python scripts/poses.py <dossier des dessins> ; JOURS : points du fond resté enfermé entre un bras et le corps.
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
S = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sources"); D = os.path.join(S, "poses")
JOURS = {"ps_fache": [(567, 442), (272, 453)], "ps_clin": [(273, 451)], "ps_ete": [(289, 482)], "ps_eteduck": [(291, 480)], "pj_danse": [(357, 780)], "pj_profil": [(568, 649)]}
# Les deux petits grains de beauté de Soso, à la base de sa narine gauche (à droite vue de face), pour chacune de ses poses une fois découpée.
GRAINS = [[(243.2, 158.4), (241.6, 165.4)],
          [(291.0, 164.5), (289.7, 171.6)],
          [(233.0, 126.7), (236.0, 131.7)],
          [(231.0, 160.2), (229.5, 167.2)],
          [(277.9, 156.5), (276.8, 163.6)],
          [(287.9, 157.5), (287.3, 164.7)],
          [(233.5, 157.9), (232.5, 165.0)],
          [(370.7, 147.7), (373.7, 151.8)],
          [(245.9, 158.0), (244.8, 165.1)],
          [(234.3, 160.7), (237.0, 165.2)],
          [(242.9, 174.7), (241.8, 181.8)],
          [(231.7, 145.7), (234.3, 150.0)]]
POSES = {
    "soso": ["ps_duck", "ps_fache", "ps_rire", "ps_etonne", "ps_marche", "ps_clin", "ps_tendre", "ps_saute", "ps_pointe", "ps_ete", "ps_eteduck", "soso_ok"],
    "jojo": ["jojo_face", "pj_doigt", "pj_etonne", "pj_clin", "pj_danse", "pj_tendre", "pj_hausse", "pj_raisin", "pj_profil", "pj_accordeon"],
}

def grains(im, points, r=1.75, teinte=(98, 54, 36)):  # le second un peu plus petit
    k = 8
    if len(points) == 2:  # accolés : le second touche le premier, dans la même direction
        (x, y), (u, v) = points; d = ((u - x) ** 2 + (v - y) ** 2) ** .5; e = r * 1.85 / d; mx, my = (x + u) / 2, (y + v) / 2
        points = [(mx - (u - x) * e / 2, my - (v - y) * e / 2), (mx + (u - x) * e / 2, my + (v - y) * e / 2)]
    for n, (x, y) in enumerate(points):
        q = r * (1 - .15 * n); m = Image.new("L", (24 * k, 24 * k)); x0, y0 = int(x) - 12, int(y) - 12
        ImageDraw.Draw(m).ellipse([(c - q) * k for c in (x - x0, y - y0)] + [(c + q) * k for c in (x - x0, y - y0)], fill=225)
        im.paste(teinte, (x0, y0), m.resize((24, 24), Image.BOX)) if im.mode == "RGB" else im.alpha_composite(Image.merge("RGBA", [Image.new("L", (24, 24), c) for c in teinte] + [m.resize((24, 24), Image.BOX)]), (x0, y0))
    return im

def detoure(chemin, blanc=236):
    a = np.asarray(Image.open(chemin).convert("RGB")).astype(int); m = a.min(2); clair = m > blanc
    l, _ = nd.label(clair); bord = np.unique(np.concatenate([l[0], l[-1], l[:, 0], l[:, -1]])); fond = np.isin(l, bord[bord > 0])
    k, n = nd.label(~fond); p = k == 1 + int(np.argmax(nd.sum(~fond, k, range(1, n + 1))))  # sans les petits traits de mouvement
    trous = [(i, nb) for i, nb in enumerate(np.bincount(l[p & clair].ravel())) if i and nb > 250]
    return a, p, l, trous

if __name__ == "__main__":
    os.makedirs(D, exist_ok=True)
    for perso, noms in POSES.items():
        for i, nom in enumerate(noms):
            a, p, l, trous = detoure(os.path.join(sys.argv[1], nom + ".png"))
            for t, _ in trous:
                y, x = np.nonzero(l == t)
                if any(abs(x.mean() - u) + abs(y.mean() - v) < 12 for u, v in JOURS.get(nom, [])): p &= ~nd.binary_dilation(l == t, iterations=1)
            al = nd.gaussian_filter(nd.binary_erosion(p, iterations=1).astype(float), .7) * 255; y, x = np.nonzero(p)
            r = Image.fromarray(np.dstack([a, al]).astype("uint8"), "RGBA").crop((x.min(), y.min(), x.max() + 1, y.max() + 1))
            if nom == "soso_ok":  # sur la carte Confirmé elle regarde vers la gauche ; les grains de beauté, eux, ne changent pas de côté
                c = grains(r.transpose(Image.FLIP_LEFT_RIGHT), [(314.2, 152.5), (314, 157.5)]); c.thumbnail((600, 600), Image.LANCZOS); c.save(os.path.join(D, "..", "..", "planches", "soso-carte.webp"), quality=90)
            if perso == "soso": grains(r, GRAINS[i])
            r.save(os.path.join(D, f"{perso}-{i:02}.png"))
