from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from functools import wraps
from models.category import Category

categories_bp = Blueprint('categories', __name__, url_prefix='/categories')


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


@categories_bp.route('/')
@login_required
def list_categories():
    user_id = session.get('user_id')

    try:
        income_categories = Category.get_income_categories(user_id)
    except Exception as e:
        flash(f'Error fetching income categories: {str(e)}', 'danger')
        income_categories = []

    try:
        expense_categories = Category.get_expense_categories(user_id)
    except Exception as e:
        flash(f'Error fetching expense categories: {str(e)}', 'danger')
        expense_categories = []

    return render_template(
        'categories/list.html',
        income_categories=income_categories,
        expense_categories=expense_categories
    )


@categories_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_category():
    user_id = session.get('user_id')

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        cat_type = request.form.get('type', '').strip()
        icon = request.form.get('icon', 'fas fa-tag').strip()
        color = request.form.get('color', '#6c757d').strip()

        errors = []

        if not name:
            errors.append('Category name is required.')
        elif len(name) < 2:
            errors.append('Category name must be at least 2 characters.')
        elif len(name) > 100:
            errors.append('Category name must not exceed 100 characters.')

        if not cat_type or cat_type not in ('income', 'expense'):
            errors.append('Please select a valid category type (income or expense).')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('categories/add.html', form_data=request.form)

        try:
            category_id = Category.create(user_id, name, cat_type, icon, color)
            if category_id:
                flash(f'Category "{name}" added successfully!', 'success')
                return redirect(url_for('categories.list_categories'))
            else:
                flash('Failed to add category. Please try again.', 'danger')
        except Exception as e:
            flash(f'Error adding category: {str(e)}', 'danger')

        return render_template('categories/add.html', form_data=request.form)

    return render_template('categories/add.html', form_data={})


@categories_bp.route('/edit/<int:category_id>', methods=['GET', 'POST'])
@login_required
def edit_category(category_id):
    user_id = session.get('user_id')

    try:
        category = Category.get_by_id(category_id)
    except Exception as e:
        flash(f'Error fetching category: {str(e)}', 'danger')
        return redirect(url_for('categories.list_categories'))

    if not category:
        flash('Category not found.', 'danger')
        return redirect(url_for('categories.list_categories'))

    if category.get('user_id') != user_id:
        flash('Access denied. You can only edit your own categories.', 'danger')
        return redirect(url_for('categories.list_categories'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        icon = request.form.get('icon', 'fas fa-tag').strip()
        color = request.form.get('color', '#6c757d').strip()

        errors = []

        if not name:
            errors.append('Category name is required.')
        elif len(name) < 2:
            errors.append('Category name must be at least 2 characters.')
        elif len(name) > 100:
            errors.append('Category name must not exceed 100 characters.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('categories/edit.html',
                                   category=category,
                                   form_data=request.form)

        try:
            success = Category.update(category_id, user_id, name, icon, color)
            if success:
                flash(f'Category "{name}" updated successfully!', 'success')
                return redirect(url_for('categories.list_categories'))
            else:
                flash('Failed to update category.', 'danger')
        except Exception as e:
            flash(f'Error updating category: {str(e)}', 'danger')

        return render_template('categories/edit.html',
                               category=category,
                               form_data=request.form)

    return render_template('categories/edit.html',
                           category=category,
                           form_data=category)


@categories_bp.route('/delete/<int:category_id>', methods=['POST'])
@login_required
def delete_category(category_id):
    user_id = session.get('user_id')

    try:
        category = Category.get_by_id(category_id)
        if not category:
            flash('Category not found.', 'danger')
            return redirect(url_for('categories.list_categories'))

        if category.get('user_id') != user_id:
            flash('Access denied.', 'danger')
            return redirect(url_for('categories.list_categories'))

        success = Category.delete(category_id, user_id)
        if success:
            flash(f'Category "{category.get("name", "")}" deleted successfully.', 'success')
        else:
            flash('Cannot delete this category because it is currently in use by income or expense records. Please reassign those records first.', 'warning')
    except Exception as e:
        flash(f'Error deleting category: {str(e)}', 'danger')

    return redirect(url_for('categories.list_categories'))
