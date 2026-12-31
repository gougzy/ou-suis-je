(() => {
  // Les planches (images et positions) sont fabriquées par scripts/fabriquer.py.
  const PLANCHES = window.PLANCHES, L = 1664, H = 928, $ = (id) => document.getElementById(id);
  // h : taille d'un personnage de la foule ; indice : secondes ajoutées au chrono par indice ; severe : un appui raté coûte 5 s.
  const NIVEAUX = {
    enfant: { nom: "Enfant", petit: true, age: "dès 2 ans", h: 150, indice: 0, lieu: "À la ferme", papier: "A4", texte: "De grands dessins, sans chrono, avec la voix" },
    confirme: { nom: "Confirmé", age: "dès 7 ans", h: 100, indice: 15, severe: true, lieu: "À la fête du village", papier: "A4", texte: "Une belle foule et quelques pièges" },
    expert: { nom: "Expert", age: "bons yeux exigés", h: 62, indice: 30, severe: true, lieu: "Aux vendanges", papier: "A3", texte: "Une marée humaine et des pièges partout" },
  };
  // Les autres scènes d'un niveau : mêmes réglages, autre lieu.
  const SCENES = { "enfant-plage": "À la plage", "enfant-parc": "Au parc", "enfant-dinos": "Chez les dinosaures", "enfant-neige": "À la neige", "enfant-maison": "À la maison", "enfant-savane": "Dans la savane", "enfant-espace": "Sur la Lune", "enfant-chevaliers": "Chez les chevaliers", "enfant-foret": "Dans la forêt", "enfant-cirque": "Au cirque", "enfant-jardin": "Au potager", "enfant-anniversaire": "À l'anniversaire", "enfant-pirates": "Chez les pirates", "enfant-creche": "À la crèche", "enfant-gare": "À la gare", "enfant-port": "Au port", "enfant-zoo": "Au zoo", "enfant-chantier": "Au chantier", "enfant-piscine": "À la piscine", "enfant-marche": "Au marché", "enfant-sirene": "Chez la sirène", "enfant-camping": "Au camping", "enfant-aeroport": "À l'aéroport", "enfant-halloween": "À Halloween", "enfant-pompiers": "Chez les pompiers", "enfant-banquise": "Sur la banquise", "enfant-desert": "Dans le désert", "enfant-ecole": "À l'école", "enfant-noel": "Chez le père Noël", "enfant-carnaval": "Au carnaval", "enfant-paques": "À la chasse aux œufs", "enfant-kermesse": "À la kermesse", "enfant-farwest": "Au Far West", "enfant-jungle": "Dans la jungle",
    "confirme-noel": "Au marché de Noël", "confirme-plage": "À la plage en plein été", "confirme-ski": "À la station de ski", "confirme-musique": "Au festival de musique", "confirme-mariage": "Au grand mariage", "confirme-fleurs": "À la fête des fleurs", "confirme-aquatique": "Au parc aquatique", "confirme-medievale": "À la fête médiévale", "confirme-gare": "À la gare un jour de départ", "confirme-cirque": "Au grand cirque", "confirme-japon": "Au Japon",
    "expert-brocante": "À la brocante", "expert-foraine": "À la fête foraine", "expert-carnaval": "Au grand carnaval", "expert-port": "À la fête du port", "expert-marche": "Au grand marché", "expert-sport": "Aux olympiades", "expert-agricole": "À la foire agricole", "expert-montgolfieres": "Aux montgolfières", "expert-pirates": "Chez les pirates", "expert-vapeur": "Au rendez-vous des vieilles machines", "expert-guinguette": "À la guinguette" };
  // Le menu Enfant est rangé par thèmes ; « Scène suivante » suit le même ordre.
  const THEMES = {
    "Nature": ["enfant", "enfant-foret", "enfant-jardin", "enfant-savane", "enfant-zoo", "enfant-banquise", "enfant-desert"],
    "Vacances": ["enfant-plage", "enfant-piscine", "enfant-neige", "enfant-camping", "enfant-gare", "enfant-port", "enfant-aeroport"],
    "En ville": ["enfant-maison", "enfant-creche", "enfant-parc", "enfant-marche", "enfant-pompiers", "enfant-chantier", "enfant-ecole"],
    "Fêtes": ["enfant-anniversaire", "enfant-cirque", "enfant-carnaval", "enfant-paques", "enfant-kermesse", "enfant-halloween", "enfant-noel"],
    "Aventure": ["enfant-chevaliers", "enfant-pirates", "enfant-sirene", "enfant-dinos", "enfant-espace", "enfant-farwest", "enfant-jungle"] };
  const RANG = Object.values(THEMES).flat(), theme = (n) => Object.keys(THEMES).find((t) => THEMES[t].includes(n));
  for (const [n, lieu] of Object.entries(SCENES)) { const de = n.split("-")[0]; NIVEAUX[n] = { ...NIVEAUX[de], lieu, de }; }
  for (const n of Object.keys(NIVEAUX)) if (!PLANCHES[n]) delete NIVEAUX[n];
  const scenes = (niveau) => { const base = NIVEAUX[niveau].de || niveau; return Object.keys(NIVEAUX).filter((n) => n === base || NIVEAUX[n].de === base).sort((a, b) => RANG.indexOf(a) - RANG.indexOf(b)); };
  const HEROS = {
    maho: { nom: "Maho", signe: "chemise à carreaux, salopette bleue et bavoir" },
    soso: { nom: "Soso", signe: "couronne de lierre, grands cheveux bouclés et tablier crème" },
    jojo: { nom: "Jojo", signe: "barbe blanche, moustache qui rebique et tablier marron" },
  };
  const NOMS = { cartable: "le cartable", crayon: "le crayon géant", livre: "le livre", oeuf: "l'œuf de Pâques", masque: "le masque", sherif: "l'étoile de shérif", fer: "le fer à cheval", lasso: "le lasso", guitare: "la guitare", micro: "le micro", bouquet: "le bouquet", gateau: "la part de gâteau", valise: "la valise", boussole: "la boussole", coupe: "la coupe", eventail: "l'éventail",
    parapluie: "le parapluie rouge", canard: "le canard jaune", cle: "la clé bleue", theiere: "la théière verte", chaussette: "la chaussette rayée", appareil: "l'appareil photo", nounours: "le nounours", reveil: "le réveil", banane: "la banane", chapeau: "le chapeau violet", trompette: "la trompette", cerfvolant: "le cerf-volant", crabe: "le crabe", jumelles: "les jumelles", lettre: "la lettre",
    arrosoir: "l'arrosoir", botte: "la botte rouge", carotte: "la carotte", bidon: "le bidon de lait", citrouille: "la citrouille", seau: "le seau", pelle: "la pelle", etoile: "l'étoile de mer", bouee: "la bouée",
    ballon: "le ballon", trottinette: "la trottinette", glace: "la glace à la fraise", moulin: "le moulin à vent", os: "l'os", ammonite: "l'ammonite", sac: "le sac à dos", jumellesnoires: "les jumelles", casque: "le casque d'explorateur", moufle: "la moufle rouge", patin: "le patin à glace", tasse: "la tasse verte", skis: "les skis", cadeau: "le cadeau",
    brouette: "la brouette", mais: "le maïs", fourche: "la fourche", lunettes: "les lunettes de soleil", coquillage: "le coquillage", velo: "le vélo", corde: "la corde à sauter", avion: "l'avion en papier",
    cloche: "la cloche", loupe: "la loupe", lanterne: "la lanterne rouge", bouleneige: "la boule à neige", pelleneige: "la pelle à neige",
    gourde: "la gourde verte", tambour: "le tambour", voiture: "la voiture verte", telescope: "le télescope", scaphandre: "le casque d'astronaute", etoiledoree: "l'étoile qui sourit", robot: "le robot bleu", soucoupe: "la soucoupe volante", drapeau: "le drapeau rouge", satellite: "le satellite", outil: "la clé à molette",
    epee: "l'épée", bouclier: "le bouclier", couronne: "la couronne", coffre: "le coffre au trésor", potion: "la potion violette", heaume: "le casque de chevalier", ballons: "les ballons de baudruche", popcorn: "le pop-corn", monocycle: "le monocycle", chaussure: "la chaussure jaune", baguette: "la baguette magique",
    champignon: "le champignon", gland: "le gland", panier: "le panier", miel: "le pot de miel", feuille: "la feuille", tente: "la tente", pommepin: "la pomme de pin" };
  const heros = (niveau) => HEROS[PLANCHES[niveau].perso];
  const TOUS = "Maho, Soso, Jojo", choses = (niveau) => PLANCHES[niveau].cibles.filter((c) => !quiEst(niveau, c)).length;
  const quiEst = (niveau, c) => c.id === "heros" ? PLANCHES[niveau].perso : HEROS[c.id] ? c.id : ""; // les trois personnages sont à trouver partout
  const nomDe = (niveau, c) => HEROS[quiEst(niveau, c)]?.nom || NOMS[c.id];
  const icone = (niveau, c) => `<img src="planches/${quiEst(niveau, c) ? quiEst(niveau, c) + "-tete" : "objet-" + c.id}.webp" alt="">`;
  const duree = (t) => `${Math.floor(t / 60)}:${String(t % 60).padStart(2, "0")}`;

  // Une partie en cours est oubliée si sa planche a été refabriquée depuis.
  const version = (niveau) => PLANCHES[niveau].cibles.map((c) => `${c.id}${Math.round(c.x)}`).join("-");
  let memoire = {};
  try { memoire = JSON.parse(localStorage.getItem("ou-suis-je-planches")) || {}; } catch { /* mémoire absente ou illisible : on repart de zéro */ }
  const garde = () => { try { localStorage.setItem("ou-suis-je-planches", JSON.stringify(memoire)); } catch { /* navigation privée */ } };
  const etat = (niveau) => memoire[niveau]?.version === version(niveau) ? memoire[niveau] : null;

  /* ---------- L'accueil ---------- */
  function accueil() {
    $("partie").hidden = true; $("accueil").hidden = false;
    $("cartes").innerHTML = Object.keys(NIVEAUX).filter((n) => !NIVEAUX[n].de).map((base) => {
      const autres = scenes(base), id = autres.includes(memoire.choix?.[base]) ? memoire.choix[base] : base, v = NIVEAUX[id];
      const t = theme(id), rayon = t ? autres.filter((n) => theme(n) === t) : autres;
      const themes = !t ? "" : `<div class="themes" role="group" aria-label="Choisir un thème">${Object.keys(THEMES).map((x) => { const fini = THEMES[x].every((n) => !NIVEAUX[n] || etat(n)?.fini); return `<button data-theme="${x}" aria-pressed="${x === t}"${fini ? ` aria-label="${x}, tout trouvé"` : ""}>${x}${fini ? " ✓" : ""}</button>`; }).join("")}</div>`;
      const choix = autres.length < 2 ? "" : `${themes}<div class="scenes" role="group" aria-label="Choisir la scène">${rayon.map((n) => `<button data-scene="${n}" aria-pressed="${n === id}" aria-label="${NIVEAUX[n].lieu}${etat(n)?.fini ? ", trouvé" : ""}" title="${NIVEAUX[n].lieu}"${etat(n)?.fini ? ' class="fait"' : ""}><img src="planches/${n}-petit.webp" alt=""></button>`).join("")}</div>`;
      const m = etat(id), nb = PLANCHES[id].cibles.length, etiquette = m?.fini ? `✓ Trouvé${!v.petit ? " en " + duree(m.t) : ""}` : m?.trouves.length ? `En cours : ${m.trouves.length} sur ${nb}` : "";
      return `<li class="carte"><div class="apercu"><img src="planches/${id}-petit.webp" alt="">${etiquette ? `<span>${etiquette}</span>` : ""}</div><div><img class="perso" src="planches/${PLANCHES[id].perso === "soso" ? "soso-carte" : PLANCHES[id].perso}.webp" alt=""><h2>${v.nom}<small>${v.age}</small></h2><p class="lieu">Trouve ${heros(id).nom} ${v.lieu[0].toLowerCase() + v.lieu.slice(1)}</p><p>${v.texte}. ${nb} choses à trouver.</p>${choix}<div class="actions"><button class="fort" data-jouer="${id}">${m?.fini ? "Revoir" : m?.trouves.length ? "Continuer" : "Jouer"}</button><button data-imprimer="${id}">Imprimer</button></div></div></li>`;
    }).join("");
  }
  function choisit(id) {
    memoire.choix = { ...memoire.choix, [NIVEAUX[id].de || id]: id }; garde(); accueil();
    $("cartes").querySelector(`[data-scene="${id}"]`)?.focus({ preventScroll: true });
  }
  // Un thème s'ouvre sur sa première scène pas encore trouvée.
  function ouvreTheme(t) {
    const liste = THEMES[t].filter((n) => NIVEAUX[n]); choisit(liste.find((n) => !etat(n)?.fini) || liste[0]);
    $("cartes").querySelector(`[data-theme="${t}"]`)?.focus({ preventScroll: true });
  }
  $("cartes").onclick = (ev) => { const b = ev.target.closest("button"); if (b?.dataset.theme) ouvreTheme(b.dataset.theme); else if (b?.dataset.scene) choisit(b.dataset.scene); else if (b?.dataset.jouer) location.hash = b.dataset.jouer; else if (b?.dataset.imprimer) ouvrePapier(b.dataset.imprimer); };

  /* ---------- La partie ---------- */
  let P = null; // { niveau, scene: { cibles, pieges }, m, vise, indice }
  let vue = { x: 0, y: 0, k: 1 }, cadre = { l: 1, h: 1, min: 1, max: 4 };
  const vueEl = $("vue");
  Object.assign($("plateau").style, { width: L + "px", height: H + "px" });
  $("marques").setAttribute("viewBox", `0 0 ${L} ${H}`);

  async function joue(niveau, neuf) {
    $("accueil").hidden = true; $("partie").hidden = false; $("attente").hidden = false; $("attente").textContent = `${heros(niveau).nom} se cache…`;
    P = null; arreteCompte();
    let m = etat(niveau);
    if (!m || neuf) m = memoire[niveau] = { version: version(niveau), t: 0, trouves: [], aides: 0, vus: [] };
    $("intitule").textContent = `${NIVEAUX[niveau].nom} · ${NIVEAUX[niveau].lieu}`;
    $("partie").classList.toggle("petit", !!NIVEAUX[niveau].petit);
    $("son").hidden = !NIVEAUX[niveau].petit || !window.speechSynthesis;
    $("chrono").textContent = ""; $("message").classList.remove("la");
    const image = $("image"); image.src = `planches/${niveau}.webp`;
    try { await image.decode(); } catch { if (location.hash === "#" + niveau) $("attente").textContent = "L'image n'a pas pu être chargée. Vérifie la connexion, puis recharge la page."; return; }
    if (location.hash !== "#" + niveau) return;
    P = { niveau, scene: PLANCHES[niveau], m, vise: null };
    const mini = $("mini"), g = 110 / L; mini.width = L * g * 2; mini.height = H * g * 2; mini.style.width = L * g + "px";
    P.reduite = document.createElement("canvas"); P.reduite.width = mini.width; P.reduite.height = mini.height; P.reduite.getContext("2d").drawImage(image, 0, 0, mini.width, mini.height);
    $("liste").scrollTo(0, 0);
    marques(); liste(); chrono(); mesure(true);
    $("attente").hidden = true;
  }

  // Au départ la scène remplit l'écran, sans jamais trop couper : sur un téléphone, on se promène dedans.
  function mesure(depart) {
    if (!P) return;
    const l = vueEl.clientWidth, h = vueEl.clientHeight, entier = Math.min(l / L, h / H), plein = Math.max(l / L, h / H);
    cadre = { l, h, min: entier, max: Math.max(entier * 2.2, Math.min(3, 190 / NIVEAUX[P.niveau].h)) };
    if (depart) { const k = Math.min(plein, entier * (l < h ? 2.6 : 1.5)); vue = { k, x: (l - L * k) / 2, y: (h - H * k) / 2 }; }
    place();
  }
  function place() {
    if (!P) return;
    const { l, h } = cadre;
    vue.k = Math.min(cadre.max, Math.max(cadre.min, vue.k));
    const borne = (v, taille, place) => taille <= place ? (place - taille) / 2 : Math.min(0, Math.max(place - taille, v));
    // En bas, on peut remonter la scène un peu plus : rien ne reste caché sous la mini-carte et les boutons.
    const haut = H * vue.k <= h ? (h - H * vue.k) / 2 : 0;
    vue.x = borne(vue.x, L * vue.k, l); vue.y = Math.min(haut, Math.max(Math.min(haut, h - H * vue.k - 110), vue.y));
    $("plateau").style.transform = `translate(${vue.x}px, ${vue.y}px) scale(${vue.k})`;
    $("plus").disabled = vue.k >= cadre.max * .999; $("moins").disabled = vue.k <= cadre.min * 1.001;
    petiteCarte();
  }
  function petiteCarte() {
    const mini = $("mini"), ctx = mini.getContext("2d"), g = mini.width / L;
    mini.hidden = vue.k <= cadre.min * 1.02;
    if (mini.hidden) return;
    ctx.drawImage(P.reduite, 0, 0);
    const x = Math.max(0, -vue.x / vue.k), y = Math.max(0, -vue.y / vue.k), l = Math.min(L, cadre.l / vue.k), h = Math.min(H, cadre.h / vue.k);
    ctx.fillStyle = "rgb(23 19 12 / .55)"; ctx.beginPath(); ctx.rect(0, 0, mini.width, mini.height); ctx.rect(x * g, y * g, l * g, h * g); ctx.fill("evenodd");
    ctx.strokeStyle = "#d7301f"; ctx.lineWidth = 4; ctx.strokeRect(x * g, y * g, l * g, h * g);
  }
  const zoome = (facteur, X = cadre.l / 2, Y = cadre.h / 2) => { const k = Math.min(cadre.max, Math.max(cadre.min, vue.k * facteur)), f = k / vue.k; vue = { k, x: X - (X - vue.x) * f, y: Y - (Y - vue.y) * f }; place(); };
  const montre = (x, y, k) => { vue = { k, x: cadre.l / 2 - x * k, y: cadre.h / 2 - y * k }; place(); };

  const rond = (c, classe) => `<ellipse class="${classe}" cx="${c.x}" cy="${c.y - c.h / 2}" rx="${c.l * .75}" ry="${c.h * .68}"/>`;
  function marques() {
    const trouves = P.scene.cibles.filter((c) => P.m.trouves.includes(c.id));
    $("marques").innerHTML = trouves.map((c) => rond(c, "halo") + rond(c, "")).join("") + (P.indice ? `<ellipse class="halo" cx="${P.indice.x}" cy="${P.indice.y}" rx="${P.indice.r}" ry="${P.indice.r}"/><ellipse class="indice" cx="${P.indice.x}" cy="${P.indice.y}" rx="${P.indice.r}" ry="${P.indice.r}"/>` : "");
  }
  const nom = (c) => nomDe(P.niveau, c);
  function liste() {
    $("liste").innerHTML = P.scene.cibles.map((c) => { const ok = P.m.trouves.includes(c.id), n = nom(c); return `<li><button data-id="${c.id}" class="${ok ? "ok" : P.vise === c.id ? "vise" : ""}" aria-label="${n}${ok ? ", trouvé" : ""}">${icone(P.niveau, c)}<small>${n[0].toUpperCase() + n.slice(1)}</small></button></li>`; }).join("");
  }
  $("liste").onclick = (ev) => {
    const id = ev.target.closest("[data-id]")?.dataset.id; if (!id || !P) return;
    const c = P.scene.cibles.find((z) => z.id === id);
    if (P.m.trouves.includes(id)) return montre(c.x, c.y - c.h / 2, Math.max(vue.k, cadre.max * .6));
    P.vise = P.vise === id ? null : id; const s = $("liste").scrollLeft; liste(); $("liste").scrollLeft = s;
    // Le cercle affiché est toujours celui de l'objet choisi, s'il a déjà eu un indice.
    P.indice = null; marques();
    if (!P.vise) return $("message").classList.remove("la");
    if (P.m.vus.includes(id)) return guide(c);
    dit(`${quiEst(P.niveau, c) ? `${nom(c)} : ${HEROS[quiEst(P.niveau, c)].signe}` : `Cherche ${nom(c)}`}. Besoin d'aide ? Touche « Indice »`);
    if (NIVEAUX[P.niveau].petit && voix && window.speechSynthesis) { speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(`Cherche ${nom(c)}`); u.lang = "fr-FR"; speechSynthesis.speak(u); }
  };
  // La voix n'existe qu'au niveau Enfant : le bouton n'apparaît que là, et le choix est retenu.
  let voix = true;
  try { voix = localStorage.getItem("ou-suis-je-voix") !== "non"; } catch { /* navigation privée */ }
  $("son").setAttribute("aria-pressed", voix);
  $("son").onclick = () => {
    voix = !voix; $("son").setAttribute("aria-pressed", voix);
    if (!voix) window.speechSynthesis?.cancel();
    try { localStorage.setItem("ou-suis-je-voix", voix ? "oui" : "non"); } catch { /* navigation privée */ }
    dit(voix ? "Voix activée" : "Voix coupée");
  };
  let finMessage;
  const dit = (texte) => { $("message").textContent = texte; $("message").classList.add("la"); clearTimeout(finMessage); finMessage = setTimeout(() => $("message").classList.remove("la"), 2600); };

  let compte = 0; // l'animation du chrono en cours, s'il y en a une
  const chrono = () => { if (!compte) $("chrono").textContent = !P || NIVEAUX[P.niveau].petit ? "" : duree(P.m.t); };
  function arreteCompte() { clearInterval(compte); compte = 0; $("chrono").classList.remove("plus"); }
  // Une pénalité : le chrono grossit en rouge, défile jusqu'au nouveau temps, et « +30 s » s'affiche dessous.
  function penalise(secondes) {
    if (!secondes) return;
    const el = $("chrono"), partie = P, depart = P.m.t, debut = performance.now(), defile = Math.min(1100, 500 + secondes * 20);
    P.m.t += secondes;
    arreteCompte(); void el.offsetWidth; // relance l'animation si une autre était en cours
    el.dataset.plus = `+${secondes} s`; el.classList.add("plus");
    const pas = () => {
      const t = performance.now();
      if (P !== partie) return arreteCompte();
      const u = Math.min(1, Math.max(0, t - debut) / defile);
      el.textContent = duree(Math.round(depart + (P.m.t - depart) * u));
      if (t - debut >= 1900) { arreteCompte(); chrono(); }
    };
    compte = setInterval(pas, 40);
  }
  setInterval(() => { if (!P || P.m.fini || document.hidden || $("partie").hidden || document.querySelector("dialog[open]")) return; P.m.t++; chrono(); if (P.m.t % 5 === 0) garde(); }, 1000);

  function touche(X, Y) {
    if (!P || P.m.fini) return;
    const x = (X - vue.x) / vue.k, y = (Y - vue.y) / vue.k, dans = (c, marge) => x > c.x - c.l / 2 - marge && x < c.x + c.l / 2 + marge && y > c.y - c.h - marge && y < c.y + marge;
    const loin = (c) => Math.hypot(x - c.x, y - c.y + c.h / 2);
    // Un doigt couvre environ 44 pixels : les petits objets ont une marge.
    const c = P.scene.cibles.filter((z) => !P.m.trouves.includes(z.id) && dans(z, Math.max(2, (44 / vue.k - Math.min(z.l, z.h)) / 2))).sort((a, b) => loin(a) - loin(b))[0];
    if (c) {
      P.m.trouves.push(c.id); if (P.vise === c.id) { P.vise = null; P.indice = null; }
      const n = nom(c), reste = P.scene.cibles.length - P.m.trouves.length;
      dit(`${n[0].toUpperCase() + n.slice(1)} ! ${reste ? `Encore ${reste}` : ""}`); marques(); liste();
      $("liste").querySelector(`[data-id="${c.id}"]`).scrollIntoView({ block: "nearest", inline: "center" });
      if (!reste) { P.m.fini = true; setTimeout(fin, 900); }
      return garde();
    }
    const pres = P.scene.pieges.filter((z) => dans(z, 3)).sort((a, b) => loin(a) - loin(b))[0];
    const presque = pres ? "Presque ! Ce n'est pas la bonne couleur" : "";
    const punition = NIVEAUX[P.niveau].severe && (presque || x > 0 && y > 0 && x < L && y < H);
    if (punition) penalise(5);
    if (presque || punition) dit((presque || "Rien ici") + (punition ? " (+5 s)" : ""));
  }
  $("aide").onclick = () => {
    if (!P || P.m.fini) return;
    const c = P.scene.cibles.find((z) => z.id === P.vise) || P.scene.cibles.find((z) => !P.m.trouves.includes(z.id));
    // Seul le premier indice d'un objet coûte du temps : revoir son cercle est gratuit.
    const cout = P.m.vus.includes(c.id) ? 0 : NIVEAUX[P.niveau].indice;
    if (!P.m.vus.includes(c.id)) { P.m.vus.push(c.id); P.m.aides++; penalise(cout); }
    P.vise = c.id; liste(); guide(c, cout); garde();
  };
  // Un objet garde toujours le même cercle : redemander l'indice ne permet pas de deviner sa position exacte.
  function guide(c, cout = 0) {
    const V = NIVEAUX[P.niveau], flou = NIVEAUX[P.niveau].petit ? 0 : V.h * 1.1, a = c.x * 7.13 + c.y * 3.37;
    // Près d'un bord, le cercle est ramené dans l'image : il reste toujours bien visible.
    const r = Math.max(c.h, flou * 1.9), dans = (v, taille) => flou ? Math.min(taille - r / 2, Math.max(r / 2, v)) : v;
    P.indice = { x: dans(c.x + Math.cos(a) * flou, L), y: dans(c.y - c.h / 2 + Math.sin(a) * flou, H), r };
    marques(); montre(P.indice.x, P.indice.y, Math.min(cadre.max, Math.max(vue.k, Math.min(cadre.l, cadre.h) / P.indice.r / 3.2)));
    dit(`Par ici : ${nom(c)}${cout ? ` (+${cout} s)` : ""}`);
  }
  function fin() {
    if (!P) return;
    const { m, niveau } = P;
    $("bilan").textContent = `${TOUS} et leurs ${choses(niveau)} affaires sont retrouvés${NIVEAUX[niveau].petit ? "" : ` en ${duree(m.t)}`}${m.aides ? `, avec ${m.aides} indice${m.aides > 1 ? "s" : ""}` : ", sans indice"}.`;
    $("fin-perso").src = `planches/${P.scene.perso}.webp`;
    const suite = scenes(niveau); P.suite = suite.length > 1 ? suite[(suite.indexOf(niveau) + 1) % suite.length] : "";
    $("autre").textContent = P.suite ? "Scène suivante" : "Voir les autres planches";
    $("fin").showModal();
  }
  $("autre").onclick = () => {
    const suite = P?.suite; $("fin").close();
    if (suite) memoire.choix = { ...memoire.choix, [NIVEAUX[suite].de || suite]: suite };
    garde(); location.hash = suite || "";
  };
  $("admirer").onclick = () => $("fin").close();
  $("rejouer").onclick = () => { $("fin").close(); joue(P.niveau, true); };
  $("quitter").onclick = () => { window.speechSynthesis?.cancel(); garde(); location.hash = ""; };
  $("vers-papier").onclick = () => P && ouvrePapier(P.niveau);
  $("plus").onclick = () => zoome(1.5); $("moins").onclick = () => zoome(1 / 1.5);

  // Un doigt déplace, deux doigts zooment, un appui sans bouger désigne.
  const doigts = new Map(); let geste = null;
  const point = (ev) => { const b = vueEl.getBoundingClientRect(); return { x: ev.clientX - b.left, y: ev.clientY - b.top }; };
  vueEl.addEventListener("pointerdown", (ev) => {
    if (ev.target.closest("button") || !P || ev.button) return;
    vueEl.setPointerCapture(ev.pointerId); doigts.set(ev.pointerId, point(ev));
    geste = { depart: point(ev), bouge: doigts.size > 1 };
  });
  vueEl.addEventListener("pointermove", (ev) => {
    const avant = doigts.get(ev.pointerId); if (!avant || !geste) return;
    const ici = point(ev);
    if (doigts.size === 1) {
      if (!geste.bouge && Math.hypot(ici.x - geste.depart.x, ici.y - geste.depart.y) < 8) return;
      if (geste.bouge) { vue.x += ici.x - avant.x; vue.y += ici.y - avant.y; place(); }
      geste.bouge = true; vueEl.classList.add("glisse");
    } else {
      const autre = [...doigts].find(([id]) => id !== ev.pointerId)[1], d0 = Math.hypot(avant.x - autre.x, avant.y - autre.y), d1 = Math.hypot(ici.x - autre.x, ici.y - autre.y);
      vue.x += (ici.x - avant.x) / 2; vue.y += (ici.y - avant.y) / 2;
      zoome(d1 / Math.max(d0, 1), (ici.x + autre.x) / 2, (ici.y + autre.y) / 2);
    }
    doigts.set(ev.pointerId, ici);
  });
  const leve = (ev) => {
    if (!doigts.delete(ev.pointerId) || doigts.size) return;
    const appui = ev.type === "pointerup" && geste && !geste.bouge; geste = null; vueEl.classList.remove("glisse");
    if (appui) { const q = point(ev); touche(q.x, q.y); } else place();
  };
  vueEl.addEventListener("pointerup", leve); vueEl.addEventListener("pointercancel", leve);
  vueEl.addEventListener("wheel", (ev) => { if (!P) return; ev.preventDefault(); const q = point(ev); zoome(Math.exp(-ev.deltaY * (ev.deltaMode ? .05 : .0016)), q.x, q.y); }, { passive: false });
  vueEl.addEventListener("keydown", (ev) => {
    const pas = { ArrowLeft: [80, 0], ArrowRight: [-80, 0], ArrowUp: [0, 80], ArrowDown: [0, -80] }[ev.key];
    if (pas) { vue.x += pas[0]; vue.y += pas[1]; place(); ev.preventDefault(); } else if (ev.key === "+") zoome(1.3); else if (ev.key === "-") zoome(1 / 1.3);
  });
  let finTaille;
  new ResizeObserver(() => { clearTimeout(finTaille); finTaille = setTimeout(() => { if (P && !$("partie").hidden) mesure(true); }, 150); }).observe(vueEl);

  /* ---------- L'impression ---------- */
  const PAPIERS = { A4: { t: 1, mm: [297, 210] }, A3: { t: Math.SQRT2, mm: [420, 297] }, A2: { t: 2, mm: [594, 420] } };
  let aImprimer;
  const choixPapier = (n) => $("papier").querySelector(`[name="${n}"]:checked`).value;
  function ouvrePapier(niveau) {
    aImprimer = { niveau };
    $("papier-carte").textContent = `${NIVEAUX[niveau].nom}, ${NIVEAUX[niveau].lieu[0].toLowerCase() + NIVEAUX[niveau].lieu.slice(1)}`;
    $("papier").querySelector(`[value="${NIVEAUX[niveau].papier}"]`).checked = true;
    notePapier(); $("papier").showModal();
  }
  const notePapier = () => { const f = choixPapier("format"); $("papier-note").textContent = f === "A4" ? (aImprimer.niveau.startsWith("expert") ? "En A4, les détails du niveau Expert sont minuscules : le A3 est conseillé." : "Convient à toutes les imprimantes.") : `Choisis aussi ${f} dans la fenêtre d'impression. Sans imprimante ${f}, choisis « Enregistrer en PDF » et porte le fichier chez un imprimeur.`; };
  $("papier").onchange = notePapier;
  $("papier").onclose = () => { if ($("papier").returnValue === "oui") imprime({ ...aImprimer, format: choixPapier("format"), colorier: choixPapier("dessin") === "colorier", solution: $("papier").querySelector("[name=solution]").checked }); };
  async function prepare({ niveau, format, colorier, solution }) {
    const { cibles } = PLANCHES[niveau], { t, mm: [l, h] } = PAPIERS[format], V = NIVEAUX[niveau], src = `planches/${niveau}${colorier ? "-colorier" : ""}.webp`;
    const pied = (sous) => `<div class="pied"><div class="nom"><b>Où suis-je ?</b>${sous}<br>${V.nom} · ${V.lieu}</div><ul>${cibles.map((c, i) => `<li>${icone(niveau, c)}${solution ? `${i + 1}. ` : ""}${nomDe(niveau, c).replace(/^(les? |la |l')/, "")}</li>`).join("")}</ul></div>`;
    const ronds = cibles.map((c, i) => { const r = Math.max(c.h * .75, 24), y = c.y - c.h / 2; return `<circle cx="${c.x}" cy="${y}" r="${r}" fill="none" stroke="#d7301f" stroke-width="5"/><text x="${Math.min(c.x + r * .72, L - 40)}" y="${Math.max(y - r * .72, 26)}" font-size="30" font-weight="900" font-family="sans-serif" fill="#d7301f" stroke="#fff" stroke-width="7" paint-order="stroke">${i + 1}</text>`; }).join("");
    const dessin = (plus, classe = "") => `<div class="dessin${classe}"><img src="${src}" alt="">${plus}</div>`;
    $("feuilles").innerHTML = `<style>@page { size: ${l}mm ${h}mm; margin: 0; } #feuilles { --l: ${l}mm; --h: ${h - .5}mm; --u: ${t}mm; --colonnes: ${cibles.length}; --icone: 15; }</style><div class="feuille">${dessin("")}${pied(`Retrouve ${TOUS} et leurs ${choses(niveau)} affaires.`)}</div>${solution ? `<div class="feuille">${dessin(`<svg viewBox="0 0 ${L} ${H}">${ronds}</svg>`, " pale")}${pied("La solution")}</div>` : ""}`;
    await Promise.all([...$("feuilles").querySelectorAll("img")].map((im) => im.complete ? 0 : new Promise((ok) => { im.onload = im.onerror = ok; })));
    await document.fonts.load('10px "Archivo Black"');
  }
  async function imprime(o) { await prepare(o); window.print(); }

  /* ---------- L'adresse décide de l'écran : #expert ---------- */
  function route() {
    const niveau = location.hash.slice(1);
    document.querySelectorAll("dialog[open]").forEach((d) => d.close("non"));
    if (Object.hasOwn(NIVEAUX, niveau)) joue(niveau); else { P = null; accueil(); }
  }
  addEventListener("hashchange", route);
  addEventListener("pagehide", garde);
  document.addEventListener("visibilitychange", () => { if (document.hidden) garde(); });
  window.JEU = { prepare, touche, montre, partie: () => P, vue: () => vue };
  route();
})();
