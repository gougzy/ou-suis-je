// Contrôle les planches : node scripts/verifier.mjs
import { readFileSync, existsSync, statSync } from "node:fs";
const ici = new URL("..", import.meta.url), w = {}; new Function("window", readFileSync(new URL("planches.js", ici), "utf8"))(w);
let soucis = 0; const dit = (t) => { soucis++; console.log("✗ " + t); }, image = (f) => { const u = new URL("planches/" + f, ici); if (!existsSync(u) || statSync(u).size < 500) dit("image absente : " + f); };
const jeu = readFileSync(new URL("jeu.js", ici), "utf8");
for (const [n, P] of Object.entries(w.PLANCHES)) {
  for (const f of ["", "-petit", "-colorier"]) image(n + f + ".webp"); image(P.perso + ".webp");
  if (new Set(P.cibles.map((c) => c.id)).size !== P.cibles.length) dit(n + " : objet en double");
  if (P.cibles[0].id !== "heros") dit(n + " : personnage absent");
  for (const c of [...P.cibles, ...P.pieges]) {
    if (c.x - c.l / 2 < 0 || c.x + c.l / 2 > 1664 || c.y > 928 || c.y - c.h < 0) dit(`${n} : ${c.id} hors de l'image`);
    if (["maho", "soso", "jojo"].includes(c.id)) image(c.id + "-tete.webp"); else if (c.id !== "heros") { image(`objet-${c.id}.webp`); if (!jeu.includes(`${c.id}: "`)) dit(`${n} : ${c.id} sans nom`); }
  }
  const tout = [...P.cibles, ...P.pieges]; tout.forEach((a, i) => tout.slice(i + 1).forEach((b) => { if (Math.hypot(a.x - b.x, a.y - b.y) < 60) dit(`${n} : ${a.id} et ${b.id} trop proches`); }));
  for (const p of P.pieges) if (!P.cibles.some((c) => c.id === p.id)) dit(`${n} : piège ${p.id} sans objet correspondant`);
  console.log(`${n} : ${P.cibles.length} à trouver, ${P.pieges.length} pièges`);
}
for (const [, n] of jeu.matchAll(/"((?:enfant|confirme|expert)-[a-z]+)": "/g)) if (!w.PLANCHES[n]) dit(`${n} : au menu, mais sans planche`);
const rayons = jeu.slice(jeu.indexOf("const THEMES"), jeu.indexOf("const RANG"));
for (const n of Object.keys(w.PLANCHES)) if (n.startsWith("enfant") && rayons.split(`"${n}"`).length !== 2) dit(`${n} : doit être dans un thème, et un seul`);
console.log(soucis + " souci(s)"); process.exit(soucis ? 1 : 0);
