import io
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph,
    Spacer, HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from openpyxl import Workbook
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side, numbers
)
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference


# ──────────────────────────────────────────────────────────────────────────────
# PDF Report Generation
# ──────────────────────────────────────────────────────────────────────────────

def generate_pdf_report(data, user, month, year):
    """
    Generate a professional PDF financial report using ReportLab.

    Args:
        data (dict): Report data with keys:
                     'income_records' (list), 'expense_records' (list),
                     'total_income' (float), 'total_expense' (float),
                     'net_savings' (float), 'income_by_category' (list),
                     'expense_by_category' (list)
        user (dict): User info with keys 'full_name', 'email', 'currency'.
        month (int): Report month (1-12).
        year (int): Report year.

    Returns:
        bytes: The PDF file content as bytes.
    """
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.5 * cm,
        leftMargin=1.5 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=22,
        textColor=colors.HexColor('#2C3E50'),
        spaceAfter=6,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )

    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.HexColor('#7F8C8D'),
        spaceAfter=4,
        alignment=TA_CENTER
    )

    section_header_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#2C3E50'),
        spaceBefore=12,
        spaceAfter=6,
        fontName='Helvetica-Bold',
        borderPad=(0, 0, 2, 0)
    )

    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.HexColor('#2C3E50')
    )

    month_names = [
        '', 'January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'
    ]
    month_name = month_names[int(month)] if 1 <= int(month) <= 12 else str(month)
    currency = user.get('currency', 'USD')

    def fmt_amount(amount):
        return f"{currency} {float(amount):,.2f}"

    story = []

    # ── Header ──────────────────────────────────────────────────────────────
    story.append(Paragraph("Expense Tracker", title_style))
    story.append(Paragraph(f"Financial Report — {month_name} {year}", subtitle_style))
    story.append(Paragraph(
        f"Prepared for: <b>{user.get('full_name', 'User')}</b> ({user.get('email', '')})",
        subtitle_style
    ))
    story.append(Paragraph(
        f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
        subtitle_style
    ))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#3498DB'), spaceAfter=16))

    # ── Summary Cards ────────────────────────────────────────────────────────
    total_income = float(data.get('total_income', 0))
    total_expense = float(data.get('total_expense', 0))
    net_savings = float(data.get('net_savings', 0))
    savings_rate = (net_savings / total_income * 100) if total_income > 0 else 0

    summary_data = [
        ['Total Income', 'Total Expenses', 'Net Savings', 'Savings Rate'],
        [
            fmt_amount(total_income),
            fmt_amount(total_expense),
            fmt_amount(net_savings),
            f"{savings_rate:.1f}%"
        ]
    ]

    summary_table = Table(summary_data, colWidths=[4.5 * cm, 4.5 * cm, 4.5 * cm, 4.5 * cm])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C3E50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#ECF0F1')]),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, 1), 11),
        ('TEXTCOLOR', (0, 1), (0, 1), colors.HexColor('#27AE60')),
        ('TEXTCOLOR', (1, 1), (1, 1), colors.HexColor('#E74C3C')),
        ('TEXTCOLOR', (2, 1), (2, 1),
         colors.HexColor('#27AE60') if net_savings >= 0 else colors.HexColor('#E74C3C')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#BDC3C7')),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('ROUNDEDCORNERS', [4]),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 16))

    # ── Income by Category ───────────────────────────────────────────────────
    income_by_cat = data.get('income_by_category', [])
    if income_by_cat:
        story.append(Paragraph("Income by Category", section_header_style))
        inc_cat_data = [['#', 'Category', 'Amount', '% of Total']]
        for idx, row in enumerate(income_by_cat, 1):
            pct = (float(row.get('total', 0)) / total_income * 100) if total_income > 0 else 0
            inc_cat_data.append([
                str(idx),
                str(row.get('name', '')),
                fmt_amount(row.get('total', 0)),
                f"{pct:.1f}%"
            ])

        inc_cat_table = Table(inc_cat_data, colWidths=[1 * cm, 8 * cm, 5 * cm, 4 * cm])
        inc_cat_table.setStyle(_get_table_style(colors.HexColor('#27AE60')))
        story.append(inc_cat_table)
        story.append(Spacer(1, 12))

    # ── Expense by Category ──────────────────────────────────────────────────
    expense_by_cat = data.get('expense_by_category', [])
    if expense_by_cat:
        story.append(Paragraph("Expenses by Category", section_header_style))
        exp_cat_data = [['#', 'Category', 'Amount', '% of Total']]
        for idx, row in enumerate(expense_by_cat, 1):
            pct = (float(row.get('total', 0)) / total_expense * 100) if total_expense > 0 else 0
            exp_cat_data.append([
                str(idx),
                str(row.get('name', '')),
                fmt_amount(row.get('total', 0)),
                f"{pct:.1f}%"
            ])

        exp_cat_table = Table(exp_cat_data, colWidths=[1 * cm, 8 * cm, 5 * cm, 4 * cm])
        exp_cat_table.setStyle(_get_table_style(colors.HexColor('#E74C3C')))
        story.append(exp_cat_table)
        story.append(Spacer(1, 12))

    # ── Income Records ───────────────────────────────────────────────────────
    income_records = data.get('income_records', [])
    if income_records:
        story.append(Paragraph("Income Transactions", section_header_style))
        inc_data = [['Date', 'Source', 'Category', 'Payment Method', 'Amount']]
        for rec in income_records:
            inc_data.append([
                str(rec.get('income_date', '')),
                str(rec.get('source', ''))[:30],
                str(rec.get('category_name', '')),
                str(rec.get('payment_method', '')),
                fmt_amount(rec.get('amount', 0))
            ])
        inc_data.append(['', '', '', 'TOTAL', fmt_amount(total_income)])

        inc_table = Table(inc_data, colWidths=[2.5 * cm, 5.5 * cm, 3.5 * cm, 3.5 * cm, 3.5 * cm])
        inc_table.setStyle(_get_detail_table_style(colors.HexColor('#27AE60')))
        story.append(inc_table)
        story.append(Spacer(1, 12))

    # ── Expense Records ──────────────────────────────────────────────────────
    expense_records = data.get('expense_records', [])
    if expense_records:
        story.append(Paragraph("Expense Transactions", section_header_style))
        exp_data = [['Date', 'Description', 'Category', 'Payment Mode', 'Amount']]
        for rec in expense_records:
            exp_data.append([
                str(rec.get('expense_date', '')),
                str(rec.get('description', ''))[:30],
                str(rec.get('category_name', '')),
                str(rec.get('payment_mode', '')),
                fmt_amount(rec.get('amount', 0))
            ])
        exp_data.append(['', '', '', 'TOTAL', fmt_amount(total_expense)])

        exp_table = Table(exp_data, colWidths=[2.5 * cm, 5.5 * cm, 3.5 * cm, 3.5 * cm, 3.5 * cm])
        exp_table.setStyle(_get_detail_table_style(colors.HexColor('#E74C3C')))
        story.append(exp_table)
        story.append(Spacer(1, 12))

    # ── Footer ───────────────────────────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#BDC3C7'), spaceBefore=16))
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.HexColor('#95A5A6'),
        alignment=TA_CENTER
    )
    story.append(Paragraph(
        f"Expense Tracker — Confidential Financial Report | {month_name} {year}",
        footer_style
    ))

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes


