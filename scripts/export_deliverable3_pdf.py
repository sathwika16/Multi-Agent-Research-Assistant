from __future__ import annotations

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


def markdown_to_story(markdown_text: str):
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleStyle",
        parent=styles["Heading1"],
        fontSize=20,
        leading=24,
        spaceAfter=12,
    )
    heading_style = ParagraphStyle(
        "HeadingStyle",
        parent=styles["Heading2"],
        fontSize=14,
        leading=18,
        spaceBefore=8,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "BodyStyle",
        parent=styles["BodyText"],
        fontSize=11,
        leading=15,
        spaceAfter=4,
    )

    story = []
    for raw_line in markdown_text.splitlines():
        line = raw_line.strip()
        if not line:
            story.append(Spacer(1, 6))
            continue

        if line.startswith("# "):
            story.append(Paragraph(line[2:].strip(), title_style))
            continue

        if line.startswith("## "):
            story.append(Paragraph(line[3:].strip(), heading_style))
            continue

        if line.startswith("- "):
            bullet_text = "• " + line[2:].strip()
            story.append(Paragraph(bullet_text, body_style))
            continue

        story.append(Paragraph(line, body_style))

    return story


def export_pdf(input_md: Path, output_pdf: Path) -> None:
    text = input_md.read_text(encoding="utf-8")
    doc = SimpleDocTemplate(
        str(output_pdf),
        pagesize=A4,
        leftMargin=2.0 * cm,
        rightMargin=2.0 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title="Deliverable 3 Documentation Slides",
        author="GCPL Option A Submission",
    )
    story = markdown_to_story(text)
    doc.build(story)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    input_md = root / "docs" / "DELIVERABLE_3_documentation_slides.md"
    if not input_md.exists():
        input_md = root / "docs" / "slides.md"
    output_pdf = root / "docs" / "DELIVERABLE_3_documentation_slides.pdf"
    export_pdf(input_md, output_pdf)
    print(f"PDF generated: {output_pdf}")
