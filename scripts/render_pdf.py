"""Render INFRA-ENGINEER-OVERVIEW.md -> self-contained HTML (Mermaid rendered in browser).

This HTML can be opened in ANY browser and printed to PDF:
  - Chrome/Edge: Ctrl+P -> Save as PDF
  - Firefox: Ctrl+P -> Save to PDF
  - Safari: Cmd+P -> Save as PDF

Mermaid diagrams are rendered client-side via mermaid.js CDN.
JavaScript required — open in a browser, not a text viewer.
"""
import os
import sys
from pathlib import Path

import markdown

try:
    MD_PATH = Path(__file__).resolve().parent.parent / "docs" / "INFRA-ENGINEER-OVERVIEW.md"
except NameError:
    MD_PATH = Path.cwd() / "docs" / "INFRA-ENGINEER-OVERVIEW.md"
OUT_HTML = MD_PATH.with_suffix(".rendered.html")

CSS = r"""
/* === Professional PDF-ready styles === */
@page { size: A4; margin: 2cm 2.5cm; }
@media print {
  body { font-size: 10pt; }
  .mermaid { page-break-inside: avoid; max-width: 100%; }
  h1, h2, h3 { page-break-after: avoid; }
  pre, table { page-break-inside: avoid; }
  .print-hint { display: none; }
}
body {
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  font-size: 11pt;
  line-height: 1.6;
  color: #1a1a2e;
  max-width: 900px;
  margin: 0 auto;
  padding: 20px 40px;
}
h1 { font-size: 22pt; color: #16213e; border-bottom: 3px solid #0f3460; padding-bottom: 0.3em; }
h2 { font-size: 16pt; color: #0f3460; border-bottom: 1px solid #e0e0e0; padding-bottom: 0.2em; margin-top: 1.5em; }
h3 { font-size: 13pt; color: #533483; }
code {
  font-family: 'Consolas', 'Courier New', monospace;
  font-size: 9pt;
  background: #f5f5f5;
  padding: 2px 4px;
  border-radius: 3px;
}
pre {
  background: #f5f5f5;
  padding: 12px;
  border-radius: 6px;
  font-size: 9pt;
  overflow-x: auto;
  line-height: 1.4;
}
pre code { background: none; padding: 0; }
table {
  border-collapse: collapse;
  width: 100%;
  margin: 1em 0;
  font-size: 9pt;
}
th, td {
  border: 1px solid #ddd;
  padding: 6px 8px;
  text-align: left;
}
th { background: #0f3460; color: white; font-weight: 600; }
tr:nth-child(even) { background: #f9f9f9; }
blockquote {
  border-left: 4px solid #0f3460;
  margin: 1em 0;
  padding: 0.5em 1em;
  background: #f0f4ff;
  color: #333;
}
.mermaid {
  max-width: 100%;
  display: block;
  margin: 1.5em auto;
  text-align: center;
}
.mermaid svg { max-width: 100%; height: auto; }
hr { border: none; border-top: 2px solid #e0e0e0; margin: 2em 0; }
.print-hint {
  background: #fff3cd;
  border: 2px solid #ffc107;
  border-radius: 8px;
  padding: 12px 16px;
  margin-bottom: 24px;
  font-size: 10pt;
}
.print-hint strong { color: #856404; }
.loading {
  text-align: center;
  padding: 40px;
  color: #999;
  font-style: italic;
}
"""

MERMAID_JS = """
<script type="module">
import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
mermaid.initialize({
  startOnLoad: true,
  theme: 'default',
  securityLevel: 'loose',
  flowchart: { useMaxWidth: true, htmlLabels: true },
  sequence: { useMaxWidth: true },
});
// After render, remove loading placeholders
setTimeout(() => {
  document.querySelectorAll('.loading').forEach(el => el.remove());
}, 500);
</script>
"""


def main():
    print(f"[READ] {MD_PATH}")
    md_text = MD_PATH.read_text(encoding="utf-8")

    # Find all ```mermaid blocks and wrap them for client-side rendering
    import re
    # Replace ```mermaid with <pre class="mermaid"> and ``` with </pre>
    # This preserves the raw mermaid source for the browser to render
    in_mermaid = False
    lines = md_text.split("\n")
    out_lines = []
    for line in lines:
        if line.startswith("```mermaid"):
            in_mermaid = True
            out_lines.append('<pre class="mermaid">')
        elif line.startswith("```") and in_mermaid:
            in_mermaid = False
            out_lines.append("</pre>")
        else:
            out_lines.append(line)

    md_text = "\n".join(out_lines)

    # Count diagrams
    mermaid_count = md_text.count('<pre class="mermaid">')
    print(f"[MERMAID] Found {mermaid_count} diagram(s)")

    print("[HTML] Converting Markdown -> HTML...")
    html_body = markdown.markdown(
        md_text, extensions=["tables", "fenced_code", "codehilite", "toc"]
    )

    print_hint = """<div class="print-hint">
<strong>&#128203; PRINT TO PDF:</strong> Open this file in any browser (Chrome/Edge/Firefox/Safari) ->
<strong>Ctrl+P</strong> (or Cmd+P on Mac) ->
<strong>Save as PDF</strong>.
Mermaid diagrams render automatically via CDN (internet required for first load).
</div>"""

    full_html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Order Service - Infrastructure Engineer Overview</title>
<style>{CSS}</style>
</head>
<body>
{print_hint}
{html_body}
{MERMAID_JS}
</body>
</html>"""

    OUT_HTML.write_text(full_html, encoding="utf-8")
    size_kb = OUT_HTML.stat().st_size / 1024
    print(f"[OK]  HTML saved -> {OUT_HTML} ({size_kb:.0f} KB)")
    print(f"      Open in browser, press Ctrl+P, Save as PDF.")


if __name__ == "__main__":
    main()
