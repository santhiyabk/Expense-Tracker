from utils.db import execute_query

class Category:
    @staticmethod
    def create(user_id, name, type_val, icon='fas fa-tag', color='#6c757d'):
        """Create a new category."""
        query = """
            INSERT INTO categories (user_id, name, type, icon, color, created_at)
            VALUES (%s, %s, %s, %s, %s, NOW())
        """
        return execute_query(query, (user_id, name, type_val, icon, color), commit=True)

    @staticmethod
    def get_all(user_id, type_val=None):
        """Get all categories for a user. Optionally filter by type (income/expense). Includes global ones."""
        if type_val:
            query = "SELECT * FROM categories WHERE (user_id = %s OR user_id IS NULL) AND type = %s ORDER BY name ASC"
            return execute_query(query, (user_id, type_val), fetchall=True)
        else:
            query = "SELECT * FROM categories WHERE (user_id = %s OR user_id IS NULL) ORDER BY type DESC, name ASC"
            return execute_query(query, (user_id,), fetchall=True)

    @staticmethod
    def get_by_id(category_id):
        """Fetch a category by ID."""
        query = "SELECT * FROM categories WHERE category_id = %s"
        category = execute_query(query, (category_id,), fetchone=True)
        if category:
            category['id'] = category['category_id']
        return category

    @staticmethod
    def update(category_id, user_id, name, icon, color):
        """Update category name, icon, and color."""
        query = """
            UPDATE categories 
            SET name = %s, icon = %s, color = %s 
            WHERE category_id = %s AND user_id = %s
        """
        result = execute_query(query, (name, icon, color, category_id, user_id), commit=True)
        return result is not None

    @staticmethod
    def delete(category_id, user_id):
        """
        Delete a category.
        Checks first if it is being used in income or expenses.
        If it's in use, return False.
        """
        # Check income table
        check_income = "SELECT COUNT(*) as cnt FROM income WHERE category_id = %s"
        inc_res = execute_query(check_income, (category_id,), fetchone=True)
        if inc_res and inc_res['cnt'] > 0:
            return False

        # Check expense table
        check_expense = "SELECT COUNT(*) as cnt FROM expenses WHERE category_id = %s"
        exp_res = execute_query(check_expense, (category_id,), fetchone=True)
        if exp_res and exp_res['cnt'] > 0:
            return False

        # Check budget table
        check_budget = "SELECT COUNT(*) as cnt FROM budgets WHERE category_id = %s"
        bud_res = execute_query(check_budget, (category_id,), fetchone=True)
        if bud_res and bud_res['cnt'] > 0:
            # We can delete from budget table first or block it. Let's delete the budget for this category, or let it cascade.
            # Let's delete budgets associated with this category
            delete_budgets = "DELETE FROM budgets WHERE category_id = %s AND user_id = %s"
            execute_query(delete_budgets, (category_id, user_id), commit=True)

        query = "DELETE FROM categories WHERE category_id = %s AND user_id = %s"
        result = execute_query(query, (category_id, user_id), commit=True)
        return result is not None

    @staticmethod
    def get_income_categories(user_id):
        """Get all income categories for a user."""
        return Category.get_all(user_id, 'income')

    @staticmethod
    def get_expense_categories(user_id):
        """Get all expense categories for a user."""
        return Category.get_all(user_id, 'expense')
