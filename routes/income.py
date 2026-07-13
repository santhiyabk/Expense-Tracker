from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from functools import wraps
from models.income import Income
from models.category import Category
import datetime

income_bp = Blueprint('income', __name__, url_prefix='/income')


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


@income_bp.route('/')
@login_required
def list_income():
    user_id = session.get('user_id')

    category_id = request.args.get('category_id', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    source = request.args.get('source', '')
    search = request.args.get('search', '')

    filters = {}
    if category_id:
        try:
            filters['category_id'] = int(category_id)
        except ValueError:
            pass
    if date_from:
        filters['date_from'] = date_from
    if date_to:
        filters['date_to'] = date_to
    if source:
        filters['source'] = source
    if search:
        filters['search'] = search

    try:
        income_list = Income.get_all(user_id, filters=filters)
    except Exception as e:
        flash(f'Error fetching income records: {str(e)}', 'danger')
        income_list = []

    try:
        categories = Category.get_income_categories(user_id)
    except Exception:
        categories = []

    now = datetime.datetime.now()
    try:
        total_this_month = Income.get_total(user_id, now.month, now.year)
    except Exception:
        total_this_month = 0

    return render_template(
        'income/list.html',
        income_list=income_list,
        categories=categories,
        total_this_month=total_this_month,
        filters={
            'category_id': category_id,
            'date_from': date_from,
            'date_to': date_to,
            'source': source,
            'search': search
        }
    )


@income_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_income():
    user_id = session.get('user_id')

    try:
        categories = Category.get_income_categories(user_id)
    except Exception:
        categories = []

    if request.method == 'POST':
        category_id = request.form.get('category_id', '').strip()
        source = request.form.get('source', '').strip()
        amount = request.form.get('amount', '').strip()
        payment_method = request.form.get('payment_method', '').strip()
        income_date = request.form.get('income_date', '').strip()
        notes = request.form.get('notes', '').strip()

        errors = []

        if not category_id:
            errors.append('Please select a category.')
        if not source:
            errors.append('Income source is required.')
        if not amount:
            errors.append('Amount is required.')
        else:
            try:
                amount_val = float(amount)
                if amount_val <= 0:
                    errors.append('Amount must be greater than zero.')
            except ValueError:
                errors.append('Amount must be a valid number.')

        if not income_date:
            errors.append('Income date is required.')
        else:
            try:
                datetime.datetime.strptime(income_date, '%Y-%m-%d')
            except ValueError:
                errors.append('Invalid date format. Use YYYY-MM-DD.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('income/add.html',
                                   categories=categories,
                                   form_data=request.form)

        try:
            income_id = Income.create(
                user_id=user_id,
                category_id=int(category_id),
                source=source,
                amount=float(amount),
                payment_method=payment_method,
                income_date=income_date,
                notes=notes
            )
            if income_id:
                flash('Income record added successfully!', 'success')
                return redirect(url_for('income.list_income'))
            else:
                flash('Failed to add income record. Please try again.', 'danger')
        except Exception as e:
            flash(f'Error adding income: {str(e)}', 'danger')

        return render_template('income/add.html',
                               categories=categories,
                               form_data=request.form)

    return render_template('income/add.html',
                           categories=categories,
                           form_data={})


@income_bp.route('/edit/<int:income_id>', methods=['GET', 'POST'])
@login_required
def edit_income(income_id):
    user_id = session.get('user_id')

    try:
        income_record = Income.get_by_id(income_id, user_id)
    except Exception as e:
        flash(f'Error fetching income record: {str(e)}', 'danger')
        return redirect(url_for('income.list_income'))

    if not income_record:
        flash('Income record not found or access denied.', 'danger')
        return redirect(url_for('income.list_income'))

    try:
        categories = Category.get_income_categories(user_id)
    except Exception:
        categories = []

    if request.method == 'POST':
        category_id = request.form.get('category_id', '').strip()
        source = request.form.get('source', '').strip()
        amount = request.form.get('amount', '').strip()
        payment_method = request.form.get('payment_method', '').strip()
        income_date = request.form.get('income_date', '').strip()
        notes = request.form.get('notes', '').strip()

        errors = []

        if not category_id:
            errors.append('Please select a category.')
        if not source:
            errors.append('Income source is required.')
        if not amount:
            errors.append('Amount is required.')
        else:
            try:
                amount_val = float(amount)
                if amount_val <= 0:
                    errors.append('Amount must be greater than zero.')
            except ValueError:
                errors.append('Amount must be a valid number.')

        if not income_date:
            errors.append('Income date is required.')
        else:
            try:
                datetime.datetime.strptime(income_date, '%Y-%m-%d')
            except ValueError:
                errors.append('Invalid date format. Use YYYY-MM-DD.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('income/edit.html',
                                   income=income_record,
                                   categories=categories,
                                   form_data=request.form)

        update_data = {
            'category_id': int(category_id),
            'source': source,
            'amount': float(amount),
            'payment_method': payment_method,
            'income_date': income_date,
            'notes': notes
        }

        try:
            success = Income.update(income_id, user_id, update_data)
            if success:
                flash('Income record updated successfully!', 'success')
                return redirect(url_for('income.list_income'))
            else:
                flash('Failed to update income record.', 'danger')
        except Exception as e:
            flash(f'Error updating income: {str(e)}', 'danger')

        return render_template('income/edit.html',
                               income=income_record,
                               categories=categories,
                               form_data=request.form)

    return render_template('income/edit.html',
                           income=income_record,
                           categories=categories,
                           form_data=income_record)


@income_bp.route('/delete/<int:income_id>', methods=['POST'])
@login_required
def delete_income(income_id):
    user_id = session.get('user_id')

    try:
        income_record = Income.get_by_id(income_id, user_id)
        if not income_record:
            flash('Income record not found or access denied.', 'danger')
            return redirect(url_for('income.list_income'))

        success = Income.delete(income_id, user_id)
        if success:
            flash('Income record deleted successfully.', 'success')
        else:
            flash('Failed to delete income record.', 'danger')
    except Exception as e:
        flash(f'Error deleting income: {str(e)}', 'danger')

    return redirect(url_for('income.list_income'))


@income_bp.route('/api/list')
@login_required
def api_list():
    user_id = session.get('user_id')

    draw = request.args.get('draw', 1, type=int)
    start = request.args.get('start', 0, type=int)
    length = request.args.get('length', 10, type=int)
    search_value = request.args.get('search[value]', '')

    filters = {}
    if search_value:
        filters['search'] = search_value

    try:
        all_records = Income.get_all(user_id, filters=filters)
        total_records = len(all_records)
        paginated = all_records[start:start + length]

        data = []
        for record in paginated:
            data.append({
                'id': record.get('id'),
                'source': record.get('source', ''),
                'category': record.get('category_name', ''),
                'amount': float(record.get('amount', 0)),
                'payment_method': record.get('payment_method', ''),
                'income_date': str(record.get('income_date', '')),
                'notes': record.get('notes', '')
            })

        return jsonify({
            'draw': draw,
            'recordsTotal': total_records,
            'recordsFiltered': total_records,
            'data': data
        })
    except Exception as e:
        return jsonify({
            'draw': draw,
            'recordsTotal': 0,
            'recordsFiltered': 0,
            'data': [],
            'error': str(e)
        }), 500
