#!/usr/bin/env python3
"""
Marketing Report PDF Generator — AI Marketing Claude Code Skills
Generates professional, client-ready PDF marketing reports with charts,
score visualizations, and prioritized action plans.

Requires: reportlab (pip install reportlab)
"""

import sys
import json
import os
from datetime import datetime

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.units import inch
    from reportlab.lib.colors import HexColor, white, black
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                     TableStyle, PageBreak, Image)
    from reportlab.graphics.shapes import Drawing, Rect, Circle, String, Line, Wedge
    from reportlab.graphics.charts.barcharts import VerticalBarChart
    from reportlab.graphics import renderPDF
except ImportError:
    print("Error: reportlab is required. Install with: pip install reportlab")
    sys.exit(1)


# Color palette
COLORS = {
    "primary": HexColor("#1B2A4A"),
    "accent": HexColor("#2D5BFF"),
    "highlight": HexColor("#FF6B35"),
    "success": HexColor("#00C853"),
    "warning": HexColor("#FFB300"),
    "danger": HexColor("#FF1744"),
    "light_bg": HexColor("#F5F7FA"),
    "text": HexColor("#2C3E50"),
    "text_light": HexColor("#7F8C9B"),
    "border": HexColor("#E0E6ED"),
    "white": white,
    "black": black,
}

# Labels en español (Chile)
LABELS = {
    "report_title": "Informe de Auditoría de Marketing",
    "generated": "Generado:",
    "overall_score": "Puntaje General de Marketing",
    "grade": "Nota",
    "score_breakdown": "Desglose de Puntajes",
    "category": "Categoría",
    "score": "Puntaje",
    "weight": "Peso",
    "status": "Estado",
    "strong": "Sólido",
    "needs_work": "Mejorable",
    "critical_status": "Crítico",
    "key_findings": "Hallazgos Clave",
    "severity": "Severidad",
    "finding": "Hallazgo",
    "action_plan": "Plan de Acción Priorizado",
    "quick_wins_title": "Ganancias Rápidas (Esta Semana)",
    "medium_term_title": "Mediano Plazo (1–3 Meses)",
    "strategic_title": "Estratégico (3–6 Meses)",
    "competitive_landscape": "Paisaje Competitivo",
    "methodology": "Metodología",
    "methodology_desc": (
        "Esta auditoría evalúa seis dimensiones clave de efectividad de marketing. "
        "Cada categoría recibe un puntaje de 0 a 100 basado en mejores prácticas "
        "del sector y benchmarks competitivos."
    ),
    "method_what": "Qué Medimos",
    "footer": "Generado por AI Marketing Suite para Claude Code",
    "method_rows": [
        ["Contenido y Mensajería", "25%", "Calidad del copy, propuesta de valor, efectividad de CTAs"],
        ["Optimización de Conversión", "20%", "Diseño del funnel, formularios, prueba social, reducción de fricción"],
        ["SEO y Visibilidad", "20%", "SEO on-page, SEO técnico, estructura de contenido"],
        ["Posicionamiento Competitivo", "15%", "Diferenciación de mercado, precios, estrategia vs competencia"],
        ["Marca y Confianza", "10%", "Calidad de diseño, señales de confianza, indicadores de autoridad"],
        ["Crecimiento y Estrategia", "10%", "Estrategia de precios, canales de adquisición, retención"],
    ],
    "severity_labels": {
        "Critical": "Crítico",
        "High": "Alto",
        "Medium": "Medio",
        "Low": "Bajo",
    },
    "positioning": "Posicionamiento",
    "pricing": "Precios",
    "social_proof": "Prueba Social",
    "content": "Contenido",
}

# Mapeo de nombres de categoría al español
CATEGORY_ES = {
    "Content & Messaging": "Contenido y Mensajería",
    "Conversion Optimization": "Optimización de Conversión",
    "SEO & Discoverability": "SEO y Visibilidad",
    "Competitive Positioning": "Posicionamiento Competitivo",
    "Brand & Trust": "Marca y Confianza",
    "Growth & Strategy": "Crecimiento y Estrategia",
}


def score_color(score):
    if score >= 80:
        return COLORS["success"]
    elif score >= 60:
        return COLORS["accent"]
    elif score >= 40:
        return COLORS["warning"]
    else:
        return COLORS["danger"]


