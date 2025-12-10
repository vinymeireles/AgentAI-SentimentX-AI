import os, re
from datetime import datetime
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer
)
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

# ---------------------------------
# CONFIG
# ---------------------------------
OUTPUT_DIR = os.path.join(os.getcwd(), 'sentiment_output')
os.makedirs(OUTPUT_DIR, exist_ok=True)

LOGO_PATH = os.path.join("Img", "logoAI.png")


# ---------------------------------
# LOAD & SAVE MARKDOWN
# ---------------------------------
def load_markdown(file_path):
    try:
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        return ""
    except Exception:
        return ""


def save_markdown(file_path, content):
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        return True
    except Exception:
        return False


# ---------------------------------
# HEADER / FOOTER (PDF)
# ---------------------------------
def header_footer(canvas, doc):
    canvas.saveState()

    # LOGO
    if os.path.exists(LOGO_PATH):
        try:
            canvas.drawImage(
                LOGO_PATH,
                x=2 * cm,
                y=27.2 * cm,
                width=3.5 * cm,
                preserveAspectRatio=True,
                mask='auto'
            )
        except Exception:
            pass

    # TÍTULO
    canvas.setFont("Helvetica-Bold", 13)
    canvas.drawString(6.2 * cm, 28.1 * cm, "AgentAI Sentiment — Relatório de Análise")

    # RODAPÉ
    canvas.setFont("Helvetica", 9)
    page = canvas.getPageNumber()
    text = f"Página {page} • AgentAI Sentiment © {datetime.now().year}"
    canvas.drawString(2 * cm, 1.5 * cm, text)

    canvas.restoreState()


# ---------------------------------
# MARKDOWN → PDF (PROFISSIONAL)
# ---------------------------------
def convert_md_to_pdf(md_path, pdf_path):
    try:
        if not os.path.exists(md_path):
            print("[ERRO] Arquivo markdown não encontrado.")
            return False

        with open(md_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        # Fonte Unicode segura para PT-BR
        pdfmetrics.registerFont(UnicodeCIDFont('HeiseiMin-W3'))

        styles = getSampleStyleSheet()

        # --------- ESTILOS ---------
        normal = ParagraphStyle(
            'NormalCustom',
            parent=styles['Normal'],
            fontName='HeiseiMin-W3',
            fontSize=11,
            leading=16
        )

        h1 = ParagraphStyle(
            'Heading1Custom',
            fontName='HeiseiMin-W3',
            textColor=colors.HexColor("#1f4acc"),
            fontSize=18,
            spaceAfter=12
        )

        h2 = ParagraphStyle(
            'Heading2Custom',
            fontName='HeiseiMin-W3',
            textColor=colors.HexColor("#3E84DF"),
            fontSize=14,
            spaceAfter=8
        )

        h3 = ParagraphStyle(
            'Heading3Custom',
            fontName='HeiseiMin-W3',
            textColor=colors.HexColor("#5a9cff"),
            fontSize=12,
            spaceAfter=6
        )

        bullet = ParagraphStyle(
            'BulletCustom',
            parent=styles['Normal'],
            fontName='HeiseiMin-W3',
            fontSize=11,
            leftIndent=20,
            leading=14
        )

        gray = ParagraphStyle(
            'GrayText',
            fontName='HeiseiMin-W3',
            textColor=colors.gray,
            alignment=TA_CENTER,
            fontSize=9,
        )

        story = []

        # --------- LIMPEZA GLOBAL ---------
        def clean_text(text):
            text = re.sub(r"[^\x00-\x7F]+", "", text)  # remove emojis quebrados
            text = text.replace("####", "").replace("###", "").replace("##", "")
            text = text.replace("**", "")
            return text.strip()

        # --------- PROCESSAMENTO MARKDOWN ---------
        for raw_line in lines:
            line = clean_text(raw_line.rstrip())

            if not line:
                story.append(Spacer(1, 8))
                continue

            # TÍTULOS
            if raw_line.strip().startswith("####"):
                story.append(Paragraph(line, h3))
                continue

            if raw_line.strip().startswith("###"):
                story.append(Paragraph(line, h3))
                continue

            if raw_line.strip().startswith("##"):
                story.append(Paragraph(line, h2))
                continue

            if raw_line.strip().startswith("#"):
                story.append(Paragraph(line, h1))
                continue

            # LISTAS
            if raw_line.strip().startswith("-"):
                content = clean_text(raw_line.replace("-", "").strip())
                story.append(Paragraph(f"• {content}", bullet))
                continue

            # TEXTO NORMAL
            story.append(Paragraph(line, normal))

        # RODAPÉ FINAL
        story.append(Spacer(1, 20))
        story.append(Paragraph("Relatório gerado automaticamente pelo AgentAI Sentiment", gray))

        # --------- CONSTRUIR PDF ---------
        doc = SimpleDocTemplate(
            pdf_path,
            pagesize=A4,
            topMargin=3.2 * cm,
            bottomMargin=2 * cm,
            leftMargin=2 * cm,
            rightMargin=2 * cm
        )

        doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)

        print(f"[OK] PDF gerado: {pdf_path}")
        return True

    except Exception as e:
        print(f"[ERRO] {e}")
        return False



# ---------------------------------
def file_exists(path):
    try:
        return os.path.exists(path) and os.path.getsize(path) > 0
    except Exception:
        return False
