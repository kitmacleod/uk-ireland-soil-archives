// Filters the collections table. Without JavaScript the full table still shows.
(() => {
  const form = document.getElementById("finder");
  const rows = [...document.querySelectorAll("#collections tbody tr")];
  const count = document.getElementById("count");
  document.documentElement.classList.add("has-js");
  const apply = () => {
    const text = form.q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const { area, kept } = { area: form.area.value, kept: form.kept.value };
    const year = /^\d{4}$/.test(form.year.value) ? +form.year.value : null;
    let shown = 0;
    for (const row of rows) {
      const d = row.dataset;
      const ok = text.every(t => d.text.includes(t))
        && (!area || d.areas.split("|").includes(area))
        && (!kept || d.kept.split("|").includes(kept))
        && (!year || d.periods.split("|").some(p => { const [a, b] = p.split("-"); return p && +a <= year && year <= +b; }));
      row.hidden = !ok;
      shown += ok;
    }
    count.textContent = shown
      ? `Showing ${shown} of ${rows.length} collections.`
      : "No collections match. Try fewer filters, or check the Gaps and leads page.";
  };
  form.addEventListener("input", apply);
  form.addEventListener("submit", e => e.preventDefault());
  form.addEventListener("reset", () => setTimeout(apply));
  apply();
})();