def draw_score_gauge(score, size=100):
    d = Drawing(size + 20, size + 30)

    cx = size / 2 + 10
    cy = size / 2 + 15

    # Background circle
    d.add(Circle(cx, cy, size / 2,
                 fillColor=COLORS["light_bg"], strokeColor=COLORS["border"], strokeWidth=2))

    # Colored ring
    color = score_color(score)
    inner_r = size / 2 - 8
    d.add(Circle(cx, cy, inner_r, fillColor=color, strokeColor=None))

    # White center
    d.add(Circle(cx, cy, inner_r - 12, fillColor=COLORS["white"], strokeColor=None))

    # Score text
    d.add(String(cx, cy - 8, str(int(score)),
                 fontSize=22, fillColor=COLORS["primary"],
                 textAnchor="middle", fontName="Helvetica-Bold"))

    return d


def create_bar_chart(categories, scores, width=460, height=190):
    d = Drawing(width, height)

    bar_height = 20
    gap = 8
    label_col_width = 175
    score_col_width = 35
    max_bar_width = width - label_col_width - score_col_width - 15
    start_y = height - 20

    for i, (cat, score) in enumerate(zip(categories, scores)):
        y = start_y - i * (bar_height + gap)

        # Category label (translated)
        label = CATEGORY_ES.get(cat, cat)
        d.add(String(5, y + 4, label[:28],
                     fontSize=8.5, fillColor=COLORS["text"],
                     textAnchor="start", fontName="Helvetica"))

        # Background bar
        bar_x = label_col_width
        d.add(Rect(bar_x, y, max_bar_width, bar_height,
                   fillColor=COLORS["light_bg"], strokeColor=None))

        # Score bar
        bar_width = (score / 100) * max_bar_width
        color = score_color(score)
        d.add(Rect(bar_x, y, bar_width, bar_height,
                   fillColor=color, strokeColor=None))

        # Score label
        d.add(String(bar_x + max_bar_width + 8, y + 4, f"{int(score)}",
                     fontSize=9, fillColor=COLORS["text"],
                     textAnchor="start", fontName="Helvetica-Bold"))

    return d


def make_cell(text, style):
    """Wrap text in a Paragraph for proper word wrapping in table cells."""
    return Paragraph(str(text), style)


