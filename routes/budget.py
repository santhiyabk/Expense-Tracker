from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from functools import wraps
from models.budget import Budget
from models.category import Category
import datetime

budget_bp = Blueprint('budget', __name__, url_prefix='/budget')


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


@budget_bp.route('/')
@login_required
def list_budgets():
    user_id = session.get('user_id')
    now = datetime.datetime.now()

    month = request.args.get('month', now.month, type=int)
    year = request.args.get('year', now.year, type=int)

    if month < 1 or month > 12:
        month = now.month
    if year < 2000 or year > 2100:
        year = now.year

    try:
        budgets = Budget.get_budgets(user_id, month, year)
        for b in budgets:
            limit = float(b.get('amount', 0))
            spent = float(b.get('spent', 0))
            b['percentage'] = round((spent / limit * 100), 2) if limit > 0 else 0
            b['remaining'] = max(0.0, limit - spent)
            b['over_budget'] = spent > limit
    except Exception as e:
        flash(f'Error fetching budgets: {str(e)}', 'danger')
        budgets = []

    total_budget = sum(float(b.get('amount', 0)) for b in budgets)
    total_spent = sum(float(b.get('spent', 0)) for b in budgets)
    total_remaining = max(0.0, total_budget - total_spent)

    months_list = []
    for m in range(1, 13):
        months_list.append({
            'value': m,
            'label': datetime.date(year, m, 1).strftime('%B')
        })

    years_list = list(range(now.year - 3, now.year + 3))

    return render_template(
        'budget/list.html',
        budgets=budgets,
        selected_month=month,
        selected_year=year,
        total_budget=total_budget,
        total_spent=total_spent,
        total_remaining=total_remaining,
        months_list=months_list,
        years_list=years_list
    )


@budget_bp.route('/set', methods=['GET', 'POST'])
@login_required
def set_budget():
    user_id = session.get('user_id')
    now = datetime.datetime.now()

    try:
        categories = Category.get_expense_categories(user_id)
    except Exception:
        categories = []

    if request.method == 'POST':
        category_id = request.form.get('category_id', '').strip()
        amount = request.form.get('amount', '').strip()
        month = request.form.get('month', str(now.month)).strip()
        year = request.form.get('year', str(now.year)).strip()

        errors = []

        if not category_id:
            errors.append('Please select a category.')
        if not amount:
            errors.append('Budget amount is required.')
        else:
            try:
                amount_val = float(amount)
                if amount_val <= 0:
                    errors.append('Budget amount must be greater than zero.')
            except ValueError:
                errors.append('Budget amount must be a valid number.')

        try:
            month_int = int(month)
            if month_int < 1 or month_int > 12:
                errors.append('Invalid month selected.')
        except ValueError:
            errors.append('Invalid month value.')

        try:
            year_int = int(year)
            if year_int < 2000 or year_int > 2100:
                errors.append('Invalid year value.')
        except ValueError:
            errors.append('Invalid year value.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('budget/set.html',
                                   categories=categories,
                                   form_data=request.form,
                                   now=now)

        try:
            budget_id = Budget.set_budget(
                user_id=user_id,
                category_id=int(category_id),
                amount=float(amount),
                month=int(month),
                year=int(year)
            )
            if budget_id:
                flash('Budget set successfully!', 'success')
                return redirect(url_for('budget.list_budgets',
                                        month=int(month), year=int(year)))
            else:
                flash('Failed to set budget. Please try again.', 'danger')
        except Exception as e:
            flash(f'Error setting budget: {str(e)}', 'danger')

        return render_template('budget/set.html',
                               categories=categories,
                               form_data=request.form,
                               now=now)

    prefill = {
        'month': request.args.get('month', now.month),
        'year': request.args.get('year', now.year),
        'category_id': request.args.get('category_id', '')
    }

    return render_template('budget/set.html',
                           categories=categories,
                           form_data=prefill,
                           now=now)


@budget_bp.route('/delete/<int:budget_id>', methods=['POST'])
@login_required
def delete_budget(budget_id):
    user_id = session.get('user_id')

    try:
        success = Budget.delete(budget_id, user_id)
        if success:
            flash('Budget deleted successfully.', 'success')
        else:
            flash('Budget not found or access denied.', 'danger')
    except Exception as e:
        flash(f'Error deleting budget: {str(e)}', 'danger')

    now = datetime.datetime.now()
    return redirect(url_for('budget.list_budgets',
                            month=now.month, year=now.year))


@budget_bp.route('/api/overview')
@login_required
def api_overview():
    user_id = session.get('user_id')
    now = datetime.datetime.now()

    month = request.args.get('month', now.month, type=int)
    year = request.args.get('year', now.year, type=int)

    try:
        budgets = Budget.get_budgets(user_id, month, year)
        result = []
        for b in budgets:
            limit = float(b.get('amount', 0))
            spent = float(b.get('spent', 0))
            percentage = round((spent / limit * 100), 2) if limit > 0 else 0
            remaining = max(0.0, limit - spent)
            result.append({
                'budget_id': b.get('id'),
                'category_id': b.get('category_id'),
                'category_name': b.get('category_name', ''),
                'category_icon': b.get('icon', ''),
                'category_color': b.get('color', ''),
                'budget_limit': limit,
                'spent': spent,
                'remaining': remaining,
                'percentage': percentage,
                'over_budget': spent > limit
            })

        return jsonify({
            'success': True,
            'month': month,
            'year': year,
            'data': result
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
