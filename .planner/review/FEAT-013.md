---
id: FEAT-013
branch: item/FEAT-013-update-the-triage-displays-wit
base: main
made: 2026-12-01 20:54
---

## Commits
3e59735 FEAT-013: Claude's answers as coloured boxes; newest open, older folded as replaced; approved badge; Claude suggests in gold

## Stat
 skill/planner/assets/tracker.html | 44 ++++++++++++++++++++++++++++++++++++++++----
 1 file changed, 40 insertions(+), 4 deletions(-)

## Diff
````diff
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index fc3efd9..ad3d719 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -199,6 +199,18 @@
   button.badge { border: 0; cursor: pointer; }
   /* T1 */
   .sugg { background: var(--accent-soft); border-radius: 10px; padding: 10px 14px; margin: 12px 0; font-size: 13.5px; }
+  /* FEAT-013: each kind of answer from Claude in its own tinted box; the newest of a kind open, older ones folded */
+  .ans, .sugg:not(.none2) { --c: #4f8cc9; border: 1px solid color-mix(in srgb, var(--c) 45%, transparent); border-left: 4px solid var(--c);
+    background: color-mix(in srgb, var(--c) 8%, transparent); border-radius: 10px; margin: 12px 0; font-size: 13.5px; }
+  .ans { padding: 0; } .ans > summary { list-style: none; cursor: pointer; padding: 8px 14px; display: flex; gap: 8px; align-items: baseline; flex-wrap: wrap; }
+  .ans > summary::-webkit-details-marker { display: none; }
+  .ans > summary::before { content: "▸"; color: var(--c); font-size: 11px; } .ans[open] > summary::before { content: "▾"; }
+  .ans .al, .sugg:not(.none2) .sh { color: var(--c); font-size: 11.5px; font-weight: 700; text-transform: uppercase; letter-spacing: .04em; }
+  .ans .a1 { flex-basis: 100%; color: var(--muted); font-size: 13px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; padding-left: 16px; }
+  .ans[open] .a1 { display: none; }
+  .ans .arep { font-size: 11.5px; color: var(--muted); } .ans .abadge { font-size: 11px; font-weight: 600; border-radius: 999px; padding: 0 8px; background: var(--good-soft); color: var(--good); }
+  .ans > .md { padding: 0 14px 10px; }
+  .ans.find { --c: #4f8cc9; } .ans.prop { --c: #9b6fd0; } .ans.evid { --c: #2aa198; } .sugg:not(.none2) { --c: #c9a227; }
   .sugg.none2 { background: var(--soft); color: var(--muted); display: flex; gap: 10px; align-items: center; justify-content: space-between; }
   .sh { font-size: 11.5px; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; color: var(--accent); margin-bottom: 4px; }
   .kv.sk { border: 0; margin: 0; padding: 0; grid-template-columns: 80px 1fr; }
@@ -1083,7 +1095,7 @@
     if (!(s.suggest_links || s.suggest_priority || s.suggest_dup || s.suggest_why))
       return `<div class="sugg none2">${claudeOn() ? "Claude hasn't looked at this yet. It was asked when the item arrived; suggestions appear here by themselves." : "Claude hasn't looked at this yet. It will when a session connects, or decide yourself below."}
         ${claudeOn() ? `<button class="mini" data-ask="${esc(i.h.id)}">Ask again</button>` : ""}</div>`;
-    return `<div class="sugg"><div class="sh">Claude suggests</div><div class="kv sk">
+    return `<div class="sugg"><div class="sh">Claude suggests · triage</div><div class="kv sk">
       ${s.suggest_type ? `<span>type</span><span>${esc(s.suggest_type)}</span>` : ""}
       ${s.suggest_links ? `<span>links</span><span>${esc(s.suggest_links)}</span>` : ""}
       ${s.suggest_priority ? `<span>priority</span><span>${esc(s.suggest_priority)}</span>` : ""}
@@ -1148,7 +1160,7 @@
       <div class="tch"><span class="foot" style="margin:0">${k + 1} of ${inbox.length}${i.h.source ? ` · from ${esc(i.h.source === "claude-test" ? "a failing test run" : i.h.source)}` : ""}${i.h.found_during ? ` · found while working on ${esc(i.h.found_during)}` : ""}${i.h.created ? ` · ${esc(i.h.created)}` : ""}</span><span class="sp"></span>
         <button class="mini" data-tnav="-1" ${k === 0 ? "disabled" : ""}>←</button><button class="mini" data-tnav="1" ${k === inbox.length - 1 ? "disabled" : ""}>→</button></div>
       <div class="ih"><span class="iid ${typeOf(i)}">${esc(i.h.id)}</span><h2>${esc(i.h.title)}</h2></div>
-      ${i.body.replace(/^##\s+History[\s\S]*$/mi, "").trim() ? `<div class="md">${mdLite(i.body.replace(/^##\s+History[\s\S]*$/mi, ""))}</div>` : ""}
+      ${i.body.replace(/^##\s+History[\s\S]*$/mi, "").trim() ? `<div class="md">${bodyHtml(i, i.body.replace(/^##\s+History[\s\S]*$/mi, ""))}</div>` : ""}
       ${UI.editing === i.h.id ? editForm(i, true) : dropExcerpt(i) + suggestBox(i) + explainBox(i) + workBox(i) + chatBox(i) + `
       <div class="tact" style="margin-top:14px"><button class="btn primary" data-tri="accept" data-id="${esc(i.h.id)}">${i.h.suggest_links || i.h.suggest_priority ? "Accept" : "Plan it"}</button>
         <button class="btn" data-tri="edit" data-id="${esc(i.h.id)}">Edit</button>
@@ -1308,6 +1320,30 @@
     return out.filter(s => s.h || s.lines.join("").trim()).map(s => ({ h: s.h, text: s.lines.join("\n").trim() }));
   }
   const joinSecs = ss => ss.map(s => (s.h ? `## ${s.h}\n` : "") + s.text).join("\n\n");
+  /* FEAT-013: an item's text with Claude's answers (## Findings / Proposed fix / Evidence gathered · time) as coloured boxes.
+     The newest of each kind starts open, older ones folded to their first line with "replaced by …"; the approved proposal has a badge */
+  const ANS = [["Findings", "find"], ["Proposed fix", "prop"], ["Evidence gathered", "evid"]];
+  const reEsc = s => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
+  function bodyHtml(i, body) {
+    const ss = sections(String(body || "").replace(/\r\n/g, "\n")), kindOf = h => ANS.find(([k]) => new RegExp("^" + k + "\\b", "i").test(h));
+    if (!ss.some(s => kindOf(s.h))) return mdLite(body);
+    const last = {}; ss.forEach((s, n) => { const k = kindOf(s.h); if (k) last[k[0]] = n; });
+    const out = []; let buf = [];
+    const flush = () => { if (buf.length) { out.push(mdLite(joinSecs(buf))); buf = []; } };
+    ss.forEach((s, n) => {
+      const k = kindOf(s.h); if (!k) { buf.push(s); return; }
+      flush();
+      const newest = last[k[0]] === n, approved = k[0] === "Proposed fix" && (i.h.approved || "") === s.h;
+      const when = approved && (String(i.body).match(new RegExp("^- \\S+ (\\d\\d:\\d\\d) you approved[^\\n]*" + reEsc(s.h), "m")) || [])[1];
+      const first = (s.text.split("\n").find(l => l.trim() && !/^```/.test(l.trim())) || "").replace(/[*`#>]/g, "").replace(/^\s*[-|]\s*/, "").trim();
+      out.push(`<details class="ans ${k[1]}" data-ans="${esc(i.h.id + " " + s.h)}"${newest ? " open" : ""}><summary><span class="al">${esc(s.h)}</span>`
+        + (approved ? `<span class="abadge">approved${when ? " " + esc(when) : ""}</span>` : "")
+        + (newest ? "" : `<span class="arep">replaced by ${esc(ss[last[k[0]]].h)}</span>`)
+        + `<span class="a1">${esc(first.length > 160 ? first.slice(0, 160) + "…" : first)}</span></summary><div class="md">${mdLite(s.text)}</div></details>`);
+    });
+    flush();
+    return out.join("");
+  }
   /* a git diff as one collapsible block per file, lines coloured */
   function diffHtml(diff) {
     const files = diff.split(/^(?=diff --git )/m).filter(s => s.startsWith("diff --git"));
@@ -1379,7 +1415,7 @@
           ${verifyBtn(i)}<button class="rbtn" data-reopenask="${esc(i.h.id)}" title="Send it back with a note">Reopen</button></div>
         ${UI.reopening === i.h.id ? reopenForm(i) : ""}</div>
       ${i.h.branch ? `<h4 class="ch4">What changed</h4>${changesBox(i)}` : ""}
-      ${rest.length ? `<h4 class="ch4">Details</h4><div class="md">${mdLite(joinSecs(rest))}</div>` : ""}
+      ${rest.length ? `<h4 class="ch4">Details</h4><div class="md">${bodyHtml(i, joinSecs(rest))}</div>` : ""}
       <details class="dhist"><summary>Fields</summary><div class="kv">${Object.keys(i.h).filter(k => !["id", "title", "seed"].includes(k) && !SUGGEST.includes(k)).map(k => `<span>${esc(k)}</span><span>${esc(i.h[k])}</span>`).join("")}</div></details>
       ${howItWent(i)}
       ${hist ? `<details class="dhist"><summary>History</summary><div class="md">${mdLite(hist.text)}</div></details>` : ""}`;
@@ -1397,7 +1433,7 @@
         ${dropExcerpt(i)}
         ${i.h.status === "inbox" ? suggestBox(i) : ""}
         ${i.h.status === "done" && UI.editing !== i.h.id ? reviewPanel(i)
-          : `<div class="md">${mdLite(i.body) || `<p class="none">No details yet.</p>`}</div>`}
+          : `<div class="md">${bodyHtml(i, i.body) || `<p class="none">No details yet.</p>`}</div>`}
         ${workBox(i)}<h4 style="margin:18px 0 4px;font-size:14px">Claude's explanation</h4>${explainBox(i)}${chatBox(i)}
         <p class="foot">File: <code>.planner/${esc(i.file)}</code>${R[i.h.id] ? ` · changes: <code>.planner/review/${esc(i.h.id)}.md</code>` : ""}</p></div>`;
   }
````
