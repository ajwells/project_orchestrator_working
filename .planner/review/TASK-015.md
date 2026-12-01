---
id: TASK-015
branch: item/TASK-015-test-failures
base: main
made: 2026-11-30 18:06
---

## Commits
07b0ef0 TASK-015: planner.py failure files test failures outside the item as inbox bugs; code blocks render

## Stat
 examples/msgdef/.planner/planner.html |  8 ++++++-
 skill/planner/SKILL.md                |  3 ++-
 skill/planner/assets/tracker.html     |  8 ++++++-
 skill/planner/references/tracker.md   | 17 ++++++++++++++
 skill/planner/scripts/planner.py      | 67 ++++++++++++++++++++++++++++++++++++++++++++++++++++++-
 5 files changed, 99 insertions(+), 4 deletions(-)

## Diff
````diff
diff --git a/examples/msgdef/.planner/planner.html b/examples/msgdef/.planner/planner.html
index 6752566..22e0c4a 100644
--- a/examples/msgdef/.planner/planner.html
+++ b/examples/msgdef/.planner/planner.html
@@ -157,6 +157,7 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  pre.code { background: var(--soft); border: 1px solid var(--line); border-radius: 8px; padding: 8px 12px; font: 12px/1.45 ui-monospace, Consolas, monospace; overflow-x: auto; max-height: 360px; margin: 6px 0; }
   .dropz { border: 1.5px dashed var(--line); border-radius: 12px; padding: 12px 14px; margin: 4px 0 18px; font-size: 13.5px; color: var(--muted); transition: background .15s, border-color .15s; }
   .dropz b { color: var(--ink); } .dropz.over { border-color: var(--accent); background: var(--accent-soft); }
   .drl { margin-top: 8px; display: flex; flex-direction: column; gap: 4px; } .dri { display: flex; gap: 8px; align-items: center; font-size: 13px; } .dri .sp { flex: 1; }
