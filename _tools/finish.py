"""Finish the pages after each render.

Fixes three accessibility problems in Quarto's page template: adds a skip link as the
first item on the page, removes a wrong role from the mobile menu button, and names the
dark mode switch. Also describes the dataset on the home page for search engines.
"""
import json
import pathlib
import re

SITE = pathlib.Path(__file__).resolve().parent.parent / "_site"
SKIP = '<a class="skip-link" href="#quarto-document-content">Skip to main content</a>'

URL = "https://kitmacleod.github.io/uk-ireland-soil-archives/"
DATASET = {
    "@context": "https://schema.org",
    "@type": "Dataset",
    "name": "UK and Ireland soil archives",
    "description": "A list of collections of physical soil samples from the UK and Ireland, with holder, "
                   "area, sampling years, depth, storage, access and contact details.",
    "url": URL,
    "license": "https://creativecommons.org/licenses/by/4.0/",
    "isAccessibleForFree": True,
    "keywords": ["soil archive", "soil samples", "soil science", "soil monitoring", "United Kingdom", "Ireland"],
    "spatialCoverage": ["United Kingdom", "Ireland"],
    "creator": {"@type": "Organization", "name": "UK and Ireland soil archives", "url": URL},
    "distribution": {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": URL + "collections.csv"},
}
JSON_LD = f'<script type="application/ld+json">{json.dumps(DATASET)}</script>'

for page in SITE.rglob("*.html"):
    text = page.read_text(encoding="utf-8")
    fixed = text
    if 'class="skip-link"' not in fixed:
        fixed = re.sub(r"(<body[^>]*>)", r"\1\n" + SKIP, fixed, count=1)
    fixed = re.sub(r'(<button class="navbar-toggler"[^>]*?) role="menu"', r"\1", fixed)
    fixed = fixed.replace('title="Toggle dark mode">', 'title="Switch between light and dark" aria-label="Switch between light and dark">')
    if page == SITE / "index.html" and "application/ld+json" not in fixed:
        fixed = fixed.replace("</head>", JSON_LD + "\n</head>", 1)
    if fixed != text:
        page.write_text(fixed, encoding="utf-8")
