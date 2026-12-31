/* L'album de l'accueil : il avance seul et s'arrête dès qu'on s'en sert. « Lecture » le lance en plein écran. */
(() => {
  const boite = document.getElementById("diaporama"), piste = boite.querySelector("ul"), vues = [...piste.children];
  const bouton = (nom) => boite.querySelector("." + nom), pause = bouton("pause"), points = bouton("points"), fermer = bouton("fermer");
  const calme = matchMedia("(prefers-reduced-motion: reduce)");
  let marche = !calme.matches, plein = false, visible = false, survol = false, minuterie = 0, cible = 0, repos = 0;
  const ici = () => Math.round(piste.scrollLeft / piste.clientWidth);
  const va = (i, net) => { cible = (i + vues.length) % vues.length; piste.scrollTo({ left: cible * piste.clientWidth, behavior: net || calme.matches ? "instant" : "smooth" }); };

  function regle() {
    clearInterval(minuterie);
    if (marche && !document.hidden && (plein || (visible && !survol))) minuterie = setInterval(() => va(cible + 1), 5000);
    const joue = plein && marche;
    pause.classList.toggle("joue", joue);
    pause.title = joue ? "Pause" : plein ? "Lecture" : "Lecture en plein écran";
    pause.setAttribute("aria-label", pause.title);
  }
  const arrete = () => { marche = false; regle(); };
  const marque = () => { points.textContent = `${ici() + 1} / ${vues.length}`; };

  // Le vrai plein écran n'existe pas partout (iPhone) : l'album couvre alors simplement la page.
  function ouvre() {
    plein = marche = true; boite.classList.add("plein"); fermer.hidden = false;
    for (const e of boite.parentElement.children) if (e !== boite) e.inert = true;
    document.documentElement.style.overflow = "hidden";
    boite.requestFullscreen?.().catch(() => {});
    regle();
  }
  function ferme() {
    if (!plein) return;
    plein = marche = false; boite.classList.remove("plein"); fermer.hidden = true;
    for (const e of boite.parentElement.children) e.inert = false;
    document.documentElement.style.overflow = "";
    if (document.fullscreenElement) document.exitFullscreen();
    regle(); boite.scrollIntoView({ block: "center", behavior: "instant" }); pause.focus({ preventScroll: true });
  }

  const pas = (d) => { arrete(); va(cible + d); };
  bouton("avant").onclick = () => pas(-1);
  bouton("apres").onclick = () => pas(1);
  pause.onclick = () => { if (!plein) ouvre(); else { marche = !marche; regle(); } };
  fermer.onclick = ferme;
  document.addEventListener("fullscreenchange", () => { if (!document.fullscreenElement) ferme(); });
  addEventListener("hashchange", ferme);
  boite.addEventListener("keydown", (ev) => {
    const d = { ArrowLeft: -1, ArrowRight: 1 }[ev.key];
    if (d) { ev.preventDefault(); pas(d); } else if (ev.key === "Escape") ferme();
  });
  piste.addEventListener("scroll", () => { marque(); clearTimeout(repos); repos = setTimeout(() => { cible = ici(); }, 250); }, { passive: true });  // après un glissement au doigt, on repart de l'image affichée
  piste.addEventListener("touchstart", arrete, { passive: true });
  piste.addEventListener("wheel", (ev) => { if (Math.abs(ev.deltaX) > Math.abs(ev.deltaY)) arrete(); }, { passive: true });
  piste.addEventListener("pointerenter", (ev) => { if (ev.pointerType === "mouse") { survol = true; regle(); } });
  piste.addEventListener("pointerleave", () => { survol = false; regle(); });
  document.addEventListener("visibilitychange", regle);
  new ResizeObserver(() => va(cible, true)).observe(piste);  // l'image en cours reste en place quand la taille change
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; regle(); }, { threshold: .3 }).observe(piste);
  marque(); regle();
})();
