/* GetMyDegree — interface.
   Tout le texte visible est écrit pour quelqu'un qui ne connaît rien à l'IA :
   on parle de « mode privé » et de « mode en ligne », jamais de modèles ou d'API. */
"use strict";

// ---------- icônes (traits simples, couleur du texte) ----------
const ICONS = {
  book: '<path d="M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2z"/><path d="M22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7z"/>',
  plus: '<path d="M5 12h14"/><path d="M12 5v14"/>',
  trash: '<path d="M3 6h18"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/><path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>',
  send: '<path d="m5 12 7-7 7 7"/><path d="M12 19V5"/>',
  settings: '<path d="M4 21v-7"/><path d="M4 10V3"/><path d="M12 21v-9"/><path d="M12 8V3"/><path d="M20 21v-5"/><path d="M20 12V3"/><path d="M1 14h6"/><path d="M9 8h6"/><path d="M17 16h6"/>',
  lock: '<rect width="18" height="11" x="3" y="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
  zap: '<path d="M13 2 3 14h9l-1 8 10-12h-9z"/>',
  x: '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
  upload: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m17 8-5-5-5 5"/><path d="M12 3v12"/>',
  download: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/>',
  edit: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
  alert: '<circle cx="12" cy="12" r="10"/><path d="M12 8v4"/><path d="M12 16h.01"/>',
  bulb: '<path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7V17h8v-2.3A7 7 0 0 0 12 2z"/>',
  key: '<circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6"/><path d="m15.5 7.5 3 3L22 7l-3-3"/>',
  copy: '<rect width="14" height="14" x="8" y="8" rx="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>',
  refresh: '<path d="M21 12a9 9 0 1 1-3-6.7L21 8"/><path d="M21 3v5h-5"/>',
  play: '<polygon points="6 3 20 12 6 21 6 3"/>',
  left: '<path d="m15 18-6-6 6-6"/>',
  right: '<path d="m9 18 6-6-6-6"/>',
  menu: '<path d="M4 6h16"/><path d="M4 12h16"/><path d="M4 18h16"/>',
  grid: '<rect width="7" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="14" y="3" rx="1"/><rect width="7" height="7" x="14" y="14" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/>',
  check: '<path d="M20 6 9 17l-5-5"/>',
  pause: '<rect x="6" y="4" width="4" height="16" rx="1"/><rect x="14" y="4" width="4" height="16" rx="1"/>',
  chat: '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
  sheet: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M16 13H8"/><path d="M16 17H8"/><path d="M10 9H8"/>',
  target: '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
  printer: '<path d="M6 9V2h12v7"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/>',
  cards: '<rect x="2" y="7" width="15" height="13" rx="2"/><path d="M7 4h13a2 2 0 0 1 2 2v11"/>',
  clock: '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
  sparkle: '<path d="M12 3l1.9 5.8L20 10l-6.1 1.2L12 17l-1.9-5.8L4 10l6.1-1.2z"/><path d="M19 17v4"/><path d="M17 19h4"/>',
};
const icon = (name) => `<svg class="i" viewBox="0 0 24 24" aria-hidden="true">${ICONS[name]}</svg>`;

// ---------- petits outils ----------
const $ = (sel, root = document) => root.querySelector(sel);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
// Mémoire de l'application (réglages, fiches, résultats, erreurs à revoir) : enregistrée par le serveur
// dans le dossier de l'utilisateur, à côté des cours. Le navigateur ne peut pas la garder : le port change
// à chaque lancement, et chaque port compte pour lui comme un site différent.
const STORE = {};
const storeTimers = {};
const pref = (k, v) => {
  if (v === undefined) return k in STORE ? STORE[k] : null;
  STORE[k] = v;
  if (k === "theme") { try { localStorage.setItem(k, v); } catch (e) { /* thème appliqué avant le chargement */ } }
  clearTimeout(storeTimers[k]);
  storeTimers[k] = setTimeout(() => writeStore(k), 300);
};
function writeStore(k) {
  delete storeTimers[k];
  fetch(`/api/store/${k}`, { method: "PUT", keepalive: true, headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ value: STORE[k] === "" ? null : STORE[k] }) }).catch(() => {});
}
window.addEventListener("pagehide", () => Object.keys(storeTimers).forEach((k) => { clearTimeout(storeTimers[k]); writeStore(k); }));

const STORE_KEYS = ["mode", "k", "privateModel", "onlineModel", "view", "studyFile", "theme", "sheets", "examHistory", "reviewItems", "currentExam", "cards"];
async function loadStore() {
  try { Object.assign(STORE, await api("/api/store")); } catch (e) { return; }
  // Anciennes données gardées par le navigateur : on les reprend une fois.
  for (const k of STORE_KEYS) {
    let old = null;
    try { old = localStorage.getItem(k); } catch (e) { /* stockage indisponible */ }
    if (old != null && !(k in STORE)) pref(k, old);
  }
  Object.assign(S, {
    mode: pref("mode") || S.mode, k: Number(pref("k")) || S.k,
    privateModel: pref("privateModel"), onlineModel: pref("onlineModel"),
    view: VIEW_NAMES.includes(pref("view")) ? pref("view") : S.view,
  });
  S.form.file = pref("studyFile");
  const theme = pref("theme");
  if (theme === "light" || theme === "dark") document.documentElement.dataset.theme = theme;
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const plural = (n, one, many) => `${n} ${n > 1 ? many : one}`;

async function api(path, options = {}) {
  const res = await fetch(path, options);
  let data = null;
  try { data = await res.json(); } catch (e) { /* réponse vide */ }
  if (!res.ok) throw new Error((data && data.detail) || "Une erreur est survenue.");
  return data;
}
const post = (path, body) => api(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body || {}) });

// ---------- état ----------
const S = {
  status: null,
  mode: pref("mode"),                  // "private" | "online"
  k: Number(pref("k")) || 4,
  privateModel: pref("privateModel"),
  onlineModel: pref("onlineModel"),
  messages: [],
  examples: [],
  busy: false,
  indexing: null,                      // job de lecture des cours en cours
  installing: null,                    // job d'installation du mode privé
  confirmDelete: null,
  sideOpen: false,
  view: "ask",
  cardSession: null,                   // séance de cartes mémoire en cours
  cardsJob: null,                      // création de cartes en cours
  // choix communs aux fiches et à l'entraînement
  form: { file: pref("studyFile"), start: null, end: null, kind: "qcm", count: 10, difficulty: "moyen" },
  sheet: { job: null, result: null, error: null },
  exam: { job: null, data: null, answers: [], submitted: false, grade: null, gradeJob: null, error: null },
  studyKey: "",
};

const ONLINE_LABELS = {
  "claude-opus-5-5": ["Le plus précis", "Recommandé"],
  "claude-sonnet-5-5": ["Équilibré", "Un peu moins cher"],
  "claude-haiku-5-5": ["Le plus rapide", "Le moins cher"],
};
const PRIVATE_LABELS = {
  "qwen2.5:7b": ["Version complète", "Plus fiable, 4,7 Go, pour la plupart des ordinateurs"],
  "qwen2.5:3b": ["Version légère", "Plus rapide, 1,9 Go, pour les ordinateurs modestes"],
};

function privateModel() {
  const p = S.status.private;
  if (p.models.includes(S.privateModel)) return S.privateModel;
  if (p.models.includes(p.default_model)) return p.default_model;
  return p.models[0];
}
function onlineModel() {
  const models = S.status.online.models;
  return models.includes(S.onlineModel) ? S.onlineModel : models[0];
}
function modeReady() {
  if (!S.status) return false;
  return S.mode === "online" ? S.status.online.has_key : S.status.private.state === "ready";
}

// ---------- démarrage ----------
// Signe de vie : l'application se ferme quand plus aucune fenêtre n'en envoie.
fetch("/api/ping").catch(() => {});
setInterval(() => fetch("/api/ping").catch(() => {}), 5000);
window.addEventListener("pagehide", () => { try { navigator.sendBeacon("/api/bye"); } catch (e) { /* rien à faire */ } });

async function init() {
  renderSplash("Ouverture…", "Je prépare ton assistant de révision.", null);
  let jobId, downloaded;
  try { ({ job: jobId, downloaded } = await post("/api/prepare")); }
  catch (e) { return renderSplashError(); }
  // Déjà téléchargé : il se charge en arrière-plan, inutile de bloquer l'écran pendant ce temps.
  while (!downloaded) {
    const job = await api(`/api/jobs/${jobId}`).catch(() => null);
    if (!job) return renderSplashError();
    if (job.state === "done") break;
    if (job.state === "error") return renderSplashError();
    if (job.progress !== null) {
      renderSplash("Préparation de ton assistant",
        "Première ouverture : je télécharge l'outil qui lit tes cours (2,3 Go). Compte 5 à 20 minutes selon ta connexion ; cela n'arrive qu'une seule fois. Garde cette fenêtre ouverte.",
        job.progress, job.message);
    }
    await sleep(700);
  }
  $("#layer").innerHTML = "";
  await loadStore();
  restoreExam();
  await refresh();
  loadExamples();
  setInterval(() => { if (!modeReady() || S.status?.stale) refresh({ quiet: true }); }, 5000);
}

function renderSplash(title, text, progress, label) {
  $("#layer").innerHTML = `
    <div class="splash"><div class="splash-card">
      <div class="brand-mark hero-mark">${icon("book")}</div>
      <h1>${esc(title)}</h1><p>${esc(text)}</p>
      <div class="progress ${progress === null ? "indeterminate" : ""}"><div style="width:${progress === null ? 35 : Math.round(progress * 100)}%"></div></div>
      ${label ? `<div class="progress-label">${esc(label)}</div>` : ""}
    </div></div>`;
}
function renderSplashError() {
  $("#layer").innerHTML = `
    <div class="splash"><div class="splash-card">
      <div class="brand-mark hero-mark">${icon("alert")}</div>
      <h1>La préparation n'a pas abouti</h1>
      <p>Je n'ai pas pu télécharger l'outil qui lit tes cours. Vérifie ta connexion à Internet, puis réessaie.</p>
      <button class="btn btn-primary btn-lg" onclick="location.reload()">${icon("refresh")} Réessayer</button>
    </div></div>`;
}

async function refresh({ quiet = false } = {}) {
  try { S.status = await api("/api/status"); }
  catch (e) { if (!quiet) toast("Impossible de joindre l'assistant. Relance l'application."); return; }
  if (!S.mode) S.mode = S.status.private.state !== "ready" && S.status.online.has_key ? "online" : "private";
  renderSidebar();
  renderTopbar();
  renderBanners();
  // Fiches et entraînement : on ne redessine que si quelque chose d'utile a changé
  // (pour ne pas faire perdre la saisie en cours).
  const key = JSON.stringify([S.status.courses.map((c) => c.file + c.pages), modeReady(), !!S.indexing, S.mode]);
  if (S.view === "ask") { if (!S.busy) renderMain(); }
  else if (key !== S.studyKey) renderMain();
  S.studyKey = key;
  renderComposer();
  // Mode privé prêt : on charge l'assistant tout de suite (une fois par version choisie).
  if (S.mode === "private" && modeReady() && S.warmed !== privateModel()) {
    S.warmed = privateModel();
    post("/api/private/warmup", { model: S.warmed }).catch(() => {});
  }
}

async function loadExamples() {
  try { S.examples = (await api("/api/examples")).topics; } catch (e) { S.examples = []; }
  if (S.view === "ask" && !S.messages.length) renderMain();
}

