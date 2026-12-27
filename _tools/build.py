"""Build the table, timeline and CSV from the front matter in collections/*.qmd.

Quarto runs this before each render. It needs Python 3 and PyYAML.
"""
import csv
import datetime
import html
import io
import pathlib
import re
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "_generated"
START, END = 1840, 2030
AREAS = ["England", "Scotland", "Wales", "Northern Ireland", "Ireland", "Worldwide"]
KEPT = ["Dried", "Frozen", "Thin sections", "Monoliths"]
GROUPS = ["Main archive", "Specialist collection", "Overseas archive"]
STATUSES = ["Confirmed by holder", "Published source", "Unconfirmed"]
REQUIRED = ["title", "description", "holder", "group", "areas", "kept", "access",
            "contact", "sources", "checked", "status"]
esc = html.escape


def load():
    records, errors = [], []
    for path in sorted((ROOT / "collections").glob("*.qmd")):
        r = yaml.safe_load(path.read_text(encoding="utf-8").split("---\n")[1])
        r["slug"] = path.stem
        errors += [f"{path.name}: missing '{k}'" for k in REQUIRED if not r.get(k)]
        for key, allowed in (("areas", AREAS), ("kept", KEPT)):
            errors += [f"{path.name}: unknown {key} '{v}'" for v in r.get(key, []) if v not in allowed]
        for key, allowed in (("group", GROUPS), ("status", STATUSES)):
            if r.get(key) not in allowed:
                errors.append(f"{path.name}: unknown {key} '{r.get(key)}'")
        for p in r.get("periods", []):
            last = END if p["to"] == "present" else p["to"]
            if not START <= p["from"] <= last <= END:
                errors.append(f"{path.name}: check years {p['from']} to {p['to']}")
        records.append(r)
    if errors:
        sys.exit("Problems in collections/:\n  " + "\n  ".join(errors))
    return sorted(records, key=lambda r: (GROUPS.index(r["group"]), first_year(r), r["title"]))


def first_year(r):
    return min((p["from"] for p in r.get("periods", [])), default=9999)


def last(p):
    return datetime.date.today().year if p["to"] == "present" else p["to"]


def years(r):
    parts = []
    for p in r.get("periods", []):
        a, b = p["from"], p["to"]
        if b == "present":
            parts.append(f"{a} to present")
        elif a == b:
            parts.append(str(a))
        else:
            parts.append(f"{a}–{str(b)[2:] if str(a)[:2] == str(b)[:2] else b}")
    return ", ".join(parts) or "Not published"


def track(r):
    span = END - START
    bars = "".join(
        f'<i style="left:{(p["from"] - START) / span:.2%};width:{(last(p) + 1 - p["from"]) / span:.2%}"></i>'
        for p in r.get("periods", []))
    return f'<span class="track" aria-hidden="true">{bars}</span>' if bars else ""


def axis():
    marks = "".join(f'<span style="left:{(y - START) / (END - START):.2%}">{y}</span>'
                    for y in (1840, 1900, 1960, 2030))
    return f'<span class="axis" aria-hidden="true">{marks}</span>'


def areas(r):
    return "Great Britain" if r["areas"] == AREAS[:3] else (
        "UK and Ireland" if r["areas"] == AREAS[:5] else ", ".join(r["areas"]))


def name_cell(r):
    return (f'<th scope="row"><a href="collections/{r["slug"]}.html">{esc(r["title"])}</a>'
            f'<span class="holder">{esc(r["holder"])}</span></th>')


def page_text(value):
    """Every word a reader sees on a collection page, without web and email addresses."""
    if isinstance(value, dict):
        return [t for k, v in value.items() if k not in ("url", "email", "request_form", "status", "checked", "slug", "from", "to")
                for t in page_text(v)]
    if isinstance(value, list):
        return [t for v in value for t in page_text(v)]
    return [re.sub(r"\]\([^)]*\)", "]", str(value))]


