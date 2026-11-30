/* Assistant de révision — interface.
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
};
const icon = (name) => `<svg class="i" viewBox="0 0 24 24" aria-hidden="true">${ICONS[name]}</svg>`;

// ---------- petits outils ----------
const $ = (sel, root = document) => root.querySelector(sel);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const pref = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } };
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
};

const ONLINE_LABELS = {
  "claude-opus-5-5": ["Le plus précis", "Recommandé"],
  "claude-sonnet-5-5": ["Équilibré", "Un peu moins cher"],
  "claude-haiku-5-5": ["Le plus rapide", "Le moins cher"],
};
const PRIVATE_LABELS = {
  "qwen2.5:7b": ["Version complète", "Plus fiable · 4,7 Go · pour la plupart des ordinateurs"],
  "qwen2.5:3b": ["Version légère", "Plus rapide · 1,9 Go · pour les ordinateurs modestes"],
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
async function init() {
  renderSplash("Ouverture…", "Je prépare ton assistant de révision.", null);
  let jobId;
  try { jobId = (await post("/api/prepare")).job; }
  catch (e) { return renderSplashError(); }
  while (true) {
    const job = await api(`/api/jobs/${jobId}`).catch(() => null);
    if (!job) return renderSplashError();
    if (job.state === "done") break;
    if (job.state === "error") return renderSplashError();
    if (job.progress !== null) {
      renderSplash("Préparation de ton assistant",
        "Première ouverture : je télécharge l'outil qui lit tes cours. Cela n'arrive qu'une seule fois. Garde cette fenêtre ouverte.",
        job.progress, job.message);
    }
    await sleep(700);
  }
  $("#layer").innerHTML = "";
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
  if (!S.busy) renderThread();
  renderComposer();
}

async function loadExamples() {
  try { S.examples = (await api("/api/examples")).topics; } catch (e) { S.examples = []; }
  if (!S.messages.length) renderThread();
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
            <span class="course-meta">${plural(c.pages, "page", "pages")} · Aperçu</span>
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
      <div><div class="brand-name">Assistant de révision</div><div class="brand-sub">Réponses tirées de tes cours</div></div>
    </div>
    <div class="side-title" style="padding: 10px 22px 8px">Mes cours <span class="count-pill">${st.courses.length}</span></div>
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

function renderTopbar() {
  const st = S.status;
  const first = S.messages.find((m) => m.role === "user");
  const title = first ? first.text : "Nouvelle conversation";
  const modeName = S.mode === "online" ? "Mode en ligne" : "Mode privé";
  $("#topbar").innerHTML = `
    <div style="display:flex;align-items:center;gap:10px;min-width:0">
      <button class="icon-btn menu-btn" data-act="toggle-side" aria-label="Afficher mes cours">${icon("menu")}</button>
      <div style="min-width:0">
        <div class="topbar-title" style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(title)}</div>
        <div class="topbar-sub">${plural(st.courses.length, "cours", "cours")} · ${modeName}</div>
      </div>
    </div>
    <div class="row" style="flex-wrap:nowrap">
      ${S.messages.length ? `<button class="btn btn-ghost btn-sm" data-act="new-chat" ${S.busy ? "disabled" : ""}>${icon("edit")} Nouvelle conversation</button>` : ""}
      <button class="icon-btn" data-act="settings" aria-label="Réglages" title="Réglages">${icon("settings")}</button>
    </div>`;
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

function renderHome() {
  return `
    <div class="hero">
      <div class="brand-mark hero-mark">${icon("book")}</div>
      <h1>Révise avec un assistant<br>qui connaît tes cours</h1>
      <p>Ajoute tes cours en PDF, pose tes questions avec tes mots, et vérifie chaque réponse sur la page d'où elle vient.</p>
    </div>
    <div class="steps">
      <div class="step"><div class="step-n">1</div><h3>Ajoute tes cours</h3><p>Des PDF de cours ou de diapositives.</p></div>
      <div class="step"><div class="step-n">2</div><h3>Pose ta question</h3><p>En français ou en anglais, comme à un camarade.</p></div>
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
      <span class="ex-icon">${icon("bulb")}</span>
      <span><span class="ex-label">Essaie par exemple</span><br><span class="ex-text">Explique-moi : ${esc(t)}</span></span>
    </button>`).join("");
  return `
    <div class="welcome">
      <h2>Bonjour 👋</h2>
      <p>Pose-moi une question sur tes cours. Je réponds <strong>uniquement</strong> à partir de tes documents,
      et chaque information renvoie à sa page, avec des repères comme <span class="cite">1</span>.
      Si la réponse n'est pas dans tes cours, je te le dis.</p>
      ${ex ? `<div class="examples">${ex}</div>` : ""}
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

// Mise en forme sûre du texte de la réponse : paragraphes, listes, gras, et repères [1] cliquables.
function md(text) {
  const inline = (s) => esc(s)
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/\[(\d+)\]/g, '<button class="cite" data-act="cite" data-n="$1" title="Voir la page">$1</button>');
  const blocks = text.trim().split(/\n\s*\n/);
  return blocks.map((b) => {
    const lines = b.split("\n");
    if (lines.every((l) => /^\s*[-*•]\s+/.test(l))) return `<ul>${lines.map((l) => `<li>${inline(l.replace(/^\s*[-*•]\s+/, ""))}</li>`).join("")}</ul>`;
    if (lines.every((l) => /^\s*\d+[.)]\s+/.test(l))) return `<ol>${lines.map((l) => `<li>${inline(l.replace(/^\s*\d+[.)]\s+/, ""))}</li>`).join("")}</ol>`;
    return `<p>${lines.map(inline).join("<br>")}</p>`;
  }).join("");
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
    if (m.refused) {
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
      <span>${m.seconds} s · ${m.mode === "online" ? "mode en ligne" : "mode privé"}</span></div>`;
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
  wrap.hidden = !st.courses.length;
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
  const bot = { role: "assistant", text: "", status: "Je cherche les passages utiles dans tes cours…", streaming: true,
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
        else if (ev.type === "done") Object.assign(bot, { cited: ev.cited, refused: ev.refused, seconds: ev.seconds, streaming: false });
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
  let page = src.page;          // null : vue d'ensemble du cours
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
            <span>${grid ? plural(max, "page", "pages") + " · clique sur une page pour l'agrandir" : `Page ${page} sur ${max}`}</span></div>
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
            <div class="range-labels"><span>2 · rapide</span><span id="k-value">${S.k}</span><span>6 · complet</span></div>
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
      renderSidebar(); renderTopbar(); renderBanners(); renderComposer();
      if (!S.messages.length) renderThread();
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
    case "new-chat": S.messages = []; renderTopbar(); renderThread(); renderComposer(); $("#question").focus(); break;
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
  if (S.viewerKeys && (e.key === "ArrowLeft" || e.key === "ArrowRight")) S.viewerKeys(e);
  if (e.key === "Escape" && $("#layer").innerHTML) { closeLayer(); refresh({ quiet: true }); }
  if ((e.key === "Enter" || e.key === " ") && e.target.matches(".dropzone")) { e.preventDefault(); $("#file-input").click(); }
});

$("#file-input").addEventListener("change", (e) => { uploadFiles(e.target.files); e.target.value = ""; });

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