// ---------- barre latérale ----------
function renderSidebar() {
  const st = S.status;
  const courses = st.courses.map((c) => S.confirmDelete === c.file ? `
      <div class="course">
        <div class="course-icon">PDF</div>
        <div class="course-text"><div class="course-name">${esc(c.name)}</div></div>
        <div class="course-confirm"><span>Retirer ce cours ?</span>
          <button class="btn btn-ghost btn-sm" data-act="cancel-del">Non</button>
          <button class="btn btn-danger btn-sm" data-act="confirm-del" data-file="${esc(c.file)}">Retirer</button>
        </div>
      </div>` : `
      <div class="course">
        <button class="course-open" data-act="open-course" data-file="${esc(c.file)}" title="Voir les pages de ce cours">
          <span class="course-icon course-thumb"><img loading="lazy" alt=""
            src="/api/page?source=${encodeURIComponent(c.file)}&page=1&size=thumb" onerror="this.remove()"></span>
          <span class="course-text">
            <span class="course-name">${esc(c.name)}</span>
            <span class="course-meta">${plural(c.pages, "page", "pages")}</span>
          </span>
        </button>
        <button class="icon-btn" data-act="ask-del" data-file="${esc(c.file)}" aria-label="Retirer ${esc(c.name)}" title="Retirer ce cours">${icon("trash")}</button>
      </div>`).join("");

  const ready = modeReady();
  let stateText, dot;
  if (S.mode === "online") {
    [stateText, dot] = ready ? ["Prêt", "ok"] : ["Clé d'accès à ajouter", "warn"];
  } else {
    const p = st.private.state;
    [stateText, dot] = { ready: ["Prêt", "ok"], no_model: ["Installation à terminer", "warn"],
      stopped: ["En pause", "warn"], not_installed: ["À installer (gratuit)", "warn"] }[p];
  }
  const desc = S.mode === "online"
    ? "Réponses en quelques secondes. Payant : quelques centimes par question."
    : "Gratuit, et rien ne quitte ton ordinateur. Compte 30 s à 1 min par réponse.";

  $("#sidebar").innerHTML = `
    <div class="brand">
      <div class="brand-mark">${icon("book")}</div>
      <div><div class="brand-name">GetMyDegree</div><div class="brand-sub">Réponses tirées de tes cours</div></div>
    </div>
    <div class="side-title">Mes cours <span class="count-pill">${st.courses.length}</span></div>
    <div class="courses">
      ${courses || `<div class="empty-courses">Aucun cours pour l'instant.</div>`}
      <button class="add-course" data-act="pick">${icon("plus")} Ajouter des cours</button>
    </div>
    <div class="side-bottom">
      <div class="mode-label">Comment répondre</div>
      <div class="segmented" role="group" aria-label="Mode de réponse">
        <button data-act="mode" data-mode="private" aria-pressed="${S.mode === "private"}">${icon("lock")} Privé</button>
        <button data-act="mode" data-mode="online" aria-pressed="${S.mode === "online"}">${icon("zap")} En ligne</button>
      </div>
      <div class="mode-state"><span class="dot ${dot}"></span>${stateText}</div>
      <div class="mode-desc">${desc}</div>
      <div class="side-actions"><button class="btn btn-ghost btn-sm" data-act="settings">${icon("settings")} Réglages</button></div>
    </div>`;
  $("#app").classList.toggle("side-open", S.sideOpen);
}

const VIEWS = [["ask", "chat", "Questions"], ["sheets", "sheet", "Fiches"], ["cards", "cards", "Cartes"], ["train", "target", "Entraînement"]];
const VIEW_NAMES = VIEWS.map((v) => v[0]);

function renderTopbar() {
  const st = S.status;
  const hasCourses = st.courses.length > 0;
  const tabs = VIEWS.map(([v, ic, label]) => {
    const running = (v === "sheets" && (S.sheet.job || S.cardsJob)) || (v === "train" && (S.exam.job || S.exam.gradeJob));
    return `<button role="tab" data-act="view" data-view="${v}" aria-selected="${S.view === v}">
      ${icon(ic)}<span>${label}</span>${running ? `<i class="tab-dot" title="En cours"></i>` : ""}</button>`;
  }).join("");
  $("#topbar").innerHTML = `
    <div class="topbar-left">
      <button class="icon-btn menu-btn" data-act="toggle-side" aria-label="Afficher mes cours">${icon("menu")}</button>
      ${hasCourses ? `<nav class="tabs" role="tablist" aria-label="Que veux-tu faire ?">${tabs}</nav>`
                   : `<div class="topbar-title">GetMyDegree</div>`}
    </div>
    <div class="row" style="flex-wrap:nowrap">
      ${S.view === "ask" && S.messages.length ? `<button class="btn btn-ghost btn-sm" data-act="new-chat" ${S.busy ? "disabled" : ""}>${icon("edit")}<span class="hide-narrow">Nouvelle conversation</span></button>` : ""}
      <button class="icon-btn" data-act="settings" aria-label="Réglages" title="Réglages">${icon("settings")}</button>
    </div>`;
}

function setView(v) {
  S.view = v; pref("view", v);
  renderTopbar(); renderMain(); renderComposer();
  $("#scroll").scrollTop = 0;
}

function renderMain() {
  if (!S.status.courses.length && !S.indexing) { $("#column").innerHTML = renderHome(); return; }
  if (S.view === "sheets") renderSheets();
  else if (S.view === "cards") renderCards();
  else if (S.view === "train") renderTrain();
  else renderThread();
}

// ---------- bandeaux (ce qui manque pour pouvoir poser une question) ----------
function renderBanners() {
  const el = $("#banners");
  if (!el) return;
  const st = S.status;
  const parts = [];
  if (S.indexing) {
    parts.push(banner("info", "book", "Je lis tes cours…", "Cela prend quelques secondes par cours.", "", true));
  } else if (st.stale) {
    parts.push(banner("warn", "refresh", "Tes cours ont changé", "Je dois les relire pour en tenir compte.",
      `<button class="btn btn-primary btn-sm" data-act="reindex">Relire mes cours</button>`));
  }
  if (st.courses.length && !modeReady()) parts.push(modeBanner());
  el.innerHTML = parts.join("");
}

function banner(kind, ic, title, text, actions = "", progress = null, label = "") {
  const bar = progress === null ? "" : progress === true
    ? `<div class="progress indeterminate"><div></div></div>`
    : `<div class="progress"><div style="width:${Math.round(progress * 100)}%"></div></div><div class="progress-label">${esc(label)}</div>`;
  return `<div class="banner ${kind}"><div class="banner-icon">${icon(ic)}</div>
    <div class="banner-body"><div class="banner-title">${title}</div><div class="banner-text">${text}</div>
    ${bar}${actions ? `<div class="banner-actions">${actions}</div>` : ""}</div></div>`;
}

function modeBanner() {
  const switchTo = (m, label) => `<button class="btn btn-ghost btn-sm" data-act="mode" data-mode="${m}">${label}</button>`;
  if (S.mode === "online") {
    return banner("info", "key", "Ajoute ta clé d'accès pour le mode en ligne",
      "Le mode en ligne utilise le service Claude d'Anthropic. Il faut une clé d'accès personnelle, un peu comme un mot de passe.",
      `<button class="btn btn-primary btn-sm" data-act="settings">${icon("key")} Ajouter ma clé</button>${switchTo("private", "Utiliser le mode privé")}`);
  }
  const p = S.status.private;
  if (S.installing) {
    const j = S.installing;
    return banner("info", "download", "Installation de l'assistant privé…",
      "Tu peux continuer à utiliser l'application pendant ce temps. Garde-la ouverte.", "", j.progress ?? true, j.message || "");
  }
  if (p.state === "not_installed") {
    return banner("warn", "lock", "Installe l'assistant privé (gratuit)",
      "Il fonctionne entièrement sur ton ordinateur grâce au logiciel gratuit <strong>Ollama</strong>. Télécharge-le, installe-le, puis reviens ici.",
      `<a class="btn btn-primary btn-sm" href="https://ollama.com/download" target="_blank" rel="noopener">${icon("download")} Télécharger Ollama</a>
       <button class="btn btn-ghost btn-sm" data-act="recheck">C'est fait, vérifier</button>${switchTo("online", "Utiliser le mode en ligne")}`);
  }
  if (p.state === "stopped") {
    return banner("warn", "pause", "L'assistant privé est en pause",
      "Ollama est installé mais pas démarré.",
      `<button class="btn btn-primary btn-sm" data-act="start-private">${icon("play")} Démarrer</button>${switchTo("online", "Utiliser le mode en ligne")}`);
  }
  return banner("warn", "download", "Dernière étape : installer l'assistant privé",
    "Il s'installe une seule fois. Choisis la version complète si ton ordinateur a 16 Go de mémoire ou plus, sinon la version légère.",
    `<button class="btn btn-primary btn-sm" data-act="install" data-model="${esc(p.default_model)}">Version complète (${String(p.sizes[p.default_model]).replace(".", ",")} Go)</button>
     <button class="btn btn-ghost btn-sm" data-act="install" data-model="${esc(p.light_model)}">Version légère (${String(p.sizes[p.light_model]).replace(".", ",")} Go)</button>`);
}

// ---------- contenu principal ----------
function renderThread() {
  const st = S.status;
  const col = $("#column");
  if (!st.courses.length && !S.indexing) {
    col.innerHTML = renderHome();
    return;
  }
  col.innerHTML = `<div id="banners"></div><div id="thread"></div>`;
  renderBanners();
  const thread = $("#thread");
  if (!S.messages.length) {
    thread.innerHTML = renderWelcome();
    return;
  }
  for (const m of S.messages) thread.appendChild(m.role === "user" ? userNode(m) : assistantNode(m));
}

// La note écrite au stylo rouge, entourée à la main (la correction est le seul endroit où le rouge apparaît).
const RING = "M70 9 C 108 6, 126 24, 121 44 C 116 66, 80 78, 48 74 C 18 70, 6 52, 12 34 C 18 16, 44 7, 78 11";
function gradeMark(value, of = 20) {
  return `<div class="grade" role="img" aria-label="Note : ${esc(String(value))} sur ${of}">
      <svg viewBox="0 0 132 84" aria-hidden="true"><path class="ring" d="${RING}"/></svg>
      <span aria-hidden="true">${esc(String(value))}<small>/${of}</small></span></div>`;
}

function renderHome() {
  return `
    <div class="hero">
      <div>
        <h1>Révise tes cours, puis <span class="nowrap">fais-toi</span> corriger.</h1>
        <p>Ajoute tes PDF : pose tes questions, crée des fiches de révision et entraîne-toi avec des QCM ou des devoirs notés sur 20.
        Chaque réponse renvoie à la page du cours d'où elle vient.</p>
      </div>
      <div class="specimen" aria-hidden="true">
        <div class="spec-grade">${gradeMark("16")}</div>
        <p>La régression prédit une <mark>valeur continue</mark>, la classification une catégorie.</p>
        <p class="spec-note">Bien vu ! Revois la p. 5.</p>
      </div>
    </div>
    <div class="steps">
      <div class="step"><div class="step-n">1</div><h3>Ajoute tes cours</h3><p>Des PDF de cours ou de diapositives.</p></div>
      <div class="step"><div class="step-n">2</div><h3>Révise</h3><p>Questions, fiches de révision et examens blancs.</p></div>
      <div class="step"><div class="step-n">3</div><h3>Vérifie la source</h3><p>Chaque réponse indique la page utilisée.</p></div>
    </div>
    <div class="dropzone" data-act="pick" role="button" tabindex="0">
      <div class="dropzone-icon">${icon("upload")}</div>
      <strong>Glisse tes cours ici</strong>
      <span>ou clique pour choisir des fichiers PDF</span>
    </div>
    <div class="privacy-note">${icon("lock")} Tes cours restent sur ton ordinateur.</div>`;
}

function renderWelcome() {
  const ready = modeReady();
  const ex = S.examples.map((t) => `
    <button class="example" data-act="example" data-q="${esc("Explique-moi : " + t)}" ${ready ? "" : "disabled"}>
      <span class="ex-icon">${icon("bulb")}</span><span class="ex-text">Explique-moi : ${esc(t)}</span>
    </button>`).join("");
  return `
    <div class="welcome">
      <h2>Bonjour 👋</h2>
      <p>Pose-moi une question sur tes cours. Je réponds <strong>uniquement</strong> à partir de tes documents,
      et chaque information renvoie à sa page, avec des repères comme <span class="cite">1</span>.
      Si la réponse n'est pas dans tes cours, je te le dis.</p>
      <div class="tools">
        <button class="tool" data-act="view" data-view="sheets">
          <span class="tool-icon">${icon("sheet")}</span>
          <span><strong>Créer une fiche de révision</strong><span>L'essentiel d'un cours, avec la page de chaque point</span></span>
        </button>
        <button class="tool" data-act="view" data-view="train">
          <span class="tool-icon">${icon("target")}</span>
          <span><strong>M'entraîner</strong><span>QCM ou devoir rédigé, corrigé et noté sur 20</span></span>
        </button>
      </div>
      ${ex ? `<p class="examples-title">Ou pose une question, par exemple :</p><div class="examples">${ex}</div>` : ""}
    </div>`;
}

