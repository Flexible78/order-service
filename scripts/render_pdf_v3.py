#!/usr/bin/env python3
"""Render INFRA-ENGINEER-OVERVIEW.md -> PDF using Microsoft Edge headless mode.

Edge (Chromium-based) is always available on Windows.
Headless mode: --headless --print-to-pdf=output.pdf
Mermaid diagrams render via CDN JavaScript before PDF capture.

Usage:
  python scripts/render_pdf_v3.py
Output:
  docs/INFRA-ENGINEER-OVERVIEW.rendered.html  (intermediate)
  docs/INFRA-ENGINEER-OVERVIEW.pdf            (final)
"""

import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD_PATH = ROOT / "docs" / "INFRA-ENGINEER-OVERVIEW.md"
HTML_PATH = ROOT / "docs" / "INFRA-ENGINEER-OVERVIEW.rendered.html"
PDF_PATH = ROOT / "docs" / "INFRA-ENGINEER-OVERVIEW.pdf"

EDGE_PATHS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Microsoft\Edge Beta\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge Beta\Application\msedge.exe",
    r"C:\Program Files (x86)\Microsoft\Edge Dev\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge Dev\Application\msedge.exe",
]


def find_edge() -> str | None:
    """Find Microsoft Edge executable."""
    # Try well-known paths first
    for p in EDGE_PATHS:
        if os.path.isfile(p):
            return p

    # Try 'where' command
    try:
        result = subprocess.run(
            ["where", "msedge"],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip().split("\n")[0]
    except Exception:
        pass

    # Try shutil.which
    edge = shutil.which("msedge")
    if edge:
        return edge

    return None


def read_md() -> str:
    with open(MD_PATH, encoding="utf-8") as f:
        return f.read()


def extract_mermaid_blocks(md: str) -> list[str]:
    """Extract all ```mermaid ... ``` blocks."""
    pattern = re.compile(r"```mermaid\n(.*?)```", re.DOTALL)
    return pattern.findall(md)


def generate_html(md: str) -> str:
    """Generate self-contained HTML with Mermaid CDN for browser-side rendering."""
    # Escape backticks in markdown for safe JS embedding
    md_escaped = md.replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Order Service — Infrastructure Engineer Overview</title>
<script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
<script>
  mermaid.initialize({{ startOnLoad: true, theme: 'default' }});
  // Signal when rendering is complete
  window.mermaidReady = false;
  window.addEventListener('load', function() {{
    // Give mermaid time to render all diagrams
    setTimeout(function() {{
      window.mermaidReady = true;
    }}, 3000);
  }});
</script>
<style>
  body {{
    font-family: 'Segoe UI', Arial, sans-serif;
    max-width: 960px;
    margin: 0 auto;
    padding: 20px;
    line-height: 1.6;
    color: #1a1a1a;
    background: #fff;
  }}
  h1 {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 8px; page-break-before: always; }}
  h1:first-of-type {{ page-break-before: avoid; }}
  h2 {{ color: #2c3e50; border-bottom: 1px solid #bdc3c7; padding-bottom: 4px; margin-top: 28px; }}
  h3 {{ color: #34495e; margin-top: 20px; }}
  table {{ border-collapse: collapse; width: 100%; margin: 12px 0; page-break-inside: avoid; }}
  th, td {{ border: 1px solid #d0d0d0; padding: 8px 12px; text-align: left; font-size: 10pt; }}
  th {{ background: #3498db; color: white; font-weight: 600; }}
  tr:nth-child(even) {{ background: #f8f9fa; }}
  code {{ background: #f0f0f0; padding: 2px 6px; border-radius: 3px; font-size: 0.9em; }}
  pre {{ background: #2d3436; color: #dfe6e9; padding: 12px 16px; border-radius: 4px; overflow-x: auto; font-size: 9pt; line-height: 1.4; }}
  pre code {{ background: none; color: inherit; padding: 0; }}
  blockquote {{ border-left: 4px solid #3498db; padding: 4px 16px; color: #555; margin: 12px 0; background: #f0f7fb; }}
  hr {{ border: none; border-top: 1px solid #bdc3c7; margin: 24px 0; }}
  .mermaid {{ max-width: 100%; margin: 16px 0; page-break-inside: avoid; }}
  img {{ max-width: 100%; }}
  @media print {{
    body {{ font-size: 10pt; }}
    h1 {{ font-size: 16pt; }}
    h2 {{ font-size: 13pt; }}
    h3 {{ font-size: 11pt; }}
    @page {{ margin: 1.5cm; }}
  }}
</style>
</head>
<body>

{md}

<script>
  // Convert ```mermaid blocks to <div class="mermaid"> for Mermaid.js
  document.querySelectorAll('pre code').forEach(function(block) {{
    var text = block.textContent || '';
    var pre = block.parentElement;
    // Check if the previous text in the pre hints at mermaid
    if (text.trim().match(/^(graph |flowchart |sequenceDiagram|classDiagram|stateDiagram|erDiagram|gantt|pie |journey)/)) {{
      var div = document.createElement('div');
      div.className = 'mermaid';
      div.textContent = text;
      pre.parentNode.replaceChild(div, pre);
    }}
  }});

  // Re-run mermaid on the new divs
  if (typeof mermaid !== 'undefined') {{
    mermaid.run();
  }}
</script>

</body>
</html>"""
    return html


def html_to_pdf_via_edge(html: str, edge_path: str) -> bool:
    """Convert HTML to PDF using Edge headless mode."""
    # Write HTML to a temp file
    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"HTML written: {HTML_PATH} ({len(html):,} chars)")

    # Build the file:// URL
    file_url = f"file:///{str(HTML_PATH).replace(chr(92), '/')}"

    # Edge headless print-to-pdf command
    cmd = [
        edge_path,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        f"--print-to-pdf={PDF_PATH}",
        "--print-to-pdf-no-header",
        "--timeout=60000",
        file_url,
    ]

    print(f"Running: {edge_path} --headless --print-to-pdf=...")
    print(f"Input:  {file_url}")
    print(f"Output: {PDF_PATH}")
    print("Waiting up to 60s for Mermaid rendering + PDF capture...")

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60,
        )
        if result.returncode == 0:
            # Edge sometimes writes asynchronously — give it a moment
            time.sleep(1)
            if PDF_PATH.exists() and PDF_PATH.stat().st_size > 1000:
                size_kb = PDF_PATH.stat().st_size / 1024
                print(f"SUCCESS! PDF: {PDF_PATH} ({size_kb:.1f} KB)")
                return True
            else:
                # Check alternate locations
                alt_pdf = ROOT / "output.pdf"
                if alt_pdf.exists():
                    shutil.move(str(alt_pdf), str(PDF_PATH))
                    size_kb = PDF_PATH.stat().st_size / 1024
                    print(f"SUCCESS! PDF moved from output.pdf ({size_kb:.1f} KB)")
                    return True
                print("Edge exited 0 but PDF not found")
                return False
    except subprocess.TimeoutExpired:
        print("TIMEOUT: Edge did not finish in 60s")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def main():
    sys.stdout.reconfigure(encoding="utf-8")

    print("=" * 60)
    print("INFRA-ENGINEER-OVERVIEW.md -> PDF via Edge Headless")
    print("=" * 60)

    # Step 1: Find Edge
    print("\n[1/4] Finding Microsoft Edge...")
    edge = find_edge()
    if not edge:
        print("ERROR: Microsoft Edge not found!")
        print("Tried paths:")
        for p in EDGE_PATHS:
            print(f"  {p}")
        sys.exit(1)
    print(f"  Found: {edge}")

    # Step 2: Read MD
    print("\n[2/4] Reading Markdown...")
    md = read_md()
    blocks = extract_mermaid_blocks(md)
    print(f"  Read: {len(md):,} chars, {len(blocks)} Mermaid diagram(s)")

    # Step 3: Generate HTML with Mermaid CDN
    print("\n[3/4] Generating HTML with Mermaid CDN...")
    html = generate_html(md)
    print(f"  Generated: {len(html):,} chars")

    # Step 4: Convert to PDF via Edge headless
    print("\n[4/4] Converting HTML -> PDF via Edge...")
    success = html_to_pdf_via_edge(html, edge)

    if success:
        print("\nDone! PDF is ready:")
        print(f"  {PDF_PATH}")
    else:
        print("\nPDF generation failed.")
        print(f"HTML is available at: {HTML_PATH}")
        print("You can open it in a browser and press Ctrl+P to print to PDF.")


if __name__ == "__main__":
    main()
