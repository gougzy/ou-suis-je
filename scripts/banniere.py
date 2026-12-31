# Prépare les images de la bannière, de l'album et l'icône du site à partir de sources/. Usage : python scripts/banniere.py
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fabriquer import D, S, ICI, poses
from poses import grains

# Les deux petits grains de beauté de Soso, à la base de sa narine gauche, image par image.
GRAINS = {
    "album-aquarium": [(1369.5, 396.3), (1368.2, 405.0)],
    "album-baille": [(1270.3, 329.0), (1269.0, 337.7)],
    "album-flaque": [(1211.6, 206.6), (1211.4, 211.6)],
    "album-chanson": [(1262.8, 295.3), (1262.6, 300.3)],
    "album-bain": [(1145.5, 345.7), (1144.2, 354.3)],
    "album-ballon": [(1135.8, 398.3), (1134.2, 407.0)],
    "album-betise": [(1205.5, 266.7), (1204.2, 274.7)],
    "album-bonhomme": [(1259.8, 286.3), (1258.5, 295.0)],
    "album-chateau": [(1292.8, 321.7), (1291.8, 330.3)],
    "album-cuisine": [(1264.2, 256.7), (1262.8, 265.3)],
    "album-etonne": [(1194.0, 368.0), (1192.3, 376.7)],
    "album-magie": [(1260.8, 285.0), (1259.5, 293.7)],
    "album-manege": [(1303.2, 323.7), (1301.8, 332.3)],
    "album-manegeeau": [(1087.2, 168.3), (1086.2, 177.0)],
    "album-moutons": [(1191.8, 285.7), (1190.5, 294.3)],
    "album-neige": [(1185.2, 270.3), (1183.5, 279.0)],
    "album-noel": [(1275.8, 276.0), (1274.5, 284.7)],
    "album-peinture": [(1295.8, 361.3), (1294.5, 370.0)],
    "album-piquenique": [(1272.5, 290.0), (1270.8, 298.3)],
    "album-plage": [(1269.5, 340.7), (1268.2, 349.3)],
    "album-pleure": [(1144.7, 292.3), (1143.3, 300.3)],
    "album-promenade": [(1277.0, 327.0), (1275.7, 335.7)],
    "album-soupe": [(1248.8, 270.0), (1247.5, 278.0)],
    "album-train": [(1258.3, 311.7), (1257.0, 320.3)],
    "banniere-vendanges": [(1272.0, 282.3), (1275.7, 288.3)],
    "banniere-panorama": [(2585.3, 284.0), (2589.0, 290.0)],
    "album-vendange": [(1282.0, 279.0), (1284.0, 287.0)],
    "album-crepes": [(1273.2, 302.3), (1271.8, 311.0)],
    "album-peche": [(1253.8, 316.3), (1252.5, 325.0)],
    "album-orchestre": [(1279.2, 273.7), (1277.8, 282.3)],
    "album-etoiles": [(1281.8, 342.6), (1281.0, 351.0)],
    "album-passage": [(380.4, 192.6), (379.9, 197.9)],
    "album-laverie": [(1271.1, 182.6), (1271.4, 188.5)],
    "album-tente": [(1338.7, 298.2), (1338.1, 304.1)],
    "album-anniversaire": [(1270.5, 328.0), (1269.2, 336.7)],
}

for source, sortie in [("banniere-vendanges", "banniere"), ("banniere-panorama", "banniere-large")] + [(f[:-4], f[:-4]) for f in sorted(os.listdir(S)) if f.startswith("album-") and f.endswith(".png")]:
    grains(Image.open(os.path.join(S, source + ".png")).convert("RGB"), GRAINS.get(source, []), r=2.3).save(os.path.join(D, sortie + ".webp"), quality=86, method=6)
# L'icône : la tête de Jojo sur fond jaune.
tete = poses("jojo")[0]; tete = tete.crop((0, 0, tete.width, round(tete.height * .345))); tete = tete.crop(tete.getbbox()); m = max(tete.size); f = Image.new("RGBA", (m, m), "#ffcb2e"); f.alpha_composite(tete, ((m - tete.width) // 2, m - tete.height))
f.resize((180, 180), Image.LANCZOS).convert("RGB").save(os.path.join(ICI, "icone.png"), optimize=True)
