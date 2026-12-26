"""Fix two accessibility problems in Quarto's page template after each render.

Adds a skip link as the first item on the page, and removes a wrong role from the
mobile menu button.
"""
import pathlib
import re

SITE = pathlib.Path(__file__).resolve().parent.parent / "_site"
SKIP = '<a class="skip-link" href="#quarto-document-content">Skip to main content</a>'

for page in SITE.rglob("*.html"):
    text = page.read_text(encoding="utf-8")
    fixed = text
    if 'class="skip-link"' not in fixed:
        fixed = re.sub(r"(<body[^>]*>)", r"\1\n" + SKIP, fixed, count=1)
    fixed = re.sub(r'(<button class="navbar-toggler"[^>]*?) role="menu"', r"\1", fixed)
    if fixed != text:
        page.write_text(fixed, encoding="utf-8")
