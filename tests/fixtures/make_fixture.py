"""Erzeugt die synthetische Testdatei SLC_Lecture2.pdf und den Antwortschlüssel answer_key.json.

Die Folien sind erfunden (keine Kursunterlagen), sehen aber aus wie echte Vorlesungsfolien:
oben eine kleine Kopfzeile, darunter die große Folienüberschrift, unten eine Fußzeile mit Seitenzahl.
Der Antwortschlüssel wurde von Hand festgelegt: jede Inhaltsfolie mit Überschrift und PDF-Seite.

    python tests/fixtures/make_fixture.py
"""
import json
from pathlib import Path

from reportlab.lib.pagesizes import landscape, A4
from reportlab.pdfgen import canvas

HERE = Path(__file__).parent
HEADER = "LECTURE 2 / SOFTWARE LIFE CYCLE"
# (Überschrift, Text, Inhaltsfolie?)
SLIDES = [
    ("Requirements and Quality Criteria", ["Session 2 · Morning", "Synthetic test slides for Jarvis"], False),
    ("Agenda", ["Functional requirements", "Acceptance criteria", "Quality model", "Quality scenarios"], False),
    ("Functional Requirements", ["A functional requirement describes what the system does.", "Example: the student can assign a PDF to an exam."], True),
    ("Acceptance Criteria", ["Acceptance criteria must be testable.", "Given / When / Then describes observable behaviour."], True),
    ("Acceptance Criteria", ["Two testers must reach the same verdict.", "Avoid words like fast, easy or user-friendly."], True),
    ("Quality Model ISO/IEC 25010", ["The product quality model defines nine characteristics.", "Interaction capability replaces usability."], True),
    ("Quality Scenarios", ["Environment, stimulus, response and measure.", "Each part must be observable."], True),
    ("Peer Review of Criteria", ["Another team checks whether the criterion is testable.", "Record ambiguity and revise."], True),
    (None, [], False),   # Bildfolie ohne Textüberschrift (nur Kopf- und Fußzeile), wie Lecture 1 Seite 10
]


def main():
    pdf = HERE / "SLC_Lecture2.pdf"
    w, h = landscape(A4)
    c = canvas.Canvas(str(pdf), pagesize=(w, h))
    c.setTitle("SLC Lecture 2 (synthetic)")
    for i, (title, lines, _) in enumerate(SLIDES, start=1):
        c.setFont("Helvetica", 9); c.drawString(40, h - 30, HEADER)
        if title is None:   # Bildfolie: nur ein Rechteck als "Bild" und eine kleine Quellenzeile
            c.rect(120, 120, w - 240, h - 240)
            c.setFont("Helvetica", 9); c.drawString(40, 45, "Image: peer review checklist (synthetic)")
        else:
            c.setFont("Helvetica-Bold", 28); c.drawString(40, h - 90, title)
        c.setFont("Helvetica", 16)
        for j, line in enumerate(lines):
            c.drawString(60, h - 150 - j * 28, line)
        c.setFont("Helvetica", 9); c.drawString(40, 25, "DHBW MANNHEIM"); c.drawRightString(w - 40, 25, f"{i:02d}")
        c.showPage()
    c.save()
    # Antwortschlüssel: jede Inhaltsüberschrift mit der ersten PDF-Seite, auf der sie steht
    key = {}
    for i, (title, _, content) in enumerate(SLIDES, start=1):
        if content and title not in key:
            key[title] = i
    (HERE / "answer_key.json").write_text(json.dumps({"file": pdf.name, "topics": [{"heading": k, "page": v} for k, v in key.items()]}, indent=2) + "\n")
    print(f"{pdf.name}: {len(SLIDES)} Seiten, {len(key)} Themen im Antwortschlüssel")


if __name__ == "__main__":
    main()