function userNode(m) {
  const el = document.createElement("div");
  el.className = "msg msg-user";
  el.innerHTML = `<div class="bubble">${esc(m.text)}</div>`;
  return el;
}

function assistantNode(m) {
  const el = document.createElement("div");
  el.className = "msg";
  el.innerHTML = `<div class="avatar">${icon("book")}</div><div class="msg-body"></div>`;
  m.el = el;
  fillAssistant(m);
  return el;
}

// Mise en forme sûre (tout est échappé) : titres, paragraphes, listes, gras,
// repères [1] cliquables (réponses) ou renvois « (p. 12) » cliquables (fiches).
function md(text, { source = null, cites = true } = {}) {
  const inline = (s) => {
    let h = esc(s)
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/`([^`]+)`/g, "<code>$1</code>");
    // [1] mais aussi [1, 2] : le modèle regroupe parfois ses citations.
    if (cites) h = h.replace(/\[(\d+(?:\s*,\s*\d+)*)\]/g, (_, list) => list.split(/\s*,\s*/).map((n) =>
      `<button class="cite" data-act="cite" data-n="${n}" title="Voir la page">${n}</button>`).join(""));
    if (source) {
      h = h.replace(/\(p\.\s?(\d+)(?:\s?[–-]\s?(\d+))?\)/g, (_, a, b) =>
        `<button class="pref" data-act="page" data-file="${esc(source)}" data-p="${a}" title="Voir la page ${a} du cours">p.&nbsp;${a}${b ? "–" + b : ""}</button>`);
    }
    return h;
  };
  const out = [];
  let para = [], list = null;
  const flushPara = () => { if (para.length) out.push(`<p>${para.map(inline).join("<br>")}</p>`); para = []; };
  const flushList = () => { if (list) out.push(`<${list.tag}>${list.items.map((i) => `<li>${inline(i)}</li>`).join("")}</${list.tag}>`); list = null; };
  const item = (tag, value) => { flushPara(); if (!list || list.tag !== tag) { flushList(); list = { tag, items: [] }; } list.items.push(value); };
  for (const raw of String(text || "").replace(/\r/g, "").split("\n")) {
    const line = raw.trimEnd();
    let m;
    if (!line.trim() || /^\s*([-*_])\1{2,}\s*$/.test(line)) { flushPara(); flushList(); continue; }
    if ((m = line.match(/^\s*(#{1,4})\s+(.*)$/))) {
      flushPara(); flushList();
      const level = Math.max(2, m[1].length);          // # et ## → h2, ### → h3, #### → h4
      out.push(`<h${level}>${inline(m[2].replace(/\*\*/g, ""))}</h${level}>`);
      continue;
    }
    if ((m = line.match(/^\s*[-*•]\s+(.*)$/))) { item("ul", m[1]); continue; }
    if ((m = line.match(/^\s*\d+[.)]\s+(.*)$/))) { item("ol", m[1]); continue; }
    if (list && /^\s{2,}/.test(raw)) { list.items[list.items.length - 1] += " " + line.trim(); continue; }
    flushList();
    para.push(line);
  }
  flushPara(); flushList();
  return out.join("");
}

function fillAssistant(m) {
  const body = $(".msg-body", m.el);
  let html = "";
  if (m.status && !m.text) {
    html += `<div class="thinking"><span class="dots"><i></i><i></i><i></i></span>${esc(m.status)}</div>`;
  }
  if (m.text) html += `<div class="answer ${m.streaming ? "streaming" : ""}">${md(m.text)}</div>`;
  if (m.error) {
    html += `<div class="note error">${icon("alert")}<div><strong>${esc(m.error)}</strong>
      <div class="row" style="margin-top:8px"><button class="btn btn-ghost btn-sm" data-act="retry">${icon("refresh")} Réessayer</button></div>
      ${m.detail ? `<details><summary>Détails techniques</summary><code>${esc(m.detail)}</code></details>` : ""}</div></div>`;
  }
  if (!m.streaming && !m.error && m.text) {
    if (m.smalltalk) {
      // simple conversation : pas de sources à montrer
    } else if (m.refused) {
      html += `<div class="note info">${icon("bulb")}<div>Je n'ai rien trouvé à ce sujet dans tes cours. Tu peux :
        <ul><li>reformuler la question avec les mots du cours ;</li><li>vérifier que le cours qui en parle a bien été ajouté.</li></ul></div></div>`;
    } else {
      const cited = (m.sources || []).filter((s) => m.cited.includes(s.n));
      const others = (m.sources || []).filter((s) => !m.cited.includes(s.n));
      if (cited.length) {
        html += `<div class="sources-title">${icon("book")} D'où vient cette réponse</div><div class="sources">${cited.map(sourceCard).join("")}</div>`;
      } else {
        html += `<div class="note warn">${icon("alert")}<div>Cette réponse n'indique pas de page : vérifie-la dans ton cours avant de t'y fier.</div></div>`;
      }
      if (others.length) {
        html += `<details class="others"><summary>Autres passages consultés (${others.length})</summary><ul>${others.map((s) =>
          `<li><button data-act="source" data-n="${s.n}">${esc(s.name)} — page ${s.page}</button></li>`).join("")}</ul></details>`;
      }
    }
    html += `<div class="msg-actions">
      <button class="icon-btn" data-act="copy" title="Copier la réponse" aria-label="Copier la réponse">${icon("copy")}</button>
      <span>${m.seconds} s en ${m.mode === "online" ? "mode en ligne" : "mode privé"}</span></div>`;
  }
  body.innerHTML = html;
}

function sourceCard(s) {
  const url = `/api/page?source=${encodeURIComponent(s.source)}&page=${s.page}`;
  return `<button class="source" data-act="source" data-n="${s.n}" title="Voir la page ${s.page}">
    <div class="source-thumb" style="background-image:url('${url}')"></div>
    <div class="source-info"><span class="cite">${s.n}</span>
      <div style="min-width:0"><div class="source-name">${esc(s.name)}</div><div class="source-page">Page ${s.page}</div></div></div>
  </button>`;
}

// ---------- saisie ----------
function renderComposer() {
  const st = S.status;
  const wrap = $("#composer-wrap");
  wrap.hidden = !st.courses.length || S.view !== "ask";
  const ta = $("#question");
  const ready = modeReady() && st.indexed && !S.indexing;
  ta.disabled = !ready;
  ta.placeholder = !st.indexed || S.indexing ? "Un instant, je lis tes cours…"
    : !modeReady() ? "Termine d'abord le réglage indiqué en haut de la page"
    : "Pose ta question sur tes cours…";
  $("#send").innerHTML = icon("send");
  $("#send").disabled = !ready || S.busy || !ta.value.trim();
}

function autosize() {
  const ta = $("#question");
  ta.style.height = "auto";
  ta.style.height = Math.min(ta.scrollHeight, 180) + "px";
  $("#send").disabled = !modeReady() || S.busy || !ta.value.trim() || S.indexing;
}

function nearBottom() {
  const sc = $("#scroll");
  return sc.scrollHeight - sc.scrollTop - sc.clientHeight < 160;
}
function toBottom() { const sc = $("#scroll"); sc.scrollTop = sc.scrollHeight; }

// ---------- poser une question ----------
async function ask(question) {
  question = question.trim();
  if (!question || S.busy || !modeReady()) return;
  S.busy = true;
  const user = { role: "user", text: question };
  const bot = { role: "assistant", text: "", status: "Un instant…", streaming: true,
    sources: [], cited: [], mode: S.mode, question };
  if (!S.messages.length) $("#thread").innerHTML = "";
  S.messages.push(user, bot);
  $("#thread").append(userNode(user), assistantNode(bot));
  renderTopbar();
  renderComposer();
  toBottom();

  const model = S.mode === "online" ? onlineModel() : privateModel();
  try {
    const res = await fetch("/api/ask", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, mode: S.mode, model, k: S.k }) });
    if (!res.ok || !res.body) throw new Error("bad response");
    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    let lastPaint = 0;
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      let nl;
      while ((nl = buffer.indexOf("\n")) >= 0) {
        const line = buffer.slice(0, nl); buffer = buffer.slice(nl + 1);
        if (!line.trim()) continue;
        const ev = JSON.parse(line);
        if (ev.type === "status") bot.status = ev.text;
        else if (ev.type === "sources") bot.sources = ev.sources;
        else if (ev.type === "token") bot.text += ev.text;
        else if (ev.type === "error") { bot.error = ev.message; bot.detail = ev.detail; bot.streaming = false; }
        else if (ev.type === "done") Object.assign(bot, { cited: ev.cited, refused: ev.refused, smalltalk: !!ev.smalltalk, seconds: ev.seconds, streaming: false });
      }
      const stick = nearBottom();
      if (performance.now() - lastPaint > 50 || !bot.streaming) { fillAssistant(bot); lastPaint = performance.now(); }
      if (stick) toBottom();
    }
  } catch (e) {
    bot.error = "La réponse a été interrompue. Vérifie que l'application est toujours ouverte, puis réessaie.";
  }
  bot.streaming = false;
  fillAssistant(bot);
  S.busy = false;
  renderTopbar();
  renderComposer();
  if (nearBottom()) toBottom();
}

// ---------- cours : ajout, retrait ----------
async function uploadFiles(fileList) {
  const files = [...fileList].filter((f) => f.name.toLowerCase().endsWith(".pdf"));
  if (!files.length) return toast("Seuls les fichiers PDF peuvent être ajoutés.");
  const form = new FormData();
  files.forEach((f) => form.append("files", f));
  let res;
  try { res = await api("/api/courses", { method: "POST", body: form }); }
  catch (e) { return toast(e.message); }
  if (res.rejected.length) toast(res.rejected.join(" "), { duration: 7000 });
  await watchIndexing(res.job, `${plural(files.length - res.rejected.length, "cours ajouté", "cours ajoutés")}.`);
}

async function removeCourse(file) {
  const course = S.status.courses.find((c) => c.file === file);
  S.confirmDelete = null;
  let res;
  try { res = await api(`/api/courses/${encodeURIComponent(file)}`, { method: "DELETE" }); }
  catch (e) { return toast(e.message); }
  toast(`« ${course ? course.name : file} » a été retiré.`, {
    action: "Annuler", duration: 8000,
    onAction: async () => {
      try { const r = await post(`/api/courses/${encodeURIComponent(file)}/restore`); await watchIndexing(r.job, "Cours remis en place."); }
      catch (e) { toast(e.message); }
    },
  });
  await watchIndexing(res.job, null);
}

async function watchIndexing(jobId, doneMessage) {
  S.indexing = jobId;
  await refresh();
  while (true) {
    const job = await api(`/api/jobs/${jobId}`).catch(() => ({ state: "error", message: "" }));
    if (job.state === "done") {
      if (doneMessage) toast(`${icon("check")} ${doneMessage}`, { html: true });
      if (job.result && job.result.empty.length) {
        toast(`Je n'ai trouvé aucun texte dans « ${job.result.empty.join(", ")} ». C'est sans doute un document scanné : il faut d'abord le convertir en PDF avec du texte (OCR).`, { duration: 10000 });
      }
      break;
    }
    if (job.state === "error") { toast("La lecture des cours a échoué. Réessaie, ou retire le dernier fichier ajouté."); break; }
    await sleep(700);
  }
  S.indexing = null;
  await refresh();
  loadExamples();
}

// ---------- mode privé : démarrer, installer ----------
async function startPrivate() {
  try { await post("/api/private/start"); } catch (e) { return toast(e.message); }
  toast("Démarrage de l'assistant privé…");
  for (let i = 0; i < 20; i++) {
    await sleep(1000);
    await refresh({ quiet: true });
    if (S.status.private.state !== "stopped") return;
  }
  toast("L'assistant privé ne démarre pas. Ouvre l'application Ollama depuis le menu Démarrer.");
}

async function installPrivate(model) {
  let res;
  try { res = await post("/api/private/install", { model }); } catch (e) { return toast(e.message); }
  S.installing = { progress: null, message: "" };
  renderBanners();
  while (true) {
    const job = await api(`/api/jobs/${res.job}`).catch(() => ({ state: "error" }));
    S.installing = job;
    if ($("#banners")) renderBanners();
    if (job.state !== "running") break;
    await sleep(1000);
  }
  S.installing = null;
  await refresh();
  const ok = S.status.private.models.includes(model);
  if (ok) { S.privateModel = model; pref("privateModel", model); toast(`${icon("check")} L'assistant privé est installé et prêt.`, { html: true }); }
  else toast("L'installation n'a pas abouti. Vérifie ta connexion à Internet et réessaie.");
}

