from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app
from functools import wraps
from models.expense import Expense
from models.category import Category
import datetime
import os
import uuid

expense_bp = Blueprint('expense', __name__, url_prefix='/expense')


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'webp'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@expense_bp.route('/')
@login_required
def list_expenses():
    user_id = session.get('user_id')

    category_id = request.args.get('category_id', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    payment_mode = request.args.get('payment_mode', '')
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
    if payment_mode:
        filters['payment_mode'] = payment_mode
    if search:
        filters['search'] = search

    try:
        expense_list = Expense.get_all(user_id, filters=filters)
    except Exception as e:
        flash(f'Error fetching expense records: {str(e)}', 'danger')
        expense_list = []

    try:
        categories = Category.get_expense_categories(user_id)
    except Exception:
        categories = []

    now = datetime.datetime.now()
    try:
        total_this_month = Expense.get_total(user_id, now.month, now.year)
    except Exception:
        total_this_month = 0

    return render_template(
        'expense/list.html',
        expense_list=expense_list,
        categories=categories,
        total_this_month=total_this_month,
        filters={
            'category_id': category_id,
            'date_from': date_from,
            'date_to': date_to,
            'payment_mode': payment_mode,
            'search': search
        }
    )


@expense_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_expense():
    user_id = session.get('user_id')

    try:
        categories = Category.get_expense_categories(user_id)
    except Exception:
        categories = []

    if request.method == 'POST':
        category_id = request.form.get('category_id', '').strip()
        description = request.form.get('description', '').strip()
        amount = request.form.get('amount', '').strip()
        payment_mode = request.form.get('payment_mode', '').strip()
        expense_date = request.form.get('expense_date', '').strip()
        notes = request.form.get('notes', '').strip()

        errors = []

        if not category_id:
            errors.append('Please select a category.')
        if not description:
            errors.append('Description is required.')
        if not amount:
            errors.append('Amount is required.')
        else:
            try:
                amount_val = float(amount)
                if amount_val <= 0:
                    errors.append('Amount must be greater than zero.')
            except ValueError:
                errors.append('Amount must be a valid number.')

        if not expense_date:
            errors.append('Expense date is required.')
        else:
            try:
                datetime.datetime.strptime(expense_date, '%Y-%m-%d')
            except ValueError:
                errors.append('Invalid date format. Use YYYY-MM-DD.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('expense/add.html',
                                   categories=categories,
                                   form_data=request.form)

        try:
            expense_id = Expense.create(
                user_id=user_id,
                category_id=int(category_id),
                description=description,
                amount=float(amount),
                payment_mode=payment_mode,
                expense_date=expense_date,
                notes=notes
            )
            if expense_id:
                flash('Expense record added successfully!', 'success')
                return redirect(url_for('expense.list_expenses'))
            else:
                flash('Failed to add expense record. Please try again.', 'danger')
        except Exception as e:
            flash(f'Error adding expense: {str(e)}', 'danger')

        return render_template('expense/add.html',
                               categories=categories,
                               form_data=request.form)

    return render_template('expense/add.html',
                           categories=categories,
                           form_data={})


@expense_bp.route('/edit/<int:expense_id>', methods=['GET', 'POST'])
@login_required
def edit_expense(expense_id):
    user_id = session.get('user_id')

    try:
        expense_record = Expense.get_by_id(expense_id, user_id)
    except Exception as e:
        flash(f'Error fetching expense record: {str(e)}', 'danger')
        return redirect(url_for('expense.list_expenses'))

    if not expense_record:
        flash('Expense record not found or access denied.', 'danger')
        return redirect(url_for('expense.list_expenses'))

    try:
        categories = Category.get_expense_categories(user_id)
    except Exception:
        categories = []

    if request.method == 'POST':
        category_id = request.form.get('category_id', '').strip()
        description = request.form.get('description', '').strip()
        amount = request.form.get('amount', '').strip()
        payment_mode = request.form.get('payment_mode', '').strip()
        expense_date = request.form.get('expense_date', '').strip()
        notes = request.form.get('notes', '').strip()

        errors = []

        if not category_id:
            errors.append('Please select a category.')
        if not description:
            errors.append('Description is required.')
        if not amount:
            errors.append('Amount is required.')
        else:
            try:
                amount_val = float(amount)
                if amount_val <= 0:
                    errors.append('Amount must be greater than zero.')
            except ValueError:
                errors.append('Amount must be a valid number.')

        if not expense_date:
            errors.append('Expense date is required.')
        else:
            try:
                datetime.datetime.strptime(expense_date, '%Y-%m-%d')
            except ValueError:
                errors.append('Invalid date format. Use YYYY-MM-DD.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('expense/edit.html',
                                   expense=expense_record,
                                   categories=categories,
                                   form_data=request.form)

        update_data = {
            'category_id': int(category_id),
            'description': description,
            'amount': float(amount),
            'payment_mode': payment_mode,
            'expense_date': expense_date,
            'notes': notes
        }

        try:
            success = Expense.update(expense_id, user_id, update_data)
            if success:
                flash('Expense record updated successfully!', 'success')
                return redirect(url_for('expense.list_expenses'))
            else:
                flash('Failed to update expense record.', 'danger')
        except Exception as e:
            flash(f'Error updating expense: {str(e)}', 'danger')

        return render_template('expense/edit.html',
                               expense=expense_record,
                               categories=categories,
                               form_data=request.form)

    return render_template('expense/edit.html',
                           expense=expense_record,
                           categories=categories,
                           form_data=expense_record)


@expense_bp.route('/delete/<int:expense_id>', methods=['POST'])
@login_required
def delete_expense(expense_id):
    user_id = session.get('user_id')

    try:
        expense_record = Expense.get_by_id(expense_id, user_id)
        if not expense_record:
            flash('Expense record not found or access denied.', 'danger')
            return redirect(url_for('expense.list_expenses'))

        success = Expense.delete(expense_id, user_id)
        if success:
            flash('Expense record deleted successfully.', 'success')
        else:
            flash('Failed to delete expense record.', 'danger')
    except Exception as e:
        flash(f'Error deleting expense: {str(e)}', 'danger')

    return redirect(url_for('expense.list_expenses'))


@expense_bp.route('/upload-receipt/<int:expense_id>', methods=['POST'])
@login_required
def upload_receipt(expense_id):
    user_id = session.get('user_id')

    try:
        expense_record = Expense.get_by_id(expense_id, user_id)
        if not expense_record:
            flash('Expense record not found or access denied.', 'danger')
            return redirect(url_for('expense.list_expenses'))
    except Exception as e:
        flash(f'Error fetching expense record: {str(e)}', 'danger')
        return redirect(url_for('expense.list_expenses'))

    if 'receipt' not in request.files:
        flash('No file selected for upload.', 'danger')
        return redirect(url_for('expense.edit_expense', expense_id=expense_id))

    file = request.files['receipt']

    if file.filename == '':
        flash('No file selected.', 'danger')
        return redirect(url_for('expense.edit_expense', expense_id=expense_id))

    if not allowed_file(file.filename):
        flash('Invalid file type. Allowed: PNG, JPG, JPEG, GIF, PDF, WEBP.', 'danger')
        return redirect(url_for('expense.edit_expense', expense_id=expense_id))

    try:
        upload_folder = os.path.join(current_app.root_path, 'static', 'uploads', 'receipts')
        os.makedirs(upload_folder, exist_ok=True)

        ext = file.filename.rsplit('.', 1)[1].lower()
        unique_filename = f"receipt_{user_id}_{expense_id}_{uuid.uuid4().hex}.{ext}"
        file_path = os.path.join(upload_folder, unique_filename)
        file.save(file_path)

        relative_path = f"uploads/receipts/{unique_filename}"
        update_data = {'receipt_url': relative_path}
        success = Expense.update(expense_id, user_id, update_data)

        if success:
            flash('Receipt uploaded successfully!', 'success')
        else:
            flash('File saved but database update failed.', 'warning')
    except Exception as e:
        flash(f'Error uploading receipt: {str(e)}', 'danger')

    return redirect(url_for('expense.edit_expense', expense_id=expense_id))