def _get_table_style(header_color):
    """Return a TableStyle for category summary tables."""
    return TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), header_color),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('ALIGN', (2, 0), (-1, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8F9FA')]),
        ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor('#DEE2E6')),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ])


def _get_detail_table_style(header_color):
    """Return a TableStyle for transaction detail tables."""
    return TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), header_color),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('ALIGN', (4, 0), (4, -1), 'RIGHT'),
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.HexColor('#F8F9FA')]),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#2C3E50')),
        ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor('#DEE2E6')),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ])


# ──────────────────────────────────────────────────────────────────────────────
# Excel Report Generation
# ──────────────────────────────────────────────────────────────────────────────

def generate_excel_report(income_data, expense_data, user, month, year):
    """
    Generate a styled Excel financial report using openpyxl.

    Args:
        income_data (list): List of income record dicts.
        expense_data (list): List of expense record dicts.
        user (dict): User info with keys 'full_name', 'email', 'currency'.
        month (int): Report month (1-12).
        year (int): Report year.

    Returns:
        bytes: The Excel file content as bytes.
    """
    wb = Workbook()
    currency = user.get('currency', 'USD')

    month_names = [
        '', 'January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'
    ]
    month_name = month_names[int(month)] if 1 <= int(month) <= 12 else str(month)

    # ── Colour palette ───────────────────────────────────────────────────────
    DARK_BLUE = '2C3E50'
    GREEN = '27AE60'
    RED = 'E74C3C'
    LIGHT_GREY = 'F8F9FA'
    MID_GREY = 'DEE2E6'
    WHITE = 'FFFFFF'
    YELLOW = 'F39C12'

    # ── Helper: thin border ──────────────────────────────────────────────────
    thin_side = Side(style='thin', color=MID_GREY)
    thin_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    def _header_font(color='FFFFFF', size=10, bold=True):
        return Font(name='Calibri', bold=bold, color=color, size=size)

    def _cell_font(bold=False, size=10, color='2C3E50'):
        return Font(name='Calibri', bold=bold, size=size, color=color)

    def _fill(hex_color):
        return PatternFill(start_color=hex_color, end_color=hex_color, fill_type='solid')

    def _center():
        return Alignment(horizontal='center', vertical='center', wrap_text=True)

    def _right():
        return Alignment(horizontal='right', vertical='center')

    def _left():
        return Alignment(horizontal='left', vertical='center')

    # ────────────────────────────────────────────────────────────────────────
    # Sheet 1: Summary
    # ────────────────────────────────────────────────────────────────────────
    ws_summary = wb.active
    ws_summary.title = 'Summary'

    # Title row
    ws_summary.merge_cells('A1:F1')
    title_cell = ws_summary['A1']
    title_cell.value = f'Expense Tracker — Financial Report | {month_name} {year}'
    title_cell.font = Font(name='Calibri', bold=True, size=16, color=WHITE)
    title_cell.fill = _fill(DARK_BLUE)
    title_cell.alignment = _center()
    ws_summary.row_dimensions[1].height = 36

    # Sub-title
    ws_summary.merge_cells('A2:F2')
    sub_cell = ws_summary['A2']
    sub_cell.value = f"Prepared for: {user.get('full_name', 'User')} ({user.get('email', '')}) | Generated: {datetime.now().strftime('%B %d, %Y')}"
    sub_cell.font = Font(name='Calibri', size=10, color='7F8C8D')
    sub_cell.fill = _fill('ECF0F1')
    sub_cell.alignment = _center()
    ws_summary.row_dimensions[2].height = 20

    ws_summary.append([])  # blank row

    # KPI headers
    kpi_headers = ['Metric', 'Value']
    ws_summary.append(kpi_headers)
    for col_idx, hdr in enumerate(kpi_headers, 1):
        cell = ws_summary.cell(row=4, column=col_idx)
        cell.font = _header_font()
        cell.fill = _fill(DARK_BLUE)
        cell.alignment = _center()
        cell.border = thin_border

    total_income = sum(float(r.get('amount', 0)) for r in income_data)
    total_expense = sum(float(r.get('amount', 0)) for r in expense_data)
    net_savings = total_income - total_expense
    savings_rate = (net_savings / total_income * 100) if total_income > 0 else 0

    kpi_rows = [
        ('Total Income', total_income),
        ('Total Expenses', total_expense),
        ('Net Savings', net_savings),
        ('Savings Rate', f"{savings_rate:.1f}%"),
        ('Total Income Transactions', len(income_data)),
        ('Total Expense Transactions', len(expense_data)),
    ]

    row_colors = [LIGHT_GREY, WHITE]
    for r_idx, (label, value) in enumerate(kpi_rows, 5):
        ws_summary.cell(row=r_idx, column=1, value=label).font = _cell_font(bold=True)
        ws_summary.cell(row=r_idx, column=1).fill = _fill(row_colors[r_idx % 2])
        ws_summary.cell(row=r_idx, column=1).border = thin_border
        ws_summary.cell(row=r_idx, column=1).alignment = _left()

        val_cell = ws_summary.cell(row=r_idx, column=2, value=value)
        val_cell.border = thin_border
        val_cell.alignment = _right()
        val_cell.fill = _fill(row_colors[r_idx % 2])
        if isinstance(value, float):
            val_cell.number_format = f'"{currency} "#,##0.00'
            color = GREEN if value >= 0 else RED
            val_cell.font = _cell_font(bold=True, color=color)
        else:
            val_cell.font = _cell_font()

    ws_summary.column_dimensions['A'].width = 30
    ws_summary.column_dimensions['B'].width = 22

    # ────────────────────────────────────────────────────────────────────────
    # Sheet 2: Income
    # ────────────────────────────────────────────────────────────────────────
    ws_income = wb.create_sheet('Income')

    ws_income.merge_cells('A1:F1')
    inc_title = ws_income['A1']
    inc_title.value = f'Income Transactions — {month_name} {year}'
    inc_title.font = Font(name='Calibri', bold=True, size=14, color=WHITE)
    inc_title.fill = _fill(GREEN)
    inc_title.alignment = _center()
    ws_income.row_dimensions[1].height = 30

    income_headers = ['#', 'Date', 'Source', 'Category', 'Payment Method', 'Amount']
    ws_income.append(income_headers)
    for col_idx, hdr in enumerate(income_headers, 1):
        cell = ws_income.cell(row=2, column=col_idx)
        cell.font = _header_font()
        cell.fill = _fill(GREEN)
        cell.alignment = _center()
        cell.border = thin_border
    ws_income.row_dimensions[2].height = 20

    for r_idx, rec in enumerate(income_data, 1):
        row_data = [
            r_idx,
            str(rec.get('income_date', '')),
            str(rec.get('source', '')),
            str(rec.get('category_name', '')),
            str(rec.get('payment_method', '')),
            float(rec.get('amount', 0))
        ]
        ws_income.append(row_data)
        excel_row = r_idx + 2
        bg = LIGHT_GREY if r_idx % 2 == 0 else WHITE
        for col_idx in range(1, 7):
            cell = ws_income.cell(row=excel_row, column=col_idx)
            cell.fill = _fill(bg)
            cell.border = thin_border
            cell.font = _cell_font()
            if col_idx == 1:
                cell.alignment = _center()
            elif col_idx == 6:
                cell.alignment = _right()
                cell.number_format = f'"{currency} "#,##0.00'
            else:
                cell.alignment = _left()

    # Total row
    total_row = ws_income.max_row + 1
    ws_income.cell(row=total_row, column=5, value='TOTAL').font = _header_font(color=DARK_BLUE)
    ws_income.cell(row=total_row, column=5).fill = _fill('ECF0F1')
    ws_income.cell(row=total_row, column=5).border = thin_border
    ws_income.cell(row=total_row, column=5).alignment = _right()
    total_cell = ws_income.cell(row=total_row, column=6, value=total_income)
    total_cell.font = Font(name='Calibri', bold=True, size=11, color=GREEN)
    total_cell.fill = _fill('ECF0F1')
    total_cell.border = thin_border
    total_cell.number_format = f'"{currency} "#,##0.00'
    total_cell.alignment = _right()

    col_widths_income = [5, 14, 28, 18, 18, 18]
    for idx, width in enumerate(col_widths_income, 1):
        ws_income.column_dimensions[get_column_letter(idx)].width = width

    # ────────────────────────────────────────────────────────────────────────
    # Sheet 3: Expenses
    # ────────────────────────────────────────────────────────────────────────
    ws_expense = wb.create_sheet('Expenses')

    ws_expense.merge_cells('A1:F1')
    exp_title = ws_expense['A1']
    exp_title.value = f'Expense Transactions — {month_name} {year}'
    exp_title.font = Font(name='Calibri', bold=True, size=14, color=WHITE)
    exp_title.fill = _fill(RED)
    exp_title.alignment = _center()
    ws_expense.row_dimensions[1].height = 30

    expense_headers = ['#', 'Date', 'Description', 'Category', 'Payment Mode', 'Amount']
    ws_expense.append(expense_headers)
    for col_idx, hdr in enumerate(expense_headers, 1):
        cell = ws_expense.cell(row=2, column=col_idx)
        cell.font = _header_font()
        cell.fill = _fill(RED)
        cell.alignment = _center()
        cell.border = thin_border
    ws_expense.row_dimensions[2].height = 20

    for r_idx, rec in enumerate(expense_data, 1):
        row_data = [
            r_idx,
            str(rec.get('expense_date', '')),
            str(rec.get('description', '')),
            str(rec.get('category_name', '')),
            str(rec.get('payment_mode', '')),
            float(rec.get('amount', 0))
        ]
        ws_expense.append(row_data)
        excel_row = r_idx + 2
        bg = LIGHT_GREY if r_idx % 2 == 0 else WHITE
        for col_idx in range(1, 7):
            cell = ws_expense.cell(row=excel_row, column=col_idx)
            cell.fill = _fill(bg)
            cell.border = thin_border
            cell.font = _cell_font()
            if col_idx == 1:
                cell.alignment = _center()
            elif col_idx == 6:
                cell.alignment = _right()
                cell.number_format = f'"{currency} "#,##0.00'
            else:
                cell.alignment = _left()

    exp_total_row = ws_expense.max_row + 1
    ws_expense.cell(row=exp_total_row, column=5, value='TOTAL').font = _header_font(color=DARK_BLUE)
    ws_expense.cell(row=exp_total_row, column=5).fill = _fill('ECF0F1')
    ws_expense.cell(row=exp_total_row, column=5).border = thin_border
    ws_expense.cell(row=exp_total_row, column=5).alignment = _right()
    exp_total_cell = ws_expense.cell(row=exp_total_row, column=6, value=total_expense)
    exp_total_cell.font = Font(name='Calibri', bold=True, size=11, color=RED)
    exp_total_cell.fill = _fill('ECF0F1')
    exp_total_cell.border = thin_border
    exp_total_cell.number_format = f'"{currency} "#,##0.00'
    exp_total_cell.alignment = _right()

    col_widths_expense = [5, 14, 28, 18, 18, 18]
    for idx, width in enumerate(col_widths_expense, 1):
        ws_expense.column_dimensions[get_column_letter(idx)].width = width

    # ────────────────────────────────────────────────────────────────────────
    # Sheet 4: Chart Data (for embedded bar chart)
    # ────────────────────────────────────────────────────────────────────────
    ws_chart = wb.create_sheet('Overview Chart')

    chart_headers = ['Category', 'Income', 'Expenses']
    ws_chart.append(chart_headers)
    for col_idx, hdr in enumerate(chart_headers, 1):
        cell = ws_chart.cell(row=1, column=col_idx)
        cell.font = _header_font()
        cell.fill = _fill(DARK_BLUE)
        cell.alignment = _center()

    ws_chart.append(['Total', total_income, total_expense])
    ws_chart.append(['Net Savings', max(net_savings, 0), 0])

    bar_chart = BarChart()
    bar_chart.type = 'col'
    bar_chart.title = f'Financial Overview — {month_name} {year}'
    bar_chart.y_axis.title = f'Amount ({currency})'
    bar_chart.x_axis.title = 'Category'
    bar_chart.style = 10
    bar_chart.width = 20
    bar_chart.height = 12

    data_ref = Reference(ws_chart, min_col=2, max_col=3, min_row=1, max_row=3)
    cats_ref = Reference(ws_chart, min_col=1, min_row=2, max_row=3)
    bar_chart.add_data(data_ref, titles_from_data=True)
    bar_chart.set_categories(cats_ref)
    bar_chart.series[0].graphicalProperties.solidFill = GREEN
    bar_chart.series[1].graphicalProperties.solidFill = RED
    ws_chart.add_chart(bar_chart, 'E2')

    ws_chart.column_dimensions['A'].width = 18
    ws_chart.column_dimensions['B'].width = 16
    ws_chart.column_dimensions['C'].width = 16

    # ── Serialise ────────────────────────────────────────────────────────────
    buffer = io.BytesIO()
    wb.save(buffer)
    excel_bytes = buffer.getvalue()
    buffer.close()
    return excel_bytes
