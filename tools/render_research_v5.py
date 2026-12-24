from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.graphics.shapes import Drawing, Rect, String, Line
from reportlab.platypus import SimpleDocTemplate, Paragraph

source = Path("docs/research/engineering_report_v5.md")
output = Path("output/pdf/Farm_Twin_Research_Engineering_Report_V5.pdf")
styles = getSampleStyleSheet()
styles["BodyText"].leading = 15
styles["BodyText"].spaceAfter = 6
story = []


def flow_diagram(line):
    labels = line.split(" > ")
    width = 170*mm
    gap = 10
    box = (width-gap*(len(labels)-1))/len(labels)
    drawing = Drawing(width, 42)
    for i, label in enumerate(labels):
        x = i*(box+gap)
        drawing.add(Rect(x, 10, box, 28, rx=4, ry=4, fillColor=colors.HexColor("#e5efe8"),
                         strokeColor=colors.HexColor("#375748")))
        words = label.split()
        lines = [""]
        for word in words:
            candidate = (lines[-1]+" "+word).strip()
            if len(candidate)*4.0 > box-6 and lines[-1]:
                lines.append(word)
            else:
                lines[-1] = candidate
        for j, text in enumerate(lines):
            drawing.add(String(x+box/2, 23+(len(lines)-1)*4-j*8, text, fontSize=7,
                               textAnchor="middle", fillColor=colors.HexColor("#19382a")))
        if i < len(labels)-1:
            drawing.add(Line(x+box, 24, x+box+gap-2, 24, strokeColor=colors.HexColor("#375748")))
    return drawing


for line in source.read_text(encoding="utf-8-sig").splitlines():
    if line.startswith("# "):
        story.append(Paragraph(escape(line[2:]), styles["Title"]))
    elif line.startswith("## "):
        story.append(Paragraph(escape(line[3:]), styles["Heading2"]))
    elif " > " in line:
        story.append(flow_diagram(line))
    elif line.strip():
        story.append(Paragraph(escape(line), styles["BodyText"]))


def footer(canvas, doc):
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(colors.HexColor("#375748"))
    canvas.drawString(20*mm, 12*mm, "Farm Twin / Research Engineering V5")
    canvas.drawRightString(190*mm, 12*mm, str(doc.page))


SimpleDocTemplate(str(output), pagesize=(210*mm, 297*mm), leftMargin=20*mm,
                  rightMargin=20*mm, topMargin=20*mm, bottomMargin=22*mm).build(
                      story, onFirstPage=footer, onLaterPages=footer)
