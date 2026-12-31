# Fabrique les planches : cache le personnage et les objets dans chaque décor de sources/, puis écrit
# planches/*.webp et planches.js (positions exactes). Usage : python scripts/fabriquer.py [niveau ...]
# Un objet n'est peint que sur le sol : tout ce qui est dessiné devant (gens, tentes, arbres) le recouvre.
import json, os, random, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from coloriages import colorie  # version à colorier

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
OBJETS_6 = ["cartable", "crayon", "livre", "oeuf", "masque", "sherif", "fer", "lasso", "guitare", "micro", "bouquet", "gateau", "valise", "boussole", "coupe", "eventail"]
# pose : pose choisie sur la planche du personnage ; taille : hauteur du personnage selon la hauteur dans l'image ;
# o : taille d'un objet par rapport au personnage ; sol : couleurs du sol ; pieges : objets d'une autre couleur.
PETIT = dict(perso="maho", taille=[(400, 185), (900, 215)], o=.52, visible=(.999, 1), ecart=165, contour=3, pieges=[])  # commun aux scènes du niveau Enfant : les objets y sont toujours entiers
ETE = dict(soso=9); CANARD = dict(soso=10)  # sans manteau quand il fait chaud
PLANCHES = {
    "enfant": dict(PETIT, pose=3, graine=4, objets=["arrosoir", "botte", "carotte", "bidon", "citrouille", "brouette"], sol=[(200, 232, 104), (248, 232, 184)], haut=330),
    "enfant-plage": dict(PETIT, poses=CANARD, taille=[(400, 125), (900, 165)], o=.62, pose=5, graine=4, objets=["seau", "pelle", "crabe", "etoile", "bouee", "lunettes"], sol=[(254, 240, 180), (242, 212, 132)], ombre=[(168, 148, 96), (222, 188, 112)], haut=330),
    "enfant-parc": dict(PETIT, poses=dict(jojo=8), taille=[(400, 150), (900, 168)], o=.6, pose=1, graine=3, objets=["ballon", "trottinette", "cerfvolant", "seau", "moulin", "velo"], sol=[(196, 228, 124), (248, 240, 212)], ombre=[(148, 176, 101)], haut=330),
    "enfant-dinos": dict(PETIT, interdit=[(490, 240, 630, 720)], pose=6, graine=1, objets=["os", "ammonite", "sac", "jumellesnoires", "casque", "loupe"], sol=[(204, 232, 96), (248, 232, 190)], haut=330),
    "enfant-neige": dict(PETIT, taille=[(400, 125), (800, 165), (900, 175)], o=.62, pose=7, graine=5, objets=["moufle", "patin", "tasse", "skis", "cadeau", "lanterne"], sol=[(222, 248, 248)], haut=330),
    "enfant-maison": dict(PETIT, pose=4, ou=(560, 880), poses=dict(soso=1, jojo=1), ous=dict(soso=(800, 760), jojo=(300, 760)), taille=[(400, 170), (900, 255)], o=.42, ecart=150, graine=2, objets=["nounours", "chaussette", "reveil", "ballon", "avion", "tasse"], sol=[(250, 232, 196)], haut=300),
    "enfant-savane": dict(PETIT, poses=ETE, taille=[(400, 130), (900, 170)], o=.6, pose=9, graine=1, objets=["jumellesnoires", "casque", "sac", "appareil", "banane", "gourde"], sol=[(246, 222, 138), (258, 234, 162)], ombre=[(210, 186, 102)], haut=330),
    "enfant-espace": dict(PETIT, taille=[(420, 165), (900, 215)], o=.5, pose=11, graine=1, objets=["telescope", "scaphandre", "etoiledoree", "robot", "soucoupe", "drapeau"], sol=[(210, 210, 246), (198, 186, 240)], ombre=[(150, 138, 198)], haut=400),
    "enfant-chevaliers": dict(PETIT, taille=[(400, 150), (900, 235)], o=.48, pose=8, graine=1, objets=["epee", "bouclier", "couronne", "coffre", "potion", "cle"], sol=[(174, 210, 90), (246, 234, 186)], ombre=[(138, 174, 78)], haut=330),
    "enfant-foret": dict(PETIT, poses=dict(jojo=8), taille=[(400, 130), (900, 200)], o=.52, pose=2, graine=1, objets=["champignon", "gland", "panier", "miel", "feuille", "tente"], sol=[(192, 216, 90), (246, 234, 186)], ombre=[(150, 172, 78)], haut=360),
    "enfant-cirque": dict(PETIT, taille=[(400, 140), (900, 210)], o=.52, pose=7, graine=1, objets=["ballons", "popcorn", "monocycle", "chaussure", "baguette", "tambour"], sol=[(250, 230, 160)], ombre=[(222, 200, 140)], haut=330),
    "enfant-jardin": dict(PETIT, taille=[(400, 150), (900, 220)], o=.5, pose=5, graine=1, objets=["arrosoir", "brouette", "carotte", "botte", "panier", "pelle"], sol=[(200, 232, 130), (188, 224, 112), (248, 230, 180)], ombre=[(150, 190, 90)], haut=330),
    "enfant-anniversaire": dict(PETIT, taille=[(400, 135), (900, 235)], o=.5, pose=0, graine=1, objets=["ballons", "cadeau", "popcorn", "nounours", "trompette", "tambour"], sol=[(176, 211, 114), (190, 222, 130)], ombre=[(130, 165, 80)], haut=330),
    "enfant-pirates": dict(PETIT, taille=[(450, 150), (900, 235)], o=.5, pose=6, graine=1, objets=["coffre", "epee", "cle", "couronne", "lanterne", "coquillage"], sol=[(255, 240, 168), (246, 218, 130)], ombre=[(215, 190, 115)], haut=470),
    "enfant-creche": dict(PETIT, taille=[(400, 150), (900, 265)], o=.45, pose=7, graine=1, objets=["ballon", "nounours", "tambour", "voiture", "canard", "robot"], sol=[(246, 234, 200)], ombre=[(210, 186, 150)], haut=330),
    "enfant-gare": dict(PETIT, poses=dict(jojo=8), taille=[(400, 150), (900, 225)], o=.5, pose=11, ou=(560, 800), graine=1, objets=["sac", "parapluie", "lettre", "reveil", "chapeau", "jumellesnoires"], sol=[(246, 234, 200)], ombre=[(198, 186, 150)], haut=330),
    "enfant-port": dict(PETIT, taille=[(400, 135), (900, 205)], o=.52, pose=9, graine=1, objets=["crabe", "etoile", "botte", "lanterne", "coquillage", "canard"], sol=[(248, 234, 194)], ombre=[(200, 186, 150)], haut=330),
    "enfant-zoo": dict(PETIT, taille=[(400, 150), (900, 240)], o=.5, pose=6, graine=1, objets=["appareil", "ballon", "chapeau", "glace", "jumellesnoires", "parapluie"], sol=[(254, 236, 202)], ombre=[(222, 198, 162)], haut=330),
    "enfant-chantier": dict(PETIT, taille=[(400, 140), (900, 215)], o=.5, pose=4, graine=1, objets=["outil", "botte", "gourde", "lanterne", "chaussette", "nounours"], sol=[(248, 234, 192)], ombre=[(222, 198, 150)], haut=420),
    "enfant-piscine": dict(PETIT, poses=ETE, taille=[(400, 130), (900, 225)], o=.5, pose=5, graine=1, objets=["canard", "lunettes", "ballon", "gourde", "appareil", "sac"], sol=[(255, 244, 212)], ombre=[(222, 210, 174)], haut=300),
    "enfant-marche": dict(PETIT, taille=[(400, 130), (900, 245)], o=.5, pose=8, graine=1, objets=["panier", "miel", "theiere", "parapluie", "chapeau", "cle"], sol=[(248, 238, 214)], ombre=[(210, 198, 174)], haut=330),
    "enfant-sirene": dict(PETIT, poses=CANARD, taille=[(400, 140), (900, 235)], o=.5, pose=1, graine=1, objets=["coffre", "couronne", "coquillage", "etoile", "crabe", "lanterne"], sol=[(119, 234, 233), (90, 220, 224), (60, 204, 218), (40, 188, 214)], ombre=[(47, 159, 179)], haut=520, bulles=True),
    "enfant-camping": dict(PETIT, poses=dict(jojo=8), taille=[(400, 130), (900, 220)], o=.5, pose=7, ou=(300, 780), graine=5, objets=["gourde", "lanterne", "sac", "botte", "jumellesnoires", "panier"], sol=[(248, 236, 200)], ombre=[(210, 198, 150)], haut=330),
    "enfant-aeroport": dict(PETIT, taille=[(400, 130), (900, 225)], o=.5, pose=11, graine=1, objets=["sac", "appareil", "parapluie", "nounours", "reveil", "lettre"], sol=[(232, 224, 212)], ombre=[(186, 186, 174)], haut=330),
    "enfant-halloween": dict(PETIT, taille=[(400, 140), (900, 235)], o=.5, pose=6, graine=1, objets=["potion", "lanterne", "champignon", "cle", "nounours", "epee"], sol=[(208, 190, 234)], ombre=[(162, 150, 186)], haut=360),
    "enfant-pompiers": dict(PETIT, taille=[(400, 130), (900, 215)], o=.5, pose=5, graine=1, objets=["reveil", "canard", "sac", "nounours", "gourde", "chaussette"], sol=[(255, 246, 214)], ombre=[(222, 186, 150), (210, 186, 150)], haut=330),
    "enfant-banquise": dict(PETIT, taille=[(400, 130), (900, 200)], o=.5, pose=9, graine=1, objets=["moufle", "bouleneige", "patin", "tasse", "jumellesnoires", "drapeau"], sol=[(202, 244, 254), (232, 252, 255)], ombre=[(138, 210, 234)], haut=300),
    "confirme": dict(perso="soso", pose=3, graine=5, taille=[(300, 84), (900, 118)], o=.5, contour=2, visible=(.6, .95), vu=(.72, .95), tete=.95, ecart=190, objets=["parapluie", "cle", "theiere", "glace", "cerfvolant", "moulin"], pieges=[("parapluie", 150), ("theiere", 130), ("glace", 130)], haut=300),
    "confirme-noel": dict(perso="soso", pose=1, graine=2, taille=[(455, 86), (928, 122)], o=.5, contour=2, visible=(.6, .95), vu=(.72, .95), tete=.95, ecart=180, objets=["bouleneige", "moufle", "patin", "cloche", "lanterne", "tasse"], pieges=[("moufle", 150), ("tasse", 130), ("lanterne", 220)], haut=500),
    "enfant-desert": dict(PETIT, poses=ETE, taille=[(400, 130), (900, 230)], o=.5, pose=6, graine=1, objets=["lanterne", "gourde", "coffre", "telescope", "cle", "chapeau"], sol=[(250, 224, 148), (248, 212, 118), (255, 236, 176)], ombre=[(214, 170, 96)], haut=440),
    "confirme-ski": dict(perso="soso", pose=2, graine=2, taille=[(450, 86), (928, 122)], o=.5, contour=2, visible=(.6, .9), vu=(.72, .95), tete=.95, ecart=180, objets=["bouleneige", "moufle", "patin", "tasse", "lanterne", "drapeau"], pieges=[("moufle", 150), ("tasse", 130), ("lanterne", 220)], haut=480),
    "confirme-plage": dict(perso="soso", pose=10, graine=3, taille=[(455, 86), (928, 122)], o=.5, contour=2, visible=(.6, .9), vu=(.72, .95), tete=.95, ecart=180, objets=["canard", "coquillage", "etoile", "crabe", "glace", "cerfvolant"], pieges=[("glace", 130), ("etoile", 150), ("canard", 130)], haut=480),
    "expert-foraine": dict(perso="jojo", pose=0, graine=3, taille=[(420, 56), (928, 90)], o=.5, visible=(.62, .8), ecart=90, vu=(.7, .95), tete=.95, objets=["robot", "epee", "telescope", "botte", "reveil", "cle", "theiere", "lanterne", "parapluie", "chaussette"], pieges=[("theiere", 130), ("cle", 90), ("parapluie", 150), ("lanterne", 220)], haut=450),
    "expert-brocante": dict(perso="jojo", pose=1, graine=7, taille=[(428, 56), (928, 90)], o=.5, visible=(.62, .8), ecart=90, vu=(.7, .95), tete=.95, objets=["theiere", "cle", "reveil", "lanterne", "robot", "couronne", "tambour", "appareil", "parapluie", "chapeau"], pieges=[("theiere", 130), ("cle", 90), ("parapluie", 150), ("lanterne", 220)], haut=450),
    "expert": dict(perso="jojo", pose=3, graine=11, taille=[(312, 50), (928, 88)], o=.5, visible=(.66, .92), ecart=85, vu=(.7, .95), tete=.95, objets=["parapluie", "canard", "cle", "theiere", "chaussette", "appareil", "nounours", "reveil", "chapeau", "trompette"], pieges=[("parapluie", 150), ("cle", 90), ("theiere", 130), ("chapeau", 220)], haut=345),
    "enfant-ecole": dict(PETIT, taille=[(400, 135), (900, 220)], o=.5, pose=4, graine=1, objets=["cartable", "crayon", "livre", "ballon", "gourde", "trottinette"], sol=[(248, 236, 202)], ombre=[(216, 200, 159)], haut=340),
    "enfant-noel": dict(PETIT, taille=[(400, 135), (900, 220)], o=.5, pose=11, graine=1, objets=["cadeau", "nounours", "robot", "cloche", "moufle", "lanterne"], sol=[(200, 242, 254)], ombre=[(161, 209, 229)], haut=340),
    "enfant-carnaval": dict(PETIT, taille=[(400, 135), (900, 220)], o=.5, pose=7, graine=1, objets=["masque", "tambour", "trompette", "ballons", "chapeau", "popcorn"], sol=[(245, 233, 202)], ombre=[(200, 184, 153)], haut=350),
    "enfant-paques": dict(PETIT, taille=[(400, 135), (900, 220)], o=.5, pose=10, graine=2, objets=["oeuf", "panier", "cloche", "botte", "carotte", "arrosoir"], sol=[(205, 248, 124), (184, 228, 104)], ombre=[(135, 183, 67)], haut=400),
    "enfant-kermesse": dict(PETIT, poses=dict(jojo=8), taille=[(400, 135), (900, 220)], o=.5, pose=5, graine=1, objets=["coupe", "gateau", "canard", "nounours", "ballon", "tambour"], sol=[(185, 223, 99), (210, 240, 113), (161, 207, 89)], ombre=[(130, 176, 72)], haut=400),
    "enfant-farwest": dict(PETIT, poses=dict(soso=8), taille=[(400, 135), (900, 220)], o=.5, pose=6, graine=1, objets=["sherif", "fer", "lasso", "guitare", "gourde", "lanterne"], sol=[(252, 231, 173), (248, 212, 150)], ombre=[(222, 182, 127)], haut=400),
    "enfant-jungle": dict(PETIT, poses=ETE, taille=[(400, 135), (900, 220)], o=.5, pose=9, graine=1, objets=["boussole", "loupe", "casque", "sac", "coffre", "lanterne"], sol=[(193, 225, 102), (165, 206, 90)], ombre=[(130, 176, 72)], haut=450),
    "confirme-musique": dict(poses=dict(jojo=9), perso="soso", pose=7, graine=1, taille=[(380, 80), (928, 122)], o=.5, contour=2, visible=(.6, .9), vu=(.72, .95), tete=.95, ecart=180, objets=["guitare", "micro", "tambour", "trompette", "gourde", "lunettes"], pieges=[("guitare", 150), ("tambour", 130), ("micro", 120)], haut=420),
    "confirme-mariage": dict(perso="soso", pose=6, graine=1, taille=[(335, 78), (928, 122)], o=.5, contour=2, visible=(.6, .9), vu=(.72, .95), tete=.95, ecart=180, objets=["bouquet", "gateau", "eventail", "appareil", "trompette", "chaussure"], pieges=[("bouquet", 150), ("eventail", 130), ("gateau", 120)], haut=375),
    "confirme-fleurs": dict(poses=dict(jojo=8), perso="soso", pose=8, graine=1, taille=[(300, 76), (928, 122)], o=.5, contour=2, visible=(.6, .9), vu=(.72, .95), tete=.95, ecart=180, objets=["arrosoir", "panier", "brouette", "bouquet", "miel", "botte"], pieges=[("arrosoir", 130), ("botte", 130), ("bouquet", 150)], haut=340),
    "confirme-aquatique": dict(perso="soso", poses=ETE, pose=10, graine=1, taille=[(408, 80), (928, 122)], o=.5, contour=2, visible=(.6, .9), vu=(.72, .95), tete=.95, ecart=180, objets=["canard", "bouee", "lunettes", "seau", "glace", "crabe"], pieges=[("canard", 130), ("seau", 150), ("glace", 130)], haut=448),
    "confirme-medievale": dict(perso="soso", pose=1, graine=1, taille=[(365, 78), (928, 122)], o=.5, contour=2, visible=(.6, .9), vu=(.72, .95), tete=.95, ecart=180, objets=["epee", "bouclier", "cle", "coffre", "potion", "lanterne"], pieges=[("bouclier", 130), ("potion", 130), ("lanterne", 220)], haut=405),
    "confirme-gare": dict(poses=dict(jojo=8), perso="soso", pose=5, graine=1, taille=[(445, 82), (928, 122)], o=.5, contour=2, visible=(.6, .9), vu=(.72, .95), tete=.95, ecart=180, objets=["valise", "reveil", "sac", "livre", "parapluie", "nounours"], pieges=[("valise", 130), ("parapluie", 150), ("livre", 130)], haut=485),
    "confirme-cirque": dict(perso="soso", pose=2, graine=1, taille=[(325, 78), (928, 122)], o=.5, contour=2, visible=(.6, .9), vu=(.72, .95), tete=.95, ecart=180, objets=["monocycle", "chapeau", "baguette", "ballons", "chaussure", "trompette"], pieges=[("chapeau", 150), ("trompette", 130), ("chaussure", 130)], haut=365),
    "confirme-japon": dict(perso="soso", pose=0, graine=1, taille=[(370, 78), (928, 122)], o=.5, contour=2, visible=(.6, .9), vu=(.72, .95), tete=.95, ecart=180, objets=["eventail", "theiere", "masque", "lanterne", "cerfvolant", "appareil"], pieges=[("eventail", 130), ("theiere", 130), ("lanterne", 220)], haut=410),
    "expert-carnaval": dict(perso="jojo", pose=4, graine=1, taille=[(410, 55), (928, 90)], o=.5, visible=(.62, .8), ecart=90, vu=(.7, .95), tete=.95, objets=["masque", "chapeau", "trompette", "tambour", "ballons", "baguette", "popcorn", "eventail", "guitare", "champignon"], pieges=[("masque", 130), ("chapeau", 130), ("tambour", 150), ("eventail", 130)], haut=450),
    "expert-port": dict(perso="jojo", pose=3, graine=1, taille=[(395, 54), (928, 90)], o=.5, visible=(.62, .8), ecart=90, vu=(.7, .95), tete=.95, objets=["crabe", "etoile", "bouee", "coquillage", "lanterne", "telescope", "boussole", "seau", "botte", "cle"], pieges=[("etoile", 150), ("seau", 150), ("botte", 130), ("cle", 90)], haut=435),
    "expert-marche": dict(perso="jojo", pose=8, graine=1, taille=[(300, 50), (928, 90)], o=.5, visible=(.62, .8), ecart=90, vu=(.7, .95), tete=.95, objets=["panier", "miel", "carotte", "citrouille", "theiere", "bouquet", "parapluie", "cle", "chaussette", "livre"], pieges=[("theiere", 130), ("parapluie", 150), ("cle", 90), ("livre", 130)], haut=340),
    "expert-sport": dict(perso="jojo", pose=2, graine=1, taille=[(268, 48), (928, 90)], o=.5, visible=(.62, .8), ecart=90, vu=(.7, .95), tete=.95, objets=["lunettes", "ballon", "velo", "corde", "gourde", "chaussette", "reveil", "drapeau", "trompette", "patin"], pieges=[("gourde", 130), ("drapeau", 130), ("chaussette", 90), ("lunettes", 150)], haut=308),
    "expert-agricole": dict(perso="jojo", pose=7, graine=1, taille=[(290, 50), (928, 90)], o=.5, visible=(.62, .8), ecart=90, vu=(.7, .95), tete=.95, objets=["mais", "fourche", "bidon", "panier", "brouette", "fer", "botte", "carotte", "miel", "cloche"], pieges=[("botte", 130), ("panier", 90), ("brouette", 130), ("fer", 150)], haut=330),
    "expert-montgolfieres": dict(perso="jojo", pose=5, graine=1, taille=[(398, 54), (928, 90)], o=.5, visible=(.62, .8), ecart=90, vu=(.7, .95), tete=.95, objets=["jumellesnoires", "boussole", "avion", "cerfvolant", "appareil", "drapeau", "telescope", "sac", "lunettes", "moulin"], pieges=[("sac", 130), ("avion", 150), ("lunettes", 130), ("cerfvolant", 90)], haut=438),
    "expert-pirates": dict(perso="jojo", pose=1, graine=1, taille=[(430, 56), (928, 90)], o=.5, visible=(.62, .8), ecart=90, vu=(.7, .95), tete=.95, objets=["coffre", "epee", "boussole", "couronne", "telescope", "lanterne", "cle", "botte", "potion", "coquillage"], pieges=[("potion", 130), ("cle", 90), ("botte", 130), ("lanterne", 220)], haut=470),
    "expert-vapeur": dict(perso="jojo", pose=6, graine=1, taille=[(408, 55), (928, 90)], o=.5, visible=(.62, .8), ecart=90, vu=(.7, .95), tete=.95, objets=["valise", "reveil", "outil", "lanterne", "chapeau", "lettre", "parapluie", "cloche", "sac", "trompette"], pieges=[("valise", 130), ("parapluie", 150), ("sac", 130), ("lanterne", 220)], haut=448),
    "expert-guinguette": dict(perso="jojo", pose=9, graine=1, taille=[(376, 53), (928, 90)], o=.5, visible=(.62, .8), ecart=90, vu=(.7, .95), tete=.95, objets=["guitare", "trompette", "panier", "gateau", "bouquet", "lanterne", "chapeau", "parapluie", "eventail", "cerfvolant"], pieges=[("gateau", 120), ("chapeau", 130), ("parapluie", 150), ("eventail", 130)], haut=416),
}