// ---------- révision : outils communs ----------
const clampInt = (v, lo, hi) => Math.max(lo, Math.min(hi, Math.round(Number(v)) || lo));
const fmtSec = (s) => (s < 60 ? `${s} s` : `${Math.floor(s / 60)} min ${String(s % 60).padStart(2, "0")}`);
const fmtNum = (x) => String(x).replace(".", ",");
const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
const fmtDate = (t) => new Date(t).toLocaleDateString("fr-FR", { day: "numeric", month: "long" });
const currentModel = () => (S.mode === "online" ? onlineModel() : privateModel());

function currentCourse() {
  const courses = S.status.courses;
  let c = courses.find((x) => x.file === S.form.file);
  if (!c) { c = courses[0]; S.form.file = c.file; S.form.start = S.form.end = null; }
  return c;
}

function pageRange() {
  const c = currentCourse();
  // Par défaut tout le cours ; la durée estimée prévient quand c'est long (cours très denses).
  let a = clampInt(S.form.start ?? 1, 1, c.pages), b = clampInt(S.form.end ?? c.pages, 1, c.pages);
  if (a > b) [a, b] = [b, a];
  const full = a === 1 && b === c.pages;
  return { start: a, end: b, full, label: full ? "tout le cours" : a === b ? `page ${a}` : `pages ${a} à ${b}` };
}

function coursePicker(disabled) {
  const c = currentCourse(), r = pageRange(), dis = disabled ? "disabled" : "";
  return `<div class="form-grid">
      <label class="fld fld-wide"><span>Cours</span>
        <select class="input" data-f="file" ${dis}>${S.status.courses.map((x) =>
          `<option value="${esc(x.file)}" ${x.file === c.file ? "selected" : ""}>${esc(x.name)}</option>`).join("")}</select></label>
      <label class="fld"><span>De la page</span><input class="input" type="number" min="1" max="${c.pages}" data-f="start" value="${r.start}" ${dis}></label>
      <label class="fld"><span>À la page</span><input class="input" type="number" min="1" max="${c.pages}" data-f="end" value="${r.end}" ${dis}></label>
    </div>
    ${r.full ? "" : `<button type="button" class="linkish" data-act="full-course" ${dis}>Prendre tout le cours (${plural(c.pages, "page", "pages")})</button>`}`;
}

function seg(key, options, disabled) {
  return `<div class="segmented" role="group" style="grid-template-columns:repeat(${options.length},1fr)">${options.map(([v, l]) =>
    `<button type="button" data-act="set" data-k="${key}" data-v="${v}" aria-pressed="${String(S.form[key]) === String(v)}" ${disabled ? "disabled" : ""}>${l}</button>`).join("")}</div>`;
}

function studyBlocker() {
  if (S.indexing) return "Un instant, je lis tes cours…";
  if (!modeReady()) return "Termine d'abord le réglage indiqué en haut de la page.";
  return "";
}

// Durée estimée avant de lancer : nombre d'appels au modèle (blocs de pages) × durée mesurée d'un appel.
// Mesuré avec qwen2.5:7b sur un PC portable : ~55 s par bloc pour une fiche, ~2 min pour un bloc de QCM.
const SECONDS_PER_CALL = { private: { sheet: 55, exam: 120 }, online: { sheet: 12, exam: 15 } };
const estimate = { key: "", blocks: null };

function estimateBox() {
  return `<div class="hint" id="estimate">${icon("clock")}<span>${estimateText()}</span></div>`;
}
function estimateText() {
  if (estimate.blocks == null || estimate.key !== estimateKey()) return "Calcul de la durée…";
  const sheet = S.view === "sheets";
  const calls = sheet ? estimate.blocks : Math.min(estimate.blocks, S.form.count);
  const per = SECONDS_PER_CALL[S.mode === "online" ? "online" : "private"][sheet ? "sheet" : "exam"];
  const total = calls * per;
  const when = total < 60 ? "moins d'une minute" : `environ ${Math.round(total / 60)} min`;
  let text = `Durée estimée : <strong>${when}</strong>${S.mode === "private" ? " en mode privé" : ""}.`;
  if (!sheet && calls > 1) text += ` Les premières questions arrivent après ${per < 60 ? "quelques secondes" : `environ ${Math.round(per / 60)} min`} : tu peux commencer sans attendre la fin.`;
  if (S.mode === "private" && total > 240) text += " Pour aller plus vite : moins de pages, ou le mode en ligne.";
  return text;
}
function estimateKey() { const c = currentCourse(), r = pageRange(); return `${c.file}|${r.start}|${r.end}`; }
async function updateEstimate() {
  const key = estimateKey();
  const paint = () => { const el = $("#estimate span"); if (el) el.innerHTML = estimateText(); };
  if (estimate.key === key && estimate.blocks != null) return paint();
  estimate.key = key; estimate.blocks = null; paint();
  const [file, start, end] = key.split("|");
  try {
    const r = await api(`/api/study/estimate?file=${encodeURIComponent(file)}&start=${start}&end=${end}`);
    if (estimate.key === key) { estimate.blocks = r.blocks; paint(); }
  } catch (e) { /* estimation indisponible : on n'affiche rien de faux */ }
}

function jobProgress(j, label) {
  const p = j.progress;
  const elapsed = Math.round((Date.now() - j.t0) / 1000);
  return `<div class="gen-progress">
      <div class="gen-progress-top"><strong><span class="spinner"></span>${esc(label)}</strong>
        <span>${j.message ? esc(j.message) + ", " : ""}${fmtSec(elapsed)}</span></div>
      <div class="progress ${p == null ? "indeterminate" : ""}"><div style="width:${p == null ? 35 : Math.max(4, Math.round(p * 100))}%"></div></div>
    </div>`;
}

const errorNote = (msg) => `<div class="note error">${icon("alert")}<div><strong>${esc(msg)}</strong></div></div>`;
const pageBtn = (file, p) => `<button class="pref" data-act="page" data-file="${esc(file)}" data-p="${p}" title="Voir la page ${p} du cours">${icon("book")} Page ${p}</button>`;

async function follow(jobId, onTick) {
  while (true) {
    const job = await api(`/api/jobs/${jobId}`).catch(() => ({ state: "error", message: "L'application ne répond plus. Relance-la puis réessaie." }));
    onTick(job);
    if (job.state !== "running") return job;
    await sleep(800);
  }
}

function studyHead(ic, title, text, actions = "") {
  return `<div class="study-head"><div class="study-icon">${icon(ic)}</div>
    <div style="flex:1;min-width:0"><h2>${title}</h2><p>${text}</p></div>${actions}</div>`;
}

// ---------- fiches de révision ----------
function savedSheets() { try { return JSON.parse(pref("sheets") || "[]"); } catch (e) { return []; } }
function storeSheets(list) { pref("sheets", JSON.stringify(list.slice(0, 30))); }

function renderSheets() {
  const sh = S.sheet;
  const col = $("#column");
  if (sh.result) { col.innerHTML = `<div id="banners"></div>${sheetDoc(sh.result)}`; renderBanners(); return; }
  const busy = !!sh.job, block = studyBlocker(), saved = savedSheets();
  col.innerHTML = `<div id="banners"></div>
    ${studyHead("sheet", "Fiches de révision", "Je résume l'essentiel d'un cours (notions, formules, pièges à éviter) en indiquant la page de chaque point.")}
    <div class="card">
      ${coursePicker(busy)}
      ${estimateBox()}
      <div class="card-actions">
        <button class="btn btn-primary" data-act="make-sheet" ${busy || block ? "disabled" : ""}>${icon("sparkle")} Créer la fiche</button>
        ${block && !busy ? `<span class="muted">${esc(block)}</span>` : ""}
      </div>
      ${busy ? jobProgress(sh.job, "Je rédige ta fiche…") : ""}
      ${sh.error ? errorNote(sh.error) : ""}
    </div>
    ${busy && sh.job.partial ? `<div class="preview-label">Aperçu, au fur et à mesure</div><article class="sheet-doc preview"><div class="sheet-body">${md(sh.job.partial, { source: sh.job.file, cites: false })}</div></article>` : ""}
    ${saved.length ? `<div class="saved-title">Mes fiches <span class="count-pill">${saved.length}</span></div>
      <div class="saved">${saved.map((s) => `
        <div class="saved-item">
          <button class="saved-open" data-act="sheet-open" data-id="${esc(s.id)}">
            <span class="tool-icon">${icon("sheet")}</span>
            <span class="saved-text"><strong>${esc(s.name)}</strong><span>${esc(cap(s.range))}, le ${fmtDate(s.date)}</span></span>
          </button>
          <button class="icon-btn" data-act="sheet-del" data-id="${esc(s.id)}" aria-label="Supprimer cette fiche" title="Supprimer cette fiche">${icon("trash")}</button>
        </div>`).join("")}</div>` : ""}`;
  renderBanners();
  updateEstimate();
}

function sheetDoc(r) {
  return `
    <div class="sheet-toolbar">
      <button class="btn btn-ghost btn-sm" data-act="sheet-back">${icon("left")} Mes fiches</button>
      <div class="row">
        ${cardsButton(r)}
        <button class="btn btn-ghost btn-sm" data-act="sheet-copy">${icon("copy")}<span class="hide-narrow">Copier</span></button>
        <button class="btn btn-primary btn-sm" data-act="print">${icon("printer")} Imprimer ou PDF</button>
      </div>
    </div>
    <article class="sheet-doc">
      <header class="sheet-title">
        <h1>${esc(r.name)}</h1>
        <div class="sheet-meta">Fiche de révision, ${esc(r.range)}, le ${fmtDate(r.date)}</div>
      </header>
      <div class="sheet-body">${md(r.markdown, { source: r.file, cites: false })}</div>
      <footer class="sheet-foot">Fiche créée à partir de ton cours. Clique sur un renvoi « p. 12 » pour voir la page d'origine.</footer>
    </article>`;
}

function cardsButton(r) {
  if (S.cardsJob && S.cardsJob.sheet === r.id) {
    return `<button class="btn btn-soft btn-sm" disabled><span class="spinner"></span> Cartes en préparation${S.cardsJob.message ? ` (${esc(S.cardsJob.message.toLowerCase())})` : ""}</button>`;
  }
  const n = allCards().filter((c) => c.deck === r.id).length;
  if (n) return `<button class="btn btn-soft btn-sm" data-act="cards-deck" data-deck="${esc(r.id)}">${icon("cards")} Réviser ces cartes (${n})</button>`;
  return `<button class="btn btn-soft btn-sm" data-act="make-cards" ${modeReady() && !S.cardsJob ? "" : "disabled"}>${icon("cards")} Créer des cartes mémoire</button>`;
}

async function makeSheet() {
  const c = currentCourse(), r = pageRange();
  let res;
  try {
    res = await post("/api/study/sheet", { file: c.file, start: r.full ? null : r.start, end: r.full ? null : r.end,
      mode: S.mode, model: currentModel() });
  } catch (e) { return toast(e.message); }
  S.sheet.error = null;
  S.sheet.job = { t0: Date.now(), progress: 0, message: "", partial: "", file: c.file };
  renderTopbar(); renderSheets();
  const job = await follow(res.job, (j) => {
    Object.assign(S.sheet.job, { progress: j.progress, message: j.message, partial: j.partial || S.sheet.job.partial });
    if (S.view === "sheets" && !S.sheet.result) renderSheets();
  });
  S.sheet.job = null;
  renderTopbar();
  if (job.state === "done") {
    const item = { id: Date.now().toString(36), file: c.file, name: c.name, range: r.label, markdown: job.result.markdown, date: Date.now() };
    storeSheets([item, ...savedSheets()]);
    const open = () => { S.sheet.result = item; setView("sheets"); };
    if (S.view === "sheets" && !S.sheet.result) { open(); toast(`${icon("check")} Ta fiche est prête.`, { html: true }); }
    else toast("Ta fiche de révision est prête.", { action: "Voir", onAction: open, duration: 10000 });
  } else {
    S.sheet.error = job.message || "La création de la fiche n'a pas abouti. Réessaie.";
    if (S.view === "sheets") renderSheets(); else toast(S.sheet.error);
  }
}

