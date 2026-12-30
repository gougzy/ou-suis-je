# Fabrique les planches : cache le personnage et les objets dans chaque décor de sources/, puis écrit
# planches/*.webp et planches.js (positions exactes). Usage : python scripts/fabriquer.py [niveau ...]
# Un objet n'est peint que sur le sol : tout ce qui est dessiné devant (gens, tentes, arbres) le recouvre.
import json, os, random, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from coloriages import contours  # version à colorier

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S, D = os.path.join(ICI, "sources"), os.path.join(ICI, "planches")
L, H = 1664, 928  # les positions sont données dans ce repère, quelle que soit la finesse de l'image

# Les 16 cases de sources/objets.png, dans l'ordre de lecture (None : dessin raté, non utilisé).
OBJETS = ["parapluie", "canard", "cle", "theiere", "chaussette", "appareil", None, "nounours", "reveil", "banane", "chapeau", "trompette", None, None, "jumelles", "lettre"]
# Les objets du niveau Enfant, assortis à chaque scène : sources/objets-1.png (4 × 4) et objets-2.png (3 × 3).
OBJETS_1 = ["arrosoir", "botte", "carotte", "bidon", "citrouille", "seau", "pelle", "crabe", "etoile", "bouee", "ballon", "trottinette", "cerfvolant", "glace", "moulin", "os"]
OBJETS_2 = ["ammonite", "sac", "jumellesnoires", "casque", "moufle", "patin", "tasse", "skis", "cadeau"]
OBJETS_3 = ["brouette", "mais", "fourche", "cloche", "lunettes", "coquillage", "tongs", "velo", "corde", "avion", "loupe", None, None, "lanterne", "bouleneige", "pelleneige"]
OBJETS_4 = ["gourde", "tambour", "voiture", None, "telescope", "scaphandre", "etoiledoree", "robot", "soucoupe", "drapeau", "satellite", "outil", "epee", "bouclier", "couronne", "coffre"]
OBJETS_5 = ["potion", "heaume", None, "ballons", "popcorn", "monocycle", "chaussure", "baguette", None, "champignon", "gland", "panier", "miel", "feuille", "tente", "pommepin"]
# pose : pose choisie sur la planche du personnage ; taille : hauteur du personnage selon la hauteur dans l'image ;
# o : taille d'un objet par rapport au personnage ; sol : couleurs du sol ; pieges : objets d'une autre couleur.
PETIT = dict(perso="maho", taille=[(400, 185), (900, 215)], o=.52, visible=(.999, 1), ecart=165, contour=3, pieges=[])  # commun aux scènes du niveau Enfant : les objets y sont toujours entiers
PLANCHES = {
    "enfant": dict(PETIT, pose=3, graine=4, objets=["arrosoir", "botte", "carotte", "bidon", "citrouille", "brouette", "mais", "fourche"], sol=[(200, 232, 104), (248, 232, 184)], haut=330),
    "enfant-plage": dict(PETIT, taille=[(400, 125), (900, 165)], o=.62, pose=5, graine=4, objets=["seau", "pelle", "crabe", "etoile", "bouee", "lunettes", "coquillage", "glace"], sol=[(254, 240, 180), (242, 212, 132)], ombre=[(168, 148, 96), (222, 188, 112)], haut=330),
    "enfant-parc": dict(PETIT, taille=[(400, 150), (900, 168)], o=.6, pose=1, graine=3, objets=["ballon", "trottinette", "cerfvolant", "seau", "moulin", "velo", "corde", "avion"], sol=[(196, 228, 124), (248, 240, 212)], ombre=[(148, 176, 101)], haut=330),
    "enfant-dinos": dict(PETIT, interdit=[(490, 240, 630, 720)], pose=6, graine=1, objets=["os", "ammonite", "sac", "jumellesnoires", "casque", "loupe", "lanterne", "appareil"], sol=[(204, 232, 96), (248, 232, 190)], haut=330),
    "enfant-neige": dict(PETIT, taille=[(400, 125), (800, 165), (900, 175)], o=.62, pose=7, graine=5, objets=["moufle", "patin", "tasse", "skis", "cadeau", "lanterne", "bouleneige", "pelleneige"], sol=[(222, 248, 248)], haut=330),
    "enfant-maison": dict(PETIT, pose=4, ou=(770, 890), taille=[(400, 170), (900, 255)], o=.42, ecart=150, graine=2, objets=["nounours", "chaussette", "reveil", "ballon", "avion", "tasse", "lunettes", "cle"], sol=[(250, 232, 196)], haut=300),
    "enfant-savane": dict(PETIT, taille=[(400, 130), (900, 170)], o=.6, pose=9, graine=1, objets=["jumellesnoires", "casque", "sac", "appareil", "banane", "gourde", "tambour", "voiture"], sol=[(246, 222, 138), (258, 234, 162)], ombre=[(210, 186, 102)], haut=330),
    "enfant-espace": dict(PETIT, taille=[(420, 165), (900, 215)], o=.5, pose=11, graine=1, objets=["telescope", "scaphandre", "etoiledoree", "robot", "soucoupe", "drapeau", "satellite", "outil"], sol=[(210, 210, 246), (198, 186, 240)], ombre=[(150, 138, 198)], haut=400),
    "enfant-chevaliers": dict(PETIT, taille=[(400, 150), (900, 235)], o=.48, pose=8, graine=1, objets=["epee", "bouclier", "couronne", "coffre", "potion", "cle", "trompette", "baguette"], sol=[(174, 210, 90), (246, 234, 186)], ombre=[(138, 174, 78)], haut=330),
    "enfant-foret": dict(PETIT, taille=[(400, 130), (900, 200)], o=.52, pose=2, graine=1, objets=["champignon", "gland", "panier", "miel", "feuille", "tente", "lanterne", "pommepin"], sol=[(192, 216, 90), (246, 234, 186)], ombre=[(150, 172, 78)], haut=360),
    "enfant-cirque": dict(PETIT, taille=[(400, 140), (900, 210)], o=.52, pose=7, graine=1, objets=["ballons", "popcorn", "monocycle", "chaussure", "baguette", "tambour", "trompette", "chapeau"], sol=[(250, 230, 160)], ombre=[(222, 200, 140)], haut=330),
    "enfant-jardin": dict(PETIT, taille=[(400, 150), (900, 220)], o=.5, pose=5, graine=1, objets=["arrosoir", "brouette", "carotte", "botte", "panier", "pelle", "miel", "champignon"], sol=[(200, 232, 130), (188, 224, 112), (248, 230, 180)], ombre=[(150, 190, 90)], haut=330),
    "enfant-anniversaire": dict(PETIT, taille=[(400, 135), (900, 235)], o=.5, pose=0, graine=1, objets=["ballons", "cadeau", "popcorn", "nounours", "trompette", "tambour", "glace", "baguette"], sol=[(176, 211, 114), (190, 222, 130)], ombre=[(130, 165, 80)], haut=330),
    "enfant-pirates": dict(PETIT, taille=[(450, 150), (900, 235)], o=.5, pose=6, graine=1, objets=["coffre", "epee", "cle", "couronne", "lanterne", "coquillage", "crabe", "bouee"], sol=[(255, 240, 168), (246, 218, 130)], ombre=[(215, 190, 115)], haut=470),
    "enfant-creche": dict(PETIT, taille=[(400, 150), (900, 265)], o=.45, pose=7, graine=1, objets=["ballon", "nounours", "tambour", "voiture", "canard", "robot", "chaussette", "trompette"], sol=[(246, 234, 200)], ombre=[(210, 186, 150)], haut=330),
    "enfant-gare": dict(PETIT, taille=[(400, 150), (900, 225)], o=.5, pose=11, ou=(560, 800), graine=1, objets=["sac", "parapluie", "lettre", "reveil", "chapeau", "jumellesnoires", "nounours", "appareil"], sol=[(246, 234, 200)], ombre=[(198, 186, 150)], haut=330),
    "enfant-port": dict(PETIT, taille=[(400, 135), (900, 205)], o=.52, pose=9, graine=1, objets=["crabe", "etoile", "botte", "lanterne", "coquillage", "canard", "lunettes", "drapeau"], sol=[(248, 234, 194)], ombre=[(200, 186, 150)], haut=330),
    "enfant-zoo": dict(PETIT, taille=[(400, 150), (900, 240)], o=.5, pose=6, graine=1, objets=["appareil", "ballon", "chapeau", "glace", "jumellesnoires", "parapluie", "nounours", "gourde"], sol=[(254, 236, 202)], ombre=[(222, 198, 162)], haut=330),
    "enfant-chantier": dict(PETIT, taille=[(400, 140), (900, 215)], o=.5, pose=4, graine=1, objets=["outil", "botte", "gourde", "lanterne", "chaussette", "nounours", "tambour", "drapeau"], sol=[(248, 234, 192)], ombre=[(222, 198, 150)], haut=420),
    "enfant-piscine": dict(PETIT, taille=[(400, 130), (900, 225)], o=.5, pose=5, graine=1, objets=["canard", "lunettes", "ballon", "gourde", "appareil", "sac", "nounours", "cerfvolant"], sol=[(255, 244, 212)], ombre=[(222, 210, 174)], haut=300),
    "enfant-marche": dict(PETIT, taille=[(400, 130), (900, 245)], o=.5, pose=8, graine=1, objets=["panier", "miel", "theiere", "parapluie", "chapeau", "cle", "ballon", "lettre"], sol=[(248, 238, 214)], ombre=[(210, 198, 174)], haut=330),
    "enfant-sirene": dict(PETIT, taille=[(400, 140), (900, 235)], o=.5, pose=1, graine=1, objets=["coffre", "couronne", "coquillage", "etoile", "crabe", "lanterne", "telescope", "botte"], sol=[(254, 242, 196), (252, 236, 182)], ombre=[(222, 210, 150)], haut=300),
    "enfant-camping": dict(PETIT, taille=[(400, 130), (900, 220)], o=.5, pose=7, ou=(300, 780), graine=5, objets=["gourde", "lanterne", "sac", "botte", "jumellesnoires", "panier", "champignon", "chapeau"], sol=[(248, 236, 200)], ombre=[(210, 198, 150)], haut=330),
    "enfant-aeroport": dict(PETIT, taille=[(400, 130), (900, 225)], o=.5, pose=11, graine=1, objets=["sac", "appareil", "parapluie", "nounours", "reveil", "lettre", "lunettes", "ballon"], sol=[(232, 224, 212)], ombre=[(186, 186, 174)], haut=330),
    "enfant-halloween": dict(PETIT, taille=[(400, 140), (900, 235)], o=.5, pose=6, graine=1, objets=["potion", "lanterne", "champignon", "cle", "nounours", "epee", "chaussette", "tambour"], sol=[(208, 190, 234)], ombre=[(162, 150, 186)], haut=360),
    "enfant-pompiers": dict(PETIT, taille=[(400, 130), (900, 215)], o=.5, pose=5, graine=1, objets=["reveil", "canard", "sac", "nounours", "gourde", "chaussette", "cle", "trompette"], sol=[(255, 246, 214)], ombre=[(222, 186, 150), (210, 186, 150)], haut=330),
    "enfant-banquise": dict(PETIT, taille=[(400, 130), (900, 200)], o=.5, pose=9, graine=1, objets=["moufle", "bouleneige", "patin", "tasse", "jumellesnoires", "drapeau", "lanterne", "telescope"], sol=[(202, 244, 254), (232, 252, 255)], ombre=[(138, 210, 234)], haut=300),
    "confirme": dict(perso="soso", pose=3, graine=5, taille=[(300, 84), (900, 118)], o=.5, contour=2, visible=(.6, .95), vu=(.72, .95), tete=.95, ecart=190, objets=["parapluie", "cle", "theiere", "glace", "cerfvolant", "moulin", "cloche", "avion"], pieges=[("parapluie", 150), ("theiere", 130), ("glace", 130)], haut=300),
    "confirme-noel": dict(perso="soso", pose=1, graine=2, taille=[(455, 86), (928, 122)], o=.5, contour=2, visible=(.6, .95), vu=(.72, .95), tete=.95, ecart=180, objets=["bouleneige", "moufle", "patin", "cloche", "lanterne", "tasse", "nounours", "trompette"], pieges=[("moufle", 150), ("tasse", 130), ("lanterne", 220)], haut=500),
    "enfant-desert": dict(PETIT, taille=[(400, 130), (900, 230)], o=.5, pose=6, graine=1, objets=["lanterne", "gourde", "coffre", "telescope", "cle", "chapeau", "theiere", "lunettes"], sol=[(250, 224, 148), (248, 212, 118), (255, 236, 176)], ombre=[(214, 170, 96)], haut=440),
    "confirme-ski": dict(perso="soso", pose=2, graine=2, taille=[(450, 86), (928, 122)], o=.5, contour=2, visible=(.6, .9), vu=(.72, .95), tete=.95, ecart=180, objets=["bouleneige", "moufle", "patin", "tasse", "lanterne", "drapeau", "jumelles", "gourde"], pieges=[("moufle", 150), ("tasse", 130), ("lanterne", 220)], haut=480),
    "confirme-plage": dict(perso="soso", pose=0, graine=3, taille=[(455, 86), (928, 122)], o=.5, contour=2, visible=(.6, .9), vu=(.72, .95), tete=.95, ecart=180, objets=["canard", "coquillage", "etoile", "crabe", "glace", "cerfvolant", "parapluie", "cle"], pieges=[("glace", 130), ("parapluie", 150), ("cle", 90)], haut=480),
    "expert-foraine": dict(perso="jojo", pose=0, graine=3, taille=[(420, 56), (928, 90)], o=.5, visible=(.62, .8), ecart=90, vu=(.7, .95), tete=.95, objets=["robot", "epee", "telescope", "botte", "reveil", "cle", "theiere", "lanterne", "parapluie", "chaussette", "canard", "champignon"], pieges=[("theiere", 130), ("cle", 90), ("parapluie", 150), ("lanterne", 220)], haut=450),
    "expert-brocante": dict(perso="jojo", pose=1, graine=7, taille=[(428, 56), (928, 90)], o=.5, visible=(.62, .8), ecart=90, vu=(.7, .95), tete=.95, objets=["theiere", "cle", "reveil", "lanterne", "robot", "couronne", "tambour", "appareil", "parapluie", "chapeau", "epee", "nounours"], pieges=[("theiere", 130), ("cle", 90), ("parapluie", 150), ("lanterne", 220)], haut=450),
    "expert": dict(perso="jojo", pose=3, graine=11, taille=[(312, 50), (928, 88)], o=.5, visible=(.66, .92), ecart=85, vu=(.7, .95), tete=.95, objets=["parapluie", "canard", "cle", "theiere", "chaussette", "appareil", "nounours", "reveil", "chapeau", "trompette", "jumelles", "lettre"], pieges=[("parapluie", 150), ("cle", 90), ("theiere", 130), ("chapeau", 220)], haut=345),
}

