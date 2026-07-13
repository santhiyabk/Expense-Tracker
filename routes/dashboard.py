from flask import Blueprint, render_template, redirect, url_for, session, flash
from functools import wraps
from models.income import Income
from models.expense import Expense
from models.budget import Budget
import datetime

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/')


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


@dashboard_bp.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard.dashboard'))
    return redirect(url_for('auth.login'))


@dashboard_bp.route('/dashboard')
@login_required
def dashboard():
    user_id = session.get('user_id')
    now = datetime.datetime.now()
    current_month = now.month
    current_year = now.year

    try:
        total_income = Income.get_total(user_id, current_month, current_year)
    except Exception:
        total_income = 0

    try:
        total_expense = Expense.get_total(user_id, current_month, current_year)
    except Exception:
        total_expense = 0

    balance = float(total_income) - float(total_expense)

    if float(total_income) > 0:
        savings_rate = round((balance / float(total_income)) * 100, 2)
    else:
        savings_rate = 0.0

    try:
        recent_income = Income.get_all(user_id, filters={
            'limit': 10,
            'order': 'income_date DESC'
        })
        for item in recent_income:
            item['transaction_type'] = 'income'
            item['date'] = item.get('income_date')
            item['label'] = item.get('source', 'Income')
    except Exception:
        recent_income = []

    try:
        recent_expenses = Expense.get_recent(user_id, limit=10)
        for item in recent_expenses:
            item['transaction_type'] = 'expense'
            item['date'] = item.get('expense_date')
            item['label'] = item.get('description', 'Expense')
    except Exception:
        recent_expenses = []

    combined = recent_income + recent_expenses
    combined_sorted = sorted(
        combined,
        key=lambda x: x.get('date') or datetime.date.min,
        reverse=True
    )
    recent_transactions = combined_sorted[:10]

    try:
        income_monthly = Income.get_monthly_totals(user_id, months=6)
    except Exception:
        income_monthly = []

    try:
        expense_monthly = Expense.get_monthly_totals(user_id, months=6)
    except Exception:
        expense_monthly = []

    income_map = {(r['year'], r['month']): float(r['total']) for r in income_monthly}
    expense_map = {(r['year'], r['month']): float(r['total']) for r in expense_monthly}

    monthly_summary = []
    for i in range(5, -1, -1):
        dt = now - datetime.timedelta(days=30 * i)
        key = (dt.year, dt.month)
        monthly_summary.append({
            'month': dt.strftime('%b %Y'),
            'income': income_map.get(key, 0),
            'expense': expense_map.get(key, 0)
        })

    try:
        expense_by_category = Expense.get_by_category(user_id, current_month, current_year)
    except Exception:
        expense_by_category = []

    try:
        budget_overview = Budget.get_budgets(user_id, current_month, current_year)
        for b in budget_overview:
            limit = float(b.get('amount', 0))
            spent = float(b.get('spent', 0))
            b['percentage'] = round((spent / limit * 100), 2) if limit > 0 else 0
            b['remaining'] = max(0, limit - spent)
            b['over_budget'] = spent > limit
    except Exception:
        budget_overview = []

    return render_template(
        'dashboard/dashboard.html',
        total_income=total_income,
        total_expense=total_expense,
        balance=balance,
        savings_rate=savings_rate,
        recent_transactions=recent_transactions,
        monthly_summary=monthly_summary,
        expense_by_category=expense_by_category,
        budget_overview=budget_overview,
        current_month=now.strftime('%B %Y')
    )
