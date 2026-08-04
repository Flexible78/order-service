#!/usr/bin/env python3
"""Render the defense presentation scripts into printable PDF decks.

For each language script in docs/defense-presentation/ this builds a
self-contained HTML file (one printed page per slide, Mermaid diagrams inlined
from diagrams/*.mmd) and then prints it to PDF with headless Microsoft Edge.

Usage:
  python scripts/render_deck.py             # all languages (ru, he, en)
  python scripts/render_deck.py ru en       # only selected languages
  python scripts/render_deck.py --html-only # skip the PDF step

Output (docs/defense-presentation/build/):
  deck-RU.html / deck-RU.pdf
  deck-HE.html / deck-HE.pdf
  deck-EN.html / deck-EN.pdf

Nothing outside docs/defense-presentation/build/ is written; the markdown
sources are only read.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
DECK_DIR = ROOT / "docs" / "defense-presentation"
DIAGRAM_DIR = DECK_DIR / "diagrams"
BUILD_DIR = DECK_DIR / "build"

# language key -> (source markdown, output stem, html lang attribute)
SOURCES = {
    "ru": ("01-slides-RU.md", "deck-RU", "ru"),
    "he": ("02-slides-HE.md", "deck-HE", "he"),
    "en": ("03-slides-EN.md", "deck-EN", "en"),
}

# slide number -> diagram source placed under that slide title
SLIDE_DIAGRAMS = {
    3: "01-architecture.mmd",
    5: "02-order-creation.mmd",
    6: "03-payment-confirmation.mmd",
    8: "04-security-model.mmd",
    9: "05-cicd-pipeline.mmd",
}

EDGE_CANDIDATES = (
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
)

MERMAID_CDN = "https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"

MD_EXTENSIONS = ["tables", "fenced_code", "sane_lists", "nl2br"]

CSS = """
@page { size: A4 landscape; margin: 12mm 14mm; }
html, body { margin: 0; padding: 0; }
body {
  font-family: "Segoe UI", Arial, sans-serif;
  font-size: 12pt;
  line-height: 1.45;
  color: #14161a;
}
section.slide {
  page-break-after: always;
  break-after: page;
  padding-bottom: 6mm;
}
section.slide:last-of-type { page-break-after: auto; break-after: auto; }
h1.deck-title { font-size: 26pt; margin: 0 0 6mm 0; color: #0b3b70; }
h3.slide-title {
  font-size: 17pt;
  margin: 0 0 4mm 0;
  color: #0b3b70;
  border-bottom: 2px solid #d7dee8;
  padding-bottom: 2mm;
}
h4 { font-size: 13pt; margin: 3mm 0 1mm 0; }
p, li { unicode-bidi: plaintext; }
ul, ol { margin: 2mm 0 2mm 5mm; padding-left: 4mm; }
li { margin: 1mm 0; }
code {
  font-family: "Cascadia Mono", Consolas, monospace;
  font-size: 10.5pt;
  background: #f2f4f7;
  padding: 0 2px;
}
pre {
  background: #f7f8fa;
  border: 1px solid #e2e6ec;
  padding: 3mm;
  page-break-inside: avoid;
  white-space: pre-wrap;
}
pre code { background: none; font-size: 10pt; }
table {
  border-collapse: collapse;
  width: 100%;
  font-size: 10.5pt;
  page-break-inside: avoid;
}
th, td { border: 1px solid #d7dee8; padding: 2mm 3mm; text-align: left; vertical-align: top; }
th { background: #eef2f7; }
blockquote {
  margin: 3mm 0;
  padding: 2mm 4mm;
  border-left: 4px solid #0b3b70;
  background: #f5f8fc;
}
hr { border: 0; border-top: 1px solid #e2e6ec; margin: 4mm 0; }
.mermaid { page-break-inside: avoid; margin: 4mm 0; text-align: center; }
.mermaid svg { max-width: 100%; height: auto; }
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="__LANG__">
<head>
<meta charset="utf-8" />
<title>__TITLE__</title>
<style>__CSS__</style>
</head>
<body>
<section class="slide">
<h1 class="deck-title">__TITLE__</h1>
__HEADER__
</section>
__SLIDES__
<script src="__MERMAID__"></script>
<script>
  mermaid.initialize({
    startOnLoad: true,
    theme: "neutral",
    securityLevel: "loose",
    flowchart: { useMaxWidth: true },
    sequence: { useMaxWidth: true, wrap: true }
  });
</script>
</body>
</html>
"""


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def load_diagram(name: str) -> str:
    raw = read_text(DIAGRAM_DIR / name).strip()
    raw = re.sub(r"^```[a-zA-Z]*\s*", "", raw)
    raw = re.sub(r"```\s*$", "", raw)
    return raw.strip()


def split_slides(md_text: str):
    """Split a slides markdown file into a header part and '## ' sections."""
    header: list[str] = []
    slides: list[dict] = []
    current: dict | None = None
    for line in md_text.splitlines():
        if line.startswith("## "):
            if current is not None:
                slides.append(current)
            current = {"title": line[3:].strip(), "body": []}
        elif current is None:
            header.append(line)
        else:
            current["body"].append(line)
    if current is not None:
        slides.append(current)
    return "\n".join(header).strip(), slides


def slide_number(title: str) -> int | None:
    match = re.search(r"(\d+)", title)
    return int(match.group(1)) if match else None


def doc_title(header_md: str, fallback: str) -> str:
    for line in header_md.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return fallback


def build_html(lang_key: str) -> Path:
    src_name, out_stem, lang_attr = SOURCES[lang_key]
    src_path = DECK_DIR / src_name
    header_md, slides = split_slides(read_text(src_path))
    converter = markdown.Markdown(extensions=MD_EXTENSIONS)

    header_lines = [ln for ln in header_md.splitlines() if not ln.startswith("# ")]
    converter.reset()
    header_html = converter.convert("\n".join(header_lines).strip())

    rendered: list[str] = []
    diagrams_used = 0
    for slide in slides:
        converter.reset()
        body_html = converter.convert("\n".join(slide["body"]).strip())
        number = slide_number(slide["title"])
        diagram_html = ""
        if number in SLIDE_DIAGRAMS:
            diagram_html = '<div class="mermaid">\n' + load_diagram(SLIDE_DIAGRAMS[number]) + "\n</div>"
            diagrams_used += 1
        title_html = '<h3 class="slide-title">' + slide["title"] + "</h3>"
        rendered.append(
            '<section class="slide">\n'
            + title_html
            + "\n"
            + diagram_html
            + "\n"
            + body_html
            + "\n</section>"
        )

    title = doc_title(header_md, out_stem)
    html = (
        TEMPLATE.replace("__CSS__", CSS)
        .replace("__MERMAID__", MERMAID_CDN)
        .replace("__LANG__", lang_attr)
        .replace("__TITLE__", title)
        .replace("__HEADER__", header_html)
        .replace("__SLIDES__", "\n".join(rendered))
    )

    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    out_path = BUILD_DIR / (out_stem + ".html")
    out_path.write_text(html, encoding="utf-8")
    print(
        "  html: "
        + out_path.name
        + " ("
        + str(len(slides))
        + " slides, "
        + str(diagrams_used)
        + " diagrams, "
        + str(out_path.stat().st_size)
        + " bytes)"
    )
    return out_path


def find_edge() -> str | None:
    for candidate in EDGE_CANDIDATES:
        if Path(candidate).exists():
            return candidate
    return None


def html_to_pdf(html_path: Path) -> Path | None:
    edge = find_edge()
    if edge is None:
        print("  pdf: skipped (Microsoft Edge not found)")
        return None
    pdf_path = html_path.with_suffix(".pdf")
    profile_dir = BUILD_DIR / ".edge-profile"
    cmd = [
        edge,
        "--headless=new",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        "--user-data-dir=" + str(profile_dir),
        "--virtual-time-budget=25000",
        "--run-all-compositor-stages-before-draw",
        "--print-to-pdf-no-header",
        "--print-to-pdf=" + str(pdf_path),
        html_path.as_uri(),
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
    except subprocess.TimeoutExpired:
        print("  pdf: timed out")
        return None
    if not pdf_path.exists():
        tail = (result.stderr or result.stdout or "").strip().splitlines()[-3:]
        print("  pdf: failed " + repr(tail))
        return None
    print("  pdf:  " + pdf_path.name + " (" + str(pdf_path.stat().st_size) + " bytes)")
    return pdf_path


def main(argv: list[str]) -> int:
    html_only = "--html-only" in argv
    keys = [a.lower() for a in argv if not a.startswith("-")]
    unknown = [k for k in keys if k not in SOURCES]
    if unknown:
        print("unknown language(s): " + ", ".join(unknown))
        print("available: " + ", ".join(SOURCES))
        return 2
    if not keys:
        keys = list(SOURCES)

    failures = 0
    for key in keys:
        print(SOURCES[key][0] + ":")
        html_path = build_html(key)
        if not html_only and html_to_pdf(html_path) is None:
            failures += 1
    print("build dir: " + str(BUILD_DIR))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
