# Compose les scènes de foule (Confirmé, Expert) : un décor vide, de grands éléments et des habitants dessinés un par un.
# Lit sources/fond-*.png, choses-*.png, gens-*.png et écrit sources/<scène>.png et sa carte du sol <scène>-sol.png, que fabriquer.py utilise ensuite.
# Usage : python scripts/foule.py [scène ...]
import colorsys, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fabriquer import S, L, H

F = 2  # finesse : l'image fait F fois le repère 1664 × 928
# elements : (numéro sur la planche, x du centre, y du pied, largeur) ; gens : planches d'habitants, avec ceux à écarter
# parce qu'ils ressemblent trop à Maho, Soso ou Jojo, ou tiennent un objet à trouver ;
# taille : hauteur d'un habitant selon la hauteur dans l'image ; nombre : habitants à placer ; haut : (x, y, creux) de l'arrondi où commence le sol.
MIXTE = ("gens-mixte", {1, 7, 13, 14}, {0, 5, 6, 8, 10, 11, 12})  # le troisième groupe : les enfants, plus petits
SCENES = {
    "confirme-ski": dict(fond="fond-ski", choses="choses-ski", gens=[("gens-ski", {0, 14}), ("gens-noel1", {10, 11, 14}), ("gens-noel2", {0, 13, 14})], graine=1, nombre=125, haut=(832, 450, 0), serre=.62, taille=[(450, 86), (928, 122)],
        elements=[(0, 400, 600, 240), (1, 860, 640, 130), (5, 1260, 600, 190), (3, 90, 640, 140), (3, 1560, 620, 140), (2, 620, 850, 230), (6, 230, 860, 170), (7, 1130, 860, 150), (8, 880, 880, 90), (4, 1440, 860, 210)]),
    "expert-foraine": dict(fond="fond-foraine", choses="choses-foraine", gens=[("gens-foraine1", {1, 2, 4}), MIXTE, ("gens-fete1", {1, 6, 12, 14}), ("gens-fete2", {4, 8, 12, 13}), ("gens-brocante", {8, 11, 12})], graine=1, nombre=330, haut=(832, 420, 110), serre=.6, taille=[(420, 56), (928, 90)],
        elements=[(0, 832, 640, 290), (1, 430, 610, 200), (2, 1190, 600, 140), (3, 1500, 660, 140), (3, 610, 810, 140), (4, 1340, 850, 180), (5, 240, 830, 190), (6, 1060, 860, 120)]),
    "confirme-plage": dict(fond="fond-plage", choses="choses-plage", gens=[("gens-plage1", {0, 1, 2, 4, 5, 9, 11}), ("gens-plage2", set()), MIXTE], graine=1, nombre=130, haut=(832, 455, 0), serre=.62, taille=[(455, 86), (928, 122)],
        elements=[(3, 1400, 455, 380), (2, 880, 570, 150), (1, 190, 610, 150), (0, 500, 640, 210), (7, 1280, 680, 190), (5, 760, 830, 270), (0, 1120, 880, 200), (6, 330, 860, 170), (7, 1530, 880, 180)], vides={1}),
    "expert-brocante": dict(fond="fond-brocante", choses="choses-brocante", gens=[("gens-brocante", {8, 11, 12}), MIXTE, ("gens-fete1", {1, 6, 12, 14}), ("gens-fete2", {4, 8, 12, 13})], graine=1, nombre=330, haut=(832, 428, 0), serre=.6, taille=[(428, 56), (928, 90)],
        elements=[(4, 300, 580, 150), (1, 620, 590, 200), (7, 960, 590, 150), (2, 1290, 610, 130), (6, 1500, 720, 190), (0, 760, 750, 170), (5, 420, 800, 170), (3, 1130, 800, 130), (4, 160, 880, 160), (7, 1420, 895, 160)]),
    "confirme-noel": dict(fond="fond-noel", choses="choses-noel", gens=[("gens-noel1", {11}), ("gens-noel2", {0})], graine=1, nombre=130, haut=(832, 455, 200), serre=.62, taille=[(455, 86), (928, 122)],
        elements=[(0, 832, 650, 225), (1, 420, 640, 190), (2, 1270, 660, 190), (6, 1060, 610, 180), (3, 560, 850, 260), (7, 1140, 880, 230), (4, 190, 850, 150), (5, 1470, 850, 130)], pleins={4}),
    "expert": dict(fond="fond-vigne", choses="choses-vigne", gens=[("gens-vigne", {11}), MIXTE, ("gens-fete1", {1, 6, 12, 14})], graine=2, nombre=400, haut=(832, 312, 0), serre=.6, taille=[(312, 50), (928, 88)],
        elements=[(3, 250, 400, 380), (3, 1420, 400, 380), (0, 832, 450, 180), (1, 170, 610, 210), (2, 1480, 640, 230), (3, 540, 560, 380), (4, 1190, 560, 130), (5, 930, 760, 330), (6, 400, 830, 210), (3, 1400, 850, 420)]),
    "confirme": dict(fond="fond-fete", choses="choses-fete", gens=[("gens-fete1", {1, 6, 12}), ("gens-fete2", {4, 8, 12, 13}), MIXTE], graine=1, nombre=150, haut=(820, 296, 200), serre=.62, taille=[(300, 84), (900, 118)],
        elements=[(3, 330, 455, 250), (0, 1260, 520, 300), (6, 800, 440, 170), (1, 150, 700, 210), (2, 1530, 760, 220), (5, 760, 680, 240), (4, 480, 860, 200), (7, 1130, 830, 170)]),
}