def generate_report(data, output_path):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=26,
        textColor=COLORS["primary"],
        spaceAfter=6,
        fontName="Helvetica-Bold"
    )

    subtitle_style = ParagraphStyle(
        "CustomSubtitle",
        parent=styles["Normal"],
        fontSize=13,
        textColor=COLORS["text_light"],
        spaceAfter=16,
        fontName="Helvetica"
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=COLORS["primary"],
        spaceBefore=20,
        spaceAfter=10,
        fontName="Helvetica-Bold"
    )

    subheading_style = ParagraphStyle(
        "CustomSubheading",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=COLORS["accent"],
        spaceBefore=14,
        spaceAfter=8,
        fontName="Helvetica-Bold"
    )

    body_style = ParagraphStyle(
        "CustomBody",
        parent=styles["Normal"],
        fontSize=9,
        textColor=COLORS["text"],
        spaceAfter=5,
        fontName="Helvetica",
        leading=13
    )

    cell_style = ParagraphStyle(
        "CellStyle",
        parent=styles["Normal"],
        fontSize=8,
        textColor=COLORS["text"],
        fontName="Helvetica",
        leading=11,
        spaceAfter=0,
        spaceBefore=0,
    )

    cell_bold_style = ParagraphStyle(
        "CellBoldStyle",
        parent=cell_style,
        fontName="Helvetica-Bold",
        textColor=COLORS["primary"],
    )

    header_cell_style = ParagraphStyle(
        "HeaderCellStyle",
        parent=styles["Normal"],
        fontSize=8,
        textColor=COLORS["white"],
        fontName="Helvetica-Bold",
        leading=11,
        spaceAfter=0,
        spaceBefore=0,
    )

    elements = []

    # === PORTADA ===
    elements.append(Spacer(1, 1.2 * inch))
    elements.append(Paragraph(LABELS["report_title"], title_style))

    url = data.get("url", "ejemplo.com")
    date_str = data.get("date", datetime.now().strftime("%d de %B de %Y"))
    elements.append(Paragraph(url, subtitle_style))
    elements.append(Paragraph(f"{LABELS['generated']} {date_str}", subtitle_style))
    elements.append(Spacer(1, 0.4 * inch))

    overall_score = data.get("overall_score", 0)
    gauge = draw_score_gauge(overall_score, size=100)
    elements.append(gauge)
    elements.append(Spacer(1, 0.25 * inch))

    grade = ("A+" if overall_score >= 90 else "A" if overall_score >= 80
             else "B" if overall_score >= 70 else "C" if overall_score >= 60
             else "D" if overall_score >= 50 else "F")
    elements.append(Paragraph(
        f"{LABELS['overall_score']}: {int(overall_score)}/100 ({LABELS['grade']}: {grade})",
        heading_style
    ))

    exec_summary = data.get("executive_summary", "")
    elements.append(Paragraph(exec_summary, body_style))

    elements.append(PageBreak())

    # === DESGLOSE DE PUNTAJES ===
    elements.append(Paragraph(LABELS["score_breakdown"], heading_style))

    categories = data.get("categories", {})
    cat_names = list(categories.keys()) if categories else [
        "Content & Messaging", "Conversion Optimization", "SEO & Discoverability",
        "Competitive Positioning", "Brand & Trust", "Growth & Strategy"
    ]
    cat_scores = [categories.get(c, {}).get("score", 50) for c in cat_names]

    chart = create_bar_chart(cat_names, cat_scores)
    elements.append(chart)
    elements.append(Spacer(1, 0.25 * inch))

    score_data = [[
        make_cell(LABELS["category"], header_cell_style),
        make_cell(LABELS["score"], header_cell_style),
        make_cell(LABELS["weight"], header_cell_style),
        make_cell(LABELS["status"], header_cell_style),
    ]]
    weights = ["25%", "20%", "20%", "15%", "10%", "10%"]
    for i, (name, score) in enumerate(zip(cat_names, cat_scores)):
        if score >= 75:
            status = LABELS["strong"]
        elif score >= 50:
            status = LABELS["needs_work"]
        else:
            status = LABELS["critical_status"]
        weight = weights[i] if i < len(weights) else "—"
        label = CATEGORY_ES.get(name, name)
        score_data.append([
            make_cell(label, cell_style),
            make_cell(f"{int(score)}/100", cell_style),
            make_cell(weight, cell_style),
            make_cell(status, cell_style),
        ])

    score_table = Table(score_data, colWidths=[200, 65, 55, 90])
    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLORS["primary"]),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, COLORS["border"]),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [COLORS["white"], COLORS["light_bg"]]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(score_table)

    elements.append(PageBreak())

    # === HALLAZGOS CLAVE ===
    elements.append(Paragraph(LABELS["key_findings"], heading_style))

    findings = data.get("findings", [])

    findings_data = [[
        make_cell(LABELS["severity"], header_cell_style),
        make_cell(LABELS["finding"], header_cell_style),
    ]]
    severity_colors = {
        "Critical": COLORS["danger"],
        "High": COLORS["highlight"],
        "Medium": COLORS["warning"],
        "Low": COLORS["accent"],
    }

    table_style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), COLORS["primary"]),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, COLORS["border"]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),
    ]

    for i, f in enumerate(findings, 1):
        severity_en = f.get("severity", "Medium")
        severity_es = LABELS["severity_labels"].get(severity_en, severity_en)
        finding_text = f.get("finding", "")
        color = severity_colors.get(severity_en, COLORS["warning"])

        sev_style = ParagraphStyle(
            f"SevStyle_{i}",
            parent=cell_style,
            fontName="Helvetica-Bold",
            textColor=color,
            alignment=1,
        )
        findings_data.append([
            make_cell(severity_es, sev_style),
            make_cell(finding_text, cell_style),
        ])
        # Alternate row backgrounds
        bg = COLORS["white"] if i % 2 == 1 else COLORS["light_bg"]
        table_style_cmds.append(("BACKGROUND", (0, i), (-1, i), bg))

    findings_table = Table(findings_data, colWidths=[75, 385])
    findings_table.setStyle(TableStyle(table_style_cmds))
    elements.append(findings_table)

    elements.append(PageBreak())

    # === PLAN DE ACCIÓN ===
    elements.append(Paragraph(LABELS["action_plan"], heading_style))

    elements.append(Paragraph(LABELS["quick_wins_title"], subheading_style))
    quick_wins = data.get("quick_wins", [])
    for i, win in enumerate(quick_wins, 1):
        elements.append(Paragraph(f"{i}. {win}", body_style))

    elements.append(Spacer(1, 0.2 * inch))

    elements.append(Paragraph(LABELS["medium_term_title"], subheading_style))
    medium_term = data.get("medium_term", [])
    for i, action in enumerate(medium_term, 1):
        elements.append(Paragraph(f"{i}. {action}", body_style))

    elements.append(Spacer(1, 0.2 * inch))

    elements.append(Paragraph(LABELS["strategic_title"], subheading_style))
    strategic = data.get("strategic", [])
    for i, action in enumerate(strategic, 1):
        elements.append(Paragraph(f"{i}. {action}", body_style))

    elements.append(PageBreak())

    # === PAISAJE COMPETITIVO ===
    if data.get("competitors"):
        elements.append(Paragraph(LABELS["competitive_landscape"], heading_style))

        brand_name = data.get("brand_name", "Empresa")
        competitors = data["competitors"][:3]

        # Número de columnas: 1 (fila label) + 1 (brand) + N competidores
        num_cols = 1 + 1 + len(competitors)
        total_width = 460
        label_col = 90
        data_col = (total_width - label_col) / (num_cols - 1)

        # Fila header
        header_row = [make_cell("", header_cell_style)]
        header_row.append(make_cell(brand_name, header_cell_style))
        for comp in competitors:
            header_row.append(make_cell(comp.get("name", "Competidor"), header_cell_style))

        comp_data = [header_row]

        # Filas de datos
        row_defs = [
            (LABELS["positioning"], "positioning"),
            (LABELS["pricing"], "pricing"),
            (LABELS["social_proof"], "social_proof"),
            (LABELS["content"], "content"),
        ]

        for row_idx, (row_label, key) in enumerate(row_defs):
            row = [make_cell(row_label, cell_bold_style)]
            # Datos de la marca principal: buscar en el primer elemento de competitors
            # que tenga el mismo nombre que brand_name, o el primero disponible
            brand_data = "—"
            brand_comp = None
            for c in competitors:
                if c.get("name", "").strip().lower() == brand_name.strip().lower():
                    brand_comp = c
                    break
            if brand_comp:
                brand_data = brand_comp.get(key, "—") or "—"
            row.append(make_cell(brand_data, cell_style))

            for comp in competitors:
                if comp.get("name", "").strip().lower() == brand_name.strip().lower():
                    row.append(make_cell("—", cell_style))
                else:
                    row.append(make_cell(comp.get(key, "—") or "—", cell_style))

            comp_data.append(row)

        col_widths = [label_col] + [data_col] * (num_cols - 1)
        comp_table = Table(comp_data, colWidths=col_widths)

        comp_table_style = [
            ("BACKGROUND", (0, 0), (-1, 0), COLORS["primary"]),
            ("FONTSIZE", (0, 0), (-1, -1), 7.5),
            ("GRID", (0, 0), (-1, -1), 0.5, COLORS["border"]),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [COLORS["white"], COLORS["light_bg"]]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ]
        comp_table.setStyle(TableStyle(comp_table_style))
        elements.append(comp_table)
        elements.append(PageBreak())

    # === METODOLOGÍA ===
    elements.append(Paragraph(LABELS["methodology"], heading_style))
    elements.append(Paragraph(LABELS["methodology_desc"], body_style))
    elements.append(Spacer(1, 0.15 * inch))

    method_data = [[
        make_cell(LABELS["category"], header_cell_style),
        make_cell(LABELS["weight"], header_cell_style),
        make_cell(LABELS["method_what"], header_cell_style),
    ]]
    for row in LABELS["method_rows"]:
        method_data.append([
            make_cell(row[0], cell_bold_style),
            make_cell(row[1], cell_style),
            make_cell(row[2], cell_style),
        ])

    method_table = Table(method_data, colWidths=[145, 45, 280])
    method_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLORS["primary"]),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, COLORS["border"]),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [COLORS["white"], COLORS["light_bg"]]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(method_table)

    elements.append(Spacer(1, 0.5 * inch))
    elements.append(Paragraph(
        LABELS["footer"],
        ParagraphStyle("Footer", parent=body_style, fontSize=8, textColor=COLORS["text_light"])
    ))

    doc.build(elements)
    return output_path


