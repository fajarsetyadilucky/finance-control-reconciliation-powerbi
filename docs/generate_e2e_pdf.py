from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_CENTER
import re

md_path  = r'D:\BOOTCAMP BUSSINESS INTELEGENCE & DATA ANALYST\project\portfolio BI Developer\docs\END_TO_END_BI_FLOW.md'
pdf_path = r'D:\BOOTCAMP BUSSINESS INTELEGENCE & DATA ANALYST\project\portfolio BI Developer\docs\END_TO_END_BI_FLOW.pdf'

DARK_BLUE  = colors.HexColor('#1a3a5c')
TEAL       = colors.HexColor('#0d6e6e')
LIGHT_GRAY = colors.HexColor('#f0f4f8')
MID_GRAY   = colors.HexColor('#6c757d')
WHITE      = colors.white
BLACK      = colors.HexColor('#1a1a2e')
GREEN      = colors.HexColor('#2d6a4f')
ORANGE     = colors.HexColor('#c94f1e')
YELLOW_BG  = colors.HexColor('#fff9e6')

doc = SimpleDocTemplate(pdf_path, pagesize=A4,
    rightMargin=1.8*cm, leftMargin=1.8*cm,
    topMargin=1.5*cm, bottomMargin=1.5*cm)

style_h1 = ParagraphStyle('H1', fontSize=18, textColor=DARK_BLUE, spaceAfter=4,
    fontName='Helvetica-Bold', alignment=TA_CENTER)
style_h1sub = ParagraphStyle('H1sub', fontSize=10, textColor=MID_GRAY, spaceAfter=2,
    fontName='Helvetica-Oblique', alignment=TA_CENTER)
style_h2 = ParagraphStyle('H2', fontSize=12, textColor=WHITE, spaceAfter=5, spaceBefore=12,
    fontName='Helvetica-Bold', backColor=DARK_BLUE,
    borderPadding=(5, 7, 5, 7))
style_h3 = ParagraphStyle('H3', fontSize=10, textColor=TEAL, spaceAfter=3, spaceBefore=7,
    fontName='Helvetica-Bold')
style_body = ParagraphStyle('Body', fontSize=9, textColor=BLACK, spaceAfter=3,
    fontName='Helvetica', leading=13)
style_note = ParagraphStyle('Note', fontSize=8.5, textColor=colors.HexColor('#5a4a00'),
    spaceAfter=4, fontName='Helvetica-Oblique', leftIndent=10, leading=12,
    backColor=YELLOW_BG, borderPadding=(4, 6, 4, 6))
style_bullet = ParagraphStyle('Bullet', fontSize=9, textColor=BLACK, spaceAfter=2,
    fontName='Helvetica', leftIndent=14, leading=13)
style_code = ParagraphStyle('Code', fontSize=7.5, textColor=GREEN, spaceAfter=1,
    fontName='Courier', leftIndent=10, leading=11, backColor=LIGHT_GRAY,
    borderPadding=(3, 6, 3, 6))
style_subtitle = ParagraphStyle('Subtitle', fontSize=9, textColor=MID_GRAY,
    fontName='Helvetica-Oblique', alignment=TA_CENTER, spaceAfter=4)

def clean_inline(txt):
    txt = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', txt)
    txt = re.sub(r'`([^`]+)`',
        lambda m: '<font name="Courier" color="#2d6a4f">' + m.group(1) + '</font>', txt)
    return txt