def planche(fichier, mini=6000):
    """Découpe une planche sur fond blanc en éléments détourés, dans l'ordre de lecture."""
    a = np.asarray(Image.open(os.path.join(S, fichier + ".png")).convert("RGB")).astype(int)
    l, n = nd.label(a.min(2) > 236); bord = np.unique(np.concatenate([l[0], l[-1], l[:, 0], l[:, -1]])); fond = np.isin(l, bord[bord > 0])
    nb = np.bincount(l.ravel()); med = nd.median(a.min(2), l, range(n + 1))
    fond |= np.isin(l, [i for i in range(1, n + 1) if nb[i] > 500 and med[i] > 250])  # jours fermés, d'un blanc parfait
    m = nd.binary_opening(~fond, iterations=1); k, n = nd.label(nd.binary_dilation(m, iterations=3)); r = []
    for i, z in enumerate(nd.find_objects(k), 1):
        p = m[z] & (k[z] == i)
        if p.sum() < mini: continue
        al = nd.gaussian_filter(nd.binary_erosion(p, iterations=1).astype(float), .7) * 255
        r.append((z, Image.fromarray(np.dstack([a[z], al]).astype("uint8"), "RGBA")))
    r.sort(key=lambda e: e[0][0].start); lignes = []
    for z, s in r:
        if lignes and z[0].start < lignes[-1][0][0].start + .5 * s.height: lignes[-1].append((z[0], z[1], s))
        else: lignes.append([(z[0], z[1], s)])
    return [s for ligne in lignes for _, _, s in sorted(ligne, key=lambda e: e[1].start)]

def teinte(s, d):
    """Change la couleur des vêtements sans toucher à la peau, aux cheveux ni aux traits."""
    a = np.asarray(s).copy(); h = np.asarray(s.convert("RGB").convert("HSV")).astype(int).copy()
    v = (h[..., 1] > 70) & (h[..., 2] > 60) & (h[..., 0] > 34) & (h[..., 0] < 245); h[..., 0][v] = (h[..., 0][v] + d) % 256
    a[..., :3] = np.asarray(Image.fromarray(h.astype("uint8"), "HSV").convert("RGB")); return Image.fromarray(a)

