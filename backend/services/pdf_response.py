from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from io import BytesIO


def render_response_pdf(text: str) -> bytes:
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    x = 50
    y = height - 50
    for line in text.split('\n'):
        # Simple wrap: split long lines roughly
        while len(line) > 90:
            c.drawString(x, y, line[:90])
            line = line[90:]
            y -= 14
            if y < 50:
                c.showPage()
                y = height - 50
        c.drawString(x, y, line)
        y -= 14
        if y < 50:
            c.showPage()
            y = height - 50
    c.showPage()
    c.save()
    pdf = buffer.getvalue()
    buffer.close()
    return pdf

