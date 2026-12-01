---
id: FEAT-008
branch: item/FEAT-008-add-the-ability-to-paste-pictu
base: main
made: 2026-11-30 22:50
---

## Commits
1cb840a FEAT-008: paste or drop pictures into quick add and chat

## Stat
 examples/msgdef/.planner/planner.html | 100 ++++++++++++++++++++++++++++++++++++++++++++++--------
 skill/planner/assets/tracker.html     | 100 ++++++++++++++++++++++++++++++++++++++++++++++--------
 skill/planner/references/tracker.md   |   5 +++
 skill/planner/scripts/serve_board.py  |  29 ++++++++++++++++
 4 files changed, 206 insertions(+), 28 deletions(-)

## Diff
```diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index fd2b4af..27374f2 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -197,6 +197,14 @@
   .wnow.waitp { color: var(--bad); font-weight: 600; display: flex; gap: 8px; align-items: center; } .wnow.waitp small { font-weight: 400; color: var(--muted); }
   .qrow.waitrow { border-color: var(--bad); background: var(--bad-soft); }
   .shots { display: flex; gap: 8px; flex-wrap: wrap; margin: 5px 0 3px; } .shotw { display: inline-flex; flex-direction: column; max-width: 190px; }
+  /* FEAT-008: pictures pasted or dropped into quick add or a chat, waiting to be sent */
+  .atts { display: flex; gap: 8px; flex-wrap: wrap; align-items: flex-start; margin: -10px 0 14px; } .chat .atts { margin: 0 14px 8px; }
+  .att { position: relative; border: 1px solid var(--line); border-radius: 6px; overflow: hidden; background: var(--card); line-height: 0; }
+  .att img { max-width: 140px; max-height: 90px; display: block; }
+  .att button { position: absolute; top: 3px; right: 3px; width: 22px; height: 22px; border-radius: 999px; border: 0; background: rgba(0,0,0,.6); color: #fff; font-size: 12px; line-height: 22px; cursor: pointer; padding: 0; }
+  .atts .foot { margin: 0; align-self: center; } .atts .attmsg { color: var(--bad); }
+  .qa.over input, .chatf.over textarea { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }
+  .msg.you a.shot { margin-top: 4px; }
   a.shot { display: inline-block; border: 1px solid var(--line); border-radius: 6px; overflow: hidden; background: var(--card); line-height: 0; cursor: zoom-in; }
   a.shot img { max-width: 180px; max-height: 120px; display: block; } .md a.shot img { max-width: min(100%, 640px); max-height: 420px; }
   a.shot.missing { padding: 8px; line-height: 1.2; font-size: 12px; color: var(--muted); } a.shot.missing::after { content: "screenshot not found"; }
@@ -360,6 +368,10 @@
     async write(p, text) {
       const r = await fetch("/__fs/write", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ path: p, text }) });
       if (!r.ok) throw new Error("the server refused to write " + p);
+    },
+    async writeBytes(p, blob) {   /* FEAT-008: a picture into shots/<ID>/ (the server takes images only, up to 5 MB) */
+      const r = await fetch("/__fs/upload?path=" + encodeURIComponent(p), { method: "POST", headers: { "Content-Type": blob.type || "application/octet-stream" }, body: blob });
+      if (!r.ok) { let m = ""; try { m = (await r.json()).error; } catch {} throw new Error("the server refused the picture" + (m ? ": " + m : "")); }
     }
   };
   function DirFS(root, label) {
@@ -377,7 +389,8 @@
       },
       async read(p) { try { const [d, n] = split(p); return await (await (await (await dir(d, false)).getFileHandle(n)).getFile()).text(); } catch { return null; } },
       async url(p) { try { const [d, n] = split(p); return URL.createObjectURL(await (await (await dir(d, false)).getFileHandle(n)).getFile()); } catch { return null; } },
-      async write(p, text) { const [d, n] = split(p); const fh = await (await dir(d, true)).getFileHandle(n, { create: true }); const w = await fh.createWritable(); await w.write(text); await w.close(); }
+      async write(p, text) { const [d, n] = split(p); const fh = await (await dir(d, true)).getFileHandle(n, { create: true }); const w = await fh.createWritable(); await w.write(text); await w.close(); },
+      async writeBytes(p, blob) { await this.write(p, blob); }   /* createWritable takes a Blob too */
     };
   }
   /* remember the picked folder between visits */
@@ -515,7 +528,35 @@
     });
     return `<div class="dx">${head}<div class="dbody">${blocks.join('<div class="dln gap">⋯</div>')}</div></div>`;
   }
-  async function quickAdd(type, title) {
+  /* FEAT-008: pictures pasted or dropped into quick add ("qa") or a chat (its item ID), until they're sent */
+  const PIC_MAX = 5 * 1024 * 1024, ATT = {}, ATTMSG = {};
+  const mb = n => (n / 1048576).toFixed(1) + " MB";
+  const picSay = (key, m) => {   /* quick add has the flash line; a chat box (item page too) shows it under the box */
+    if (key === "qa") return flash(m, true);
+    ATTMSG[key] = m; render(); setTimeout(() => { if (ATTMSG[key] === m) { delete ATTMSG[key]; render(); } }, 8000);
+  };
+  function attach(key, files) {
+    for (const f of files) {
+      if (!/^image\/(png|jpeg)$/.test(f.type)) { picSay(key, `${f.name || "That picture"} is ${f.type || "not an image"}: only PNG and JPEG pictures can be attached.`); continue; }
+      if (f.size > PIC_MAX) { picSay(key, `${f.name || "That picture"} is ${mb(f.size)}: pictures up to 5 MB can be attached. Crop it or save it smaller.`); continue; }
+      (ATT[key] = ATT[key] || []).push({ file: f, url: URL.createObjectURL(f) });
+    }
+    render();
+  }
+  const attsHtml = (key, hint) => (ATTMSG[key] ? `<div class="atts"><span class="foot attmsg">${esc(ATTMSG[key])}</span></div>` : "") + ((ATT[key] || []).length ? `<div class="atts">${ATT[key].map((a, k) => `<span class="att"><img src="${a.url}" alt="picture to attach"><button type="button" data-attx="${esc(key)}" data-k="${k}" title="Remove this picture">✕</button></span>`).join("")}${hint ? `<span class="foot">${hint}</span>` : ""}</div>` : "");
+  const dropAtts = key => { for (const a of ATT[key] || []) URL.revokeObjectURL(a.url); delete ATT[key]; };
+  async function savePics(id, pics) {   /* -> markdown lines, one per picture, in shots/<ID>/you-<time>.png */
+    const now = new Date(), p2 = n => String(n).padStart(2, "0");
+    const t = `${now.getFullYear()}${p2(now.getMonth() + 1)}${p2(now.getDate())}-${p2(now.getHours())}${p2(now.getMinutes())}${p2(now.getSeconds())}`;
+    const out = [];
+    for (let k = 0; k < pics.length; k++) {
+      const f = pics[k].file, p = `shots/${id}/you-${t}${pics.length > 1 ? "-" + (k + 1) : ""}.${f.type === "image/jpeg" ? "jpg" : "png"}`;
+      await FS.writeBytes(p, f);
+      out.push(`![your screenshot](${p})`);
+    }
+    return out;
+  }
+  async function quickAdd(type, title, pics) {
     const pre = PREFIX[type];
     const used = I.map(i => i.h.id).filter(id => id.startsWith(pre + "-")).map(id => parseInt(id.split("-")[1], 10) || 0);
     let n = Math.max(0, ...used) + 1, id;
@@ -524,7 +565,8 @@
     const day = `${now.getFullYear()}-${p2(now.getMonth() + 1)}-${p2(now.getDate())}`;  /* local date, like the time below */
     const h = { id, type, title, status: "inbox", source: "you", created: day };
     const when = `${day} ${now.toTimeString().slice(0, 5)}`;
-    await FS.write(`items/${id}.md`, writeDoc(h, `\n## History\n- ${when} created by you (quick-add)\n`));
+    const shots = pics && pics.length ? await savePics(id, pics) : [];
+    await FS.write(`items/${id}.md`, writeDoc(h, (shots.length ? `\n## From you\n${shots.join("\n")}\n` : "") + `\n## History\n- ${when} created by you (quick-add${shots.length ? `, ${shots.length} picture${shots.length > 1 ? "s" : ""}` : ""})\n`));
     return id;
   }
 