// ---------- cartes mémoire ----------
// Créées à partir d'une fiche. Révision espacée : une carte sue revient de plus en plus tard
// (1, 3, 7 puis 21 jours) ; une carte pas encore sue revient dans la séance, puis le lendemain.
const CARD_DAYS = [0, 0, 1, 3, 7, 21];
function allCards() { return loadJSON("cards", []); }
function storeCards(list) { saveJSON("cards", list); }
const dueCards = (list = allCards()) => list.filter((c) => c.due <= Date.now());

function decks() {
  const map = new Map();
  for (const c of allCards()) {
    if (!map.has(c.deck)) map.set(c.deck, { id: c.deck, name: c.deckName, range: c.deckRange, file: c.file, cards: [] });
    map.get(c.deck).cards.push(c);
  }
  return [...map.values()];
}

async function makeCards(sheet) {
  let res;
  try { res = await post("/api/study/cards", { markdown: sheet.markdown, mode: S.mode, model: currentModel() }); }
  catch (e) { return toast(e.message); }
  S.cardsJob = { sheet: sheet.id, t0: Date.now(), progress: 0, message: "" };
  if (S.view === "sheets") renderSheets();
  renderTopbar();
  const job = await follow(res.job, (j) => {
    Object.assign(S.cardsJob, { progress: j.progress, message: j.message });
    if (S.view === "sheets" && S.sheet.result && S.sheet.result.id === sheet.id) renderSheets();
  });
  S.cardsJob = null;
  renderTopbar();
  if (job.state === "done") {
    const now = Date.now();
    const made = job.result.cards.map((c, i) => ({
      id: `${sheet.id}-${now.toString(36)}-${i}`, deck: sheet.id, deckName: sheet.name, deckRange: sheet.range,
      file: sheet.file, front: c.front, back: c.back, page: c.page, box: 1, due: now,
    }));
    storeCards([...allCards().filter((c) => c.deck !== sheet.id), ...made]);
    toast(`${plural(made.length, "carte mémoire créée", "cartes mémoire créées")}.`, { action: "Réviser", duration: 10000,
      onAction: () => { setView("cards"); startCards(sheet.id); } });
  } else toast(job.message || "La création des cartes n'a pas abouti. Réessaie.", { duration: 8000 });
  if (S.view === "sheets") renderSheets();
}

// Séance : les cartes à revoir aujourd'hui (d'un paquet ou de tous) ; si rien n'est dû, tout le paquet.
function startCards(deckId = null) {
  let pool = allCards().filter((c) => !deckId || c.deck === deckId);
  const due = dueCards(pool);
  if (due.length) pool = due;
  if (!pool.length) return;
  pool.sort(() => Math.random() - 0.5);
  S.cardSession = { queue: pool.slice(0, 30).map((c) => c.id), index: 0, flipped: false, known: 0, total: Math.min(pool.length, 30), retried: [] };
  renderCards(); $("#scroll").scrollTop = 0;
}

function rateCard(knew) {
  const ss = S.cardSession;
  const id = ss.queue[ss.index];
  const list = allCards();
  const card = list.find((c) => c.id === id);
  const first = !ss.retried.includes(id);
  if (card) {
    if (knew) {
      if (first) { card.box = Math.min(card.box + 1, 5); card.due = Date.now() + CARD_DAYS[card.box] * DAY; ss.known++; }
    } else {
      card.box = 1; card.due = Date.now() + DAY;
      if (first) { ss.retried.push(id); ss.queue.push(id); }  // on la revoit en fin de séance
    }
    storeCards(list);
  }
  ss.index++; ss.flipped = false;
  renderCards();
}

function renderCards() {
  const col = $("#column");
  const ss = S.cardSession;
  if (ss) { col.innerHTML = `<div id="banners"></div>${ss.index < ss.queue.length ? cardView() : cardSummary()}`; renderBanners(); return; }
  const all = allCards(), due = dueCards(all), list = decks();
  const empty = `<div class="card cards-empty">
      <p>Les cartes mémoire se créent à partir d'une fiche de révision : ouvre une fiche, puis clique sur <strong>Créer des cartes mémoire</strong>.</p>
      <button class="btn btn-primary" data-act="view" data-view="sheets">${icon("sheet")} Aller à mes fiches</button>
    </div>`;
  col.innerHTML = `<div id="banners"></div>
    ${studyHead("cards", "Cartes mémoire", "Une question au recto, la réponse au verso. Celles que tu sais reviennent de plus en plus tard, les autres dès le lendemain.")}
    ${!all.length ? empty : due.length ? `<div class="review-card">
        <div class="review-count">${due.length}</div>
        <div class="review-text"><strong>${due.length > 1 ? "cartes à réviser" : "carte à réviser"} aujourd'hui</strong>
          <span>Environ ${Math.max(1, Math.round(due.length * 12 / 60))} min. Réponds dans ta tête, puis retourne la carte.</span></div>
        <button class="btn btn-primary" data-act="cards-start">${icon("cards")} Réviser</button>
      </div>` : `<div class="review-card calm"><div class="review-text"><strong>Rien à réviser aujourd'hui.</strong>
        <span>Tu peux quand même revoir un paquet ci-dessous.</span></div></div>`}
    ${list.length ? `<div class="saved-title">Mes paquets <span class="count-pill">${list.length}</span></div>
      <div class="saved">${list.map((d) => {
        const dueN = dueCards(d.cards).length, learnt = d.cards.filter((c) => c.box >= 4).length;
        return `<div class="saved-item">
          <button class="saved-open" data-act="cards-start" data-deck="${esc(d.id)}">
            <span class="tool-icon">${icon("cards")}</span>
            <span class="saved-text"><strong>${esc(d.name)}</strong>
              <span>${esc(cap(d.range || ""))}, ${plural(d.cards.length, "carte", "cartes")}, ${learnt} bien ${learnt > 1 ? "sues" : "sue"}${dueN ? `, ${dueN} à revoir` : ""}</span></span>
          </button>
          <button class="icon-btn" data-act="cards-del" data-deck="${esc(d.id)}" aria-label="Supprimer ce paquet" title="Supprimer ce paquet">${icon("trash")}</button>
        </div>`;
      }).join("")}</div>` : ""}`;
  renderBanners();
}

function cardView() {
  const ss = S.cardSession;
  const card = allCards().find((c) => c.id === ss.queue[ss.index]);
  if (!card) { ss.index++; return ss.index < ss.queue.length ? cardView() : cardSummary(); }
  const again = ss.retried.includes(card.id) && ss.queue.indexOf(card.id) < ss.index;
  return `
    <div class="flash-top">
      <span>Carte ${Math.min(ss.index + 1, ss.queue.length)} sur ${ss.queue.length}${again ? ", on la retente" : ""}</span>
      <button class="btn btn-ghost btn-sm" data-act="cards-stop">Terminer</button>
    </div>
    <div class="progress"><div style="width:${Math.round(ss.index / ss.queue.length * 100)}%"></div></div>
    <div class="flash ${ss.flipped ? "flipped" : ""}" data-act="cards-flip" role="button" tabindex="0"
         aria-label="${ss.flipped ? "Réponse affichée" : "Retourner la carte pour voir la réponse"}">
      <div class="flash-inner">
        <div class="flash-face flash-front"><p>${esc(card.front)}</p><span class="flash-from">${esc(card.deckName)}</span></div>
        <div class="flash-face flash-back"><p>${esc(card.back)}</p>
          ${card.page ? `<span class="flash-from">${pageBtn(card.file, card.page)}</span>` : ""}</div>
      </div>
    </div>
    <div class="flash-actions">${ss.flipped
      ? `<button class="btn btn-ghost btn-lg flash-no" data-act="cards-rate" data-knew="0">${icon("x")} Pas encore</button>
         <button class="btn btn-primary btn-lg" data-act="cards-rate" data-knew="1">${icon("check")} Je savais</button>`
      : `<button class="btn btn-primary btn-lg" data-act="cards-flip">Voir la réponse</button>`}</div>
    <p class="flash-keys">Clavier : Espace pour retourner, ← pas encore, → je savais.</p>`;
}

function cardSummary() {
  const ss = S.cardSession;
  const ratio = ss.total ? ss.known / ss.total : 1;
  const msg = ratio >= 0.8 ? "Très bien, tu les connais !" : ratio >= 0.5 ? "Bonne séance, ça rentre." : "C'est en les revoyant qu'on les retient.";
  return `<div class="exam-head">
      <div class="study-icon">${icon("cards")}</div>
      <div class="exam-title"><h2>Séance terminée</h2>
        <p class="remark">${msg}</p>
        <p>Tu savais ${plural(ss.known, "carte", "cartes")} sur ${ss.total} du premier coup.
        ${ss.retried.length ? `${plural(ss.retried.length, "carte reviendra", "cartes reviendront")} demain.` : "Elles reviendront dans quelques jours."}</p>
        <div class="row"><button class="btn btn-primary" data-act="cards-stop">${icon("left")} Retour aux paquets</button></div>
      </div>
      ${gradeMark(`${ss.known}`, ss.total)}
    </div>`;
}

// ---------- entraînement : QCM et devoirs ----------
// Sauvegarde : l'examen en cours survit à la fermeture de l'application ; les résultats
// forment un historique ; les questions de QCM ratées reviennent en « Revoir mes erreurs ».
const loadJSON = (k, fallback) => { try { return JSON.parse(pref(k) || "") ?? fallback; } catch (e) { return fallback; } };
const saveJSON = (k, v) => pref(k, JSON.stringify(v));
const DAY = 86400000;
const REVIEW_DAYS = [0, 0, 1, 3, 7];   // jours avant la prochaine révision quand une question monte en boîte 2, 3 ou 4

function saveExam() {
  const ex = S.exam;
  if (!ex.data) return pref("currentExam", "");
  saveJSON("currentExam", { data: { ...ex.data, loading: false }, answers: ex.answers, submitted: ex.submitted, grade: ex.grade });
}
function restoreExam() {
  const saved = loadJSON("currentExam", null);
  if (saved && saved.data && saved.data.questions && saved.data.questions.length) Object.assign(S.exam, saved);
}

function history() { return loadJSON("examHistory", []); }
function addHistory(entry) { saveJSON("examHistory", [entry, ...history()].slice(0, 60)); }

function reviewItems() { return loadJSON("reviewItems", []); }
function dueItems() { const now = Date.now(); return reviewItems().filter((it) => it.due <= now); }
const itemId = (file, q) => `${file}|${q.question}`;

// Après un QCM : une question ratée entre (ou revient) dans la boîte 1 ; une question
// déjà à revoir et réussie monte d'une boîte et reviendra plus tard ; après la boîte 4, elle est acquise.
function updateReview(d, answers) {
  const items = reviewItems();
  const now = Date.now();
  let mastered = 0, added = 0;
  d.questions.forEach((q, i) => {
    const file = q.file || d.file;
    const id = itemId(file, q);
    const k = items.findIndex((it) => it.id === id);
    const right = answers[i] === q.answer;
    if (!right) {
      const item = { id, file, name: q.name || d.name, question: q.question, choices: q.choices, answer: q.answer,
                     explanation: q.explanation, page: q.page, box: 1, due: d.review ? now + DAY : now };
      if (k >= 0) items[k] = item; else { items.push(item); added++; }
    } else if (k >= 0) {
      const box = items[k].box + 1;
      if (box > 4) { items.splice(k, 1); mastered++; }
      else Object.assign(items[k], { box, due: now + REVIEW_DAYS[box] * DAY });
    }
  });
  saveJSON("reviewItems", items);
  return { mastered, added };
}

function startReview() {
  const due = dueItems().sort(() => Math.random() - 0.5).slice(0, 20);
  if (!due.length) return;
  const questions = due.map((it) => {
    const q = { question: it.question, choices: [...it.choices], answer: it.answer, explanation: it.explanation,
                page: it.page, file: it.file, name: it.name };
    shuffleChoices(q);
    return q;
  });
  const data = { kind: "qcm", review: true, name: "Mes erreurs à revoir", file: due[0].file, range: "", questions };
  Object.assign(S.exam, { data, answers: [], submitted: false, grade: null, gradeJob: null, error: null });
  saveExam(); renderTrain(); $("#scroll").scrollTop = 0;
}

