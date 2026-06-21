import os
import pandas as pd
import io
from datetime import datetime
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

from utils.calculations import calculate_metrics
from services.analytics_engine import (
    get_campaign_rankings, 
    get_platform_analysis, 
    get_geographic_analysis, 
    generate_business_insights
)
from services.health_score_engine import calculate_campaign_health_scores, get_alerts
from services.recommendation_engine import (
    generate_executive_ai_summary,
    generate_detailed_briefing,
    scan_opportunities,
    get_budget_recommendations,
    get_ai_action_plan
)

def set_cell_background(cell, color_hex):
    """Word table cell helper to set background color."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color_hex)
    tcPr.append(shd)

def generate_pdf_report(df: pd.DataFrame, file_path: str):
    """
    Generates a professional 11-section PDF marketing intelligence report.
    """
    metrics = calculate_metrics(df)
    rankings = get_campaign_rankings(df)
    platforms = get_platform_analysis(df)
    countries = get_geographic_analysis(df)
    briefing = generate_detailed_briefing(df)
    health_df = calculate_campaign_health_scores(df)
    opps = scan_opportunities(df)
    recs = get_budget_recommendations(df)
    action_plan = get_ai_action_plan(df)
    insights = generate_business_insights(df)

    doc = SimpleDocTemplate(
        file_path,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    primary_color = colors.HexColor("#2a5298")
    secondary_color = colors.HexColor("#11998e")
    dark_neutral = colors.HexColor("#212529")
    light_neutral = colors.HexColor("#f8f9fa")
    
    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=26,
        leading=32,
        textColor=primary_color,
        spaceAfter=15,
        alignment=1
    )
    
    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=13,
        leading=18,
        textColor=colors.HexColor("#6c757d"),
        spaceAfter=40,
        alignment=1
    )
    
    meta_style = ParagraphStyle(
        'CoverMeta',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=14,
        textColor=dark_neutral,
        alignment=1
    )
    
    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=22,
        textColor=primary_color,
        spaceBefore=15,
        spaceAfter=10,
        keepWithNext=True
    )
    
    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=secondary_color,
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=dark_neutral,
        spaceAfter=8
    )
    
    body_bold = ParagraphStyle(
        'BodyBold',
        parent=body_style,
        fontName='Helvetica-Bold'
    )

    table_header_style = ParagraphStyle(
        'TableHeaderStyle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=11,
        textColor=colors.white,
        alignment=1
    )
    
    table_cell_style = ParagraphStyle(
        'TableCellStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=dark_neutral,
        alignment=1
    )
    
    table_cell_left = ParagraphStyle(
        'TableCellLeftStyle',
        parent=table_cell_style,
        alignment=0
    )

    story = []
    
    # ------------------ COVER PAGE ------------------
    story.append(Spacer(1, 100))
    story.append(Paragraph("📊", ParagraphStyle('Icon', parent=title_style, fontSize=60, leading=70, spaceAfter=20)))
    story.append(Paragraph("AI-POWERED MARKETING CAMPAIGN INTELLIGENCE", title_style))
    story.append(Paragraph("EXECUTIVE REPORT & PORTFOLIO PERFORMANCE BRIEF", subtitle_style))
    story.append(Spacer(1, 100))
    story.append(Paragraph(f"<b>Date:</b> {datetime.now().strftime('%B %d, %Y')}", meta_style))
    story.append(Paragraph("<b>Prepared For:</b> Senior Executive Leadership", meta_style))
    story.append(Paragraph("<b>Platform Scope:</b> Unified Performance Data Engine", meta_style))
    story.append(Paragraph("<b>Security Level:</b> Confidential - Internal Use Only", ParagraphStyle('CoverSec', parent=meta_style, textColor=colors.HexColor("#dc3545"), spaceBefore=10)))
    story.append(PageBreak())
    
    # ------------------ EXECUTIVE SUMMARY ------------------
    story.append(Paragraph("1. Executive Summary", h1_style))
    story.append(Paragraph("<b>Briefing Assessment:</b>", h2_style))
    story.append(Paragraph(briefing['overview'], body_style))
    story.append(Spacer(1, 10))
    
    story.append(Paragraph("<b>AI Strategic Overview:</b>", h2_style))
    summary_ai = generate_executive_ai_summary(df)
    story.append(Paragraph(summary_ai, body_style))
    story.append(PageBreak())
    
    # ------------------ KPI OVERVIEW ------------------
    story.append(Paragraph("2. KPI Performance Overview", h1_style))
    story.append(Paragraph(
        "A consolidated summary of core marketing metrics aggregated across all active campaigns, geographies, and channels.",
        body_style
    ))
    
    kpi_data = [
        [Paragraph("Performance Metric", table_header_style), Paragraph("Calculated Value", table_header_style), Paragraph("Definition & Benchmark", table_header_style)],
        [Paragraph("Total Revenue", table_cell_left), Paragraph(f"${metrics['total_revenue']:,.2f}", table_cell_style), Paragraph("Total financial return generated by campaigns.", table_cell_left)],
        [Paragraph("Ad Spend (Cost)", table_cell_left), Paragraph(f"${metrics['total_spend']:,.2f}", table_cell_style), Paragraph("Total advertising investment across channels.", table_cell_left)],
        [Paragraph("Return on Ad Spend (ROAS)", table_cell_left), Paragraph(f"<b>{metrics['roas']:.2f}x</b>", table_cell_style), Paragraph("Revenue generated per dollar spent. Target >= 2.0x.", table_cell_left)],
        [Paragraph("Total Conversions", table_cell_left), Paragraph(f"{metrics['total_conversions']:,}", table_cell_style), Paragraph("Completed acquisition actions (sales, leads).", table_cell_left)],
        [Paragraph("Total Impressions", table_cell_left), Paragraph(f"{metrics['total_impressions']:,}", table_cell_style), Paragraph("Total times ad was served to target users.", table_cell_left)],
        [Paragraph("Total Clicks", table_cell_left), Paragraph(f"{metrics['total_clicks']:,}", table_cell_style), Paragraph("Total inbound ad engagements recorded.", table_cell_left)],
        [Paragraph("Click-Through Rate (CTR)", table_cell_left), Paragraph(f"{metrics['ctr']:.2f}%", table_cell_style), Paragraph("Clicks divided by Impressions. Target >= 1.5%.", table_cell_left)],
        [Paragraph("Conversion Rate (CVR)", table_cell_left), Paragraph(f"{metrics['conversion_rate']:.2f}%", table_cell_style), Paragraph("Conversions divided by Clicks. Target >= 2.0%.", table_cell_left)],
        [Paragraph("Cost Per Click (CPC)", table_cell_left), Paragraph(f"${metrics['cpc']:.2f}", table_cell_style), Paragraph("Average ad cost per inbound click registered.", table_cell_left)],
        [Paragraph("Cost Per Acquisition (CPA)", table_cell_left), Paragraph(f"${metrics['cpa']:.2f}", table_cell_style), Paragraph("Average cost spent to acquire one conversion.", table_cell_left)]
    ]
    
    kpi_table = Table(kpi_data, colWidths=[150, 100, 254])
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), primary_color),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#dee2e6")),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, light_neutral])
    ]))
    story.append(kpi_table)
    story.append(PageBreak())
    
    # ------------------ CAMPAIGN ANALYSIS ------------------
    story.append(Paragraph("3. Campaign Analysis", h1_style))
    story.append(Paragraph(
        "Rankings of the top campaign structures operating in this portfolio, ordered by gross revenue contributions.",
        body_style
    ))
    
    camp_df = rankings['all'].head(10)
    camp_headers = ["Campaign Name", "Spend", "Revenue", "Conversions", "CPA", "ROAS"]
    camp_rows = [[Paragraph(h, table_header_style) for h in camp_headers]]
    
    for _, r in camp_df.iterrows():
        camp_rows.append([
            Paragraph(r['campaign_name'], table_cell_left),
            Paragraph(f"${r['spend']:,.2f}", table_cell_style),
            Paragraph(f"${r['revenue']:,.2f}", table_cell_style),
            Paragraph(f"{r['conversions']:,}", table_cell_style),
            Paragraph(f"${r['cpa']:.2f}", table_cell_style),
            Paragraph(f"<b>{r['roas']:.2f}x</b>", table_cell_style)
        ])
        
    camp_table = Table(camp_rows, colWidths=[174, 65, 65, 65, 65, 70])
    camp_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), primary_color),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#dee2e6")),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, light_neutral])
    ]))
    story.append(camp_table)
    story.append(Spacer(1, 20))
    
    # ------------------ PLATFORM ANALYSIS ------------------
    story.append(Paragraph("4. Platform Channel Performance", h1_style))
    story.append(Paragraph(
        "Cross-channel network comparison comparing spend distribution, revenue contribution, and capital efficiency.",
        body_style
    ))
    
    plat_df = platforms['data']
    plat_headers = ["Platform", "Impressions", "Spend", "Revenue", "CVR", "ROAS"]
    plat_rows = [[Paragraph(h, table_header_style) for h in plat_headers]]
    
    for _, r in plat_df.iterrows():
        plat_rows.append([
            Paragraph(r['platform'], table_cell_left),
            Paragraph(f"{r['impressions']:,}", table_cell_style),
            Paragraph(f"${r['spend']:,.2f}", table_cell_style),
            Paragraph(f"${r['revenue']:,.2f}", table_cell_style),
            Paragraph(f"{r['conversion_rate']:.2f}%", table_cell_style),
            Paragraph(f"<b>{r['roas']:.2f}x</b>", table_cell_style)
        ])
        
    plat_table = Table(plat_rows, colWidths=[124, 75, 75, 75, 75, 80])
    plat_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), primary_color),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#dee2e6")),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, light_neutral])
    ]))
    story.append(plat_table)
    story.append(PageBreak())
    
    # ------------------ GEOGRAPHIC ANALYSIS ------------------
    story.append(Paragraph("5. Geographic Market Breakdown", h1_style))
    story.append(Paragraph(
        "Breakdown of localized performance indicators across target geographic regions.",
        body_style
    ))
    
    geo_df = countries['data']
    geo_headers = ["Country", "Spend", "Revenue", "Conversions", "CPA", "ROAS"]
    geo_rows = [[Paragraph(h, table_header_style) for h in geo_headers]]
    
    for _, r in geo_df.iterrows():
        geo_rows.append([
            Paragraph(r['country'], table_cell_left),
            Paragraph(f"${r['spend']:,.2f}", table_cell_style),
            Paragraph(f"${r['revenue']:,.2f}", table_cell_style),
            Paragraph(f"{r['conversions']:,}", table_cell_style),
            Paragraph(f"${r['cpa']:.2f}", table_cell_style),
            Paragraph(f"<b>{r['roas']:.2f}x</b>", table_cell_style)
        ])
        
    geo_table = Table(geo_rows, colWidths=[124, 75, 75, 75, 75, 80])
    geo_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), primary_color),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#dee2e6")),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, light_neutral])
    ]))
    story.append(geo_table)
    story.append(Spacer(1, 20))
    
    # ------------------ AI INSIGHTS ------------------
    story.append(Paragraph("6. Corporate AI Insights", h1_style))
    for ins in insights[:4]:
        border_col = colors.HexColor("#28a745") if ins['type'] == 'success' else colors.HexColor("#dc3545") if ins['type'] == 'danger' else colors.HexColor("#fd7e14")
        ins_data = [[
            Paragraph(f"<b>{ins['title']}</b><br/>{ins['message']}<br/><i>Action Plan:</i> {ins['action']}", body_style)
        ]]
        ins_table = Table(ins_data, colWidths=[504])
        ins_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), light_neutral),
            ('BOX', (0,0), (-1,-1), 1.5, border_col),
            ('TOPPADDING', (0,0), (-1,-1), 8),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ('LEFTPADDING', (0,0), (-1,-1), 12),
            ('RIGHTPADDING', (0,0), (-1,-1), 12)
        ]))
        story.append(ins_table)
        story.append(Spacer(1, 10))
    story.append(PageBreak())
    
    # ------------------ CAMPAIGN HEALTH SCORES ------------------
    story.append(Paragraph("7. Campaign Health Score Diagnostic", h1_style))
    story.append(Paragraph(
        "A multi-dimensional scoring profile (0-100) evaluating CPA margins, ROAS return, CTR engagement, and conversion flows.",
        body_style
    ))
    
    health_headers = ["Campaign Name", "Score", "Status", "Spend", "ROAS", "Diagnostic explanation"]
    health_rows = [[Paragraph(h, table_header_style) for h in health_headers]]
    
    for _, r in health_df.head(10).iterrows():
        health_rows.append([
            Paragraph(r['campaign_name'], table_cell_left),
            Paragraph(f"<b>{r['health_score']}</b>", table_cell_style),
            Paragraph(r['status'], table_cell_style),
            Paragraph(f"${r['spend']:,.2f}", table_cell_style),
            Paragraph(f"{r['roas']:.2f}x", table_cell_style),
            Paragraph(r['explanation'], ParagraphStyle('HealthNote', parent=table_cell_style, fontSize=7.5, leading=9, alignment=0))
        ])
        
    health_table = Table(health_rows, colWidths=[100, 40, 50, 60, 44, 210])
    health_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), primary_color),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#dee2e6")),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, light_neutral])
    ]))
    story.append(health_table)
    story.append(PageBreak())
    
    # ------------------ OPPORTUNITIES ------------------
    story.append(Paragraph("8. Growth & Scaling Opportunities", h1_style))
    story.append(Paragraph(
        "AI-detected scaling areas designed to capture incremental returns by shifting budget structures.",
        body_style
    ))
    
    for opp in opps[:3]:
        opp_block = [
            Paragraph(f"<b>💡 {opp['title']}</b> - Target: {opp['campaign']}", h2_style),
            Paragraph(f"<b>Impact Rating:</b> {opp['impact']}", body_bold),
            Paragraph(opp['explanation'], body_style),
            Paragraph(f"<b>⚡ Suggested Scaling Action:</b> {opp['action']}", ParagraphStyle('ActionBold', parent=body_style, fontName='Helvetica-Bold', textColor=secondary_color)),
            Spacer(1, 10)
        ]
        story.append(KeepTogether(opp_block))
    story.append(Spacer(1, 10))
    
    # ------------------ BUDGET RECOMMENDATIONS ------------------
    story.append(Paragraph("9. Strategic Budget Recommendations", h1_style))
    story.append(Paragraph(
        "Capital reallocation plan containing explicit campaign-level Increase, Reduce, or Pause directions.",
        body_style
    ))
    
    rec_headers = ["Action Direction", "Target Campaign", "Analytical Justification", "Projected Business Impact"]
    rec_rows = [[Paragraph(h, table_header_style) for h in rec_headers]]
    
    for r in recs[:5]:
        act_col = colors.HexColor("#28a745") if r['action'] == "Increase Budget" else colors.HexColor("#fd7e14") if r['action'] == "Reduce Budget" else colors.HexColor("#dc3545")
        rec_rows.append([
            Paragraph(f"<font color='{act_col.hexval()}'><b>{r['action']}</b></font>", table_cell_style),
            Paragraph(r['campaign'], table_cell_left),
            Paragraph(r['reason'], ParagraphStyle('ReasonCell', parent=table_cell_style, fontSize=7.5, leading=10, alignment=0)),
            Paragraph(r['impact'], ParagraphStyle('ImpactCell', parent=table_cell_style, fontSize=7.5, leading=10, alignment=0))
        ])
        
    rec_table = Table(rec_rows, colWidths=[90, 114, 150, 150])
    rec_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), primary_color),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#dee2e6")),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, light_neutral])
    ]))
    story.append(rec_table)
    story.append(PageBreak())
    
    # ------------------ ACTION PLAN ------------------
    story.append(Paragraph("10. Tactical Operations Action Plan", h1_style))
    story.append(Paragraph(
        "A structured, prioritized checklist of operations to execute immediately to minimize ad spend waste and accelerate ROI.",
        body_style
    ))
    
    for p_label, tasks in action_plan.items():
        if not tasks:
            continue
        p_color = "#dc3545" if "Priority 1" in p_label else "#e0a800" if "Priority 2" in p_label else "#11998e"
        story.append(Paragraph(f"<font color='{p_color}'><b>{p_label.upper()}</b></font>", h2_style))
        for t in tasks:
            story.append(Paragraph(f"• {t}", ParagraphStyle('BulletStyle', parent=body_style, leftIndent=15, spaceAfter=4)))
        story.append(Spacer(1, 10))
        
    doc.build(story)

def generate_docx_report(df: pd.DataFrame, file_path: str):
    """
    Generates a professional 11-section Word Document marketing intelligence report.
    """
    metrics = calculate_metrics(df)
    rankings = get_campaign_rankings(df)
    platforms = get_platform_analysis(df)
    countries = get_geographic_analysis(df)
    briefing = generate_detailed_briefing(df)
    health_df = calculate_campaign_health_scores(df)
    opps = scan_opportunities(df)
    recs = get_budget_recommendations(df)
    action_plan = get_ai_action_plan(df)
    insights = generate_business_insights(df)

    doc = Document()
    
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    primary_color = RGBColor(42, 82, 152)
    secondary_color = RGBColor(17, 153, 142)
    dark_neutral = RGBColor(33, 37, 41)
    light_gray = "F8F9FA"

    def format_run(run, font_name="Calibri", size_pt=11, color=dark_neutral, bold=False, italic=False):
        run.font.name = font_name
        run.font.size = Pt(size_pt)
        run.font.color.rgb = color
        run.bold = bold
        run.italic = italic

    # COVER PAGE
    p_spacing = doc.add_paragraph()
    p_spacing.paragraph_format.space_before = Pt(120)
    
    p_icon = doc.add_paragraph()
    p_icon.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_icon = p_icon.add_run("📊")
    format_run(run_icon, font_name="Calibri", size_pt=50)
    
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(10)
    run_title = p_title.add_run("AI-POWERED MARKETING CAMPAIGN INTELLIGENCE")
    format_run(run_title, font_name="Calibri", size_pt=24, color=primary_color, bold=True)
    
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(150)
    run_sub = p_sub.add_run("Executive Performance Audit & Optimization Roadmap")
    format_run(run_sub, font_name="Calibri", size_pt=12, color=RGBColor(108, 117, 125), italic=True)
    
    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.paragraph_format.line_spacing = 1.3
    
    run_meta1 = p_meta.add_run(f"Report Date: {datetime.now().strftime('%B %d, %Y')}\n")
    format_run(run_meta1, font_name="Calibri", size_pt=10, bold=True)
    
    run_meta2 = p_meta.add_run("Prepared For: Senior Executive Leadership\n")
    format_run(run_meta2, font_name="Calibri", size_pt=10)
    
    run_meta3 = p_meta.add_run("Classification: Confidential - Internal Operations Review")
    format_run(run_meta3, font_name="Calibri", size_pt=9, color=RGBColor(220, 53, 69), bold=True)
    
    doc.add_page_break()

    def add_section_heading(text, level=1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.keep_with_next = True
        
        if level == 1:
            run = p.add_run(text)
            format_run(run, font_name="Calibri", size_pt=16, color=primary_color, bold=True)
        else:
            run = p.add_run(text)
            format_run(run, font_name="Calibri", size_pt=12, color=secondary_color, bold=True)
        return p

    def add_body_text(text, bold=False, italic=False):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        run = p.add_run(text)
        format_run(run, font_name="Calibri", size_pt=10.5, color=dark_neutral, bold=bold, italic=italic)
        return p

    # EXECUTIVE SUMMARY
    add_section_heading("1. Executive Summary")
    add_section_heading("Briefing Assessment:", level=2)
    add_body_text(briefing['overview'])
    
    add_section_heading("AI Strategic Overview:", level=2)
    summary_ai = generate_executive_ai_summary(df)
    add_body_text(summary_ai)
    doc.add_page_break()

    # KPI OVERVIEW
    add_section_heading("2. KPI Performance Overview")
    add_body_text("A consolidated account summary of core marketing KPIs and investment returns.")
    
    kpi_headers = ["Performance Indicator", "Value", "Definition / Benchmark Target"]
    kpi_table_data = [
        ("Total Revenue", f"${metrics['total_revenue']:,.2f}", "Total financial return generated by campaigns."),
        ("Ad Spend (Cost)", f"${metrics['total_spend']:,.2f}", "Total advertising investment across channels."),
        ("Return on Ad Spend (ROAS)", f"{metrics['roas']:.2f}x", "Revenue generated per dollar spent. Target >= 2.0x."),
        ("Total Conversions", f"{metrics['total_conversions']:,}", "Completed acquisition actions (sales, leads)."),
        ("Total Impressions", f"{metrics['total_impressions']:,}", "Total times ad was served to target users."),
        ("Total Clicks", f"{metrics['total_clicks']:,}", "Total inbound ad engagements recorded."),
        ("Click-Through Rate (CTR)", f"{metrics['ctr']:.2f}%", "Clicks divided by Impressions. Target >= 1.5%."),
        ("Conversion Rate (CVR)", f"{metrics['conversion_rate']:.2f}%", "Conversions divided by Clicks. Target >= 2.0%."),
        ("Cost Per Click (CPC)", f"${metrics['cpc']:.2f}", "Average ad cost per inbound click registered."),
        ("Cost Per Acquisition (CPA)", f"${metrics['cpa']:.2f}", "Average cost spent to acquire one conversion.")
    ]
    
    table = doc.add_table(rows=1, cols=3)
    table.style = 'Light Shading Accent 1'
    hdr_cells = table.rows[0].cells
    for idx, header in enumerate(kpi_headers):
        hdr_cells[idx].text = header
        set_cell_background(hdr_cells[idx], "2A5298")
        run = hdr_cells[idx].paragraphs[0].runs[0]
        format_run(run, font_name="Calibri", size_pt=10, color=RGBColor(255, 255, 255), bold=True)
        
    for row_idx, row_data in enumerate(kpi_table_data):
        row_cells = table.add_row().cells
        for col_idx, cell_value in enumerate(row_data):
            row_cells[col_idx].text = cell_value
            if row_idx % 2 == 1:
                set_cell_background(row_cells[col_idx], light_gray)
            run = row_cells[col_idx].paragraphs[0].runs[0]
            bold = True if col_idx == 1 and "x" in cell_value else False
            format_run(run, font_name="Calibri", size_pt=9.5, bold=bold)
            
    doc.add_page_break()

    # CAMPAIGN ANALYSIS
    add_section_heading("3. Campaign Analysis")
    add_body_text("Rankings of top individual campaign structures operating in this account portfolio, ordered by gross revenue contributions.")
    
    camp_headers = ["Campaign Name", "Spend", "Revenue", "Conversions", "CPA", "ROAS"]
    camp_df = rankings['all'].head(10)
    
    c_table = doc.add_table(rows=1, cols=6)
    c_table.style = 'Light Shading Accent 1'
    hdr_cells = c_table.rows[0].cells
    for idx, header in enumerate(camp_headers):
        hdr_cells[idx].text = header
        set_cell_background(hdr_cells[idx], "2A5298")
        run = hdr_cells[idx].paragraphs[0].runs[0]
        format_run(run, font_name="Calibri", size_pt=9.5, color=RGBColor(255, 255, 255), bold=True)
        
    for r_idx, (_, r) in enumerate(camp_df.iterrows()):
        row_cells = c_table.add_row().cells
        row_values = [
            r['campaign_name'],
            f"${r['spend']:,.2f}",
            f"${r['revenue']:,.2f}",
            f"{r['conversions']:,}",
            f"${r['cpa']:.2f}",
            f"{r['roas']:.2f}x"
        ]
        for col_idx, val in enumerate(row_values):
            row_cells[col_idx].text = str(val)
            if r_idx % 2 == 1:
                set_cell_background(row_cells[col_idx], light_gray)
            run = row_cells[col_idx].paragraphs[0].runs[0]
            format_run(run, font_name="Calibri", size_pt=9, bold=(col_idx == 5))
            
    # PLATFORM ANALYSIS
    doc.add_paragraph()
    add_section_heading("4. Platform Channel Performance")
    add_body_text("Cross-channel ad network performance summary comparing budget weights and revenue multipliers.")
    
    plat_df = platforms['data']
    plat_headers = ["Platform", "Impressions", "Spend", "Revenue", "CVR", "ROAS"]
    p_table = doc.add_table(rows=1, cols=6)
    p_table.style = 'Light Shading Accent 1'
    hdr_cells = p_table.rows[0].cells
    for idx, header in enumerate(plat_headers):
        hdr_cells[idx].text = header
        set_cell_background(hdr_cells[idx], "2A5298")
        run = hdr_cells[idx].paragraphs[0].runs[0]
        format_run(run, font_name="Calibri", size_pt=9.5, color=RGBColor(255, 255, 255), bold=True)
        
    for r_idx, (_, r) in enumerate(plat_df.iterrows()):
        row_cells = p_table.add_row().cells
        row_values = [
            r['platform'],
            f"{r['impressions']:,}",
            f"${r['spend']:,.2f}",
            f"${r['revenue']:,.2f}",
            f"{r['conversion_rate']:.2f}%",
            f"{r['roas']:.2f}x"
        ]
        for col_idx, val in enumerate(row_values):
            row_cells[col_idx].text = str(val)
            if r_idx % 2 == 1:
                set_cell_background(row_cells[col_idx], light_gray)
            run = row_cells[col_idx].paragraphs[0].runs[0]
            format_run(run, font_name="Calibri", size_pt=9, bold=(col_idx == 5))

    doc.add_page_break()

    # GEOGRAPHIC ANALYSIS
    add_section_heading("5. Geographic Market Breakdown")
    add_body_text("Breakdown of localized performance indicators across target geographic regions.")
    
    geo_df = countries['data']
    geo_headers = ["Country", "Spend", "Revenue", "Conversions", "CPA", "ROAS"]
    g_table = doc.add_table(rows=1, cols=6)
    g_table.style = 'Light Shading Accent 1'
    hdr_cells = g_table.rows[0].cells
    for idx, header in enumerate(geo_headers):
        hdr_cells[idx].text = header
        set_cell_background(hdr_cells[idx], "2A5298")
        run = hdr_cells[idx].paragraphs[0].runs[0]
        format_run(run, font_name="Calibri", size_pt=9.5, color=RGBColor(255, 255, 255), bold=True)
        
    for r_idx, (_, r) in enumerate(geo_df.iterrows()):
        row_cells = g_table.add_row().cells
        row_values = [
            r['country'],
            f"${r['spend']:,.2f}",
            f"${r['revenue']:,.2f}",
            f"{r['conversions']:,}",
            f"${r['cpa']:.2f}",
            f"{r['roas']:.2f}x"
        ]
        for col_idx, val in enumerate(row_values):
            row_cells[col_idx].text = str(val)
            if r_idx % 2 == 1:
                set_cell_background(row_cells[col_idx], light_gray)
            run = row_cells[col_idx].paragraphs[0].runs[0]
            format_run(run, font_name="Calibri", size_pt=9, bold=(col_idx == 5))

    # AI INSIGHTS
    doc.add_paragraph()
    add_section_heading("6. Corporate AI Insights")
    
    for idx, ins in enumerate(insights[:4]):
        c_box = doc.add_table(rows=1, cols=1)
        c_box.style = 'Table Grid'
        cell = c_box.rows[0].cells[0]
        set_cell_background(cell, light_gray)
        
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        
        run_title = p.add_run(f"• {ins['title']}\n")
        format_run(run_title, font_name="Calibri", size_pt=10, color=primary_color, bold=True)
        
        run_msg = p.add_run(f"{ins['message']}\n")
        format_run(run_msg, font_name="Calibri", size_pt=9.5)
        
        run_act = p.add_run(f"Action Recommendation: {ins['action']}")
        format_run(run_act, font_name="Calibri", size_pt=9.5, italic=True)
        
        doc.add_paragraph().paragraph_format.space_after = Pt(2)
        
    doc.add_page_break()

    # CAMPAIGN HEALTH DIAGNOSTICS
    add_section_heading("7. Campaign Health Score Diagnostic")
    add_body_text("A multi-dimensional scoring profile (0-100) evaluating CPA margins, ROAS return, CTR engagement, and conversion flows.")
    
    health_headers = ["Campaign Name", "Score", "Status", "Spend", "ROAS", "Action Directive"]
    
    h_table = doc.add_table(rows=1, cols=6)
    h_table.style = 'Light Shading Accent 1'
    hdr_cells = h_table.rows[0].cells
    for idx, header in enumerate(health_headers):
        hdr_cells[idx].text = header
        set_cell_background(hdr_cells[idx], "2A5298")
        run = hdr_cells[idx].paragraphs[0].runs[0]
        format_run(run, font_name="Calibri", size_pt=9.5, color=RGBColor(255, 255, 255), bold=True)
        
    for r_idx, (_, r) in enumerate(health_df.head(10).iterrows()):
        row_cells = h_table.add_row().cells
        row_values = [
            r['campaign_name'],
            f"{r['health_score']}/100",
            r['status'],
            f"${r['spend']:,.2f}",
            f"{r['roas']:.2f}x",
            r['explanation']
        ]
        for col_idx, val in enumerate(row_values):
            row_cells[col_idx].text = str(val)
            if r_idx % 2 == 1:
                set_cell_background(row_cells[col_idx], light_gray)
            run = row_cells[col_idx].paragraphs[0].runs[0]
            format_run(run, font_name="Calibri", size_pt=9, bold=(col_idx in [1, 2]))
            
    doc.add_page_break()

    # GROWTH OPPORTUNITIES
    add_section_heading("8. Growth & Scaling Opportunities")
    add_body_text("AI-detected scaling areas designed to capture incremental returns by shifting ad budget weights.")
    
    for opp in opps[:3]:
        p_title = doc.add_paragraph()
        run_ico = p_title.add_run("💡 ")
        format_run(run_ico, size_pt=12)
        run_tit = p_title.add_run(f"{opp['title']} ({opp['campaign']})")
        format_run(run_tit, font_name="Calibri", size_pt=11.5, color=primary_color, bold=True)
        
        p_desc = doc.add_paragraph()
        p_desc.paragraph_format.left_indent = Inches(0.25)
        run_imp = p_desc.add_run(f"Revenue Impact Potential: {opp['impact']}\n")
        format_run(run_imp, font_name="Calibri", size_pt=9.5, bold=True)
        run_expl = p_desc.add_run(f"{opp['explanation']}\n")
        format_run(run_expl, font_name="Calibri", size_pt=9.5)
        run_act = p_desc.add_run(f"Recommended Scaling Directive: {opp['action']}")
        format_run(run_act, font_name="Calibri", size_pt=9.5, color=secondary_color, bold=True)
        
        doc.add_paragraph()

    # BUDGET RECOMMENDATIONS
    add_section_heading("9. Strategic Budget Recommendations")
    add_body_text("Strategic budget reallocation plan containing explicit Campaign Increase, Reduce, or Pause directions.")
    
    rec_headers = ["Direction", "Target Campaign", "Analytical Reasoning", "Projected Outcome"]
    r_table = doc.add_table(rows=1, cols=4)
    r_table.style = 'Light Shading Accent 1'
    hdr_cells = r_table.rows[0].cells
    for idx, header in enumerate(rec_headers):
        hdr_cells[idx].text = header
        set_cell_background(hdr_cells[idx], "2A5298")
        run = hdr_cells[idx].paragraphs[0].runs[0]
        format_run(run, font_name="Calibri", size_pt=9.5, color=RGBColor(255, 255, 255), bold=True)
        
    for r_idx, r in enumerate(recs[:5]):
        row_cells = r_table.add_row().cells
        row_cells[0].text = r['action']
        row_cells[1].text = r['campaign']
        row_cells[2].text = r['reason']
        row_cells[3].text = r['impact']
        
        for col_idx in range(4):
            if r_idx % 2 == 1:
                set_cell_background(row_cells[col_idx], light_gray)
            run = row_cells[col_idx].paragraphs[0].runs[0]
            
            if col_idx == 0:
                if r['action'] == "Increase Budget":
                    color = RGBColor(40, 167, 69)
                elif r['action'] == "Reduce Budget":
                    color = RGBColor(253, 126, 20)
                else:
                    color = RGBColor(220, 53, 69)
                format_run(run, font_name="Calibri", size_pt=9, color=color, bold=True)
            else:
                format_run(run, font_name="Calibri", size_pt=8.5)
                
    doc.add_page_break()

    # ACTION PLAN
    add_section_heading("10. Tactical Operations Action Plan")
    add_body_text("A structured roadmap checklist to re-engineer ad portfolios and maximize efficiency.")
    
    for p_label, tasks in action_plan.items():
        if not tasks:
            continue
            
        p_color = RGBColor(220, 53, 69) if "Priority 1" in p_label else RGBColor(224, 168, 0) if "Priority 2" in p_label else secondary_color
        p_head = doc.add_paragraph()
        p_head.paragraph_format.space_before = Pt(8)
        p_head.paragraph_format.keep_with_next = True
        run_p = p_head.add_run(p_label.upper())
        format_run(run_p, font_name="Calibri", size_pt=11, color=p_color, bold=True)
        
        for t in tasks:
            p_task = doc.add_paragraph(style='List Bullet')
            p_task.paragraph_format.space_after = Pt(3)
            run_t = p_task.add_run(t)
            format_run(run_t, font_name="Calibri", size_pt=9.5)
            
    doc.save(file_path)

def export_df_to_pdf(df: pd.DataFrame, title: str) -> bytes:
    """
    Exports a pandas DataFrame to a PDF file in memory as bytes.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=letter, 
        leftMargin=36, 
        rightMargin=36, 
        topMargin=36, 
        bottomMargin=36
    )
    styles = getSampleStyleSheet()
    story = []
    
    story.append(Paragraph(
        title, 
        ParagraphStyle(
            'ExportTitle', 
            parent=styles['Normal'], 
            fontName='Helvetica-Bold', 
            fontSize=14, 
            leading=18, 
            textColor=colors.HexColor("#2a5298"), 
            spaceAfter=15
        )
    ))
    
    cols = df.columns.tolist()
    header_style = ParagraphStyle(
        'HStyle', 
        parent=styles['Normal'], 
        fontName='Helvetica-Bold', 
        fontSize=8, 
        leading=10, 
        textColor=colors.white, 
        alignment=1
    )
    cell_style = ParagraphStyle(
        'CStyle', 
        parent=styles['Normal'], 
        fontName='Helvetica', 
        fontSize=7.5, 
        leading=9, 
        alignment=1
    )
    
    table_data = [[Paragraph(str(c), header_style) for c in cols]]
    
    for _, r in df.iterrows():
        table_data.append([Paragraph(str(r[c]), cell_style) for c in cols])
        
    num_cols = len(cols)
    col_width = 540 / num_cols if num_cols > 0 else 540
    
    t = Table(table_data, colWidths=[col_width] * num_cols)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#2a5298")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#dee2e6")),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f8f9fa")]),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('TOPPADDING', (0,0), (-1,-1), 4)
    ]))
    story.append(t)
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