@@ -626,10 +668,10 @@
     const ms = messages(i.h.id), last = ms[ms.length - 1];
     const waiting = last && last.who === "you";
     return `<div class="chat"><div class="ch">Talk it through with Claude</div>
-      ${ms.length ? `<div class="msgs">${ms.map(m => `<div class="msg ${m.who === "you" ? "you" : "cl"}"><div class="who">${m.who === "you" ? "You" : "Claude"} · ${esc(m.when)}</div>${m.who === "you" ? `<div>${esc(m.body).replace(/\n/g, "<br>")}</div>` : `<div class="md">${mdLite(m.body)}</div>`}</div>`).join("")}</div>` : ""}
+      ${ms.length ? `<div class="msgs">${ms.map(m => `<div class="msg ${m.who === "you" ? "you" : "cl"}"><div class="who">${m.who === "you" ? "You" : "Claude"} · ${esc(m.when)}</div>${m.who === "you" ? `<div>${esc(m.body).replace(/!\[([^\]]*)\]\((shots\/[^)\s]+\.(?:png|jpe?g))\)/gi, (x, cap, p) => shotHtml(p)).replace(/\n/g, "<br>")}</div>` : `<div class="md">${mdLite(m.body)}</div>`}</div>`).join("")}</div>` : ""}
       ${waiting ? `<span class="xwait">${claudeOn() ? "Claude is replying…" : "Sent. Claude replies when a session connects to this project"}</span>` : ""}
       <form class="chatf" data-chat="${esc(i.h.id)}"><textarea data-chatin rows="1" maxlength="4000" placeholder="${ms.length ? "Reply…" : "Ask about this, add detail, or push back on Claude's suggestion…"}"></textarea><button class="btn primary">Send</button></form>
-      <div class="foot" style="margin:-4px 14px 8px">Enter sends · Shift+Enter for a new line · saved with the item</div></div>`;
+      ${attsHtml(i.h.id, "sent with your message")}<div class="foot" style="margin:-4px 14px 8px">Enter sends · Shift+Enter for a new line · paste or drop a picture to attach it · saved with the item</div></div>`;
   }
   function explainBox(i) {
     const lv = levels(i.h.id), pend = UI.pending[i.h.id];
@@ -1196,7 +1238,8 @@
       </div></div>
       <main>
         ${tr && !UI.item ? `<form class="qa" id="qa"><select id="qatype" aria-label="Type"><option value="bug">Bug</option><option value="feature">Feature</option><option value="task">Task</option></select>
