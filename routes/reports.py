from flask import Blueprint, render_template, request, redirect, url_for, session, flash, make_response, current_app
from functools import wraps
from models.income import Income
from models.expense import Expense
import datetime
import io

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


@reports_bp.route('/')
@login_required
def reports():
    user_id = session.get('user_id')
    now = datetime.datetime.now()

    month = request.args.get('month', now.month, type=int)
    year = request.args.get('year', now.year, type=int)

    if month < 1 or month > 12:
        month = now.month
    if year < 2000 or year > 2100:
        year = now.year

    try:
        income_total = Income.get_total(user_id, month, year)
    except Exception:
        income_total = 0

    try:
        expense_total = Expense.get_total(user_id, month, year)
    except Exception:
        expense_total = 0

    savings = float(income_total) - float(expense_total)
    savings_rate = round((savings / float(income_total) * 100), 2) if float(income_total) > 0 else 0

    try:
        income_by_category = Income.get_by_category(user_id, month, year)
    except Exception:
        income_by_category = []

    try:
        expense_by_category = Expense.get_by_category(user_id, month, year)
    except Exception:
        expense_by_category = []

    income_monthly_raw = []
    expense_monthly_raw = []
    try:
        income_monthly_raw = Income.get_monthly_totals(user_id, months=12)
    except Exception:
        pass
    try:
        expense_monthly_raw = Expense.get_monthly_totals(user_id, months=12)
    except Exception:
        pass

    income_map = {(r['year'], r['month']): float(r['total']) for r in income_monthly_raw}
    expense_map = {(r['year'], r['month']): float(r['total']) for r in expense_monthly_raw}

    monthly_trend = []
    for i in range(11, -1, -1):
        dt = now - datetime.timedelta(days=30 * i)
        key = (dt.year, dt.month)
        monthly_trend.append({
            'month': dt.strftime('%b %Y'),
            'income': income_map.get(key, 0),
            'expense': expense_map.get(key, 0)
        })

    try:
        all_expenses = Expense.get_all(user_id, filters={
            'month': month,
            'year': year
        })
        top_expenses = sorted(all_expenses, key=lambda x: float(x.get('amount', 0)), reverse=True)[:10]
    except Exception:
        top_expenses = []

    try:
        all_income = Income.get_all(user_id, filters={
            'month': month,
            'year': year
        })
        top_income_sources = sorted(all_income, key=lambda x: float(x.get('amount', 0)), reverse=True)[:10]
    except Exception:
        top_income_sources = []

    months_list = []
    for m in range(1, 13):
        months_list.append({
            'value': m,
            'label': datetime.date(year if year else now.year, m, 1).strftime('%B')
        })

    years_list = list(range(now.year - 5, now.year + 2))

    return render_template(
        'reports/reports.html',
        income_total=income_total,
        expense_total=expense_total,
        savings=savings,
        savings_rate=savings_rate,
        income_by_category=income_by_category,
        expense_by_category=expense_by_category,
        monthly_trend=monthly_trend,
        top_expenses=top_expenses,
        top_income_sources=top_income_sources,
        selected_month=month,
        selected_year=year,
        months_list=months_list,
        years_list=years_list,
        month_label=datetime.date(year, month, 1).strftime('%B %Y')
    )