def make_table(rows):
    if not rows:
        return None
    cleaned = []
    for row in rows:
        cells = [c.strip() for c in row.strip().strip('|').split('|')]
        cleaned.append(cells)
    data = []
    for row in cleaned:
        if not all(re.match(r'^[-:]+$', c.strip()) for c in row if c.strip()):
            data.append(row)
    if len(data) < 1:
        return None
    max_cols = max(len(r) for r in data)
    data = [r + [''] * (max_cols - len(r)) for r in data]
    col_width = (A4[0] - 3.6 * cm) / max_cols
    col_widths = [col_width] * max_cols
    para_data = []
    for i, row in enumerate(data):
        para_row = []
        for cell in row:
            cell_clean = re.sub(r'\*\*(.*?)\*\*', r'\1', cell)
            if i == 0:
                para_row.append(Paragraph('<b>' + cell_clean + '</b>',
                    ParagraphStyle('TH', fontSize=8, textColor=WHITE,
                        fontName='Helvetica-Bold', leading=10)))
            else:
                para_row.append(Paragraph(cell_clean,
                    ParagraphStyle('TD', fontSize=8, textColor=BLACK,
                        fontName='Helvetica', leading=10)))
        para_data.append(para_row)
    t = Table(para_data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), DARK_BLUE),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, LIGHT_GRAY]),
        ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor('#dee2e6')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]))
    return t

with open(md_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

content = []
table_rows = []
in_table = False
in_code = False
code_lines = []
h1_count = 0

i = 0
while i < len(lines):
    line = lines[i].rstrip()

    # Code block
    if line.strip().startswith('```'):
        if not in_code:
            in_code = True
            code_lines = []
        else:
            in_code = False
            for cl in code_lines:
                content.append(Paragraph(cl if cl.strip() else '&nbsp;', style_code))
            content.append(Spacer(1, 4))
        i += 1
        continue

    if in_code:
        code_lines.append(line if line else ' ')
        i += 1
        continue

    # Table
    if line.startswith('|'):
        in_table = True
        table_rows.append(line)
        i += 1
        continue
    else:
        if in_table and table_rows:
            t = make_table(table_rows)
            if t:
                content.append(t)
                content.append(Spacer(1, 6))
            table_rows = []
            in_table = False

    # H1
    if re.match(r'^# [^#]', line):
        h1_count += 1
        txt = line[2:].strip()
        if h1_count == 1:
            content.append(Spacer(1, 4))
            content.append(Paragraph(txt, style_h1))
        else:
            content.append(Paragraph(txt, style_h1))
        i += 1
        continue

    # H2
    if re.match(r'^## [^#]', line):
        content.append(Spacer(1, 6))
        content.append(Paragraph('&nbsp;&nbsp;' + clean_inline(line[3:].strip()), style_h2))
        content.append(Spacer(1, 3))
        i += 1
        continue

    # H3
    if re.match(r'^### ', line):
        content.append(Paragraph(clean_inline(line[4:].strip()), style_h3))
        i += 1
        continue

    # HR
    if re.match(r'^---+$', line.strip()):
        content.append(HRFlowable(width='100%', thickness=0.5,
            color=colors.HexColor('#dee2e6'), spaceAfter=4))
        i += 1
        continue

    # Blockquote
    if line.startswith('> '):
        content.append(Paragraph(clean_inline(line[2:].strip()), style_note))
        i += 1
        continue

    # Bullet
    if re.match(r'^[-*] ', line):
        content.append(Paragraph('• ' + clean_inline(line[2:].strip()), style_bullet))
        i += 1
        continue

    # Numbered list
    if re.match(r'^\d+\. ', line):
        txt = re.sub(r'^\d+\. ', '', line)
        content.append(Paragraph('&nbsp;&nbsp;' + clean_inline(txt.strip()), style_bullet))
        i += 1
        continue

    # Italic subtitle
    if re.match(r'^\*[^*].+[^*]\*$', line.strip()):
        content.append(Paragraph(line.strip().strip('*'), style_subtitle))
        i += 1
        continue

    # Normal paragraph
    if line.strip():
        content.append(Paragraph(clean_inline(line.strip()), style_body))
    else:
        content.append(Spacer(1, 3))

    i += 1

if table_rows:
    t = make_table(table_rows)
    if t:
        content.append(t)

doc.build(content)
print('PDF berhasil:', pdf_path)