-          <input id="qat" placeholder="Quick add to the inbox: what's wrong, or what's needed?" autocomplete="off" maxlength="200"><button class="btn primary">Add</button></form>
+          <input id="qat" placeholder="Quick add to the inbox: what's wrong, or what's needed? (paste a picture to attach it)" autocomplete="off" maxlength="200"><button class="btn primary">Add</button></form>
+        ${attsHtml("qa", "filed with the item when you click Add")}
         <div class="flash ${flashErr ? "err" : ""}">${esc(flashMsg)}</div>` : `<div style="height:22px"></div>`}
         ${bad.length ? `<div class="warnbox">Couldn't read ${bad.length} file${bad.length > 1 ? "s" : ""} (no header or no <code>id:</code>): ${bad.map(b => `<code>${esc(b)}</code>`).join(", ")}</div>` : ""}
         ${body}
@@ -1384,20 +1427,48 @@
   app.addEventListener("keydown", e => {
     if ("chatin" in e.target.dataset && e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); e.target.form.requestSubmit(); }
   });
-  async function sendChat(id, text) {
+  async function sendChat(id, text, pics) {
     const path = `chat/${id}.md`, cur = await FS.read(path);
     const base = cur && /^---/.test(cur) ? cur.replace(/\s*$/, "") + "\n\n" : `---\nid: ${id}\n---\n\n`;
-    await FS.write(path, base + `## you · ${stampNow()}\n${text.replace(/^(?=#)/gm, " ")}\n`);
-    await askClaude("chat", id, text);
-  }
+    const shots = pics && pics.length ? await savePics(id, pics) : [];
+    const msg = [text.replace(/^(?=#)/gm, " "), ...shots].filter(Boolean).join("\n");
+    await FS.write(path, base + `## you · ${stampNow()}\n${msg}\n`);
+    await askClaude("chat", id, [text, ...shots].filter(Boolean).join("\n"));
+  }
+  /* FEAT-008: paste (Ctrl+V) or drop a picture onto the quick-add box or a chat box; ✕ removes it */
+  const picKey = el => { const f = el && el.closest && el.closest("#qa, form[data-chat]"); return f ? (f.id === "qa" ? "qa" : f.dataset.chat) : null; };
+  const imagesIn = dt => [...((dt && dt.files) || [])].filter(f => /^image\//.test(f.type));
+  app.addEventListener("paste", e => {
+    const key = picKey(e.target), imgs = imagesIn(e.clipboardData); if (!key || !imgs.length) return;
+    e.preventDefault(); attach(key, imgs);
+  });
+  app.addEventListener("dragover", e => {
+    const key = picKey(e.target); if (!key || !hasFiles(e)) return;
+    e.preventDefault(); e.stopPropagation(); e.dataTransfer.dropEffect = "copy";
+    document.querySelectorAll(".qa.over, .chatf.over").forEach(x => x.classList.remove("over")); e.target.closest("#qa, form[data-chat]").classList.add("over");
+  });
+  app.addEventListener("dragleave", e => { const f = e.target.closest && e.target.closest("#qa, form[data-chat]"); if (f && !f.contains(e.relatedTarget)) f.classList.remove("over"); });
+  app.addEventListener("drop", e => {
+    const key = picKey(e.target); if (!key || !hasFiles(e)) return;
+    document.querySelectorAll(".qa.over, .chatf.over").forEach(x => x.classList.remove("over"));
+    const imgs = imagesIn(e.dataTransfer); if (!imgs.length) return;   /* not a picture: the drop zone takes it, as before */
+    e.preventDefault(); e.stopPropagation(); attach(key, imgs);
+  });
+  app.addEventListener("click", e => {
+    const b = e.target.closest("[data-attx]"); if (!b) return;
+    const arr = ATT[b.dataset.attx] || [], [a] = arr.splice(+b.dataset.k, 1);
+    if (a) URL.revokeObjectURL(a.url);
+    if (!arr.length) delete ATT[b.dataset.attx];
+    render();
+  });
   app.addEventListener("submit", e => {
     const cid = e.target.dataset.chat;
     if (cid) {
       e.preventDefault();
-      const ta = e.target.querySelector("[data-chatin]"), text = (ta.value || "").trim();
-      if (!text) return;
+      const ta = e.target.querySelector("[data-chatin]"), text = (ta.value || "").trim(), pics = ATT[cid] || [];
+      if (!text && !pics.length) return;
       ta.value = "";
-      run(() => sendChat(cid, text));
+      run(async () => { try { await sendChat(cid, text, pics); dropAtts(cid); } catch (err) { picSay(cid, "Couldn't send: " + err.message); throw err; } });
       return;
     }
     const r = e.target.dataset.reopen;
@@ -1532,7 +1603,8 @@
     e.preventDefault();
     const t = document.getElementById("qat"), title = t.value.trim(), type = document.getElementById("qatype").value;
     if (!title) return;
-    try { const id = await quickAdd(type, title); t.value = ""; flashMsg = `${id} added to the inbox`; flashErr = false; askClaude("triage", id); }
+    const pics = ATT.qa || [];
+    try { const id = await quickAdd(type, title, pics); t.value = ""; dropAtts("qa"); flashMsg = `${id} added to the inbox${pics.length ? ` with ${pics.length} picture${pics.length > 1 ? "s" : ""}` : ""}`; flashErr = false; askClaude("triage", id); }
     catch (err) { flashMsg = "Couldn't save: " + err.message; flashErr = true; }
     await refresh(true); render();
     setTimeout(() => { flashMsg = ""; render(); }, 4000);
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index fd2b4af..27374f2 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -197,6 +197,14 @@
   .wnow.waitp { color: var(--bad); font-weight: 600; display: flex; gap: 8px; align-items: center; } .wnow.waitp small { font-weight: 400; color: var(--muted); }
   .qrow.waitrow { border-color: var(--bad); background: var(--bad-soft); }
   .shots { display: flex; gap: 8px; flex-wrap: wrap; margin: 5px 0 3px; } .shotw { display: inline-flex; flex-direction: column; max-width: 190px; }
+  /* FEAT-008: pictures pasted or dropped into quick add or a chat, waiting to be sent */
+  .atts { display: flex; gap: 8px; flex-wrap: wrap; align-items: flex-start; margin: -10px 0 14px; } .chat .atts { margin: 0 14px 8px; }
+  .att { position: relative; border: 1px solid var(--line); border-radius: 6px; overflow: hidden; background: var(--card); line-height: 0; }
+  .att img { max-width: 140px; max-height: 90px; display: block; }
+  .att button { position: absolute; top: 3px; right: 3px; width: 22px; height: 22px; border-radius: 999px; border: 0; background: rgba(0,0,0,.6); color: #fff; font-size: 12px; line-height: 22px; cursor: pointer; padding: 0; }
+  .atts .foot { margin: 0; align-self: center; } .atts .attmsg { color: var(--bad); }
+  .qa.over input, .chatf.over textarea { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }
+  .msg.you a.shot { margin-top: 4px; }
   a.shot { display: inline-block; border: 1px solid var(--line); border-radius: 6px; overflow: hidden; background: var(--card); line-height: 0; cursor: zoom-in; }
   a.shot img { max-width: 180px; max-height: 120px; display: block; } .md a.shot img { max-width: min(100%, 640px); max-height: 420px; }
   a.shot.missing { padding: 8px; line-height: 1.2; font-size: 12px; color: var(--muted); } a.shot.missing::after { content: "screenshot not found"; }
@@ -360,6 +368,10 @@
     async write(p, text) {
       const r = await fetch("/__fs/write", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ path: p, text }) });
       if (!r.ok) throw new Error("the server refused to write " + p);
+    },
+    async writeBytes(p, blob) {   /* FEAT-008: a picture into shots/<ID>/ (the server takes images only, up to 5 MB) */
+      const r = await fetch("/__fs/upload?path=" + encodeURIComponent(p), { method: "POST", headers: { "Content-Type": blob.type || "application/octet-stream" }, body: blob });
+      if (!r.ok) { let m = ""; try { m = (await r.json()).error; } catch {} throw new Error("the server refused the picture" + (m ? ": " + m : "")); }
     }
   };
   function DirFS(root, label) {
@@ -377,7 +389,8 @@
       },
       async read(p) { try { const [d, n] = split(p); return await (await (await (await dir(d, false)).getFileHandle(n)).getFile()).text(); } catch { return null; } },
       async url(p) { try { const [d, n] = split(p); return URL.createObjectURL(await (await (await dir(d, false)).getFileHandle(n)).getFile()); } catch { return null; } },
-      async write(p, text) { const [d, n] = split(p); const fh = await (await dir(d, true)).getFileHandle(n, { create: true }); const w = await fh.createWritable(); await w.write(text); await w.close(); }
+      async write(p, text) { const [d, n] = split(p); const fh = await (await dir(d, true)).getFileHandle(n, { create: true }); const w = await fh.createWritable(); await w.write(text); await w.close(); },
+      async writeBytes(p, blob) { await this.write(p, blob); }   /* createWritable takes a Blob too */
     };
   }
   /* remember the picked folder between visits */
@@ -515,7 +528,35 @@
     });
     return `<div class="dx">${head}<div class="dbody">${blocks.join('<div class="dln gap">⋯</div>')}</div></div>`;
   }
