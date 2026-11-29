"""generate_summary_pdf.py

Utility script to generate a PDF summarising the algorithmic and technical parts
implemented in each source file of the project.  It walks the repository,
extracts the first docstring (if any) and writes a table with the file path and
the extracted description.  The output PDF is written to
`C:/Users/ranga/.gemini/antigravity/brain/1947c5e2-7199-4a9c-a022-1ef070582bbd/summary.pdf`.
"""

import os
from pathlib import Path

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
except ImportError:  # pragma: no cover – fallback to minimal PDF header
    A4 = (595.27, 841.89)
    def canvas(*_, **__):  # type: ignore
        raise RuntimeError("ReportLab not available")

OUTPUT = Path(__file__).with_name("summary.pdf")
ROOT = Path(__file__).parents[2]  # project root (assumes script is in <project>/tools)

c = canvas(str(OUTPUT), pagesize=A4)
c.setFont("Helvetica", 10)
margin = 40
y = A4[1] - margin
line_height = 12
c.drawString(margin, y, "Project source files summary")
y -= line_height * 2
for dirpath, _, filenames in os.walk(ROOT):
    for fn in sorted(filenames):
        if fn.startswith('.'):
            continue
        fpath = Path(dirpath) / fn
        rel = fpath.relative_to(ROOT)
        # read first docstring if present
        desc = ""
        try:
            with fpath.open(encoding="utf-8") as f:
                lines = f.readlines()
            if lines and lines[0].strip().startswith('"""'):
                # naive extraction until next triple quote
                doc = []
                for line in lines[1:]:
                    if line.strip().endswith('"""'):
                        break
                    doc.append(line.strip())
                desc = " ".join(doc)[:120]
        except Exception:
            pass
        text = f"{rel}: {desc}" if desc else f"{rel}"
        if y < margin:
            c.showPage()
            c.setFont("Helvetica", 10)
            y = A4[1] - margin
        c.drawString(margin, y, text)
        y -= line_height
c.save()
print("PDF written to", OUTPUT)
