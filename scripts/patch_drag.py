"""Make ranked lists in a round page drag-and-drop (mouse, pen and touch).

Idempotent: running it twice changes nothing. The ↑/↓ buttons stay as a
keyboard-friendly fallback.

    py scripts/patch_drag.py mockups/track-d8.html [more pages...]
"""
import sys

MARK = "/* drag-rank */"

CSS = """  /* drag-rank */
  .rank li { cursor: grab; user-select: none; touch-action: none; transition: box-shadow .12s, border-color .12s; }
  .rank li:hover { border-color: color-mix(in srgb, var(--accent) 45%, var(--line)); }
  .rank li.dragging { cursor: grabbing; border-color: var(--accent); box-shadow: 0 6px 18px rgba(0,0,0,.25); position: relative; z-index: 2; }
  .rank.sorting li:not(.dragging) { transition: transform .12s; }
  .rank .grip { color: var(--muted); font-size: 13px; letter-spacing: -3px; padding-right: 3px; }
"""

OLD_LI = '<li><span class="rk">${j + 1}</span>'
NEW_LI = '<li data-rq="${q.id}" data-j="${j}" title="Drag to reorder"><span class="grip">⋮⋮</span><span class="rk">${j + 1}</span>'

JS = """  /* drag-rank */
  let drag = null;
  document.addEventListener("pointerdown", e => {
    const li = e.target.closest(".rank li[data-rq]");
    if (!li || e.target.closest("button") || e.button > 0) return;
    e.preventDefault();
    drag = { li, ol: li.parentElement, y0: e.clientY, moved: false };
    try { li.setPointerCapture(e.pointerId); } catch (_) {}
  });
  document.addEventListener("pointermove", e => {
    if (!drag) return;
    const { li, ol } = drag;
    if (!drag.moved && Math.abs(e.clientY - drag.y0) < 4) return;
    drag.moved = true; li.classList.add("dragging"); ol.classList.add("sorting");
    const after = [...ol.children].filter(x => x !== li)
      .find(x => { const r = x.getBoundingClientRect(); return e.clientY < r.top + r.height / 2; });
    if (after) { if (li.nextElementSibling !== after) ol.insertBefore(li, after); }
    else if (ol.lastElementChild !== li) ol.appendChild(li);
    [...ol.children].forEach((x, i) => { const n = x.querySelector(".rk"); if (n) n.textContent = i + 1; });
  });
  const endDrag = () => {
    if (!drag) return;
    const { li, ol, moved } = drag; drag = null;
    li.classList.remove("dragging"); ol.classList.remove("sorting");
    if (!moved) return;
    const q = ROUND.questions.find(x => x.id === li.dataset.rq), cur = rankOf(q);
    S.rank[q.id] = [...ol.children].map(x => cur[+x.dataset.j]);
    save(); render();
  };
  document.addEventListener("pointerup", endDrag);
  document.addEventListener("pointercancel", endDrag);

"""

END = "  render();\n})();"


def patch(path):
    s = open(path, encoding="utf-8").read()
    if MARK in s:
        print(f"{path}: already patched")
        return
    for needle in ("</style>", OLD_LI, END):
        if needle not in s:
            sys.exit(f"{path}: can't find {needle!r}")
    s = s.replace("</style>", CSS + "</style>", 1)
    s = s.replace(OLD_LI, NEW_LI)
    i = s.rindex(END)
    s = s[:i] + JS + s[i:]
    open(path, "w", encoding="utf-8").write(s)
    print(f"{path}: patched")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        patch(p)