-  async function quickAdd(type, title) {
+  /* FEAT-008: pictures pasted or dropped into quick add ("qa") or a chat (its item ID), until they're sent */
+  const PIC_MAX = 5 * 1024 * 1024, ATT = {}, ATTMSG = {};
+  const mb = n => (n / 1048576).toFixed(1) + " MB";
+  const picSay = (key, m) => {   /* quick add has the flash line; a chat box (item page too) shows it under the box */
+    if (key === "qa") return flash(m, true);
+    ATTMSG[key] = m; render(); setTimeout(() => { if (ATTMSG[key] === m) { delete ATTMSG[key]; render(); } }, 8000);
+  };
+  function attach(key, files) {
+    for (const f of files) {
+      if (!/^image\/(png|jpeg)$/.test(f.type)) { picSay(key, `${f.name || "That picture"} is ${f.type || "not an image"}: only PNG and JPEG pictures can be attached.`); continue; }
+      if (f.size > PIC_MAX) { picSay(key, `${f.name || "That picture"} is ${mb(f.size)}: pictures up to 5 MB can be attached. Crop it or save it smaller.`); continue; }
+      (ATT[key] = ATT[key] || []).push({ file: f, url: URL.createObjectURL(f) });
+    }
+    render();
+  }
+  const attsHtml = (key, hint) => (ATTMSG[key] ? `<div class="atts"><span class="foot attmsg">${esc(ATTMSG[key])}</span></div>` : "") + ((ATT[key] || []).length ? `<div class="atts">${ATT[key].map((a, k) => `<span class="att"><img src="${a.url}" alt="picture to attach"><button type="button" data-attx="${esc(key)}" data-k="${k}" title="Remove this picture">✕</button></span>`).join("")}${hint ? `<span class="foot">${hint}</span>` : ""}</div>` : "");
+  const dropAtts = key => { for (const a of ATT[key] || []) URL.revokeObjectURL(a.url); delete ATT[key]; };
+  async function savePics(id, pics) {   /* -> markdown lines, one per picture, in shots/<ID>/you-<time>.png */
+    const now = new Date(), p2 = n => String(n).padStart(2, "0");
+    const t = `${now.getFullYear()}${p2(now.getMonth() + 1)}${p2(now.getDate())}-${p2(now.getHours())}${p2(now.getMinutes())}${p2(now.getSeconds())}`;
+    const out = [];
+    for (let k = 0; k < pics.length; k++) {
+      const f = pics[k].file, p = `shots/${id}/you-${t}${pics.length > 1 ? "-" + (k + 1) : ""}.${f.type === "image/jpeg" ? "jpg" : "png"}`;
+      await FS.writeBytes(p, f);
+      out.push(`![your screenshot](${p})`);
+    }
+    return out;
+  }
+  async function quickAdd(type, title, pics) {
     const pre = PREFIX[type];
     const used = I.map(i => i.h.id).filter(id => id.startsWith(pre + "-")).map(id => parseInt(id.split("-")[1], 10) || 0);
     let n = Math.max(0, ...used) + 1, id;
@@ -524,7 +565,8 @@
     const day = `${now.getFullYear()}-${p2(now.getMonth() + 1)}-${p2(now.getDate())}`;  /* local date, like the time below */
     const h = { id, type, title, status: "inbox", source: "you", created: day };
     const when = `${day} ${now.toTimeString().slice(0, 5)}`;
-    await FS.write(`items/${id}.md`, writeDoc(h, `\n## History\n- ${when} created by you (quick-add)\n`));
+    const shots = pics && pics.length ? await savePics(id, pics) : [];
+    await FS.write(`items/${id}.md`, writeDoc(h, (shots.length ? `\n## From you\n${shots.join("\n")}\n` : "") + `\n## History\n- ${when} created by you (quick-add${shots.length ? `, ${shots.length} picture${shots.length > 1 ? "s" : ""}` : ""})\n`));
     return id;
   }
 
@@ -626,10 +668,10 @@
     const ms = messages(i.h.id), last = ms[ms.length - 1];
     const waiting = last && last.who === "you";
     return `<div class="chat"><div class="ch">Talk it through with Claude</div>
-      ${ms.length ? `<div class="msgs">${ms.map(m => `<div class="msg ${m.who === "you" ? "you" : "cl"}"><div class="who">${m.who === "you" ? "You" : "Claude"} · ${esc(m.when)}</div>${m.who === "you" ? `<div>${esc(m.body).replace(/\n/g, "<br>")}</div>` : `<div class="md">${mdLite(m.body)}</div>`}</div>`).join("")}</div>` : ""}
+      ${ms.length ? `<div class="msgs">${ms.map(m => `<div class="msg ${m.who === "you" ? "you" : "cl"}"><div class="who">${m.who === "you" ? "You" : "Claude"} · ${esc(m.when)}</div>${m.who === "you" ? `<div>${esc(m.body).replace(/!\[([^\]]*)\]\((shots\/[^)\s]+\.(?:png|jpe?g))\)/gi, (x, cap, p) => shotHtml(p)).replace(/\n/g, "<br>")}</div>` : `<div class="md">${mdLite(m.body)}</div>`}</div>`).join("")}</div>` : ""}
       ${waiting ? `<span class="xwait">${claudeOn() ? "Claude is replying…" : "Sent. Claude replies when a session connects to this project"}</span>` : ""}
       <form class="chatf" data-chat="${esc(i.h.id)}"><textarea data-chatin rows="1" maxlength="4000" placeholder="${ms.length ? "Reply…" : "Ask about this, add detail, or push back on Claude's suggestion…"}"></textarea><button class="btn primary">Send</button></form>
-      <div class="foot" style="margin:-4px 14px 8px">Enter sends · Shift+Enter for a new line · saved with the item</div></div>`;
+      ${attsHtml(i.h.id, "sent with your message")}<div class="foot" style="margin:-4px 14px 8px">Enter sends · Shift+Enter for a new line · paste or drop a picture to attach it · saved with the item</div></div>`;
   }
   function explainBox(i) {
     const lv = levels(i.h.id), pend = UI.pending[i.h.id];
@@ -1196,7 +1238,8 @@
       </div></div>
       <main>
         ${tr && !UI.item ? `<form class="qa" id="qa"><select id="qatype" aria-label="Type"><option value="bug">Bug</option><option value="feature">Feature</option><option value="task">Task</option></select>
