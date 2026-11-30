---
id: TASK-013
branch: item/TASK-013-evidence
base: main
made: 2026-11-30 17:54
---

## Commits
7e43e89 TASK-013: evidence points you tick one by one, Not convinced quotes the point into Reopen

## Stat
 examples/msgdef/.planner/planner.html | 63 +++++++++++++++++++++++++++++++++++++++++++++++++++----
 skill/planner/assets/tracker.html     | 63 +++++++++++++++++++++++++++++++++++++++++++++++++++----
 skill/planner/references/tracker.md   |  6 +++++-
 3 files changed, 123 insertions(+), 9 deletions(-)

## Diff
```diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index 898d5d9..889a824 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -157,6 +157,15 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .evh { display: flex; gap: 8px; align-items: center; margin: 12px 0 6px; font-size: 14px; } .evh .sp { flex: 1; } .evh small { color: var(--muted); }
+  .rbtn.sm { padding: 3px 9px; font-size: 12px; font-weight: 500; }
+  .evl { display: flex; flex-direction: column; gap: 6px; }
+  .evp { display: flex; gap: 10px; align-items: flex-start; background: var(--card); border: 1px solid var(--line); border-radius: 9px; padding: 8px 10px; }
+  .evp .md { flex: 1; min-width: 0; } .evp .md p { margin: 0; }
+  .evp.ok { border-color: var(--good); } .evp.ok .md { color: var(--muted); }
+  .evc { flex: none; width: 22px; height: 22px; border-radius: 6px; border: 1.5px solid var(--muted); background: var(--card); color: #fff; font-weight: 700; cursor: pointer; padding: 0; line-height: 1; }
+  .evp.ok .evc { background: var(--good); border-color: var(--good); }
+  .evf { font-size: 11.5px; color: var(--muted); margin-top: 2px; } .evo { margin-top: 8px; }
   .work .xask { flex-wrap: wrap; } .work .ract.prop { background: var(--accent-soft); }
   .rvcard { border: 1px solid var(--good); background: var(--good-soft); border-radius: 12px; padding: 12px 14px 4px; margin: 12px 0; }
   .rvcard .rvt { font: 700 12px var(--ui); text-transform: uppercase; letter-spacing: .05em; color: var(--good); }
@@ -693,14 +702,43 @@
       ${diffHtml(diff)}${cut ? `<p class="none">The diff is cut short here; the rest is in git (<code>git diff ${esc(r.h.base || "main")}...${esc(r.h.branch || "")}</code>).</p>` : ""}</div>`;
   }
   /* done item: what Claude says changed (Summary, else Evidence), the decision, the diff, the rest */
