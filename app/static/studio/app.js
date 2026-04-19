const API = "/studio/api";

let projectId = sessionStorage.getItem("studio_project_id") || "";
const messages = { 1: [], 2: [], 3: [] };

function el(id) {
  return document.getElementById(id);
}

function setStatus(text, cls) {
  const s = el("statusBar");
  s.textContent = text || "";
  s.className = "status-bar" + (cls ? " " + cls : "");
}

function setSessionLabel() {
  el("sessionLabel").textContent = projectId || "—";
}

async function initSession() {
  setStatus("Creating project…");
  const r = await fetch(`${API}/session`, { method: "POST" });
  const j = await r.json();
  projectId = j.project_id;
  sessionStorage.setItem("studio_project_id", projectId);
  messages[1] = [];
  messages[2] = [];
  messages[3] = [];
  [1, 2, 3].forEach((t) => renderChat(t));
  setSessionLabel();
  setStatus("Session ready.", "ok");
}

async function saveProfile() {
  if (!projectId) return setStatus("Start a project first.", "err");
  const body = {
    audience: el("audience").value,
    vibe: el("vibe").value,
    humor_style: el("humor").value,
  };
  await fetch(`${API}/session/${projectId}/profile`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  setStatus("buildUserProfile + profile saved.", "ok");
}

async function confirmPlatform(tab) {
  if (!projectId) await initSession();
  const platform = el(`platform${tab}`).value.trim();
  if (!platform) return setStatus("Enter a platform first.", "err");
  await fetch(`${API}/session/${projectId}/context`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      target_platform: platform,
      selected_tab: tab === "1" ? "idea_to_meme" : tab === "2" ? "photo_to_meme" : "meme_to_video",
      audience: el("audience").value,
      humor_style: el("humor").value,
    }),
  });
  setStatus(`planSocialContext: platform “${platform}” (tab ${tab}).`, "ok");
}

async function runTrends() {
  if (!projectId) return setStatus("Start a project first.", "err");
  setStatus("extractTrendContext (manual)…");
  const platform = el("platform1").value.trim() || "general";
  const r = await fetch(`${API}/trends`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      project_id: projectId,
      use_trends: el("useTrends").checked,
      platform,
      audience: el("audience").value,
      meme_type: "meme / short-form social",
      social_context: el("audience").value,
      search_terms: [platform, el("humor").value, el("vibe").value].filter(Boolean),
    }),
  });
  const j = await r.json();
  if (j.error) {
    setStatus(j.error, "err");
    return;
  }
  setStatus("trend_context.json updated.", "ok");
}

function renderChat(tab) {
  const box = el(`chat${tab}`);
  box.innerHTML = "";
  messages[tab].forEach((m) => {
    const d = document.createElement("div");
    d.className = `bubble ${m.role === "user" ? "user" : "model"}`;
    d.textContent = m.content;
    box.appendChild(d);
  });
  box.scrollTop = box.scrollHeight;
}