-          <input id="qat" placeholder="Quick add to the inbox: what's wrong, or what's needed?" autocomplete="off" maxlength="200"><button class="btn primary">Add</button></form>
+          <input id="qat" placeholder="Quick add to the inbox: what's wrong, or what's needed? (paste a picture to attach it)" autocomplete="off" maxlength="200"><button class="btn primary">Add</button></form>
+        ${attsHtml("qa", "filed with the item when you click Add")}
         <div class="flash ${flashErr ? "err" : ""}">${esc(flashMsg)}</div>` : `<div style="height:22px"></div>`}
         ${bad.length ? `<div class="warnbox">Couldn't read ${bad.length} file${bad.length > 1 ? "s" : ""} (no header or no <code>id:</code>): ${bad.map(b => `<code>${esc(b)}</code>`).join(", ")}</div>` : ""}
         ${body}
@@ -1384,20 +1427,48 @@
   app.addEventListener("keydown", e => {
     if ("chatin" in e.target.dataset && e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); e.target.form.requestSubmit(); }
   });
-  async function sendChat(id, text) {
+  async function sendChat(id, text, pics) {
     const path = `chat/${id}.md`, cur = await FS.read(path);
     const base = cur && /^---/.test(cur) ? cur.replace(/\s*$/, "") + "\n\n" : `---\nid: ${id}\n---\n\n`;
-    await FS.write(path, base + `## you · ${stampNow()}\n${text.replace(/^(?=#)/gm, " ")}\n`);
-    await askClaude("chat", id, text);
-  }
+    const shots = pics && pics.length ? await savePics(id, pics) : [];
+    const msg = [text.replace(/^(?=#)/gm, " "), ...shots].filter(Boolean).join("\n");
+    await FS.write(path, base + `## you · ${stampNow()}\n${msg}\n`);
+    await askClaude("chat", id, [text, ...shots].filter(Boolean).join("\n"));
+  }
+  /* FEAT-008: paste (Ctrl+V) or drop a picture onto the quick-add box or a chat box; ✕ removes it */
+  const picKey = el => { const f = el && el.closest && el.closest("#qa, form[data-chat]"); return f ? (f.id === "qa" ? "qa" : f.dataset.chat) : null; };
+  const imagesIn = dt => [...((dt && dt.files) || [])].filter(f => /^image\//.test(f.type));
+  app.addEventListener("paste", e => {
+    const key = picKey(e.target), imgs = imagesIn(e.clipboardData); if (!key || !imgs.length) return;
+    e.preventDefault(); attach(key, imgs);
+  });
+  app.addEventListener("dragover", e => {
+    const key = picKey(e.target); if (!key || !hasFiles(e)) return;
+    e.preventDefault(); e.stopPropagation(); e.dataTransfer.dropEffect = "copy";
+    document.querySelectorAll(".qa.over, .chatf.over").forEach(x => x.classList.remove("over")); e.target.closest("#qa, form[data-chat]").classList.add("over");
+  });
+  app.addEventListener("dragleave", e => { const f = e.target.closest && e.target.closest("#qa, form[data-chat]"); if (f && !f.contains(e.relatedTarget)) f.classList.remove("over"); });
+  app.addEventListener("drop", e => {
+    const key = picKey(e.target); if (!key || !hasFiles(e)) return;
+    document.querySelectorAll(".qa.over, .chatf.over").forEach(x => x.classList.remove("over"));
+    const imgs = imagesIn(e.dataTransfer); if (!imgs.length) return;   /* not a picture: the drop zone takes it, as before */
+    e.preventDefault(); e.stopPropagation(); attach(key, imgs);
+  });
+  app.addEventListener("click", e => {
+    const b = e.target.closest("[data-attx]"); if (!b) return;
+    const arr = ATT[b.dataset.attx] || [], [a] = arr.splice(+b.dataset.k, 1);
+    if (a) URL.revokeObjectURL(a.url);
+    if (!arr.length) delete ATT[b.dataset.attx];
+    render();
+  });
   app.addEventListener("submit", e => {
     const cid = e.target.dataset.chat;
     if (cid) {
       e.preventDefault();
-      const ta = e.target.querySelector("[data-chatin]"), text = (ta.value || "").trim();
-      if (!text) return;
+      const ta = e.target.querySelector("[data-chatin]"), text = (ta.value || "").trim(), pics = ATT[cid] || [];
+      if (!text && !pics.length) return;
       ta.value = "";
-      run(() => sendChat(cid, text));
+      run(async () => { try { await sendChat(cid, text, pics); dropAtts(cid); } catch (err) { picSay(cid, "Couldn't send: " + err.message); throw err; } });
       return;
     }
     const r = e.target.dataset.reopen;
@@ -1532,7 +1603,8 @@
     e.preventDefault();
     const t = document.getElementById("qat"), title = t.value.trim(), type = document.getElementById("qatype").value;
     if (!title) return;
-    try { const id = await quickAdd(type, title); t.value = ""; flashMsg = `${id} added to the inbox`; flashErr = false; askClaude("triage", id); }
+    const pics = ATT.qa || [];
+    try { const id = await quickAdd(type, title, pics); t.value = ""; dropAtts("qa"); flashMsg = `${id} added to the inbox${pics.length ? ` with ${pics.length} picture${pics.length > 1 ? "s" : ""}` : ""}`; flashErr = false; askClaude("triage", id); }
     catch (err) { flashMsg = "Couldn't save: " + err.message; flashErr = true; }
     await refresh(true); render();
     setTimeout(() => { flashMsg = ""; render(); }, 4000);
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index 37cbcb8..68b84af 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -143,6 +143,11 @@ after handling every event**, or the page shows Claude as not connected.
    `.planner/shots/<ID>/` (git-ignored) and appears in the live panel under the step you were on, so the user sees
    the check as it happens. In `## Evidence`, put the picture right in the point it proves, on its own indented
    line: `  ![caption](shots/<ID>/<file>.png)` (the path `shot` printed). The review then shows it inline.
+   **Pictures from the user** are part of the report. The user can paste or drop a PNG or JPEG (up to 5 MB) into
+   quick add or a chat; the page saves it as `.planner/shots/<ID>/you-<time>.png` (through `POST /__fs/upload` in
+   server mode) and links it as `![your screenshot](shots/<ID>/…)` under the item's `## From you` section or in the
+   chat message. Open and look at every one of these pictures (read the file) when you triage, investigate or
+   answer: it often shows the bug better than the words do.
 6. When it's finished: commit on the branch, set `status: done`, replace `## Progress` with:
    - `## Summary`: 2–4 bullets in plain words: what changed for the user and why. The item page shows it first.
    - `## Evidence`: one `- ` bullet per claim the user can check on its own (a test run and its result, a
diff --git a/skill/planner/scripts/serve_board.py b/skill/planner/scripts/serve_board.py
index 4988f24..a837359 100644
--- a/skill/planner/scripts/serve_board.py
+++ b/skill/planner/scripts/serve_board.py
@@ -19,6 +19,8 @@ Two commands, both run by Claude as background tasks:
            GET  /planner                   -> the Tracker page (assets/tracker.html)
            GET  /__fs/list?dir=items       -> {"files": [{name, mtime}]}  (.md / .json only)
            GET  /__fs/read?path=items/X.md -> {"ok": true, "text": "..."}
+           POST /__fs/upload?path=shots/<ID>/<name>.png  (body: the image bytes) -> FEAT-008: a picture the
+                user pasted or dropped; PNG or JPEG only, into .planner/shots/<ID>/ only, up to 5 MB
            POST /__fs/write {path, text}   -> writes inside .planner only
            POST /__planner_event {event, item, note} -> an event that wakes Claude, or, when no session
                 is listening, a request in <planner>/queue that the next session's `wait` runs first
@@ -135,6 +137,31 @@ def serve(args):
             p = os.path.realpath(os.path.join(planner, rel))
             return p if p == planner or p.startswith(planner + os.sep) else None
 
+        def _upload(self):
+            """FEAT-008: a picture from the page, written to .planner/shots/<ID>/ and nowhere else."""
+            n = int(self.headers.get("Content-Length") or 0)
+            if n > MAX_BODY:
+                if n <= 4 * MAX_BODY:   # read it, so the page gets the answer instead of a reset
+                    while n > 0:
+                        n -= len(self.rfile.read(min(n, 65536)) or b"x" * n)
+                else:
+                    self.close_connection = True
+                return self._json(413, {"ok": False, "error": "pictures up to 5 MB"})
+            body = self.rfile.read(n) if n > 0 else b""
+            rel = ((parse_qs(urlparse(self.path).query).get("path") or [""])[0]).replace("\\", "/")
+            parts = rel.split("/")
+            p = self._fs_path(rel)
+            if not p or len(parts) != 3 or parts[0] != "shots" or parts[1].startswith(".") or SAFE.search(parts[1]) or SAFE.search(parts[2]) or not parts[2].lower().endswith(IMG_EXT):
+                return self._json(400, {"ok": False, "error": "only into shots/<ID>/"})
+            if not (body.startswith(b"\x89PNG\r\n\x1a\n") or body.startswith(b"\xff\xd8\xff")):
+                return self._json(400, {"ok": False, "error": "PNG or JPEG images only"})
+            os.makedirs(os.path.dirname(p), exist_ok=True)
+            tmp = p + ".tmp"
+            with open(tmp, "wb") as f:
+                f.write(body)
+            os.replace(tmp, p)
+            return self._json(200, {"ok": True, "path": rel})
+
         def do_GET(self):
             u = urlparse(self.path)
             q = parse_qs(u.query)
@@ -193,6 +220,8 @@ def serve(args):
             return super().do_GET()
 
         def do_POST(self):
+            if urlparse(self.path).path == "/__fs/upload":
+                return self._upload()
             try:
                 data = self._body()
             except Exception:
```
