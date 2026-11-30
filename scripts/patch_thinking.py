"""Add the live "Claude is thinking" panel to round pages built from the generic renderer.

Usage: py patch_thinking.py page.html [page2.html ...]   (idempotent)
"""
import sys

CSS = r'''
/* ---- after Send: live status from Claude ---- */
.think { position: fixed; left: 50%; bottom: 84px; transform: translateX(-50%); z-index: 20; width: min(560px, 92vw);
  background: var(--card); border: 1px solid color-mix(in srgb, var(--accent) 45%, var(--line)); border-radius: 14px;
  box-shadow: 0 14px 40px rgba(0,0,0,.22); padding: 14px 16px 12px; animation: xin .3s ease; }
.think .th { display: flex; align-items: center; gap: 10px; font-weight: 650; font-size: 15px; }
.think .th .el { margin-left: auto; font: 500 12px var(--ui); color: var(--muted); }
.think .th .x { border: none; background: none; color: var(--muted); cursor: pointer; font-size: 15px; padding: 0 2px; }
.think ol { list-style: none; margin: 10px 0 0; padding: 0; font-size: 13.5px; }
.think li { display: flex; gap: 9px; align-items: center; padding: 3px 0; color: var(--muted); }
.think li.cur { color: var(--ink); }
.think li .ic { flex: none; width: 16px; text-align: center; color: var(--good); }
.think .dotsx::after { content: ""; animation: dd 1.4s steps(4) infinite; }
@keyframes dd { 0% { content: ""; } 25% { content: "."; } 50% { content: ".."; } 75% { content: "..."; } }
.think .go { display: flex; align-items: center; gap: 12px; margin-top: 10px; padding-top: 10px; border-top: 1px solid var(--line); font-size: 13.5px; }
.think .go a { text-decoration: none; }
.think.ready { border-color: var(--good); }
.think .ok { display: inline-grid; place-items: center; width: 18px; height: 18px; border-radius: 50%; background: var(--good); color: var(--card); font-size: 12px; }
.thinking-dim main { opacity: .55; transition: opacity .3s; }
@media (prefers-reduced-motion: reduce) { .think .dotsx::after { animation: none; content: "…"; } }
</style>'''

JS = r'''
  /* ---- after Send: show what Claude is doing, then open the next round ---- */
  const TH = document.createElement("div"); TH.className = "think"; TH.hidden = true; TH.setAttribute("role", "status"); document.body.appendChild(TH);
  let thPoll = null, thLast = null, thClosed = false;
  const ago = t => { const s = Math.max(0, Math.round(Date.now() / 1000 - t)); return s < 60 ? `${s}s` : `${Math.floor(s / 60)}m ${String(s % 60).padStart(2, "0")}s`; };
  function drawThink(st) {
    if (!st || st.state === "none" || thClosed) { TH.hidden = true; document.body.classList.remove("thinking-dim"); return; }
    const done = st.state === "ready" || st.state === "done", log = st.log || [], t0 = log.length ? log[0].t : Date.now() / 1000;
    const head = done ? `<span class="ok">✓</span>${st.state === "ready" ? "Next round is ready" : "Claude has replied"}`
      : `<span class="spin"></span><span>${st.state === "sent" ? "Sent. Waiting for Claude to pick it up" : "Claude is thinking"}<span class="dotsx"></span></span>`;
    TH.className = "think" + (done ? " ready" : "");
    TH.innerHTML = `<div class="th">${head}<span class="el">${done ? "took " + ago(t0 + Date.now() / 1000 - log[log.length - 1].t) : ago(t0)}</span>${done ? `<button class="x" data-thx title="Hide">✕</button>` : ""}</div>
      <ol>${log.map((l, i) => { const cur = i === log.length - 1 && !done; return `<li class="${cur ? "cur" : ""}"><span class="ic">${cur ? "•" : "✓"}</span><span>${esc(l.m)}${cur ? `<span class="dotsx"></span>` : ""}</span></li>`; }).join("")}</ol>
      ${st.state === "ready" && st.next ? `<div class="go"><a class="btn primary" href="${esc(st.next)}">Open the next round →</a><span id="thcd"></span></div>`
        : st.state === "done" ? `<div class="go">Claude's reply is in your terminal.</div>` : ""}`;
    TH.hidden = false;
    document.body.classList.toggle("thinking-dim", !done);
    if (done) { clearInterval(thPoll); thPoll = null; }
    if (st.state === "ready" && st.next && !(S.opened || {})[st.next] && (st.log || []).length && thLast !== "ready") {
      S.opened = { ...(S.opened || {}), [st.next]: 1 }; save();
      let n = 3; const cd = () => { const e = document.getElementById("thcd"); if (e) e.textContent = `opening in ${n}s…`; if (n-- <= 0) location.href = st.next; else setTimeout(cd, 1000); }; cd();
    }
    thLast = st.state;
  }
  async function pollThink() {
    try { const r = await fetch("/__status?board=" + encodeURIComponent(ROUND.id)); drawThink(await r.json()); } catch {}
  }
  function watchThink() { thClosed = false; if (!thPoll) { pollThink(); thPoll = setInterval(pollThink, 1500); } }
  document.addEventListener("click", e => { if (e.target.closest("[data-thx]")) { thClosed = true; TH.hidden = true; document.body.classList.remove("thinking-dim"); } });
  if (location.protocol.startsWith("http") && S.sentAt) watchThink();
'''

for path in sys.argv[1:]:
    s = open(path, encoding="utf-8").read()
    if "after Send: show what Claude is doing" in s:
        print("already patched:", path); continue
    s = s.replace("</style>", CSS, 1)
    old = 'b.textContent = "Sent ✓"; msg("Claude has it and will reply in your terminal. You can close this tab.", "ok");'
    assert old in s, path
    s = s.replace(old, 'b.textContent = "Sent ✓"; msg("", "ok"); S.sentAt = Date.now(); save(); thClosed = false; thLast = null; watchThink();', 1)
    tail = "  render();\n})();"
    assert tail in s, path
    s = s.replace(tail, JS + tail, 1)
    open(path, "w", encoding="utf-8").write(s)
    print("patched:", path)