+  /* evidence points: the top-level "- " bullets of ## Evidence (and ## Evidence gathered …), each with its continuation lines.
+     Accepting one stores a short hash of its text in the header (accepted: h1,h2), so an edited point needs a fresh look. */
+  const hashOf = s => { let h = 5381; for (const ch of s.trim()) h = ((h * 33) ^ ch.charCodeAt(0)) >>> 0; return h.toString(36).slice(0, 6); };
+  function evidencePoints(ss) {
+    const pts = [], other = [];
+    for (const s of ss.filter(s => /^evidence\b/i.test(s.h))) {
+      const gathered = !/^evidence$/i.test(s.h);
+      let cur = null;
+      for (const line of s.text.split("\n")) {
+        if (/^- /.test(line)) { cur = { text: line.slice(2), from: gathered ? s.h : "" }; pts.push(cur); }
+        else if (cur && /^\s+\S/.test(line)) cur.text += "\n" + line.trim();
+        else { cur = null; if (line.trim()) other.push(line); }
+      }
+    }
+    pts.forEach(pt => pt.key = hashOf(pt.text));
+    return { pts, other: other.join("\n") };
+  }
+  function evidenceBox(i, ev) {
+    if (!ev.pts.length) return ev.other ? `<div class="md">${mdLite(ev.other)}</div>` : `<p class="none">Claude listed no evidence. Ask for some with <b>Gather evidence</b> below, or Reopen.</p>`;
+    const acc = list(i.h.accepted), n = ev.pts.filter(pt => acc.includes(pt.key)).length;
+    return `<div class="evh"><b>Evidence</b><span class="sp"></span><small>${n === ev.pts.length ? "✓ You accepted all of it" : `${n} of ${ev.pts.length} accepted`}</small>${n < ev.pts.length ? `<button class="rbtn sm" data-accall="${esc(i.h.id)}">Accept all</button>` : ""}</div>
+      <div class="evl">${ev.pts.map(pt => { const ok = acc.includes(pt.key); return `<div class="evp ${ok ? "ok" : ""}">
+        <button class="evc" data-accept="${esc(i.h.id)}" data-key="${pt.key}" title="${ok ? "Undo" : "I've checked this and it holds"}">${ok ? "✓" : ""}</button>
+        <div class="md">${mdLite(pt.text)}${pt.from ? `<div class="evf">${esc(pt.from)}</div>` : ""}</div>
+        ${ok ? "" : `<button class="rbtn sm" data-doubt="${esc(i.h.id)}" data-key="${pt.key}" title="Send it back to Claude with this point quoted">Not convinced</button>`}</div>`; }).join("")}</div>
+      ${ev.other ? `<div class="md evo">${mdLite(ev.other)}</div>` : ""}`;
+  }
   function reviewPanel(i) {
     const ss = sections(i.body);
-    const top = ss.find(s => /^summary$/i.test(s.h)) || ss.find(s => /^evidence$/i.test(s.h));
-    const rest = ss.filter(s => s !== top && !/^history$/i.test(s.h)), hist = ss.find(s => /^history$/i.test(s.h));
+    const top = ss.find(s => /^summary$/i.test(s.h)), ev = evidencePoints(ss);
+    const rest = ss.filter(s => s !== top && !/^evidence\b/i.test(s.h) && !/^history$/i.test(s.h)), hist = ss.find(s => /^history$/i.test(s.h));
     const merges = i.h.branch && !/merged/.test(i.h.branch);
+    const acc = list(i.h.accepted), all = ev.pts.length && ev.pts.every(pt => acc.includes(pt.key));
     return `<div class="rvcard"><div class="rvt">Ready for your review</div>
-        <div class="md">${top ? mdLite(top.text) : `<p class="none">Claude left no summary. Check the changes below.</p>`}</div>
-        <div class="ract"><span>${merges ? `<b>Merge &amp; done</b> merges <code>${esc(i.h.branch)}</code> into main and closes the item.` : "Looks right?"}</span><span class="sp"></span>
+        <div class="md">${top ? mdLite(top.text) : `<p class="none">Claude left no summary. Check the evidence and the changes below.</p>`}</div>
+        ${evidenceBox(i, ev)}
+        <div class="ract"><span>${all ? "You accepted the evidence. " : ""}${merges ? `<b>Merge &amp; done</b> merges <code>${esc(i.h.branch)}</code> into main and closes the item.` : "Looks right?"}</span><span class="sp"></span>
           ${verifyBtn(i)}<button class="rbtn" data-reopenask="${esc(i.h.id)}" title="Send it back with a note">Reopen</button></div>
         ${UI.reopening === i.h.id ? reopenForm(i) : ""}</div>
       ${i.h.branch ? `<h4 class="ch4">What changed</h4>${changesBox(i)}` : ""}
@@ -866,6 +904,23 @@
     else if (d.notthis) {
       const t = document.querySelector("[data-chatin]"); if (t) { t.value = t.value || "About the proposed fix: "; t.focus(); t.scrollIntoView({ block: "center" }); }
     }
+    else if (d.accept || d.accall) {
+      const i = I.find(x => x.h.id === (d.accept || d.accall)); if (!i) return;
+      const pts = evidencePoints(sections(i.body)).pts, acc = new Set(list(i.h.accepted).filter(k => pts.some(pt => pt.key === k)));
+      if (d.accall) pts.forEach(pt => acc.add(pt.key));
+      else if (acc.has(d.key)) acc.delete(d.key);
+      else acc.add(d.key);
+      const full = pts.length && pts.every(pt => acc.has(pt.key));
+      run(() => saveItem(i, { accepted: [...acc].join(",") || null }, full ? "you accepted all the evidence" : null));
+    }
+    else if (d.doubt) {
+      const i = I.find(x => x.h.id === d.doubt); if (!i) return;
+      const pt = evidencePoints(sections(i.body)).pts.find(pt => pt.key === d.key);
+      UI.reopening = i.h.id; saveUI(); render();
+      const f = document.querySelector("[data-rnote]");
+      const s = (pt ? pt.text : "").split("\n")[0].replace(/[*`]/g, ""), q = s.length > 90 ? s.slice(0, 90).replace(/\s+\S*$/, "") + "…" : s;
+      if (f) { f.value = `Not convinced by "${q}": `; f.focus(); f.setSelectionRange(f.value.length, f.value.length); }
+    }
     else if (d.verify) {
       const i = I.find(x => x.h.id === d.verify); if (!i) return;
       UI.reopening = null;
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index 898d5d9..889a824 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -157,6 +157,15 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  .evh { display: flex; gap: 8px; align-items: center; margin: 12px 0 6px; font-size: 14px; } .evh .sp { flex: 1; } .evh small { color: var(--muted); }
+  .rbtn.sm { padding: 3px 9px; font-size: 12px; font-weight: 500; }
+  .evl { display: flex; flex-direction: column; gap: 6px; }
+  .evp { display: flex; gap: 10px; align-items: flex-start; background: var(--card); border: 1px solid var(--line); border-radius: 9px; padding: 8px 10px; }
+  .evp .md { flex: 1; min-width: 0; } .evp .md p { margin: 0; }
+  .evp.ok { border-color: var(--good); } .evp.ok .md { color: var(--muted); }
+  .evc { flex: none; width: 22px; height: 22px; border-radius: 6px; border: 1.5px solid var(--muted); background: var(--card); color: #fff; font-weight: 700; cursor: pointer; padding: 0; line-height: 1; }
+  .evp.ok .evc { background: var(--good); border-color: var(--good); }
+  .evf { font-size: 11.5px; color: var(--muted); margin-top: 2px; } .evo { margin-top: 8px; }
   .work .xask { flex-wrap: wrap; } .work .ract.prop { background: var(--accent-soft); }
   .rvcard { border: 1px solid var(--good); background: var(--good-soft); border-radius: 12px; padding: 12px 14px 4px; margin: 12px 0; }
   .rvcard .rvt { font: 700 12px var(--ui); text-transform: uppercase; letter-spacing: .05em; color: var(--good); }
@@ -693,14 +702,43 @@
       ${diffHtml(diff)}${cut ? `<p class="none">The diff is cut short here; the rest is in git (<code>git diff ${esc(r.h.base || "main")}...${esc(r.h.branch || "")}</code>).</p>` : ""}</div>`;
   }
   /* done item: what Claude says changed (Summary, else Evidence), the decision, the diff, the rest */
+  /* evidence points: the top-level "- " bullets of ## Evidence (and ## Evidence gathered …), each with its continuation lines.
+     Accepting one stores a short hash of its text in the header (accepted: h1,h2), so an edited point needs a fresh look. */
+  const hashOf = s => { let h = 5381; for (const ch of s.trim()) h = ((h * 33) ^ ch.charCodeAt(0)) >>> 0; return h.toString(36).slice(0, 6); };
+  function evidencePoints(ss) {
+    const pts = [], other = [];
+    for (const s of ss.filter(s => /^evidence\b/i.test(s.h))) {
+      const gathered = !/^evidence$/i.test(s.h);
+      let cur = null;
+      for (const line of s.text.split("\n")) {
+        if (/^- /.test(line)) { cur = { text: line.slice(2), from: gathered ? s.h : "" }; pts.push(cur); }
+        else if (cur && /^\s+\S/.test(line)) cur.text += "\n" + line.trim();
+        else { cur = null; if (line.trim()) other.push(line); }
+      }
+    }
+    pts.forEach(pt => pt.key = hashOf(pt.text));
+    return { pts, other: other.join("\n") };
+  }
+  function evidenceBox(i, ev) {
+    if (!ev.pts.length) return ev.other ? `<div class="md">${mdLite(ev.other)}</div>` : `<p class="none">Claude listed no evidence. Ask for some with <b>Gather evidence</b> below, or Reopen.</p>`;
+    const acc = list(i.h.accepted), n = ev.pts.filter(pt => acc.includes(pt.key)).length;
+    return `<div class="evh"><b>Evidence</b><span class="sp"></span><small>${n === ev.pts.length ? "✓ You accepted all of it" : `${n} of ${ev.pts.length} accepted`}</small>${n < ev.pts.length ? `<button class="rbtn sm" data-accall="${esc(i.h.id)}">Accept all</button>` : ""}</div>
+      <div class="evl">${ev.pts.map(pt => { const ok = acc.includes(pt.key); return `<div class="evp ${ok ? "ok" : ""}">
+        <button class="evc" data-accept="${esc(i.h.id)}" data-key="${pt.key}" title="${ok ? "Undo" : "I've checked this and it holds"}">${ok ? "✓" : ""}</button>
+        <div class="md">${mdLite(pt.text)}${pt.from ? `<div class="evf">${esc(pt.from)}</div>` : ""}</div>
+        ${ok ? "" : `<button class="rbtn sm" data-doubt="${esc(i.h.id)}" data-key="${pt.key}" title="Send it back to Claude with this point quoted">Not convinced</button>`}</div>`; }).join("")}</div>
+      ${ev.other ? `<div class="md evo">${mdLite(ev.other)}</div>` : ""}`;
+  }
   function reviewPanel(i) {
     const ss = sections(i.body);
-    const top = ss.find(s => /^summary$/i.test(s.h)) || ss.find(s => /^evidence$/i.test(s.h));
-    const rest = ss.filter(s => s !== top && !/^history$/i.test(s.h)), hist = ss.find(s => /^history$/i.test(s.h));
+    const top = ss.find(s => /^summary$/i.test(s.h)), ev = evidencePoints(ss);
+    const rest = ss.filter(s => s !== top && !/^evidence\b/i.test(s.h) && !/^history$/i.test(s.h)), hist = ss.find(s => /^history$/i.test(s.h));
     const merges = i.h.branch && !/merged/.test(i.h.branch);
+    const acc = list(i.h.accepted), all = ev.pts.length && ev.pts.every(pt => acc.includes(pt.key));
     return `<div class="rvcard"><div class="rvt">Ready for your review</div>
-        <div class="md">${top ? mdLite(top.text) : `<p class="none">Claude left no summary. Check the changes below.</p>`}</div>
-        <div class="ract"><span>${merges ? `<b>Merge &amp; done</b> merges <code>${esc(i.h.branch)}</code> into main and closes the item.` : "Looks right?"}</span><span class="sp"></span>
+        <div class="md">${top ? mdLite(top.text) : `<p class="none">Claude left no summary. Check the evidence and the changes below.</p>`}</div>
+        ${evidenceBox(i, ev)}
+        <div class="ract"><span>${all ? "You accepted the evidence. " : ""}${merges ? `<b>Merge &amp; done</b> merges <code>${esc(i.h.branch)}</code> into main and closes the item.` : "Looks right?"}</span><span class="sp"></span>
           ${verifyBtn(i)}<button class="rbtn" data-reopenask="${esc(i.h.id)}" title="Send it back with a note">Reopen</button></div>
         ${UI.reopening === i.h.id ? reopenForm(i) : ""}</div>
       ${i.h.branch ? `<h4 class="ch4">What changed</h4>${changesBox(i)}` : ""}
@@ -866,6 +904,23 @@
     else if (d.notthis) {
       const t = document.querySelector("[data-chatin]"); if (t) { t.value = t.value || "About the proposed fix: "; t.focus(); t.scrollIntoView({ block: "center" }); }
     }
+    else if (d.accept || d.accall) {
+      const i = I.find(x => x.h.id === (d.accept || d.accall)); if (!i) return;
+      const pts = evidencePoints(sections(i.body)).pts, acc = new Set(list(i.h.accepted).filter(k => pts.some(pt => pt.key === k)));
+      if (d.accall) pts.forEach(pt => acc.add(pt.key));
+      else if (acc.has(d.key)) acc.delete(d.key);
+      else acc.add(d.key);
+      const full = pts.length && pts.every(pt => acc.has(pt.key));
+      run(() => saveItem(i, { accepted: [...acc].join(",") || null }, full ? "you accepted all the evidence" : null));
+    }
+    else if (d.doubt) {
+      const i = I.find(x => x.h.id === d.doubt); if (!i) return;
+      const pt = evidencePoints(sections(i.body)).pts.find(pt => pt.key === d.key);
+      UI.reopening = i.h.id; saveUI(); render();
+      const f = document.querySelector("[data-rnote]");
+      const s = (pt ? pt.text : "").split("\n")[0].replace(/[*`]/g, ""), q = s.length > 90 ? s.slice(0, 90).replace(/\s+\S*$/, "") + "…" : s;
+      if (f) { f.value = `Not convinced by "${q}": `; f.focus(); f.setSelectionRange(f.value.length, f.value.length); }
+    }
     else if (d.verify) {
       const i = I.find(x => x.h.id === d.verify); if (!i) return;
       UI.reopening = null;
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index f9dbbaa..008f610 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -123,7 +123,11 @@ after handling every event**, or the page shows Claude as not connected.
 5. Report each step with `serve_board.py progress` (below), so the strip shows `Claude · <ID> · <step>`.
 6. When it's finished: commit on the branch, set `status: done`, replace `## Progress` with:
    - `## Summary`: 2–4 bullets in plain words: what changed for the user and why. The item page shows it first.
-   - `## Evidence`: tests run, what you checked, and how the user can check it.
+   - `## Evidence`: one `- ` bullet per claim the user can check on its own (a test run and its result, a
+     screenshot or replay you looked at, steps to reproduce). The review shows each bullet with **✓** and
+     **Not convinced**. Accepted bullets are stored as short hashes in `accepted:` (the user's field: never set it).
+     Editing a bullet's text clears its tick, so after a reopen rewrite only the points that changed.
+     Lines that aren't bullets (such as **To check:**) show under the list.
 
    Then save the diff for the page: `py <skill>/scripts/planner.py review --repo . --item <ID>` (writes
    `review/<ID>.md`; run it again after any later commit on the branch). It waits in To review, where
```
