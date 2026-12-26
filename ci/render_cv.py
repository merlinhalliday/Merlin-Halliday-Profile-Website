"""Build both public CV formats from one trusted, private Markdown document."""
from html import escape
from pathlib import Path

from markdown import markdown
from playwright.sync_api import sync_playwright


def render_cv(source, site):
    role, _, text = source.strip().partition("\n")
    if not text.lstrip().startswith("# ") or "\n## " not in text:
        raise ValueError("Expected a role line, a # name and at least one ## section in cv.md")
    body = f'<div class="label">{escape(role)}</div>\n' + markdown(text, extensions=["nl2br"])
    intro, heading, sections = body.partition("<h2>")
    if not heading or "{%" in body or "{{" in body or "{#" in body:
        raise ValueError("Expected plain Markdown with section headings in cv.md")

    template = """{% extends "base.html" %}
{% block title %}CV · Merlin Halliday{% endblock %}
{% block main %}
<article>
  <a class="back" href="/">← Home</a>
  INTRO
  <a class="button" href="/static/Merlin-Halliday-CV.pdf?v={{ build }}" download>Download CV · PDF ↓</a>
  SECTIONS
</article>
{% endblock %}
"""
    web = template.replace("SECTIONS", heading + sections).replace("INTRO", intro, 1)
    (site / "templates/cv.html").write_text(web, encoding="utf-8")

    css = Path(__file__).with_name("cv.css").read_text(encoding="utf-8")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(java_script_enabled=False, offline=True)
        page.set_content(f"""<!doctype html><html lang="en-GB"><meta charset="utf-8">
            <base href="https://merlindigital.net/"><title>Merlin Halliday · CV</title>
            <style>{css}</style><body>{body}</body></html>""")
        page.pdf(path=site / "static/Merlin-Halliday-CV.pdf", format="A4", tagged=True)
        browser.close()