def main():
    if len(sys.argv) < 2:
        sample_data = {
            "url": "https://ejemplo.com",
            "date": datetime.now().strftime("%d de %B de %Y"),
            "overall_score": 62,
            "brand_name": "Empresa Ejemplo",
            "executive_summary": (
                "Esta auditoría revela oportunidades de alto impacto para mejorar las tasas de conversión "
                "y fortalecer el posicionamiento competitivo. El sitio tiene bases sólidas de contenido "
                "pero presenta brechas en optimización de conversión y posicionamiento competitivo."
            ),
            "categories": {
                "Content & Messaging": {"score": 68, "weight": "25%"},
                "Conversion Optimization": {"score": 52, "weight": "20%"},
                "SEO & Discoverability": {"score": 74, "weight": "20%"},
                "Competitive Positioning": {"score": 48, "weight": "15%"},
                "Brand & Trust": {"score": 70, "weight": "10%"},
                "Growth & Strategy": {"score": 55, "weight": "10%"},
            },
            "findings": [
                {"severity": "Critical", "finding": "El titular de la homepage es genérico — no comunica la propuesta de valor al público objetivo en menos de 5 segundos"},
                {"severity": "Critical", "finding": "No hay prueba social visible por encima del pliegue en la homepage"},
                {"severity": "High", "finding": "El botón de CTA principal dice 'Enviar' — debería usar texto orientado al valor"},
                {"severity": "High", "finding": "La página de precios carece de comparativas y no aborda objeciones"},
                {"severity": "Medium", "finding": "Faltan páginas de comparación con competidores — se pierde tráfico de alta intención"},
                {"severity": "Medium", "finding": "Los artículos del blog no tienen enlaces internos a páginas de producto"},
                {"severity": "Low", "finding": "Links a redes sociales en el footer pero sin integración de prueba social"},
            ],
            "quick_wins": [
                "Reescribir el titular: 'Bienvenido a nuestra plataforma' → 'Triplica tus leads calificados en 30 días — sin llamadas en frío'",
                "Agregar 5 logos de clientes con el texto 'Con la confianza de +500 empresas' sobre el pliegue",
                "Cambiar el botón del formulario de 'Enviar' a 'Obtener Mi Auditoría Gratuita'",
                "Agregar sección de testimonios con nombre, foto, empresa y resultados específicos",
            ],
            "medium_term": [
                "Crear landing pages '[Competidor] Alternativa' para los 3 principales competidores",
                "Producir 3 casos de éxito en video con resultados medibles de clientes",
                "Implementar popup de intención de salida con oferta de lead magnet",
                "Lanzar secuencia de email nurturing para leads que no convierten de inmediato",
            ],
            "strategic": [
                "Desarrollar hub de autoridad de contenido con 10 páginas pilar para keywords de alto volumen",
                "Construir programa de referidos con incentivos dobles",
                "Lanzar campañas de retargeting en Meta y Google con mensajes basados en el funnel",
                "Crear herramienta gratuita o evaluación para capturar leads en la parte superior del funnel",
            ],
            "competitors": [
                {"name": "Comp A", "positioning": "Plataforma todo-en-uno", "pricing": "$49–199/mes", "social_proof": "+10.000 usuarios", "content": "Blog activo"},
                {"name": "Comp B", "positioning": "Enfoque enterprise", "pricing": "Precio personalizado", "social_proof": "Logos Fortune 500", "content": "Whitepapers"},
                {"name": "Comp C", "positioning": "Económico", "pricing": "Gratis–$29/mes", "social_proof": "4,8★ en G2", "content": "Canal YouTube"},
            ],
        }

        output = "MARKETING-REPORT-sample.pdf"
        generate_report(sample_data, output)
        print(f"Reporte de muestra generado: {output}")
        return

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "MARKETING-REPORT.pdf"

    with open(input_file, "r") as f:
        data = json.load(f)

    generate_report(data, output_file)
    print(f"Report generated: {output_file}")


if __name__ == "__main__":
    main()