def decoupe(fichier, seuil=228, trous=True, mini=3000, rangs=4, net=False):
    a = np.asarray(Image.open(os.path.join(S, fichier)).convert("RGB")).astype(int)
    l, _ = nd.label(a.min(2) > seuil)
    fond = (set(l[0]) | set(l[-1]) | set(l[:, 0]) | set(l[:, -1])) - {0}
    if trous:  # l'intérieur d'une anse est du fond aussi
        nb = np.bincount(l.ravel()); clair = nd.mean(a.min(2), l, np.arange(len(nb)))
        jours = {i for i in range(1, len(nb)) if nb[i] > 250 and clair[i] > 241}
        if net: jours = {i for i in jours if np.median(a.max(2)[nd.binary_dilation(l == i, iterations=5) & ~nd.binary_dilation(l == i, iterations=2)]) < 90}  # un vrai jour est bordé de noir, un reflet non
        fond |= jours
    plein = nd.binary_erosion(~np.isin(l, list(fond)))
    l, _ = nd.label(nd.binary_dilation(plein, iterations=4)); r = []
    for i, s in enumerate(nd.find_objects(l), 1):
        m = plein[s] & (l[s] == i)
        if m.sum() > mini:
            alpha = np.clip(nd.gaussian_filter(m * 255., .8), 0, 255).astype("uint8")
            r.append((round((s[0].start + s[0].stop) / 2 / a.shape[0] * (rangs if trous else 2) - .5), s[1].start, Image.fromarray(np.dstack([a[s].astype("uint8"), alpha]))))
    return [x[2] for x in sorted(r, key=lambda t: t[:2])]