@@ -675,7 +676,7 @@
     }
     const k = Math.min(UI.ti || 0, inbox.length - 1), i = inbox[k];
     return out + `<div class="tcard">
-      <div class="tch"><span class="foot" style="margin:0">${k + 1} of ${inbox.length}${i.h.source ? ` · from ${esc(i.h.source)}` : ""}${i.h.created ? ` · ${esc(i.h.created)}` : ""}</span><span class="sp"></span>
+      <div class="tch"><span class="foot" style="margin:0">${k + 1} of ${inbox.length}${i.h.source ? ` · from ${esc(i.h.source === "claude-test" ? "a failing test run" : i.h.source)}` : ""}${i.h.found_during ? ` · found while working on ${esc(i.h.found_during)}` : ""}${i.h.created ? ` · ${esc(i.h.created)}` : ""}</span><span class="sp"></span>
         <button class="mini" data-tnav="-1" ${k === 0 ? "disabled" : ""}>←</button><button class="mini" data-tnav="1" ${k === inbox.length - 1 ? "disabled" : ""}>→</button></div>
       <div class="ih"><span class="iid ${typeOf(i)}">${esc(i.h.id)}</span><h2>${esc(i.h.title)}</h2></div>
       ${i.body.replace(/^##\s+History[\s\S]*$/mi, "").trim() ? `<div class="md">${mdLite(i.body.replace(/^##\s+History[\s\S]*$/mi, ""))}</div>` : ""}
@@ -716,9 +717,13 @@
     const tableHtml = rows => { const r = rows.filter(l => !/^\s*\|[\s:|-]+\|\s*$/.test(l)).map(cells), [h, ...b] = r;
       return `<div class="tw"><table class="mdt"><tr>${h.map(c => `<th>${inl(c)}</th>`).join("")}</tr>${b.map(row => `<tr>${row.map(c => `<td>${inl(c)}</td>`).join("")}</tr>`).join("")}</table></div>`; };
     const inl = s => esc(s).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>").replace(/(^|[\s(])\*([^*\s][^*]*)\*/g, "$1<i>$2</i>");
+    let code = null, fence = "";  /* any other fenced block: shown as plain text, escaped */
     for (const raw of String(body).split(/\r?\n/)) {
+      if (code) { if (raw.trim() === fence) { out.push(`<pre class="code">${esc(code.join("\n"))}</pre>`); code = null; } else code.push(raw); continue; }
       if (raw2) { if (/^\s*```\s*$/.test(raw)) { out.push(raw2.join("\n")); raw2 = null; } else raw2.push(raw); continue; }
       if (/^\s*```html\s*$/i.test(raw)) { if (ul) { out.push("</ul>"); ul = false; } raw2 = []; continue; }
+      const fm = /^\s*(`{3,})[\w-]*\s*$/.exec(raw);
+      if (fm) { if (ul) { out.push("</ul>"); ul = false; } if (tb) { out.push(tableHtml(tb)); tb = null; } code = []; fence = fm[1]; continue; }
       const line = raw.trimEnd();
       const tr = /^\s*\|.*\|\s*$/.test(line);
       if (!tr && tb) { out.push(tableHtml(tb)); tb = null; }
@@ -730,6 +735,7 @@
       else if (line.trim()) out.push(`<p>${inl(line)}</p>`);
     }
     if (raw2) out.push(raw2.join("\n"));
+    if (code) out.push(`<pre class="code">${esc(code.join("\n"))}</pre>`);
     if (tb) out.push(tableHtml(tb));
     if (ul) out.push("</ul>");
     return out.join("");
diff --git a/skill/planner/SKILL.md b/skill/planner/SKILL.md
index 7d41ada..839da0d 100644
--- a/skill/planner/SKILL.md
+++ b/skill/planner/SKILL.md
@@ -115,13 +115,14 @@ The page's buttons arrive as `planner-<event>-<ID>` events (details in the refer
 - `investigate`, `propose`, `evidence`: look into an item without changing code. Add a `## Findings`, `## Proposed fix` or `## Evidence gathered` section; an approved proposal arrives as `start`.
 - `drop`: the user dropped a log or capture. Draft inbox items from `drops/<id>.json`, each pointing at its lines, then a `drops/<id>.md` note.
 - `reopen`: a done item came back with a note. Fix it on the same branch and mark it done again.
+- A test run failing on something outside your item: don't fix it there, file it with `planner.py failure` (see the reference).
 - `merge`: the user verified an item that has a branch. Merge it into `main`.
 
 ## Files
 
 - `scripts/serve_board.py`: page server (Send, Explain, live status, Tracker files) and the event waiter.
 - `scripts/build_round.py`: ROUND data → page.
-- `scripts/planner.py`: `init`, `seed`, `session-start`, `hook` and `review` (an item branch's diff for its page).
+- `scripts/planner.py`: `init`, `seed`, `session-start`, `hook`, `review` (an item branch's diff for its page) and `failure` (a test failure outside your item → inbox).
 - `assets/round.html`: the one renderer behind every round, explore and plan page.
 - `assets/tracker.html`: the Tracker.
 - `references/rounds.md`: ROUND fields, question types, sketches, plan pages.
diff --git a/skill/planner/assets/tracker.html b/skill/planner/assets/tracker.html
index 6752566..22e0c4a 100644
--- a/skill/planner/assets/tracker.html
+++ b/skill/planner/assets/tracker.html
@@ -157,6 +157,7 @@
   .rhead { display: flex; align-items: center; gap: 8px; } .rhead .sub { flex: 1; }
   .ract { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; background: var(--soft); border-radius: 10px; padding: 10px 12px; margin: 12px 0; font-size: 13.5px; }
   .ract .sp { flex: 1; }
+  pre.code { background: var(--soft); border: 1px solid var(--line); border-radius: 8px; padding: 8px 12px; font: 12px/1.45 ui-monospace, Consolas, monospace; overflow-x: auto; max-height: 360px; margin: 6px 0; }
   .dropz { border: 1.5px dashed var(--line); border-radius: 12px; padding: 12px 14px; margin: 4px 0 18px; font-size: 13.5px; color: var(--muted); transition: background .15s, border-color .15s; }
   .dropz b { color: var(--ink); } .dropz.over { border-color: var(--accent); background: var(--accent-soft); }
   .drl { margin-top: 8px; display: flex; flex-direction: column; gap: 4px; } .dri { display: flex; gap: 8px; align-items: center; font-size: 13px; } .dri .sp { flex: 1; }
@@ -675,7 +676,7 @@
     }
     const k = Math.min(UI.ti || 0, inbox.length - 1), i = inbox[k];
     return out + `<div class="tcard">
-      <div class="tch"><span class="foot" style="margin:0">${k + 1} of ${inbox.length}${i.h.source ? ` · from ${esc(i.h.source)}` : ""}${i.h.created ? ` · ${esc(i.h.created)}` : ""}</span><span class="sp"></span>
+      <div class="tch"><span class="foot" style="margin:0">${k + 1} of ${inbox.length}${i.h.source ? ` · from ${esc(i.h.source === "claude-test" ? "a failing test run" : i.h.source)}` : ""}${i.h.found_during ? ` · found while working on ${esc(i.h.found_during)}` : ""}${i.h.created ? ` · ${esc(i.h.created)}` : ""}</span><span class="sp"></span>
         <button class="mini" data-tnav="-1" ${k === 0 ? "disabled" : ""}>←</button><button class="mini" data-tnav="1" ${k === inbox.length - 1 ? "disabled" : ""}>→</button></div>
       <div class="ih"><span class="iid ${typeOf(i)}">${esc(i.h.id)}</span><h2>${esc(i.h.title)}</h2></div>
       ${i.body.replace(/^##\s+History[\s\S]*$/mi, "").trim() ? `<div class="md">${mdLite(i.body.replace(/^##\s+History[\s\S]*$/mi, ""))}</div>` : ""}
@@ -716,9 +717,13 @@
     const tableHtml = rows => { const r = rows.filter(l => !/^\s*\|[\s:|-]+\|\s*$/.test(l)).map(cells), [h, ...b] = r;
       return `<div class="tw"><table class="mdt"><tr>${h.map(c => `<th>${inl(c)}</th>`).join("")}</tr>${b.map(row => `<tr>${row.map(c => `<td>${inl(c)}</td>`).join("")}</tr>`).join("")}</table></div>`; };
     const inl = s => esc(s).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>").replace(/(^|[\s(])\*([^*\s][^*]*)\*/g, "$1<i>$2</i>");
+    let code = null, fence = "";  /* any other fenced block: shown as plain text, escaped */
     for (const raw of String(body).split(/\r?\n/)) {
+      if (code) { if (raw.trim() === fence) { out.push(`<pre class="code">${esc(code.join("\n"))}</pre>`); code = null; } else code.push(raw); continue; }
       if (raw2) { if (/^\s*```\s*$/.test(raw)) { out.push(raw2.join("\n")); raw2 = null; } else raw2.push(raw); continue; }
       if (/^\s*```html\s*$/i.test(raw)) { if (ul) { out.push("</ul>"); ul = false; } raw2 = []; continue; }
+      const fm = /^\s*(`{3,})[\w-]*\s*$/.exec(raw);
+      if (fm) { if (ul) { out.push("</ul>"); ul = false; } if (tb) { out.push(tableHtml(tb)); tb = null; } code = []; fence = fm[1]; continue; }
       const line = raw.trimEnd();
       const tr = /^\s*\|.*\|\s*$/.test(line);
       if (!tr && tb) { out.push(tableHtml(tb)); tb = null; }
@@ -730,6 +735,7 @@
       else if (line.trim()) out.push(`<p>${inl(line)}</p>`);
     }
     if (raw2) out.push(raw2.join("\n"));
+    if (code) out.push(`<pre class="code">${esc(code.join("\n"))}</pre>`);
     if (tb) out.push(tableHtml(tb));
     if (ul) out.push("</ul>");
     return out.join("");
diff --git a/skill/planner/references/tracker.md b/skill/planner/references/tracker.md
index ee7176f..e560742 100644
--- a/skill/planner/references/tracker.md
+++ b/skill/planner/references/tracker.md
@@ -138,6 +138,23 @@ after handling every event**, or the page shows Claude as not connected.
 
 One item at a time: never start a second item while one is in doing, unless the user asked for parallel work.
 
+### Test failures outside the item
+
+When a test run you make while working on an item fails on something that item didn't cause
+(it fails on `main` too, or in code the item doesn't touch), don't fix it on the item's branch and
+don't drop it. File it:
+
+```
+py <skill>/scripts/planner.py failure --repo . --during <ID> --command "<command as run>" --exit <code> --output run.log \
+   --note "fails on main too" --links <milestone> --priority <p> --why "<one sentence>"
+```
+
+That drafts an inbox bug (`source: claude-test`, `found_during: <ID>`) holding the command, the
+first error line and the last 40 lines of output. The same failure again (same command and first
+error, ignoring numbers, addresses and quoted values) only adds a "seen again" line to the open
+item. Mention it in the item's progress note, then carry on. If the failure blocks the item, say
+so under **Blocked on** instead.
+
 To show progress while working on an item, report each step (the strip shows
 `Claude · BUG-014 · running tests (3/5)`), and say when you're finished:
 
diff --git a/skill/planner/scripts/planner.py b/skill/planner/scripts/planner.py
index b7648c8..c5d788f 100644
--- a/skill/planner/scripts/planner.py
+++ b/skill/planner/scripts/planner.py
@@ -325,6 +325,61 @@ def review(args):
     print(out)
 
 
+# the error line that names the failure: specific ones (AssertionError: …, panic: …) before summaries (FAILED, 1 failed)
+ERR_RES = [re.compile(r"\b\w*(Error|Exception)\b\s*:|\bassert(ion)?\b|\bpanic(ked)?\b|\bfatal\b", re.I),
+           re.compile(r"(error|exception|fail|failed|failure|traceback)", re.I)]
+NOISE_RE = re.compile(r"0x[0-9a-f]+|\d+(\.\d+)?|'[^']*'|\"[^\"]*\"|\s+", re.I)
+
+
+def failure(args):
+    """File a failing test run that is outside the item Claude is working on as an inbox bug.
+    The same failure again (same command, same first error line once numbers, addresses and
+    quoted values are stripped) adds a "seen again" line to the open item instead of a new one."""
+    repo = os.path.abspath(args.repo)
+    root = os.path.join(repo, ".planner")
+    out = sys.stdin.read() if args.output == "-" else open(args.output, encoding="utf-8", errors="replace").read()
+    lines = out.rstrip("\n").split("\n")
+    first = next((l.strip() for rx in ERR_RES for l in lines if rx.search(l)), lines[-1].strip() if lines else "")
+    import hashlib
+    key = hashlib.sha1((args.run_cmd.strip() + "|" + NOISE_RE.sub(" ", first).strip().lower()).encode()).hexdigest()[:10]
+    now = datetime.now()
+    when = f"{now:%Y-%m-%d %H:%M}"
+    during = f" while working on {args.during}" if args.during else ""
+    for h, body in items(root):
+        if h.get("failure_key") == key and h.get("status") not in ("verified", "dismissed", "merged"):
+            path = os.path.join(root, "items", h["id"] + ".md")
+            text = open(path, encoding="utf-8").read().rstrip("\n")
+            text += f"\n- {when} Claude saw the same failure again{during} (exit {args.exit})\n"
+            with open(path, "w", encoding="utf-8", newline="\n") as fh:
+                fh.write(text)
+            print(f"{h['id']} (seen again)")
+            return
+    used = [int(h["id"].split("-")[1]) for h, _ in items(root) if h.get("id", "").startswith("BUG-") and h["id"].split("-")[1].isdigit()]
+    n = max(used, default=0) + 1
+    while os.path.exists(os.path.join(root, "items", f"BUG-{n:03d}.md")):
+        n += 1
+    iid = f"BUG-{n:03d}"
+    clean = re.sub(r"^[A-Z]\s{2,}", "", first)  # pytest's "E   " marker
+    title = args.title or ("Test failure: " + clean)[:120]
+    tail = "\n".join(lines[-args.tail:])
+    fence = "````" if "```" in tail else "```"
+    h = {"id": iid, "type": "bug", "title": title, "status": "inbox", "source": "claude-test",
+         "created": f"{now:%Y-%m-%d}", "failure_key": key}
+    if args.during:
+        h["found_during"] = args.during
+    if args.links:
+        h["suggest_links"] = args.links
+    if args.priority:
+        h["suggest_priority"] = args.priority
+    if args.why:
+        h["suggest_why"] = args.why
+    body = (f"\n## Failure\n- Command: `{args.run_cmd}` (exit {args.exit}){during}\n- First error: `{clean[:300]}`\n"
+            + (f"- {args.note}\n" if args.note else "")
+            + f"\n{fence}text\n{tail}\n{fence}\n\n## History\n- {when} filed by Claude from a failing test run{during}\n")
+    write_new(os.path.join(root, "items", iid + ".md"), header(h, body))
+    print(iid)
+
+
 def main():
     ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
     sub = ap.add_subparsers(dest="cmd", required=True)
@@ -340,6 +395,16 @@ def main():
     ss.add_argument("--repo", required=True)
     hk = sub.add_parser("hook", help="install the session-start hook in <repo>/.claude/settings.local.json")
     hk.add_argument("--repo", required=True)
+    fl = sub.add_parser("failure", help="file a failing test run outside the current item as an inbox bug (or note a repeat)")
+    fl.add_argument("--repo", required=True)
+    fl.add_argument("--command", dest="run_cmd", required=True, help="the command that failed, exactly as run")
+    fl.add_argument("--exit", default="1", help="its exit code")
+    fl.add_argument("--output", default="-", help="file with the run's output, or - for stdin")
+    fl.add_argument("--during", help="the item Claude was working on")
+    fl.add_argument("--title", help="default: 'Test failure: <first error line>'")
+    fl.add_argument("--note", help="one line on why it's not part of --during")
+    fl.add_argument("--links"); fl.add_argument("--priority"); fl.add_argument("--why")
+    fl.add_argument("--tail", type=int, default=40, help="lines of output to keep")
     rv = sub.add_parser("review", help="write .planner/review/<ID>.md (the item branch's diff) for the item page")
     rv.add_argument("--repo", required=True)
     rv.add_argument("--item", required=True)
@@ -348,7 +413,7 @@ def main():
     args = ap.parse_args()
     if not os.path.isfile(PAGE):
         sys.exit(f"missing {PAGE}")
-    return {"init": init, "seed": seed, "session-start": session_start, "hook": hook, "review": review}[args.cmd](args)
+    return {"init": init, "seed": seed, "session-start": session_start, "hook": hook, "review": review, "failure": failure}[args.cmd](args)
 
 
 if __name__ == "__main__":
````
