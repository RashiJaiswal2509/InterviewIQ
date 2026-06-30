from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


def generate_report(feedback_list):
    pdf_path = "static/interview_report.pdf"

    doc = SimpleDocTemplate(pdf_path)
    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph("Interview Performance Report", styles["Title"])
    )

    elements.append(Spacer(1, 20))

    for i, feedback in enumerate(feedback_list, start=1):
        elements.append(
            Paragraph(f"<b>Question {i}:</b> {feedback['question']}",
                      styles["Heading2"])
        )

        elements.append(
            Paragraph(f"<b>Your Answer:</b> {feedback['answer']}",
                      styles["BodyText"])
        )

        elements.append(
            Paragraph(f"<b>Technical Score:</b> {feedback['score']}/100",
                      styles["BodyText"])
        )

        elements.append(
            Paragraph(f"<b>Communication:</b> {feedback['communication']}",
                      styles["BodyText"])
        )

        elements.append(
            Paragraph(f"<b>Confidence:</b> {feedback['confidence']}",
                      styles["BodyText"])
        )

        elements.append(Spacer(1, 20))

    doc.build(elements)