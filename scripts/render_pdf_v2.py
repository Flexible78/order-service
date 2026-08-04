#!/usr/bin/env python3
"""Render INFRA-ENGINEER-OVERVIEW.md to PDF using the best available method.

Strategy (tried in order):
  1. npx md-to-pdf (if cached Chromium exists — fast)
  2. Online API fallback: api.html2pdf.app (free tier)
  3. Generate self-contained HTML and open browser instructions

Usage:
  python scripts/render_pdf_v2.py
Output:
  docs/INFRA-ENGINEER-OVERVIEW.pdf
"""

import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from urllib.error import URLError

ROOT = Path(__file__).resolve().parent.parent
MD_PATH = ROOT / "docs" / "INFRA-ENGINEER-OVERVIEW.md"
PDF_PATH = ROOT / "docs" / "INFRA-ENGINEER-OVERVIEW.pdf"
HTML_PATH = ROOT / "docs" / "INFRA-ENGINEER-OVERVIEW.rendered.html"

KROKI_URL = "https://kroki.io/mermaid/svg"


def read_md() -> str:
    """Read the Markdown file."""
    with open(MD_PATH, encoding="utf-8") as f:
        return f.read()


def extract_mermaid_blocks(md: str) -> list[str]:
    """Extract all ```mermaid ... ``` blocks from Markdown."""
    pattern = re.compile(r"```mermaid\n(.*?)```", re.DOTALL)
    return pattern.findall(md)