def teinte(im, degres):
    h, s, v = im.convert("RGB").convert("HSV").split()
    h = h.point(lambda x: (x + round(degres * 256 / 360)) % 256)
    r = Image.merge("HSV", (h, s, v)).convert("RGBA"); r.putalpha(im.getchannel("A")); return r

def cerne(s, e):  # un trait noir autour du dessin, comme sur les personnages
    r = Image.new("RGBA", (s.width + 2 * e, s.height + 2 * e)); r.paste(s, (e, e)); al = np.asarray(r.getchannel("A"))
    y, x = np.ogrid[-e:e + 1, -e:e + 1]; bord = nd.gaussian_filter(nd.grey_dilation(al, footprint=x * x + y * y <= e * e).astype(float), .6)
    fond = Image.new("RGBA", r.size, (20, 14, 12, 255)); fond.putalpha(Image.fromarray(bord.astype("uint8"))); fond.alpha_composite(r); return fond

def sol(a, couleurs, f, mini=5000, tolerance=38, ombre=()):  # ombre : couleurs des ombres au sol, à reconnaître de plus près
    m = np.zeros(a.shape[:2], bool)
    for c in couleurs: m |= np.abs(a.astype(int) - c).max(2) < tolerance
    for c in ombre: m |= np.abs(a.astype(int) - c).max(2) < 14
    l, _ = nd.label(nd.binary_erosion(m)); t = np.bincount(l.ravel()); t[0] = 0
    m = nd.binary_dilation(np.isin(l, np.where(t > mini * f * f)[0]), iterations=2) & (m | nd.binary_closing(m))
    m = nd.binary_closing(m, iterations=2)
    l, _ = nd.label(~m); return m | (np.bincount(l.ravel()) < 380 * f * f)[l]  # brins d'herbe, cailloux