@reports_bp.route('/download/pdf')
@login_required
def download_pdf():
    user_id = session.get('user_id')
    now = datetime.datetime.now()

    month = request.args.get('month', now.month, type=int)
    year = request.args.get('year', now.year, type=int)

    if month < 1 or month > 12:
        month = now.month
    if year < 2000 or year > 2100:
        year = now.year

    try:
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
        from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    except ImportError:
        flash('PDF generation requires the reportlab library. Install it with: pip install reportlab', 'warning')
        return redirect(url_for('reports.reports', month=month, year=year))

    try:
        income_total = Income.get_total(user_id, month, year)
        expense_total = Expense.get_total(user_id, month, year)
        savings = float(income_total) - float(expense_total)

        income_by_category = Income.get_by_category(user_id, month, year)
        expense_by_category = Expense.get_by_category(user_id, month, year)

        all_income = Income.get_all(user_id, filters={'month': month, 'year': year})
        all_expenses = Expense.get_all(user_id, filters={'month': month, 'year': year})
    except Exception as e:
        flash(f'Error generating report data: {str(e)}', 'danger')
        return redirect(url_for('reports.reports', month=month, year=year))

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=72, leftMargin=72,
                            topMargin=72, bottomMargin=18)
    styles = getSampleStyleSheet()
    elements = []

    title_style = ParagraphStyle('Title', parent=styles['Title'],
                                  fontSize=24, textColor=colors.HexColor('#2c3e50'),
                                  spaceAfter=6, alignment=TA_CENTER)
    subtitle_style = ParagraphStyle('Subtitle', parent=styles['Normal'],
                                    fontSize=12, textColor=colors.HexColor('#7f8c8d'),
                                    spaceAfter=20, alignment=TA_CENTER)
    heading_style = ParagraphStyle('Heading', parent=styles['Heading2'],
                                   fontSize=14, textColor=colors.HexColor('#2c3e50'),
                                   spaceBefore=16, spaceAfter=8)
    normal_style = styles['Normal']

    month_label = datetime.date(year, month, 1).strftime('%B %Y')
    elements.append(Paragraph('Expense Tracker', title_style))
    elements.append(Paragraph(f'Financial Report - {month_label}', subtitle_style))
    elements.append(HRFlowable(width='100%', thickness=1,
                                color=colors.HexColor('#bdc3c7'), spaceAfter=20))

    elements.append(Paragraph('Financial Summary', heading_style))
    summary_data = [
        ['Metric', 'Amount'],
        ['Total Income', f'${float(income_total):,.2f}'],
        ['Total Expenses', f'${float(expense_total):,.2f}'],
        ['Net Savings', f'${savings:,.2f}'],
    ]
    summary_table = Table(summary_data, colWidths=[3 * inch, 2 * inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f2f3f4')]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 20))

    if income_by_category:
        elements.append(Paragraph('Income by Category', heading_style))
        inc_data = [['Category', 'Amount']]
        for row in income_by_category:
            inc_data.append([row.get('category_name', 'N/A'),
                             f'${float(row.get("total", 0)):,.2f}'])
        inc_table = Table(inc_data, colWidths=[3 * inch, 2 * inch])
        inc_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#27ae60')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#eafaf1')]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('PADDING', (0, 0), (-1, -1), 7),
        ]))
        elements.append(inc_table)
        elements.append(Spacer(1, 16))

    if expense_by_category:
        elements.append(Paragraph('Expenses by Category', heading_style))
        exp_data = [['Category', 'Amount']]
        for row in expense_by_category:
            exp_data.append([row.get('category_name', 'N/A'),
                             f'${float(row.get("total", 0)):,.2f}'])
        exp_table = Table(exp_data, colWidths=[3 * inch, 2 * inch])
        exp_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fdedec')]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('PADDING', (0, 0), (-1, -1), 7),
        ]))
        elements.append(exp_table)
        elements.append(Spacer(1, 16))

    if all_income:
        elements.append(Paragraph('Income Transactions', heading_style))
        tr_data = [['Date', 'Source', 'Category', 'Amount', 'Method']]
        for r in all_income:
            tr_data.append([
                str(r.get('income_date', '')),
                r.get('source', ''),
                r.get('category_name', ''),
                f'${float(r.get("amount", 0)):,.2f}',
                r.get('payment_method', '')
            ])
        col_widths = [1.1 * inch, 1.5 * inch, 1.4 * inch, 1.1 * inch, 1.1 * inch]
        tr_table = Table(tr_data, colWidths=col_widths)
        tr_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#27ae60')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#eafaf1')]),
            ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor('#bdc3c7')),
            ('ALIGN', (3, 0), (3, -1), 'RIGHT'),
            ('PADDING', (0, 0), (-1, -1), 5),
        ]))
        elements.append(tr_table)
        elements.append(Spacer(1, 16))

    if all_expenses:
        elements.append(Paragraph('Expense Transactions', heading_style))
        ex_data = [['Date', 'Description', 'Category', 'Amount', 'Mode']]
        for r in all_expenses:
            ex_data.append([
                str(r.get('expense_date', '')),
                r.get('description', ''),
                r.get('category_name', ''),
                f'${float(r.get("amount", 0)):,.2f}',
                r.get('payment_mode', '')
            ])
        col_widths = [1.1 * inch, 1.5 * inch, 1.4 * inch, 1.1 * inch, 1.1 * inch]
        ex_table = Table(ex_data, colWidths=col_widths)
        ex_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fdedec')]),
            ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor('#bdc3c7')),
            ('ALIGN', (3, 0), (3, -1), 'RIGHT'),
            ('PADDING', (0, 0), (-1, -1), 5),
        ]))
        elements.append(ex_table)

    doc.build(elements)
    buffer.seek(0)
    pdf_bytes = buffer.getvalue()
    buffer.close()

    filename = f'report_{month_label.replace(" ", "_")}.pdf'
    response = make_response(pdf_bytes)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