def compose(nom):
    P = SCENES[nom]; rnd = random.Random(P["graine"]); im = Image.open(os.path.join(S, P["fond"] + ".png")).convert("RGB").resize((L * F, H * F), Image.LANCZOS).convert("RGBA")
    choses = planche(P["choses"], 20000); gens, petits = [], set(); ys, hs = zip(*P["taille"])
    for f, sauf, *enfants in P["gens"]:
        for i, g in enumerate(planche(f)):
            if i in sauf: continue
            if enfants and i in enfants[0]: petits.add(len(gens))
            gens.append(g)
    for i in P.get("pleins", ()):  # un dessin blanc à l'intérieur, comme le bonhomme de neige, que le découpage a cru percé
        a = np.asarray(choses[i]).copy(); a[..., 3] = np.maximum(a[..., 3], nd.binary_fill_holes(a[..., 3] > 128) * 255); choses[i] = Image.fromarray(a)
    for i in P.get("vides", ()):  # à l'inverse, du fond resté blanc entre les poteaux d'une tour
        a = np.asarray(choses[i]).copy(); a[..., 3][nd.binary_dilation(a[..., :3].min(2) > 205, iterations=2)] = 0; choses[i] = Image.fromarray(a)
    pose, zones = [], []
    for i, x, y, w in P["elements"]:
        s = choses[i]; h = w * s.height / s.width; pose.append((y, x, w, h, s, True)); zones.append((x - w / 2, y - h * .72, x + w / 2, y + 4))
    pieds, ordre, deja = [], [], []
    for essai in range(200000):
        if len(pieds) == P["nombre"]: break
        x = rnd.uniform(-8, L + 8); a, b, c = P["haut"]; y = rnd.uniform(b + c * ((x - a) / (L / 2)) ** 2, H + 26); h = np.interp(y, ys, hs)
        if any(a - .1 * h < x < c + .1 * h and b < y < d for a, b, c, d in zones): continue
        if any(((x - u) / (P["serre"] * h)) ** 2 + ((y - v) / (.55 * P["serre"] * h)) ** 2 < 1 for u, v in pieds): continue
        if len(ordre) < len(gens): ordre += [(i, m) for i in range(len(gens)) for m in (0, 1)]; rnd.shuffle(ordre)
        loin = lambda i: min([((x - u) ** 2 + (y - v) ** 2) ** .5 for u, v, j in deja if j == i], default=9e9)  # les jumeaux loin l'un de l'autre
        k = max(range(len(ordre)), key=lambda k: min(loin(ordre[k][0]), 330)); i, m = ordre.pop(k); deja.append((x, y, i)); s = gens[i]; pieds.append((x, y)); s = s.transpose(Image.FLIP_LEFT_RIGHT) if m else s
        d = rnd.choice([0, 0, 40, 85, 130, 170, 210]); s = teinte(s, d) if d else s
        k = h * rnd.uniform(.94, 1.05) * (.74 if i in petits else 1); pose.append((y, x, k * s.width / s.height, k, s, False))
    ombre = Image.new("L", im.size, 0); d = ImageDraw.Draw(ombre)
    for y, x, w, h, s, grand in pose:
        r = (.5 if grand else .42) * w; e = (.09 * h if grand else .055 * h); d.ellipse([(x - r + 3) * F, (y - e) * F, (x + r + 5) * F, (y + e * .8) * F], fill=70)
    im.paste(Image.new("RGBA", im.size, (70, 60, 30, 255)), (0, 0), ombre.filter(ImageFilter.GaussianBlur(1.2 * F)))
    X, Y = np.meshgrid(np.arange(L * F) / F, np.arange(H * F) / F); a, b, c = P["haut"]; sol = Image.fromarray(((Y > b - 14 + c * ((X - a) / (L / 2)) ** 2) * 255).astype("uint8"))
    for y, x, w, h, s, _ in sorted(pose, key=lambda p: p[0]):
        s = s.resize((max(1, round(w * F)), max(1, round(h * F))), Image.LANCZOS); s, ou = decale(s, round((x - w / 2) * F), round((y - h) * F))
        im.alpha_composite(s, ou); sol.paste(0, ou, s.getchannel("A").point(lambda v: 255 if v > 40 else 0))
    im.convert("RGB").save(os.path.join(S, nom + ".png")); sol.save(os.path.join(S, nom + "-sol.png")); print(nom, len(pieds), "habitants,", len(gens), "dessins")

def decale(s, x, y):  # alpha_composite refuse les positions négatives
    return s.crop((max(0, -x), max(0, -y), s.width, s.height)), (max(0, x), max(0, y))

if __name__ == "__main__":
    for n in sys.argv[1:] or SCENES: compose(n)