AGES = dict(maho=.57, soso=1, jojo=1)  # tailles comparées
# soso : 0 bouche en canard, 1 fâchée, 2 éclate de rire, 3 étonnée, 4 marche, 5 clin d'œil, 6 attendrie, 7 saute, 8 montre, 9 été, 10 été en canard, 11 salue
# jojo : 0 salue, 1 fâché, 2 étonné, 3 clin d'œil, 4 danse, 5 attendri, 6 hausse les épaules, 7 panier de raisin, 8 de profil, tête nue, avec sa tresse, 9 accordéon
POSES = dict(maho=[0, 5, 9, 7, 6, 4, 1, 11, 2, 8], soso=[11, 0, 2, 8, 5, 0, 4, 3, 0, 7, 6], jojo=[4, 0, 3, 2, 7, 6, 5])
AFFICHE = dict(maho=0, soso=11, jojo=0)  # le dessin montré dans les menus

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

def bulle(s, part):  # une grosse bulle d'air autour de la tête, pour respirer sous l'eau
    al = np.asarray(s.getchannel("A"))[:round(s.height * part)] > 128; xs = np.nonzero(al[:round(al.shape[0] * .8)].any(0))[0]
    b = al.shape[0]; cx = np.average(np.arange(s.width), weights=al[:b // 2].sum(0)); r = round(b * .68); m = round(r * .4); g = Image.new("RGBA", (s.width + 2 * r, s.height + m)); g.alpha_composite(s, (r, m))
    c = (r + cx, m + b * .5); v = Image.new("RGBA", g.size); d = ImageDraw.Draw(v); e = max(3, r // 22); z = lambda k: [c[0] - r * k, c[1] - r * k, c[0] + r * k, c[1] + r * k]
    d.ellipse(z(1), fill=(190, 240, 255, 60), outline=(255, 255, 255, 235), width=e * 2); d.ellipse(z(1), outline=(20, 60, 90, 255), width=e // 2 + 1)
    d.arc(z(.84), 195, 250, fill=(255, 255, 255, 240), width=e * 2); d.arc(z(.84), 20, 45, fill=(255, 255, 255, 200), width=e)
    g.alpha_composite(v); return g.crop(g.getbbox())

def sol(a, couleurs, f, mini=5000, tolerance=38, ombre=()):  # ombre : couleurs des ombres au sol, à reconnaître de plus près
    m = np.zeros(a.shape[:2], bool)
    for c in couleurs: m |= np.abs(a.astype(int) - c).max(2) < tolerance
    for c in ombre: m |= np.abs(a.astype(int) - c).max(2) < 14
    l, _ = nd.label(nd.binary_erosion(m)); t = np.bincount(l.ravel()); t[0] = 0
    m = nd.binary_dilation(np.isin(l, np.where(t > mini * f * f)[0]), iterations=2) & (m | nd.binary_closing(m))
    m = nd.binary_closing(m, iterations=2)
    l, _ = nd.label(~m); return m | (np.bincount(l.ravel()) < 380 * f * f)[l]  # brins d'herbe, cailloux

def poses(perso):
    d = os.path.join(S, "poses"); r = sorted(f for f in os.listdir(d) if f.startswith(perso + "-")) if os.path.isdir(d) else []
    if r: return [Image.open(os.path.join(d, f)).convert("RGBA") for f in r]  # poses déjà découpées : soso-00.png, soso-01.png…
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
    # Profondeur : ce qui touche le sol plus haut que les pieds d'un personnage est derrière lui, et ne doit pas lui couper la tête.
    decor = ~libre; numeros, nombre = nd.label(decor); lignes = np.arange(decor.shape[0])[:, None]
    bases = np.zeros(nombre + 1, int); np.maximum.at(bases, numeros.ravel(), np.broadcast_to(lignes, decor.shape).ravel())
    ciel = np.zeros(nombre + 1, bool); ciel[numeros[0]] = True; ciel[0] = False  # le ciel, et tout ce qui s'y rattache
    fin = np.zeros(decor.shape, int)  # où s'arrête le décor en descendant tout droit
    for y in range(decor.shape[0] - 1, -1, -1): fin[y] = np.where(decor[y], np.where(decor[y + 1], fin[y + 1], y) if y + 1 < decor.shape[0] else y, 0)
    pris = np.zeros(decor.shape, bool)
    rnd = random.Random(P["graine"]); places = []
    casque = (lambda s, q: bulle(s, .5 if q == "maho" else .27)) if P.get("bulles") else (lambda s, q: s)
    perso = casque(poses(P["perso"])[P["pose"]], P["perso"]); rang = list(PLANCHES).index(niveau)
    # Les trois personnages sont à trouver partout : la vedette du niveau, puis les deux autres, dans une pose qui change d'une scène à l'autre.
    autres = []
    for q in ("maho", "soso", "jojo"):
        if q != P["perso"]: t = poses(q); autres.append((q, casque(t[P.get("poses", {}).get(q, POSES[q][rang % len(POSES[q])])], q)))
    ys, hs = zip(*P["taille"])
    def pose(sprite, id, part, visible, tete=False, ou=None):
        sprite = sprite.copy(); sprite.thumbnail((round(max(hs) * part * f * 1.6),) * 2, Image.LANCZOS)
        deja = {}
        for essai in range(15000):
            bas = ou[1] if ou else rnd.randint(P["haut"], H - 8); h = max(12, round(np.interp(bas, ys, hs) * part * f / 6) * 6); k = h / sprite.height if tete else h / max(sprite.size)
            if essai % 300 == 0: angle = 0 if tete else rnd.randint(-18, 18); deja = {}
            if h not in deja:
                s = sprite.resize((max(1, round(sprite.width * k)), max(1, round(sprite.height * k))), Image.LANCZOS)
                if angle: s = s.rotate(angle, Image.BICUBIC, expand=True)
                if P.get("contour") and (not tete or P["perso"] == "maho"): s = cerne(s, round((1.5 if tete else P["contour"]) * f))
                sa = np.asarray(s).astype(np.float32); deja[h] = s, sa, sa[..., 3] / 255
            s, sa, al = deja[h]
            x, y = round(rnd.uniform(8, L - 8 - s.width / f) * f), round(bas * f) - s.height
            if ou: x, y = round(ou[0] * f - s.width / 2), round(ou[1] * f) - s.height  # personnage à une place choisie
            mou = min(1, max(0, essai - 1500) / 9000)  # quand la place manque, on devient peu à peu moins exigeant
            if y < 0 or any((x / f + s.width / f / 2 - q["x"]) ** 2 + (bas - q["y"]) ** 2 < (P["ecart"] * (1 - .4 * mou)) ** 2 for q in places): continue
            g = libre[y:y + s.height, x:x + s.width]; p = slice(None, None, 6)
            if (al[p, p] * g[p, p]).sum() < (visible[0] - .3 * mou - .08) * al[p, p].sum(): continue  # premier tri, rapide
            v = (al * g).sum() / al.sum(); demi = s.height // 2
            if not visible[0] - .3 * mou <= v <= visible[1] or tete and (al[:demi] * g[:demi]).sum() / al[:demi].sum() < P.get("tete", .985) - .1 * mou: continue
            l, _ = nd.label((al > .5) & g); nb = np.bincount(l.ravel())[1:]
            if nb.max() < .96 * nb.sum(): continue  # l'objet doit rester d'un seul tenant
            vu_ici = g
            if tete:
                ou_la, pieds = (slice(y, y + s.height), slice(x, x + s.width)), round(bas * f) - s.height // 40; n = numeros[ou_la]
                vu_ici = g | decor[ou_la] & ~pris[ou_la] & ((bases[n] < pieds) | ciel[n] & (fin[ou_la] < pieds))
            m = (al * nd.gaussian_filter(vu_ici.astype(float), .6))[..., None]
            if tete and P["perso"] == "maho":  # l'ombre au pied du personnage, seulement sur le sol libre
                Y, X = np.ogrid[:a.shape[0], :a.shape[1]]; pied = np.nonzero(al[-max(4, s.height // 12):].any(0))[0]; c, w = x + (pied[0] + pied[-1]) / 2, max(20, (pied[-1] - pied[0]) * .75)
                o = np.clip(1.6 - 1.6 * (((X - c - w * .15) / w) ** 2 + ((Y - y - s.height + 5) / (w * .24)) ** 2), 0, 1) * .3 * nd.gaussian_filter(libre.astype(float), .6); a[:] = (a * (1 - o[..., None])).astype("uint8")
            a[y:y + s.height, x:x + s.width] = (a[y:y + s.height, x:x + s.width] * (1 - m) + sa[..., :3] * m).astype("uint8")
            libre[y:y + s.height, x:x + s.width] &= al < .3  # rien ne viendra par-dessus
            pris[y:y + s.height, x:x + s.width] |= al >= .3
            q = dict(id=id, x=round(x / f + s.width / f / 2, 1), y=round(bas, 1), l=round(s.width / f, 1), h=round(s.height / f, 1)); places.append(q); return q
        raise SystemExit(f"{niveau} : pas de place pour {id}")
    vu, ous = P.get("vu", (.9, 1)), {P["perso"]: P.get("ou"), **P.get("ous", {})}; k = AGES[P["perso"]]
    grands = sorted([("heros", P["perso"], perso)] + [(q, q, s) for q, s in autres], key=lambda t: (not ous.get(t[1]), -AGES[t[1]]))  # les places choisies d'abord, puis les plus grands
    faits = {i: pose(s, i, (.74 if q == "maho" and P["perso"] == "jojo" else AGES[q]) / k, vu, tete=True, ou=ous.get(q)) for i, q, s in grands}
    cibles = [faits["heros"]] + [faits[q] for q, _ in autres] + [pose(objets[o], o, P["o"], P["visible"]) for o in P["objets"]]
    pieges = [pose(teinte(objets[o], d), o, P["o"], P["visible"]) for o, d in P["pieges"]]
    r = Image.fromarray(a); r.save(os.path.join(D, niveau + ".webp"), quality=88, method=4)
    r.resize((720, round(720 * H / L)), Image.LANCZOS).save(os.path.join(D, niveau + "-petit.webp"), quality=82, method=4)
    colorie(niveau, a, f)
    print(niveau, r.size, len(cibles), "à trouver,", len(pieges), "pièges")
    return dict(perso=P["perso"], cibles=cibles, pieges=pieges)

if __name__ == "__main__":
    os.makedirs(D, exist_ok=True); objets = {}
    for fichier, noms, rangs in (("objets.png", OBJETS, 4), ("objets-1.png", OBJETS_1, 4), ("objets-2.png", OBJETS_2, 3), ("objets-3.png", OBJETS_3, 4), ("objets-4.png", OBJETS_4, 4), ("objets-5.png", OBJETS_5, 4), ("objets-6.png", OBJETS_6, 4)):
        feuille = decoupe(fichier, rangs=rangs, net=noms is not OBJETS); assert len(feuille) == len(noms), (fichier, len(feuille))
        objets.update({n: s for n, s in zip(noms, feuille) if n})
    a = np.array(objets["ballon"]); a[..., 3] = np.where(nd.binary_fill_holes(a[..., 3] > 128), 255, a[..., 3]); objets["ballon"] = Image.fromarray(a)  # le rond blanc du ballon
    utiles = {o for P in PLANCHES.values() for o in P["objets"]}; objets = {n: s for n, s in objets.items() if n in utiles}
    for n, s in objets.items(): c = s.copy(); c.thumbnail((320, 320), Image.LANCZOS); c.save(os.path.join(D, f"objet-{n}.webp"), quality=88)
    with ProcessPoolExecutor(3) as file:
        noms = sys.argv[1:] or list(PLANCHES)
        faites = {n: file.submit(fabrique, n, objets) for n in noms}
        for p, d in {P["perso"]: file.submit(poses, P["perso"]) for P in PLANCHES.values()}.items():
            d = d.result(); assert len(d) >= 4, (p, len(d))
            c = d[AFFICHE[p]]; t = c.crop((0, 0, c.width, round(c.height * (.6 if p == "maho" else .36)))); t = t.crop(t.getbbox()); t.thumbnail((320, 320), Image.LANCZOS); t.save(os.path.join(D, p + "-tete.webp"), quality=90)  # le buste, pour la liste
            c.thumbnail((600, 600), Image.LANCZOS); c.save(os.path.join(D, p + ".webp"), quality=90)
        faites = {n: x.result() for n, x in faites.items()}
    js = os.path.join(ICI, "planches.js"); tout = {}
    if os.path.exists(js): tout = json.loads(open(js, encoding="utf-8").read().split("=", 1)[1].rstrip().rstrip(";"))
    tout.update(faites)
    open(js, "w", encoding="utf-8", newline="\n").write("// Écrit par scripts/fabriquer.py : ne pas modifier à la main.\nwindow.PLANCHES = " + json.dumps({n: tout[n] for n in PLANCHES if n in tout}, ensure_ascii=False, indent=1) + ";\n")