def finder(records):
    def options(values):
        return "".join(f"<option>{v}</option>" for v in values if any(v in r["areas"] + r["kept"] for r in records))
    rows = []
    for r in records:
        text = " ".join([areas(r), *page_text(r)]).lower()
        periods = "|".join(f"{p['from']}-{last(p)}" for p in r.get("periods", []))
        rows.append(
            f'<tr data-areas="{"|".join(r["areas"])}" data-kept="{"|".join(r["kept"])}" '
            f'data-periods="{periods}" data-text="{esc(text)}">{name_cell(r)}'
            f'<td data-label="Area">{areas(r)}</td><td data-label="Kept as">{", ".join(r["kept"])}</td>'
            f'<td class="bars" data-label="Sampled">{years(r)}{track(r)}</td></tr>')
    return f"""<form id="finder" class="finder js-only" aria-label="Filter collections">
<div class="wide"><label for="q">Filter by archive, place or topic</label>
<input id="q" name="q" type="search" autocomplete="off" enterkeyhint="search" aria-describedby="q-hint">
<p id="q-hint">For example: Rothamsted, Aberdeen, woodland or DNA. The list below changes as you type.</p>
<p id="count" role="status"></p></div>
<div><label for="area">Area</label><select id="area" name="area"><option value="">Any area</option>{options(AREAS)}</select></div>
<div><label for="kept">Kept as</label><select id="kept" name="kept"><option value="">Any form</option>{options(KEPT)}</select></div>
<div><label for="year">Sampled in year</label><input id="year" name="year" inputmode="numeric" maxlength="4" autocomplete="off"></div>
<button type="reset">Clear filters</button>
</form>
<table id="collections" class="records">
<caption class="visually-hidden">Soil collections, with area, storage and sampling years</caption>
<thead><tr><th scope="col">Collection and holder</th><th scope="col">Area</th><th scope="col">Kept as</th><th scope="col" class="bars">Sampling years{axis()}</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table>
<script src="assets/finder.js"></script>"""


def timeline(records):
    dated = sorted((r for r in records if r.get("periods")), key=first_year)
    rows = "".join(
        f'<tr>{name_cell(r)}<td>{track(r)}<ul class="list-unstyled mb-0 mt-2">'
        + "".join(f"<li>{years({'periods': [p]})}: {esc(p['label'])}</li>" for p in r["periods"])
        + "</ul></td></tr>" for r in dated)
    return (f'<table class="records"><caption class="visually-hidden">Sampling years by collection, earliest first</caption>'
            f'<thead><tr><th scope="col">Collection and holder</th><th scope="col">Sampling years{axis()}</th></tr></thead>'
            f"<tbody>{rows}</tbody></table>")


def matrix(records):
    cols = AREAS[:5]
    head = "".join(f'<th scope="col">{a}</th>' for a in cols)
    rows = "".join(f"<tr>{name_cell(r)}" + "".join(f"<td>{'Yes' if a in r['areas'] else '–'}</td>" for a in cols) + "</tr>"
                   for r in records if "Worldwide" not in r["areas"])
    return (f'<div class="scroll" tabindex="0" role="region" aria-label="Collections by area"><table class="records matrix">'
            f'<caption class="visually-hidden">Which areas each collection covers</caption>'
            f'<thead><tr><th scope="col">Collection and holder</th>{head}</tr></thead><tbody>{rows}</tbody></table></div>')


def to_csv(records):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["id", "title", "holder", "place", "group", "areas", "sampling_years", "dates_note", "sites", "samples",
                "depth", "kept_as", "material", "access", "request_form", "contact_name", "contact_email",
                "contact_phone", "url", "status", "checked", "notes", "sources"])
    for r in records:
        c = r["contact"]
        w.writerow([r["slug"], r["title"], r["holder"], r.get("place"), r["group"], "; ".join(r["areas"]), years(r),
                    r.get("dates_note"), r.get("sites"), r.get("samples"), r.get("depth"), "; ".join(r["kept"]),
                    r.get("material"), r["access"], r.get("request_form"), c.get("name"), c.get("email"), c.get("phone"),
                    r.get("url"), r["status"], r["checked"], r.get("notes"), "; ".join(s["url"] for s in r["sources"])])
    return buf.getvalue()


def with_roles(body):
    """Keep table meaning for screen readers when small screens restyle the rows."""
    for tag, role in (("table", "table"), ("thead", "rowgroup"), ("tbody", "rowgroup"), ("tr", "row"), ("td", "cell")):
        body = re.sub(rf"<{tag}(?=[ >])", f'<{tag} role="{role}"', body)
    return body.replace('<th scope="row"', '<th role="rowheader" scope="row"').replace(
        '<th scope="col"', '<th role="columnheader" scope="col"')


def write(path, text):
    """Write only when something changed, so that quarto preview does not loop."""
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    data = load()
    for name, body in (("finder", finder(data)), ("timeline", timeline(data)), ("matrix", matrix(data))):
        write(OUT / f"{name}.html", with_roles(body) + "\n")
    write(ROOT / "collections.csv", to_csv(data))
    print(f"Built tables for {len(data)} collections")