async function sendChat(tab) {
  if (!projectId) await initSession();
  const text = el(`msg${tab}`).value.trim();
  if (!text) return;
  el(`msg${tab}`).value = "";
  messages[tab].push({ role: "user", content: text });
  renderChat(tab);
  setStatus("Gemini agent thinking…");
  const r = await fetch(`${API}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      project_id: projectId,
      tab: String(tab),
      messages: messages[tab].slice(0, -1),
      message: text,
    }),
  });
  const j = await r.json();
  if (j.error) {
    messages[tab].push({ role: "model", content: "Error: " + j.error });
    setStatus(j.error, "err");
  } else {
    messages[tab].push({ role: "model", content: j.reply });
    setStatus("Reply received.", "ok");
  }
  renderChat(tab);
}

function switchTab(n) {
  document.querySelectorAll(".tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.tab === n);
    b.setAttribute("aria-selected", b.dataset.tab === n);
  });
  ["1", "2", "3"].forEach((id) => {
    const p = el(`panel${id}`);
    const on = id === n;
    p.hidden = !on;
    p.classList.toggle("active", on);
  });
  if (n === "3" && projectId) {
    refreshOutputs();
  }
}

function closeLightbox() {
  const box = el("lightbox");
  const img = el("lbImg");
  box.hidden = true;
  img.removeAttribute("src");
}

function openLightbox(src) {
  el("lbImg").src = src;
  el("lightbox").hidden = false;
}

el("lightbox").addEventListener("click", (e) => {
  if (e.target === el("lightbox")) closeLightbox();
});

el("lbClose").addEventListener("click", (e) => {
  e.stopPropagation();
  closeLightbox();
});

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && !el("lightbox").hidden) {
    closeLightbox();
  }
});

function platformForTab(tab) {
  return el(`platform${tab}`).value.trim() || el("platform1").value.trim() || "";
}

function appendPathLine(path) {
  const ta = el("assets3");
  const lines = ta.value.split("\n").map((s) => s.trim()).filter(Boolean);
  if (!lines.includes(path)) {
    ta.value += (ta.value && !ta.value.endsWith("\n") ? "\n" : "") + path + "\n";
  }
  refreshChipState();
}

function refreshChipState() {
  const selected = new Set(
    el("assets3")
      .value.split("\n")
      .map((s) => s.trim())
      .filter(Boolean)
  );
  document.querySelectorAll(".chip").forEach((c) => {
    c.classList.toggle("on", selected.has(c.dataset.path));
  });
}

async function refreshOutputs() {
  if (!projectId) await initSession();
  setStatus("Loading project outputs…");
  const r = await fetch(`${API}/session/${projectId}/outputs`);
  const j = await r.json();
  const chips = el("assetChips");
  chips.innerHTML = "";
  const add = (arr) => {
    (arr || []).forEach((path) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "chip";
      b.dataset.path = path;
      b.textContent = path;
      b.addEventListener("click", () => {
        const ta = el("assets3");
        const set = new Set(
          ta.value
            .split("\n")
            .map((s) => s.trim())
            .filter(Boolean)
        );
        if (set.has(path)) {
          set.delete(path);
        } else {
          set.add(path);
        }
        ta.value = Array.from(set).join("\n") + (set.size ? "\n" : "");
        refreshChipState();
      });
      chips.appendChild(b);
    });
  };
  add(j.cartoon_outputs);
  add(j.anchor_outputs);
  add(j.video_assets_uploads);
  refreshChipState();
  setStatus("Output list refreshed.", "ok");
}

el("btnNewSession").addEventListener("click", () => initSession());
el("btnSaveProfile").addEventListener("click", () => saveProfile());
el("btnTrends").addEventListener("click", () => runTrends());

el("btnTranslate").addEventListener("click", async () => {
  if (!projectId) await initSession();
  setStatus("translateCopywriting…");
  const r = await fetch(`${API}/translate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      project_id: projectId,
      original_text: el("txSource").value,
      target_language: el("txLang").value,
      platform: el("txPlat").value.trim() || platformForTab("1"),
      vibe: el("txVibe").value.trim() || el("vibe").value,
      humor_style: el("humor").value,
    }),
  });
  const j = await r.json();
  if (j.error) {
    setStatus(j.error, "err");
    return;
  }
  el("txOut").value = j.translated_text || "";
  setStatus("Translation ready (saved on context_plan if session active).", "ok");
});
el("confirm1").addEventListener("click", () => confirmPlatform("1"));
el("confirm2").addEventListener("click", () => confirmPlatform("2"));
el("confirm3").addEventListener("click", () => confirmPlatform("3"));
el("btnRefreshAssets").addEventListener("click", () => refreshOutputs());

document.querySelectorAll(".tab").forEach((b) => {
  b.addEventListener("click", () => switchTab(b.dataset.tab));
});

el("send1").addEventListener("click", () => sendChat(1));
el("send2").addEventListener("click", () => sendChat(2));
el("send3").addEventListener("click", () => sendChat(3));

el("gen1").addEventListener("click", async () => {
  if (!projectId) await initSession();
  setStatus(el("trendAware1").checked ? "extractTrendContext → generateCartoonPack…" : "generateCartoonPack…");
  const r = await fetch(`${API}/generate/cartoon`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      project_id: projectId,
      idea: el("idea1").value,
      platform: platformForTab("1"),
      audience: el("audience").value,
      humor_style: el("humor").value,
      trend_aware: el("trendAware1").checked,
    }),
  });
  const j = await r.json();
  if (j.error) return setStatus(j.error, "err");
  const g = el("gallery1");
  g.innerHTML = "";
  j.memes.forEach((m) => {
    const d = document.createElement("div");
    d.className = "thumb";
    const img = document.createElement("img");
    img.src = m.preview_url;
    img.alt = m.title || "";
    img.addEventListener("click", () => openLightbox(m.preview_url));
    const a = document.createElement("a");
    a.href = m.download_path;
    a.download = "";
    a.textContent = "Download PNG";
    d.appendChild(img);
    d.appendChild(a);
    g.appendChild(d);
  });
  setStatus("Cartoon pack ready — click images to enlarge.", "ok");
});