@reports_bp.route('/download/excel')
@login_required
def download_excel():
    user_id = session.get('user_id')
    now = datetime.datetime.now()

    month = request.args.get('month', now.month, type=int)
    year = request.args.get('year', now.year, type=int)

    if month < 1 or month > 12:
        month = now.month
    if year < 2000 or year > 2100:
        year = now.year

    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        from openpyxl.utils import get_column_letter
    except ImportError:
        flash('Excel generation requires the openpyxl library. Install it with: pip install openpyxl', 'warning')
        return redirect(url_for('reports.reports', month=month, year=year))

    try:
        income_total = Income.get_total(user_id, month, year)
        expense_total = Expense.get_total(user_id, month, year)
        savings = float(income_total) - float(expense_total)
        income_by_category = Income.get_by_category(user_id, month, year)
        expense_by_category = Expense.get_by_category(user_id, month, year)
        all_income = Income.get_all(user_id, filters={'month': month, 'year': year})
        all_expenses = Expense.get_all(user_id, filters={'month': month, 'year': year})
    except Exception as e:
        flash(f'Error generating report data: {str(e)}', 'danger')
        return redirect(url_for('reports.reports', month=month, year=year))

    wb = openpyxl.Workbook()
    month_label = datetime.date(year, month, 1).strftime('%B %Y')

    header_font = Font(bold=True, color='FFFFFF', size=11)
    income_fill = PatternFill(start_color='27AE60', end_color='27AE60', fill_type='solid')
    expense_fill = PatternFill(start_color='E74C3C', end_color='E74C3C', fill_type='solid')
    summary_fill = PatternFill(start_color='2C3E50', end_color='2C3E50', fill_type='solid')
    alt_fill = PatternFill(start_color='F2F3F4', end_color='F2F3F4', fill_type='solid')
    center_align = Alignment(horizontal='center', vertical='center')
    right_align = Alignment(horizontal='right', vertical='center')
    thin_border = Border(
        left=Side(style='thin', color='BDC3C7'),
        right=Side(style='thin', color='BDC3C7'),
        top=Side(style='thin', color='BDC3C7'),
        bottom=Side(style='thin', color='BDC3C7')
    )

    ws_summary = wb.active
    ws_summary.title = 'Summary'
    ws_summary.merge_cells('A1:B1')
    title_cell = ws_summary['A1']
    title_cell.value = f'Financial Report - {month_label}'
    title_cell.font = Font(bold=True, size=14, color='FFFFFF')
    title_cell.fill = summary_fill
    title_cell.alignment = center_align
    ws_summary.row_dimensions[1].height = 28

    ws_summary['A2'] = 'Metric'
    ws_summary['B2'] = 'Amount'
    for cell in [ws_summary['A2'], ws_summary['B2']]:
        cell.font = header_font
        cell.fill = summary_fill
        cell.alignment = center_align
        cell.border = thin_border

    summary_rows = [
        ('Total Income', float(income_total)),
        ('Total Expenses', float(expense_total)),
        ('Net Savings', savings),
        ('Savings Rate', f"{round(savings / float(income_total) * 100, 2) if float(income_total) > 0 else 0}%")
    ]
    for i, (label, value) in enumerate(summary_rows, start=3):
        ws_summary[f'A{i}'] = label
        ws_summary[f'B{i}'] = value
        ws_summary[f'A{i}'].font = Font(bold=False)
        ws_summary[f'B{i}'].alignment = right_align
        if i % 2 == 0:
            ws_summary[f'A{i}'].fill = alt_fill
            ws_summary[f'B{i}'].fill = alt_fill
        for col in ['A', 'B']:
            ws_summary[f'{col}{i}'].border = thin_border

    ws_summary.column_dimensions['A'].width = 22
    ws_summary.column_dimensions['B'].width = 18

    ws_income = wb.create_sheet('Income')
    income_headers = ['Date', 'Source', 'Category', 'Amount', 'Payment Method', 'Notes']
    for col_idx, header in enumerate(income_headers, start=1):
        cell = ws_income.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = income_fill
        cell.alignment = center_align
        cell.border = thin_border

    for row_idx, record in enumerate(all_income, start=2):
        row_data = [
            str(record.get('income_date', '')),
            record.get('source', ''),
            record.get('category_name', ''),
            float(record.get('amount', 0)),
            record.get('payment_method', ''),
            record.get('notes', '')
        ]
        for col_idx, value in enumerate(row_data, start=1):
            cell = ws_income.cell(row=row_idx, column=col_idx, value=value)
            cell.border = thin_border
            if row_idx % 2 == 0:
                cell.fill = PatternFill(start_color='EAFAF1', end_color='EAFAF1', fill_type='solid')
            if col_idx == 4:
                cell.alignment = right_align

    for col_idx in range(1, len(income_headers) + 1):
        ws_income.column_dimensions[get_column_letter(col_idx)].width = 18

    ws_expense = wb.create_sheet('Expenses')
    expense_headers = ['Date', 'Description', 'Category', 'Amount', 'Payment Mode', 'Notes']
    for col_idx, header in enumerate(expense_headers, start=1):
        cell = ws_expense.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = expense_fill
        cell.alignment = center_align
        cell.border = thin_border

    for row_idx, record in enumerate(all_expenses, start=2):
        row_data = [
            str(record.get('expense_date', '')),
            record.get('description', ''),
            record.get('category_name', ''),
            float(record.get('amount', 0)),
            record.get('payment_mode', ''),
            record.get('notes', '')
        ]
        for col_idx, value in enumerate(row_data, start=1):
            cell = ws_expense.cell(row=row_idx, column=col_idx, value=value)
            cell.border = thin_border
            if row_idx % 2 == 0:
                cell.fill = PatternFill(start_color='FDEDEC', end_color='FDEDEC', fill_type='solid')
            if col_idx == 4:
                cell.alignment = right_align

    for col_idx in range(1, len(expense_headers) + 1):
        ws_expense.column_dimensions[get_column_letter(col_idx)].width = 18

    ws_inc_cat = wb.create_sheet('Income by Category')
    inc_cat_headers = ['Category', 'Total Amount']
    for col_idx, header in enumerate(inc_cat_headers, start=1):
        cell = ws_inc_cat.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = income_fill
        cell.alignment = center_align
        cell.border = thin_border

    for row_idx, record in enumerate(income_by_category, start=2):
        ws_inc_cat.cell(row=row_idx, column=1, value=record.get('category_name', '')).border = thin_border
        amount_cell = ws_inc_cat.cell(row=row_idx, column=2, value=float(record.get('total', 0)))
        amount_cell.alignment = right_align
        amount_cell.border = thin_border
        if row_idx % 2 == 0:
            ws_inc_cat.cell(row=row_idx, column=1).fill = PatternFill(start_color='EAFAF1', end_color='EAFAF1', fill_type='solid')
            amount_cell.fill = PatternFill(start_color='EAFAF1', end_color='EAFAF1', fill_type='solid')

    ws_inc_cat.column_dimensions['A'].width = 24
    ws_inc_cat.column_dimensions['B'].width = 18

    ws_exp_cat = wb.create_sheet('Expenses by Category')
    exp_cat_headers = ['Category', 'Total Amount']
    for col_idx, header in enumerate(exp_cat_headers, start=1):
        cell = ws_exp_cat.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = expense_fill
        cell.alignment = center_align
        cell.border = thin_border

    for row_idx, record in enumerate(expense_by_category, start=2):
        ws_exp_cat.cell(row=row_idx, column=1, value=record.get('category_name', '')).border = thin_border
        amount_cell = ws_exp_cat.cell(row=row_idx, column=2, value=float(record.get('total', 0)))
        amount_cell.alignment = right_align
        amount_cell.border = thin_border
        if row_idx % 2 == 0:
            ws_exp_cat.cell(row=row_idx, column=1).fill = PatternFill(start_color='FDEDEC', end_color='FDEDEC', fill_type='solid')
            amount_cell.fill = PatternFill(start_color='FDEDEC', end_color='FDEDEC', fill_type='solid')

    ws_exp_cat.column_dimensions['A'].width = 24
    ws_exp_cat.column_dimensions['B'].width = 18

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    excel_bytes = buffer.getvalue()
    buffer.close()

    filename = f'report_{month_label.replace(" ", "_")}.xlsx'
    response = make_response(excel_bytes)
    response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response
