# Prépare les images de la bannière, de l'album et l'icône du site à partir de sources/. Usage : python scripts/banniere.py
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fabriquer import D, S, ICI, poses

for source, sortie in (("banniere-vendanges", "banniere"), ("banniere-panorama", "banniere-large"), ("album-piquenique",) * 2, ("album-chateau",) * 2, ("album-promenade",) * 2, ("album-betise",) * 2, ("album-plage",) * 2, ("album-neige",) * 2, ("album-cuisine",) * 2, ("album-manege",) * 2, ("album-pleure",) * 2, ("album-etonne",) * 2, ("album-baille",) * 2, ("album-noel",) * 2, ("album-bonhomme",) * 2, ("album-soupe",) * 2, ("album-aquarium",) * 2, ("album-bain",) * 2, ("album-manegeeau",) * 2, ("album-peinture",) * 2, ("album-train",) * 2, ("album-ballon",) * 2, ("album-moutons",) * 2, ("album-magie",) * 2):
    Image.open(os.path.join(S, source + ".png")).convert("RGB").save(os.path.join(D, sortie + ".webp"), quality=86, method=6)
# L'icône : la tête de Jojo sur fond jaune.
tete = poses("jojo")[0]; b = tete.crop((60, 0, 285, 225)); f = Image.new("RGBA", b.size, "#ffcb2e"); f.alpha_composite(b)
f.resize((180, 180), Image.LANCZOS).convert("RGB").save(os.path.join(ICI, "icone.png"), optimize=True)