function renderTrain() {
  const ex = S.exam;
  let html = `<div id="banners"></div>`;
  if (!ex.data) html += trainSetup();
  else html += ex.data.kind === "devoir" ? homeworkView() : qcmView();
  $("#column").innerHTML = html;
  renderBanners();
  if (!ex.data) updateEstimate();
}

// Redessine l'examen sans faire perdre la saisie en cours (questions qui arrivent pendant qu'on écrit).
function renderTrainKeepFocus() {
  const a = document.activeElement, id = a && a.id;
  const sel = id && a.selectionStart != null ? [a.selectionStart, a.selectionEnd] : null;
  const top = $("#scroll").scrollTop;
  renderTrain();
  $("#scroll").scrollTop = top;
  const el = id && document.getElementById(id);
  if (el) { el.focus({ preventScroll: true }); if (sel) el.setSelectionRange(...sel); }
}

function reviewCard() {
  const all = reviewItems(), due = dueItems();
  if (!all.length) return "";
  if (due.length) {
    return `<div class="review-card">
        <div class="review-count">${due.length}</div>
        <div class="review-text"><strong>${due.length > 1 ? "questions ratées à revoir" : "question ratée à revoir"} aujourd'hui</strong>
          <span>Réussis-les plusieurs fois, à quelques jours d'écart, pour les retenir pour de bon. C'est instantané.</span></div>
        <button class="btn btn-primary" data-act="review">${icon("refresh")} Revoir mes erreurs</button>
      </div>`;
  }
  const next = Math.min(...all.map((it) => it.due));
  const days = Math.max(1, Math.round((next - Date.now()) / DAY));
  return `<div class="review-card calm">
      <div class="review-text"><strong>Rien à revoir aujourd'hui.</strong>
        <span>${plural(all.length, "question", "questions")} en cours de mémorisation ; prochaine révision ${days === 1 ? "demain" : `dans ${days} jours`}.</span></div>
    </div>`;
}

function historyList() {
  const h = history();
  if (!h.length) return "";
  return `<div class="saved-title">Mes résultats <span class="count-pill">${h.length}</span></div>
    <div class="results">${h.slice(0, 15).map((e) => `
      <button class="result" data-act="history-open" data-id="${esc(e.id)}">
        <span class="result-text"><strong>${esc(e.name)}</strong>
          <span>${e.kind === "devoir" ? "Devoir" : "QCM"} de ${plural(e.data.questions.length, "question", "questions")}, ${esc(e.data.range)}, le ${fmtDate(e.date)}</span></span>
        <span class="result-grade">${fmtNum(e.grade20)}<small>/20</small></span>
      </button>`).join("")}</div>`;
}

function trainSetup() {
  const ex = S.exam, f = S.form, busy = !!ex.job, block = studyBlocker();
  const homework = f.kind === "devoir";
  const counts = homework ? [2, 3, 4, 5] : [5, 10, 15, 20];
  if (!counts.includes(f.count)) f.count = homework ? 3 : 10;
  return `
    ${studyHead("target", "Entraînement", "Un examen blanc créé à partir de ton cours, puis corrigé, avec la page où revoir chaque réponse.")}
    ${reviewCard()}
    <div class="card">
      ${coursePicker(busy)}
      <div class="form-grid">
        <div class="fld fld-wide"><span>Type d'examen</span>${seg("kind", [["qcm", "QCM"], ["devoir", "Devoir rédigé"]], busy)}</div>
      </div>
      <div class="form-grid two">
        <div class="fld"><span>Nombre de questions</span>${seg("count", counts.map((n) => [n, n]), busy)}</div>
        <div class="fld"><span>Niveau</span>${seg("difficulty", [["facile", "Facile"], ["moyen", "Moyen"], ["difficile", "Difficile"]], busy)}</div>
      </div>
      <p class="card-text">${homework
        ? "Questions ouvertes avec barème : tu rédiges tes réponses, puis je corrige ta copie et je la note sur 20."
        : "Quatre propositions par question, une seule bonne réponse. Correction et explications à la fin."}</p>
      ${estimateBox()}
      <div class="card-actions">
        <button class="btn btn-primary" data-act="make-exam" ${busy || block ? "disabled" : ""}>${icon("sparkle")} Créer l'examen</button>
        ${block && !busy ? `<span class="muted">${esc(block)}</span>` : ""}
      </div>
      ${busy ? jobProgress(ex.job, "Je prépare tes questions…") : ""}
      ${ex.error ? errorNote(ex.error) : ""}
    </div>
    ${historyList()}`;
}

// En-tête d'examen ; une fois corrigé, la note entourée au stylo rouge et la remarque du correcteur.
function examHead(d, subtitle, result = null) {
  const kind = d.kind === "devoir" ? "edit" : d.review ? "refresh" : "target";
  const newBtn = `<button class="btn btn-ghost btn-sm" data-act="exam-new">${icon(d.review ? "left" : "plus")} ${d.review ? "Retour" : "Nouvel examen"}</button>`;
  return `<div class="exam-head">
      <div class="study-icon">${icon(kind)}</div>
      <div class="exam-title">
        <h2>${esc(d.name)}</h2>
        <p>${subtitle}</p>
        ${result ? `
          <p class="remark">${result.remark}</p>
          <div class="score-line"><span>${result.line}</span>
            ${result.again ? `<button class="btn btn-ghost btn-sm" data-act="exam-again">${icon("refresh")} ${result.again}</button>` : ""}${newBtn}</div>`
        : `<div class="row">${newBtn}</div>`}
      </div>
      ${result ? gradeMark(fmtNum(result.grade)) : ""}
    </div>`;
}

function remark(ratio) {
  return ratio >= 0.8 ? "Excellent travail !"
    : ratio >= 0.6 ? "Bien, quelques points à revoir."
    : ratio >= 0.4 ? "Des bases, à consolider."
    : "À retravailler : relis les pages indiquées.";
}
const on20 = (part, whole) => Math.round(part / whole * 40) / 2;

// Questions encore en préparation : l'élève répond déjà aux premières.
function moreComing(d) {
  if (!d.loading) return "";
  const j = S.exam.job;
  const left = Math.max(0, (d.expected || 0) - d.questions.length);
  return `<div class="more-coming"><span class="spinner"></span>
      <span>${left ? `Encore ${plural(left, "question", "questions")} en préparation` : "Dernières vérifications"}${j && j.message ? ` (${esc(j.message.toLowerCase())})` : ""}.
      Tu peux commencer à répondre.</span></div>`;
}

function qcmView() {
  const ex = S.exam, d = ex.data, done = ex.submitted, n = d.questions.length;
  const answered = ex.answers.filter((a) => a != null).length;
  const score = d.questions.filter((q, i) => ex.answers[i] === q.answer).length;
  const result = done && { grade: on20(score, n), remark: remark(score / n), again: d.review ? "" : "Refaire ce QCM",
    line: `${plural(score, "bonne réponse", "bonnes réponses")} sur ${n}.${d.reviewNote ? " " + d.reviewNote : ""}` };
  const subtitle = d.review ? `${plural(n, "question ratée", "questions ratées")} à retenter, tirées de tes QCM.`
    : `QCM de ${plural(d.loading ? d.expected : n, "question", "questions")}, niveau ${esc(d.difficulty || "moyen")}, ${esc(d.range)}`;
  let html = examHead(d, subtitle, result);
  html += d.questions.map((q, i) => {
    const a = ex.answers[i];
    return `<section class="q">
        <div class="q-head"><span class="q-n">${i + 1}</span><div class="q-text">${esc(q.question)}
          ${d.review ? `<div class="q-source">${esc(q.name)}</div>` : ""}</div></div>
        <div class="q-choices">${q.choices.map((c, j) => {
          const cls = done ? (j === q.answer ? "right" : j === a ? "wrong" : "") : "";
          const mark = done && j === q.answer ? icon("check") : done && j === a ? icon("x") : "";
          return `<button class="q-choice ${cls}" data-act="qcm-pick" data-q="${i}" data-c="${j}" aria-pressed="${a === j}" ${done ? "disabled" : ""}>
              <span class="q-letter">${"ABCD"[j]}</span><span class="q-label">${esc(c)}</span>${mark}</button>`;
        }).join("")}</div>
        ${done ? `<div class="q-expl">${a == null ? "<strong>Pas de réponse.</strong> " : ""}${esc(q.explanation)} ${pageBtn(q.file || d.file, q.page)}</div>` : ""}
      </section>`;
  }).join("");
  html += moreComing(d);
  if (!done) {
    html += `<div class="submit-bar"><span id="answered">${answered}/${n} réponses</span>
      <button class="btn btn-primary btn-lg" data-act="qcm-submit" ${d.loading ? "disabled" : ""}>${icon("check")} ${d.loading ? "Valider (quand tout est prêt)" : "Valider mes réponses"}</button></div>`;
  }
  return html;
}

