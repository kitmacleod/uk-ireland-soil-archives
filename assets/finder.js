// Filters the collections table. Without JavaScript the full table still shows.
(() => {
  const form = document.getElementById("finder");
  const rows = [...document.querySelectorAll("#collections tbody tr")];
  const count = document.getElementById("count");
  document.documentElement.classList.add("has-js");
  // Matches the start of a word. One or two letters, such as "pH", must match a whole word.
  const matcher = word => {
    const safe = word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    return new RegExp(`(?<![\\p{L}\\p{N}])${safe}${word.length < 3 ? "(?![\\p{L}\\p{N}])" : ""}`, "u");
  };
  const apply = () => {
    const text = form.q.value.trim().toLowerCase().split(/[\s,]+/).filter(w => /[\p{L}\p{N}]/u.test(w)).map(matcher);
    const { area, kept } = { area: form.area.value, kept: form.kept.value };
    const year = /^\d{4}$/.test(form.year.value) ? +form.year.value : null;
    let shown = 0;
    for (const row of rows) {
      const d = row.dataset;
      const ok = text.every(t => t.test(d.text))
        && (!area || d.areas.split("|").includes(area))
        && (!kept || d.kept.split("|").includes(kept))
        && (!year || d.periods.split("|").some(p => { const [a, b] = p.split("-"); return p && +a <= year && year <= +b; }));
      row.hidden = !ok;
      shown += ok;
    }
    count.textContent = shown
      ? `Showing ${shown} of ${rows.length} collections.`
      : "No collections match. This site has summaries, not sample lists, so soil types and tests are often missing. Try a place, an archive or fewer filters.";
  };
  form.addEventListener("input", apply);
  form.addEventListener("submit", e => e.preventDefault());
  form.addEventListener("keydown", e => {
    if (e.key !== "Enter" || e.target.tagName !== "INPUT") return;
    // The search key on a phone closes the keyboard and shows the results.
    e.preventDefault();
    e.target.blur();
    document.getElementById("collections").scrollIntoView();
  });
  form.addEventListener("reset", () => setTimeout(apply));
  apply();
})();