el("gen2").addEventListener("click", async () => {
  if (!projectId) await initSession();
  setStatus(el("trendAware2").checked ? "extractTrendContext → generateAnchorPack…" : "generateAnchorPack…");
  const r = await fetch(`${API}/generate/anchor`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      project_id: projectId,
      stylize: el("stylize2").checked,
      guidance: el("guide2").value,
      platform: platformForTab("2"),
      audience: el("audience").value,
      humor_style: el("humor").value,
      trend_aware: el("trendAware2").checked,
    }),
  });
  const j = await r.json();
  if (j.error) return setStatus(j.error, "err");
  const g = el("gallery2");
  g.innerHTML = "";
  j.memes.forEach((m) => {
    const d = document.createElement("div");
    d.className = "thumb";
    const img = document.createElement("img");
    img.src = m.preview_url;
    img.addEventListener("click", () => openLightbox(m.preview_url));
    const a = document.createElement("a");
    a.href = m.download_path;
    a.download = "";
    a.textContent = "Download PNG";
    d.appendChild(img);
    d.appendChild(a);
    g.appendChild(d);
  });
  setStatus("Anchor pack ready.", "ok");
});

el("gen3").addEventListener("click", async () => {
  if (!projectId) await initSession();
  const lines = el("assets3")
    .value.split("\n")
    .map((s) => s.trim())
    .filter(Boolean);
  if (!lines.length) return setStatus("Add at least one asset path.", "err");
  setStatus(el("trendAware3").checked ? "extractTrendContext → generateEmojiVideo…" : "generateEmojiVideo…");
  const r = await fetch(`${API}/generate/video`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      project_id: projectId,
      assets: lines,
      duration_sec: Number(el("dur3").value) || 12,
      platform: platformForTab("3"),
      audience: el("audience").value,
      humor_style: el("humor").value,
      trend_aware: el("trendAware3").checked,
    }),
  });
  const j = await r.json();
  if (j.error) return setStatus(j.error, "err");
  const out = el("videoOut");
  out.innerHTML = "";
  const v = document.createElement("video");
  v.controls = true;
  v.playsInline = true;
  v.src = j.video_url;
  const row = document.createElement("div");
  row.className = "dl-row";
  const a1 = document.createElement("a");
  a1.href = j.download_path;
  a1.textContent = "Download video (video_assets)";
  a1.className = "dl";
  a1.download = "";
  const a2 = document.createElement("a");
  a2.href = j.download_path_root;
  a2.textContent = "Download final_video.mp4";
  a2.className = "dl";
  a2.download = "";
  row.appendChild(a1);
  row.appendChild(a2);
  out.appendChild(v);
  out.appendChild(row);
  setStatus("Video ready — playback below.", "ok");
});

function setupDropzone() {
  const z = el("drop2");
  const fin = el("file2");
  z.addEventListener("dragover", (e) => {
    e.preventDefault();
    z.classList.add("drag");
  });
  z.addEventListener("dragleave", () => z.classList.remove("drag"));
  z.addEventListener("drop", async (e) => {
    e.preventDefault();
    z.classList.remove("drag");
    const f = e.dataTransfer.files[0];
    if (f) await uploadAnchor(f);
  });
  fin.addEventListener("change", async () => {
    const f = fin.files[0];
    if (f) await uploadAnchor(f);
  });
}

async function uploadAnchor(file) {
  if (!projectId) await initSession();
  const fd = new FormData();
  fd.append("project_id", projectId);
  fd.append("file", file);
  const r = await fetch(`${API}/upload/anchor`, { method: "POST", body: fd });
  const j = await r.json();
  if (j.error) setStatus(j.error, "err");
  else setStatus("Anchor saved: " + j.path, "ok");
}

el("upload3").addEventListener("click", async () => {
  if (!projectId) await initSession();
  const files = el("file3").files;
  if (!files.length) return setStatus("Choose files to upload.", "err");
  for (const file of files) {
    const fd = new FormData();
    fd.append("project_id", projectId);
    fd.append("file", file);
    const r = await fetch(`${API}/upload/video-input`, { method: "POST", body: fd });
    const j = await r.json();
    if (j.error) setStatus(j.error, "err");
    else appendPathLine(j.path);
  }
  setStatus("Uploads added to asset list.", "ok");
});

el("assets3").addEventListener("input", refreshChipState);

setSessionLabel();
setupDropzone();
if (!projectId) {
  initSession();
}