def poses(perso):
    r = decoupe(perso + ".png", seuil=190 if perso == "maho" else 228, trous=False)
    if perso == "maho": r += [q for f in ("maho-2.png", "maho-3.png") for q in decoupe(f, seuil=190, trous=False, mini=20000)]  # 4 boude, 5 éclate de rire, 6 s'étonne, 7 tire la langue, 8 pleure, 9 bâille, 10 prépare une bêtise, 11 s'émerveille
    if perso == "jojo":  # le jour entre le bras levé et le visage
        a = np.array(r[3]); l, _ = nd.label(a[..., :3].min(2) > 243); y, x = round(a.shape[0] * .25), round(a.shape[1] * .76)
        if l[y, x]: a[..., 3][nd.binary_dilation(l == l[y, x], iterations=2)] = 0
        r[3] = Image.fromarray(a)
    return r

def fabrique(niveau, objets):
    P = PLANCHES[niveau]; im = Image.open(os.path.join(S, niveau + ".png")).convert("RGB")
    f = im.width / L; a = np.asarray(im).copy(); carte = os.path.join(S, niveau + "-sol.png")  # carte exacte du sol quand la scène vient de foule.py
    libre = np.array(Image.open(carte)) > 128 if "sol" not in P else sol(a, P["sol"], f, P.get("aire", 5000), ombre=P.get("ombre", ()))
    for x0, y0, x1, y1 in P.get("interdit", []): libre[round(y0 * f):round(y1 * f), round(x0 * f):round(x1 * f)] = False  # façades, de la couleur du chemin
    rnd = random.Random(P["graine"]); places = []
    perso = poses(P["perso"])[P["pose"]]
    ys, hs = zip(*P["taille"])
    def pose(sprite, id, part, visible, tete=False):
        sprite = sprite.copy(); sprite.thumbnail((round(max(hs) * part * f * 1.6),) * 2, Image.LANCZOS)
        for essai in range(60000):
            bas = P["ou"][1] if tete and "ou" in P else rnd.randint(P["haut"], H - 8); h = np.interp(bas, ys, hs) * part * f; k = h / max(sprite.size) if part < 1 else h / sprite.height
            if essai % 300 == 0: angle = 0 if tete else rnd.randint(-18, 18)
            s = sprite.resize((max(1, round(sprite.width * k)), max(1, round(sprite.height * k))), Image.LANCZOS)
            if angle: s = s.rotate(angle, Image.BICUBIC, expand=True)
            if part < 1 and P.get("contour"): s = cerne(s, round(P["contour"] * f))
            x, y = round(rnd.uniform(8, L - 8 - s.width / f) * f), round(bas * f) - s.height
            if tete and "ou" in P: x, y = round(P["ou"][0] * f - s.width / 2), round(P["ou"][1] * f) - s.height  # personnage à une place choisie
            if y < 0 or any((x / f + s.width / f / 2 - q["x"]) ** 2 + (bas - q["y"]) ** 2 < P["ecart"] ** 2 for q in places): continue
            sa = np.asarray(s).astype(float); al = sa[..., 3] / 255; g = libre[y:y + s.height, x:x + s.width]
            v = (al * g).sum() / al.sum(); demi = s.height // 2
            if not visible[0] <= v <= visible[1] or tete and (al[:demi] * g[:demi]).sum() / al[:demi].sum() < P.get("tete", .985): continue
            l, _ = nd.label((al > .5) & g); nb = np.bincount(l.ravel())[1:]
            if nb.max() < .96 * nb.sum(): continue  # l'objet doit rester d'un seul tenant
            m = (al * nd.gaussian_filter(g.astype(float), .6))[..., None]
            a[y:y + s.height, x:x + s.width] = (a[y:y + s.height, x:x + s.width] * (1 - m) + sa[..., :3] * m).astype("uint8")
            libre[y:y + s.height, x:x + s.width] &= al < .3  # rien ne viendra par-dessus
            q = dict(id=id, x=round(x / f + s.width / f / 2, 1), y=round(bas, 1), l=round(s.width / f, 1), h=round(s.height / f, 1)); places.append(q); return q
        raise SystemExit(f"{niveau} : pas de place pour {id}")
    cibles = [pose(perso, "heros", 1, P.get("vu", (.9, 1)), tete=True)] + [pose(objets[o], o, P["o"], P["visible"]) for o in P["objets"]]
    pieges = [pose(teinte(objets[o], d), o, P["o"], P["visible"]) for o, d in P["pieges"]]
    r = Image.fromarray(a); r.save(os.path.join(D, niveau + ".webp"), quality=88, method=4)
    r.resize((720, round(720 * H / L)), Image.LANCZOS).save(os.path.join(D, niveau + "-petit.webp"), quality=82, method=4)
    contours(a, f, "espace" in niveau).save(os.path.join(D, niveau + "-colorier.webp"), quality=80, method=4)
    print(niveau, r.size, len(cibles), "à trouver,", len(pieges), "pièges")
    return dict(perso=P["perso"], cibles=cibles, pieges=pieges)