function homeworkView() {
  const ex = S.exam, d = ex.data, g = ex.grade, grading = !!ex.gradeJob, n = d.questions.length;
  const total = d.questions.reduce((s, q) => s + q.points, 0);
  const answered = d.questions.filter((_, i) => (ex.answers[i] || "").trim()).length;
  const result = g && { grade: g.on20, remark: remark(g.total / g.max), again: "Refaire ce devoir",
    line: `${fmtNum(g.total)} points sur ${g.max}.` };
  const subtitle = d.loading ? `Devoir de ${plural(d.expected, "question", "questions")}, ${esc(d.range)}`
    : `Devoir de ${plural(n, "question", "questions")} sur ${total} points, ${esc(d.range)}`;
  let html = examHead(d, subtitle, result);
  html += d.questions.map((q, i) => {
    const r = g && g.items[i];
    return `<section class="q">
        <div class="q-head"><span class="q-n">${i + 1}</span><div class="q-text">${esc(q.question)}</div>
          ${r ? "" : `<span class="pts">${plural(q.points, "point", "points")}</span>`}</div>
        <div class="copy ${r ? "graded" : ""}">
          <div>
            <label class="sr-only" for="ans-${i}">Ta réponse à la question ${i + 1}</label>
            <textarea class="answer-box" id="ans-${i}" data-ans="${i}" rows="5" placeholder="Rédige ta réponse ici…" ${g || grading ? "readonly" : ""}>${esc(ex.answers[i] || "")}</textarea>
            ${r && r.missing.length ? `<div class="missing"><strong>Ce qu'il manquait :</strong><ul>${r.missing.map((m) => `<li>${esc(m)}</li>`).join("")}</ul></div>` : ""}
            ${r ? `<details class="corrige"><summary>Voir le corrigé</summary><p>${esc(q.expected)}</p>${pageBtn(d.file, q.page)}</details>` : ""}
          </div>
          ${r ? `<aside class="margin-note"><span class="hand-score">${fmtNum(r.score)}/${r.max}</span>${esc(r.feedback)}</aside>` : ""}
        </div>
      </section>`;
  }).join("");
  html += moreComing(d);
  if (!g) {
    html += grading ? jobProgress(ex.gradeJob, "Je corrige ta copie…")
      : `<div class="submit-bar"><span id="answered">${answered}/${n} réponses rédigées</span>
          <button class="btn btn-primary btn-lg" data-act="hw-submit" ${modeReady() && !d.loading ? "" : "disabled"}>${icon("check")} ${d.loading ? "Rendre (quand tout est prêt)" : "Rendre ma copie"}</button></div>`;
  }
  if (ex.error) html += errorNote(ex.error);
  return html;
}

async function makeExam() {
  const c = currentCourse(), r = pageRange(), f = S.form;
  let res;
  try {
    res = await post("/api/study/exam", { file: c.file, start: r.full ? null : r.start, end: r.full ? null : r.end,
      kind: f.kind, count: f.count, difficulty: f.difficulty, mode: S.mode, model: currentModel() });
  } catch (e) { return toast(e.message); }
  S.exam.error = null;
  S.exam.job = { t0: Date.now(), progress: 0, message: "" };
  renderTopbar(); renderTrain();
  // L'examen s'ouvre dès les premières questions ; les suivantes s'ajoutent au fur et à mesure.
  const data = { kind: f.kind, file: c.file, name: c.name, range: r.label, difficulty: f.difficulty,
                 questions: [], loading: true, expected: f.count };
  const attach = () => {
    Object.assign(S.exam, { data, answers: [], submitted: false, grade: null, gradeJob: null, error: null });
    saveExam();
  };
  let announced = false;
  const job = await follow(res.job, (j) => {
    Object.assign(S.exam.job, { progress: j.progress, message: j.message });
    const qs = j.questions || [];
    if (qs.length > data.questions.length) {
      data.questions = qs;
      if (!S.exam.data) attach();
      if (S.exam.data === data) {
        saveExam();
        if (S.view === "train") renderTrainKeepFocus();
        else if (!announced) {
          announced = true;
          toast("Les premières questions de ton examen sont prêtes.", { action: "Commencer", onAction: () => setView("train"), duration: 10000 });
        }
      } else if (!announced) {
        announced = true;  // l'élève regarde un autre examen : on ne le remplace pas sans son accord
        toast("Les premières questions de ton examen sont prêtes.", { action: "Commencer", onAction: () => { attach(); setView("train"); }, duration: 10000 });
      }
    } else if (S.view === "train" && !S.exam.data) renderTrain();
  });
  S.exam.job = null;
  data.loading = false;
  if (job.state === "done") data.questions = job.result.questions;
  else if (data.questions.length) toast(`Je n'ai pu préparer que ${plural(data.questions.length, "question", "questions")} : ${job.message || "le modèle a cessé de répondre."}`, { duration: 9000 });
  else S.exam.error = job.message || "La création de l'examen n'a pas abouti. Réessaie.";
  if (S.exam.data === data) saveExam();
  renderTopbar();
  if (S.view === "train") renderTrainKeepFocus();
}

async function gradeHomework() {
  const ex = S.exam, d = ex.data;
  let res;
  try {
    res = await post("/api/study/grade", { file: d.file, questions: d.questions,
      answers: d.questions.map((_, i) => ex.answers[i] || ""), mode: S.mode, model: currentModel() });
  } catch (e) { return toast(e.message); }
  ex.error = null;
  ex.gradeJob = { t0: Date.now(), progress: 0, message: "" };
  renderTopbar(); renderTrain();
  const job = await follow(res.job, (j) => {
    if (S.exam.data !== d) return;
    Object.assign(ex.gradeJob, { progress: j.progress, message: j.message });
    if (S.view === "train") renderTrain();
  });
  if (S.exam.data !== d) return;  // l'élève est passé à un autre examen entre-temps
  ex.gradeJob = null;
  if (job.state === "done") {
    ex.grade = job.result;
    addHistory({ id: Date.now().toString(36), date: Date.now(), kind: "devoir", name: d.name, grade20: ex.grade.on20,
                 data: d, answers: [...ex.answers], grade: ex.grade });
    saveExam();
  } else ex.error = job.message || "La correction n'a pas abouti. Réessaie.";
  renderTopbar();
  if (S.view === "train") { renderTrain(); if (ex.grade) $("#scroll").scrollTop = 0; }
  else if (ex.grade) toast("Ta copie est corrigée.", { action: "Voir ma note", onAction: () => setView("train"), duration: 10000 });
}

function submitQcm() {
  const ex = S.exam, d = ex.data;
  ex.submitted = true;
  const n = d.questions.length, score = d.questions.filter((q, i) => ex.answers[i] === q.answer).length;
  const { mastered, added } = updateReview(d, ex.answers);
  if (d.review) d.reviewNote = mastered ? `${plural(mastered, "question acquise", "questions acquises")} pour de bon.` : "";
  else {
    d.reviewNote = added ? `${plural(added, "question ratée reviendra", "questions ratées reviendront")} dans « Revoir mes erreurs ».` : "";
    addHistory({ id: Date.now().toString(36), date: Date.now(), kind: "qcm", name: d.name, grade20: on20(score, n),
                 data: d, answers: [...ex.answers] });
  }
  saveExam();
  renderTrain(); $("#scroll").scrollTop = 0;
}

// ---------- visionneuse de page ----------
// Visionneuse : toutes les pages d'un cours en miniatures, ou une page en grand.
// openViewer({source, name, page, n}) ouvre une page précise (source citée) ;
// openCourse(fichier) ouvre l'aperçu complet du cours.
function openCourse(file) {
  const c = S.status.courses.find((x) => x.file === file);
  if (c) openViewer({ source: c.file, name: c.name, page: null });
}

function openViewer(src) {
  const course = S.status.courses.find((c) => c.file === src.source);
  const max = course ? course.pages : src.page || 1;
  const url = (p, size) => `/api/page?source=${encodeURIComponent(src.source)}&page=${p}${size ? `&size=${size}` : ""}`;
  let page = src.page === null ? null : Math.min(Math.max(1, src.page), max);  // null : vue d'ensemble du cours
  let gridScroll = 0;

  const draw = () => {
    const grid = page === null;
    const prevScroll = $(".viewer-body") && grid ? gridScroll : 0;
    $("#layer").innerHTML = `
      <div class="viewer-backdrop" data-v="close"></div>
      <aside class="viewer" role="dialog" aria-label="Aperçu du cours ${esc(src.name)}">
        <div class="viewer-head">
          ${grid ? `<div class="viewer-doc">${icon("book")}</div>`
                 : `<button class="btn btn-ghost btn-sm" data-v="grid" title="Voir toutes les pages">${icon("grid")} Toutes les pages</button>`}
          <div class="viewer-title"><strong>${esc(src.name)}</strong>
            <span>${grid ? plural(max, "page", "pages") + ". Clique sur une page pour l'agrandir." : `Page ${page} sur ${max}`}</span></div>
          ${grid ? "" : `
          <div class="viewer-nav">
            ${page === src.page && src.n ? `<span class="cite" title="Source ${src.n} de la réponse">${src.n}</span>` : ""}
            <button class="icon-btn" data-v="prev" aria-label="Page précédente" ${page <= 1 ? "disabled" : ""}>${icon("left")}</button>
            <button class="icon-btn" data-v="next" aria-label="Page suivante" ${page >= max ? "disabled" : ""}>${icon("right")}</button>
          </div>`}
          <button class="icon-btn" data-v="close" aria-label="Fermer">${icon("x")}</button>
        </div>
        ${grid ? `
        <div class="viewer-body viewer-grid">
          ${Array.from({ length: max }, (_, i) => i + 1).map((p) => `
            <button class="page-thumb" data-v="open" data-p="${p}" aria-label="Agrandir la page ${p}">
              <img loading="lazy" alt="" src="${url(p, "thumb")}"><span>${p}</span>
            </button>`).join("")}
        </div>` : `
        <div class="viewer-body"><img class="page-large" alt="Page ${page} du cours ${esc(src.name)}" src="${url(page)}"></div>`}
      </aside>`;
    const body = $(".viewer-body");
    if (grid && body) body.scrollTop = prevScroll;
  };

  const layer = $("#layer");
  layer.onclick = (e) => {
    const t = e.target.closest("[data-v]");
    if (!t) return;
    const v = t.dataset.v;
    if (v === "close") return closeLayer();
    if (v === "grid") { page = null; return draw(); }
    if (v === "open") { gridScroll = $(".viewer-body").scrollTop; page = Number(t.dataset.p); return draw(); }
    if (v === "prev" && page > 1) { page--; draw(); }
    if (v === "next" && page < max) { page++; draw(); }
  };
  S.viewerKeys = (e) => {
    if (page === null) return;
    if (e.key === "ArrowLeft" && page > 1) { page--; draw(); }
    if (e.key === "ArrowRight" && page < max) { page++; draw(); }
  };
  draw();
}
function closeLayer() { $("#layer").innerHTML = ""; $("#layer").onclick = null; S.viewerKeys = null; }

// ---------- réglages ----------
function openSettings() {
  const st = S.status;
  const p = st.private, o = st.online;
  const theme = pref("theme") || "auto";
  const privateChoices = Object.keys(PRIVATE_LABELS).map((m) => {
    const installed = p.models.includes(m);
    const [name, desc] = PRIVATE_LABELS[m];
    return `<label class="choice"><input type="radio" name="pmodel" value="${m}" ${installed ? "" : "disabled"} ${installed && m === privateModel() ? "checked" : ""}>
      <span class="choice-text"><strong>${name}</strong><span>${desc}</span></span>
      ${installed ? `<span class="tag ok">Installée</span>` : p.state === "ready" || p.state === "no_model"
        ? `<button type="button" class="btn btn-soft btn-sm" data-act="install" data-model="${m}">Installer</button>` : `<span class="tag">Non installée</span>`}
    </label>`;
  }).join("");
  const onlineChoices = o.models.map((m) => {
    const [name, desc] = ONLINE_LABELS[m] || [m, ""];
    return `<label class="choice"><input type="radio" name="omodel" value="${m}" ${m === onlineModel() ? "checked" : ""}>
      <span class="choice-text"><strong>${name}</strong><span>${desc}</span></span></label>`;
  }).join("");

  $("#layer").innerHTML = `
    <div class="modal-backdrop" data-act="close-modal">
      <div class="modal" role="dialog" aria-modal="true" aria-labelledby="settings-title">
        <div class="modal-head"><h2 id="settings-title">Réglages</h2>
          <button class="icon-btn" data-act="close-modal" aria-label="Fermer">${icon("x")}</button></div>
        <div class="modal-body">
          <section class="field">
            <h3>${icon("zap")} Mode en ligne</h3>
            ${o.has_key ? `
              <p>Ta clé d'accès est enregistrée. Choisis la version de l'assistant :</p>
              <div class="choices">${onlineChoices}</div>
              <div class="row" style="margin-top:12px"><button class="btn btn-ghost btn-sm" data-act="forget-key">Retirer ma clé</button></div>` : `
              <p>Le mode en ligne utilise Claude, le service d'Anthropic. Il faut une <strong>clé d'accès</strong> :
              crée un compte sur <a href="https://console.anthropic.com/settings/keys" target="_blank" rel="noopener">console.anthropic.com</a>,
              ajoute un peu de crédit, puis copie ta clé ici.</p>
              <form id="key-form">
                <div class="row"><input class="input" style="flex:1" id="key-input" type="password" placeholder="sk-ant-…" autocomplete="off">
                <button class="btn btn-primary" type="submit">Enregistrer</button></div>
                <label class="check"><input type="checkbox" id="key-remember" checked> Se souvenir de la clé sur cet ordinateur</label>
                <div class="form-error" id="key-error" hidden></div>
              </form>`}
          </section>
          <section class="field">
            <h3>${icon("lock")} Mode privé</h3>
            <p>Fonctionne sans Internet, directement sur ton ordinateur.</p>
            <div class="choices">${privateChoices}</div>
          </section>
          <section class="field">
            <h3>${icon("book")} Passages lus avant de répondre</h3>
            <p>Plus de passages donne des réponses plus complètes, mais un peu plus lentes.</p>
            <input class="range" type="range" min="2" max="6" step="1" id="k-input" value="${S.k}">
            <div class="range-labels"><span>2, rapide</span><span id="k-value">${S.k}</span><span>6, complet</span></div>
          </section>
          <section class="field">
            <h3>Apparence</h3>
            <div class="segmented" style="grid-template-columns:repeat(3,1fr)">
              ${[["auto", "Automatique"], ["light", "Clair"], ["dark", "Sombre"]].map(([v, l]) =>
                `<button data-act="theme" data-theme="${v}" aria-pressed="${theme === v}">${l}</button>`).join("")}
            </div>
          </section>
        </div>
      </div>
    </div>`;

  const layer = $("#layer");
  layer.querySelectorAll("input[name=pmodel]").forEach((r) => (r.onchange = () => { S.privateModel = r.value; pref("privateModel", r.value); }));
  layer.querySelectorAll("input[name=omodel]").forEach((r) => (r.onchange = () => { S.onlineModel = r.value; pref("onlineModel", r.value); }));
  const k = $("#k-input");
  k.oninput = () => { S.k = Number(k.value); pref("k", k.value); $("#k-value").textContent = k.value; };
  const form = $("#key-form");
  if (form) {
    $("#key-input").focus();
    form.onsubmit = async (e) => {
      e.preventDefault();
      const err = $("#key-error");
      try {
        await post("/api/online/key", { key: $("#key-input").value, remember: $("#key-remember").checked });
        S.mode = "online"; pref("mode", "online");
        await refresh();
        openSettings();
        toast(`${icon("check")} Clé enregistrée : le mode en ligne est prêt.`, { html: true });
      } catch (ex) { err.textContent = ex.message; err.hidden = false; }
    };
  }
}

// ---------- notifications ----------
function toast(message, { action, onAction, duration = 4500, html = false } = {}) {
  const el = document.createElement("div");
  el.className = "toast";
  el.innerHTML = `<span>${html ? message : esc(message)}</span>`;
  if (action) {
    const b = document.createElement("button");
    b.className = "btn btn-sm";
    b.innerHTML = `${action}`;
    b.onclick = () => { el.remove(); onAction(); };
    el.appendChild(b);
  }
  $("#toasts").appendChild(el);
  setTimeout(() => el.remove(), duration);
}

// ---------- événements ----------
document.addEventListener("click", async (e) => {
  const t = e.target.closest("[data-act]");
  if (!t) return;
  const act = t.dataset.act;
  const lastBot = () => S.messages.filter((m) => m.role === "assistant").find((m) => m.el && m.el.contains(t));
  switch (act) {
    case "pick": $("#file-input").click(); break;
    case "open-course": openCourse(t.dataset.file); break;
    case "ask-del": S.confirmDelete = t.dataset.file; renderSidebar(); break;
    case "cancel-del": S.confirmDelete = null; renderSidebar(); break;
    case "confirm-del": removeCourse(t.dataset.file); break;
    case "mode":
      S.mode = t.dataset.mode; pref("mode", S.mode);
      renderSidebar(); renderTopbar(); renderComposer();
      if (S.view !== "ask" || !S.messages.length) renderMain(); else renderBanners();
      break;
    case "settings": openSettings(); break;
    case "close-modal": if (e.target === t || t.classList.contains("icon-btn")) { closeLayer(); refresh(); } break;
    case "theme": {
      const v = t.dataset.theme;
      pref("theme", v);
      if (v === "auto") delete document.documentElement.dataset.theme; else document.documentElement.dataset.theme = v;
      t.parentElement.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", b === t));
      break;
    }
    case "forget-key":
      await api("/api/online/key", { method: "DELETE" });
      await refresh(); openSettings(); toast("Ta clé a été retirée de cet ordinateur.");
      break;
    case "new-chat": S.messages = []; renderTopbar(); renderMain(); renderComposer(); $("#question").focus(); break;
    case "view": S.sideOpen = false; $("#app").classList.remove("side-open"); setView(t.dataset.view); break;
    case "set": {
      const k = t.dataset.k;
      S.form[k] = k === "count" ? Number(t.dataset.v) : t.dataset.v;
      renderMain();
      break;
    }
    case "page": {
      const c = S.status.courses.find((x) => x.file === t.dataset.file);
      if (!c) { toast("Ce cours a été retiré : sa page n'est plus disponible."); break; }
      openViewer({ source: c.file, name: c.name, page: Number(t.dataset.p) });
      break;
    }
    case "make-sheet": makeSheet(); break;
    case "sheet-open": {
      const s = savedSheets().find((x) => x.id === t.dataset.id);
      if (s) { S.sheet.result = s; renderSheets(); $("#scroll").scrollTop = 0; }
      break;
    }
    case "sheet-del": {
      const list = savedSheets();
      const i = list.findIndex((x) => x.id === t.dataset.id);
      if (i < 0) break;
      const [removed] = list.splice(i, 1);
      storeSheets(list); renderSheets();
      toast("Fiche supprimée.", { action: "Annuler", duration: 8000, onAction: () => {
        const now = savedSheets(); now.splice(Math.min(i, now.length), 0, removed); storeSheets(now);
        if (S.view === "sheets" && !S.sheet.result) renderSheets();
      } });
      break;
    }
    case "sheet-back": S.sheet.result = null; renderSheets(); $("#scroll").scrollTop = 0; break;
    case "sheet-copy":
      try { await navigator.clipboard.writeText(S.sheet.result.markdown); toast("Fiche copiée."); }
      catch (ex) { toast("La copie n'a pas fonctionné."); }
      break;
    case "print": window.print(); break;
    case "make-exam": makeExam(); break;
    case "make-cards": if (S.sheet.result) makeCards(S.sheet.result); break;
    case "cards-deck": setView("cards"); startCards(t.dataset.deck); break;
    case "cards-start": startCards(t.dataset.deck || null); break;
    case "cards-flip": if (S.cardSession && !S.cardSession.flipped) { S.cardSession.flipped = true; renderCards(); } break;
    case "cards-rate": rateCard(t.dataset.knew === "1"); break;
    case "cards-stop": S.cardSession = null; renderCards(); $("#scroll").scrollTop = 0; break;
    case "cards-del": {
      const before = allCards();
      const gone = before.filter((c) => c.deck === t.dataset.deck);
      storeCards(before.filter((c) => c.deck !== t.dataset.deck));
      renderCards();
      toast("Paquet supprimé.", { action: "Annuler", duration: 8000, onAction: () => {
        storeCards([...allCards(), ...gone]); if (S.view === "cards") renderCards();
      } });
      break;
    }
    case "qcm-pick": {
      if (S.exam.submitted) break;
      S.exam.answers[Number(t.dataset.q)] = Number(t.dataset.c);
      t.parentElement.querySelectorAll(".q-choice").forEach((b) => b.setAttribute("aria-pressed", b === t));
      saveExam();
      const n = S.exam.data.questions.length;
      $("#answered").textContent = `${S.exam.answers.filter((a) => a != null).length}/${n} réponses`;
      break;
    }
    case "qcm-submit": submitQcm(); break;
    case "review": startReview(); break;
    case "full-course": S.form.start = 1; S.form.end = currentCourse().pages; renderMain(); break;
    case "history-open": {
      const e = history().find((x) => x.id === t.dataset.id);
      if (!e) break;
      Object.assign(S.exam, { data: e.data, answers: [...e.answers], submitted: e.kind === "qcm", grade: e.grade || null, gradeJob: null, error: null });
      saveExam(); renderTrain(); $("#scroll").scrollTop = 0;
      break;
    }
    case "hw-submit": gradeHomework(); break;
    case "exam-again":
      Object.assign(S.exam, { answers: [], submitted: false, grade: null, error: null });
      if (S.exam.data.kind === "qcm") S.exam.data = { ...S.exam.data, questions: S.exam.data.questions.map((q) => { const c = { ...q }; shuffleChoices(c); return c; }) };
      saveExam(); renderTrain(); $("#scroll").scrollTop = 0;
      break;
    case "exam-new": {
      const previous = { ...S.exam };
      const started = previous.answers.some((a) => a != null && a !== "") && !previous.submitted && !previous.grade;
      Object.assign(S.exam, { data: null, answers: [], submitted: false, grade: null, gradeJob: null, error: null });
      saveExam(); renderTopbar(); renderTrain(); $("#scroll").scrollTop = 0;
      if (started) toast("Examen en cours abandonné.", { action: "Annuler", duration: 8000, onAction: () => {
        if (!S.exam.data) { Object.assign(S.exam, previous); saveExam(); setView("train"); }
      } });
      break;
    }
    case "example": ask(t.dataset.q); break;
    case "reindex": try { const r = await post("/api/reindex"); watchIndexing(r.job, "Tes cours sont à jour."); } catch (ex) { toast(ex.message); } break;
    case "recheck": await refresh(); if (S.status.private.state === "not_installed") toast("Je ne trouve pas encore Ollama. Une fois installé, il faut parfois le lancer une première fois."); break;
    case "start-private": startPrivate(); break;
    case "install": closeLayer(); installPrivate(t.dataset.model); break;
    case "cite": case "source": {
      const m = lastBot();
      const src = m && m.sources.find((s) => String(s.n) === t.dataset.n);
      if (src) openViewer(src);
      break;
    }
    case "copy": {
      const m = lastBot();
      if (m) { try { await navigator.clipboard.writeText(m.text); toast("Réponse copiée."); } catch (ex) { toast("La copie n'a pas fonctionné."); } }
      break;
    }
    case "retry": {
      const m = lastBot();
      if (!m) break;
      const i = S.messages.indexOf(m);
      S.messages.splice(i - 1, 2);
      renderThread();
      ask(m.question);
      break;
    }
    case "toggle-side": S.sideOpen = !S.sideOpen; $("#app").classList.toggle("side-open", S.sideOpen); break;
  }
});

document.addEventListener("keydown", (e) => {
  const ss = S.cardSession;
  if (ss && S.view === "cards" && ss.index < ss.queue.length && !$("#layer").innerHTML && !e.target.matches("input, textarea, select")) {
    if ((e.key === " " || e.key === "Enter") && !ss.flipped && !e.target.matches("button")) { e.preventDefault(); ss.flipped = true; renderCards(); return; }
    if (ss.flipped && e.key === "ArrowRight") { e.preventDefault(); rateCard(true); return; }
    if (ss.flipped && e.key === "ArrowLeft") { e.preventDefault(); rateCard(false); return; }
  }
  if (S.viewerKeys && (e.key === "ArrowLeft" || e.key === "ArrowRight")) S.viewerKeys(e);
  if (e.key === "Escape" && $("#layer").innerHTML) { closeLayer(); refresh({ quiet: true }); }
  if ((e.key === "Enter" || e.key === " ") && e.target.matches(".dropzone")) { e.preventDefault(); $("#file-input").click(); }
});

$("#file-input").addEventListener("change", (e) => { uploadFiles(e.target.files); e.target.value = ""; });

// Pour « Refaire ce QCM » : mêmes questions, propositions dans un autre ordre.
function shuffleChoices(q) {
  const order = [0, 1, 2, 3].sort(() => Math.random() - 0.5);
  const right = q.choices[q.answer];
  q.choices = order.map((j) => q.choices[j]);
  q.answer = q.choices.indexOf(right);
}

// Saisies des fiches et de l'entraînement : gardées dans l'état, pour survivre aux mises à jour de l'écran.
document.addEventListener("input", (e) => {
  const t = e.target;
  if (t.matches("[data-ans]")) {
    S.exam.answers[Number(t.dataset.ans)] = t.value;
    clearTimeout(S.saveTimer); S.saveTimer = setTimeout(saveExam, 600);
    const d = S.exam.data, el = $("#answered");
    if (d && el) el.textContent = `${d.questions.filter((_, i) => (S.exam.answers[i] || "").trim()).length}/${d.questions.length} réponses rédigées`;
  } else if (t.matches("[data-f=start], [data-f=end]")) {
    S.form[t.dataset.f] = t.value === "" ? null : Number(t.value);
    clearTimeout(S.estimateTimer); S.estimateTimer = setTimeout(updateEstimate, 400);
  }
});
document.addEventListener("change", (e) => {
  const t = e.target;
  if (t.matches("[data-f=file]")) {
    S.form.file = t.value; S.form.start = S.form.end = null; pref("studyFile", t.value);
    renderMain();
  } else if (t.matches("[data-f=start], [data-f=end]")) {
    const r = pageRange();   // remet les numéros dans l'ordre et dans les limites du cours
    S.form.start = r.start; S.form.end = r.end;
    renderMain();
  }
});

const ta = $("#question");
ta.addEventListener("input", autosize);
ta.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
    e.preventDefault();
    if (!$("#send").disabled) { const q = ta.value; ta.value = ""; autosize(); ask(q); }
  }
});
$("#composer").addEventListener("submit", (e) => {
  e.preventDefault();
  const q = ta.value; ta.value = ""; autosize(); ask(q);
});

// Glisser-déposer des PDF n'importe où dans la fenêtre
let dragDepth = 0;
const hasFiles = (e) => [...(e.dataTransfer?.types || [])].includes("Files");
window.addEventListener("dragenter", (e) => {
  if (!hasFiles(e) || !S.status) return;
  e.preventDefault();
  if (dragDepth++ === 0) {
    const o = document.createElement("div");
    o.className = "drop-overlay"; o.id = "drop-overlay";
    o.innerHTML = `<div>${icon("upload")}<strong>Dépose tes cours ici</strong><span>Fichiers PDF uniquement</span></div>`;
    document.body.appendChild(o);
  }
});
window.addEventListener("dragover", (e) => { if (hasFiles(e)) e.preventDefault(); });
window.addEventListener("dragleave", () => { if (--dragDepth <= 0) { dragDepth = 0; $("#drop-overlay")?.remove(); } });
window.addEventListener("drop", (e) => {
  if (!hasFiles(e)) return;
  e.preventDefault();
  dragDepth = 0; $("#drop-overlay")?.remove();
  uploadFiles(e.dataTransfer.files);
});

init();