def render_mermaid_via_kroki(code: str, idx: int) -> str | None:
    """Render a Mermaid diagram via kroki.io and return SVG text."""
    encoded = code.encode("utf-8")
    req = urllib.request.Request(
        KROKI_URL,
        data=encoded,
        headers={"Content-Type": "text/plain"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            if resp.status == 200:
                svg = resp.read().decode("utf-8")
                print(f"  Diagram #{idx + 1}: {len(svg)} bytes SVG (via kroki.io)")
                return svg
            else:
                print(f"  Diagram #{idx + 1}: kroki.io returned {resp.status}")
                return None
    except URLError as e:
        print(f"  Diagram #{idx + 1}: kroki.io error: {e}")
        return None
    except Exception as e:
        print(f"  Diagram #{idx + 1}: unexpected error: {e}")
        return None


def md_to_html_with_kroki(md: str, svgs: list[str | None]) -> str:
    """Convert MD to HTML with kroki-rendered Mermaid SVGs inline."""
    try:
        import markdown
    except ImportError:
        print("ERROR: pip install markdown")
        sys.exit(1)

    # Prepare markdown source with Mermaid blocks intact for markdown library
    # markdown library will treat ```mermaid blocks as code blocks.
    # We'll post-process to replace them with SVGs.

    html = markdown.markdown(
        md,
        extensions=["tables", "fenced_code", "codehilite", "toc"],
        output_format="html5",
    )

    # Replace each <pre><code class="language-mermaid">...</code></pre> with SVG
    mermaid_pattern = re.compile(
        r'<pre.*?><code class="language-mermaid">(.*?)</code></pre>',
        re.DOTALL,
    )
    idx = [0]  # mutable counter

    def replace_with_svg(m):
        i = idx[0]
        idx[0] += 1
        if i < len(svgs) and svgs[i]:
            # Wrap SVG in a container div for styling
            return (
                f'<div class="mermaid-diagram" style="'
                f'max-width:100%; overflow-x:auto; '
                f'margin:1em 0; padding:0.5em; '
                f'background:#fff; border:1px solid #ddd; '
                f'border-radius:4px;">'
                f'{svgs[i]}'
                f'</div>'
            )
        else:
            return m.group(0)  # keep original if SVG not available

    html = mermaid_pattern.sub(replace_with_svg, html)

    # Full HTML wrapper
    css = """
    <style>
      body {
        font-family: 'Segoe UI', Arial, sans-serif;
        max-width: 900px;
        margin: 0 auto;
        padding: 20px;
        line-height: 1.6;
        color: #333;
        background: #fff;
      }
      h1 { color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 8px; }
      h2 { color: #2c3e50; border-bottom: 1px solid #bdc3c7; padding-bottom: 4px; margin-top: 24px; }
      h3 { color: #34495e; }
      table { border-collapse: collapse; width: 100%; margin: 12px 0; }
      th, td { border: 1px solid #ddd; padding: 8px 12px; text-align: left; }
      th { background: #3498db; color: white; }
      tr:nth-child(even) { background: #f8f9fa; }
      code { background: #f4f4f4; padding: 2px 6px; border-radius: 3px; font-size: 0.9em; }
      pre { background: #2d3436; color: #dfe6e9; padding: 16px; border-radius: 4px; overflow-x: auto; }
      pre code { background: none; color: inherit; padding: 0; }
      blockquote { border-left: 4px solid #3498db; padding-left: 16px; color: #555; margin: 12px 0; }
      hr { border: none; border-top: 1px solid #bdc3c7; margin: 24px 0; }
      .mermaid-diagram { page-break-inside: avoid; }
      @media print {
        body { font-size: 11pt; }
        h1 { font-size: 18pt; }
        h2 { font-size: 14pt; }
        h3 { font-size: 12pt; }
      }
    </style>
    """

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Order Service — Infrastructure Engineer Overview</title>
{css}
</head>
<body>
{html}
</body>
</html>"""


def method_1_npx_md_to_pdf() -> bool:
    """Try npx md-to-pdf (needs cached Chromium)."""
    print("\n=== METHOD 1: npx md-to-pdf ===")
    try:
        result = subprocess.run(
            ["npx", "--yes", "md-to-pdf", str(MD_PATH)],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=300,
        )
        if PDF_PATH.exists() and PDF_PATH.stat().st_size > 1000:
            print(f"  SUCCESS: PDF generated ({PDF_PATH.stat().st_size} bytes)")
            return True
        else:
            print(f"  FAILED: exit={result.returncode}")
            if result.stderr:
                print(f"  stderr: {result.stderr[:500]}")
            return False
    except subprocess.TimeoutExpired:
        print("  TIMEOUT: Chromium download still in progress")
        return False
    except FileNotFoundError:
        print("  npx not found")
        return False


def method_2_html_to_pdf_via_api(html: str) -> bool:
    """Try online HTML-to-PDF API."""
    print("\n=== METHOD 2: HTML → PDF via online API ===")

    # Try html2pdf.app free API
    try:
        import urllib.request
        import urllib.parse

        data = urllib.parse.urlencode({"html": html}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.html2pdf.app/v1/generate",
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            if resp.status == 200:
                pdf_bytes = resp.read()
                with open(PDF_PATH, "wb") as f:
                    f.write(pdf_bytes)
                print(f"  SUCCESS: PDF generated via html2pdf.app ({len(pdf_bytes)} bytes)")
                return True
            else:
                print(f"  API returned {resp.status}")
                return False
    except URLError as e:
        print(f"  API error: {e}")
        return False
    except Exception as e:
        print(f"  Unexpected error: {e}")
        return False


def method_3_save_html_and_instruct(html: str):
    """Save the HTML and give instructions."""
    print("\n=== METHOD 3: Save HTML + manual print ===")
    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"  HTML saved: {HTML_PATH}")
    print(f"  Size: {len(html):,} bytes")
    print()
    print("  To get PDF:")
    print(f"  1. Open {HTML_PATH} in Chrome/Edge/Firefox")
    print("  2. Press Ctrl+P")
    print("  3. Choose 'Save as PDF'")
    print("  4. Done — all diagrams will be included!")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    print("=" * 60)
    print("INFRA-ENGINEER-OVERVIEW.md -> PDF Renderer")
    print("=" * 60)

    md = read_md()
    print(f"Read: {MD_PATH} ({len(md):,} chars)")

    # Step 1: Try npx md-to-pdf (fastest if Chromium cached)
    if method_1_npx_md_to_pdf():
        print("\nDone! PDF is ready.")
        return

    # Step 2: Pre-render Mermaid diagrams via kroki.io
    print("\n--- Pre-rendering Mermaid diagrams via kroki.io ---")
    mermaid_blocks = extract_mermaid_blocks(md)
    print(f"Found {len(mermaid_blocks)} Mermaid diagram(s)")

    svgs = []
    for i, block in enumerate(mermaid_blocks):
        svg = render_mermaid_via_kroki(block, i)
        svgs.append(svg)
        time.sleep(0.5)  # rate limit

    success_count = sum(1 for s in svgs if s is not None)
    print(f"Rendered: {success_count}/{len(mermaid_blocks)} diagrams")

    # Step 3: Convert MD to HTML with embedded SVGs
    print("\n--- Converting MD → HTML ---")
    html = md_to_html_with_kroki(md, svgs)
    print(f"HTML generated: {len(html):,} chars")

    # Step 4: Try online API for HTML->PDF
    if method_2_html_to_pdf_via_api(html):
        print("\nDone! PDF is ready.")
        return

    # Step 5: Save HTML, give manual instructions
    method_3_save_html_and_instruct(html)


if __name__ == "__main__":
    main()