if __name__ == "__main__":
    os.makedirs(D, exist_ok=True); objets = {}
    for fichier, noms, rangs in (("objets.png", OBJETS, 4), ("objets-1.png", OBJETS_1, 4), ("objets-2.png", OBJETS_2, 3), ("objets-3.png", OBJETS_3, 4), ("objets-4.png", OBJETS_4, 4), ("objets-5.png", OBJETS_5, 4)):
        feuille = decoupe(fichier, rangs=rangs, net=noms is not OBJETS); assert len(feuille) == len(noms), (fichier, len(feuille))
        objets.update({n: s for n, s in zip(noms, feuille) if n})
    a = np.array(objets["ballon"]); a[..., 3] = np.where(nd.binary_fill_holes(a[..., 3] > 128), 255, a[..., 3]); objets["ballon"] = Image.fromarray(a)  # le rond blanc du ballon
    utiles = {o for P in PLANCHES.values() for o in P["objets"]}; objets = {n: s for n, s in objets.items() if n in utiles}
    for n, s in objets.items(): c = s.copy(); c.thumbnail((160, 160), Image.LANCZOS); c.save(os.path.join(D, f"objet-{n}.webp"), quality=88)
    with ProcessPoolExecutor(3) as file:
        noms = sys.argv[1:] or list(PLANCHES)
        faites = {n: file.submit(fabrique, n, objets) for n in noms}
        for p, d in {P["perso"]: file.submit(poses, P["perso"]) for P in PLANCHES.values()}.items():
            d = d.result(); assert len(d) >= 4, (p, len(d))
            d[0].thumbnail((600, 600), Image.LANCZOS); d[0].save(os.path.join(D, p + ".webp"), quality=90)
        faites = {n: x.result() for n, x in faites.items()}
    js = os.path.join(ICI, "planches.js"); tout = {}
    if os.path.exists(js): tout = json.loads(open(js, encoding="utf-8").read().split("=", 1)[1].rstrip().rstrip(";"))
    tout.update(faites)
    open(js, "w", encoding="utf-8", newline="\n").write("// Écrit par scripts/fabriquer.py : ne pas modifier à la main.\nwindow.PLANCHES = " + json.dumps({n: tout[n] for n in PLANCHES if n in tout}, ensure_ascii=False, indent=1) + ";\n")
