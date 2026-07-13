import os
from flask import Flask
from flask_session import Session
from config import config


def create_app(config_name=None):
    """Application factory function."""

    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app = Flask(
        __name__,
        static_folder='static',
        template_folder='templates'
    )

    # Load configuration
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)

    # Initialize Flask-Session
    Session(app)

    # Register blueprints
    _register_blueprints(app)

    # Register error handlers
    _register_error_handlers(app)

    # Register context processors
    _register_context_processors(app)

    return app


def _register_blueprints(app):
    """Register all application blueprints."""

    # Auth blueprint
    from routes.auth import auth as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    # Dashboard blueprint
    from routes.dashboard import dashboard_bp
    app.register_blueprint(dashboard_bp, url_prefix='/')

    # Income blueprint
    from routes.income import income_bp
    app.register_blueprint(income_bp, url_prefix='/income')

    # Expense blueprint
    from routes.expense import expense_bp
    app.register_blueprint(expense_bp, url_prefix='/expense')

    # Categories blueprint
    from routes.categories import categories_bp
    app.register_blueprint(categories_bp, url_prefix='/categories')

    # Budget blueprint
    from routes.budget import budget_bp
    app.register_blueprint(budget_bp, url_prefix='/budget')

    # Reports blueprint
    from routes.reports import reports_bp
    app.register_blueprint(reports_bp, url_prefix='/reports')

    # Profile blueprint
    from routes.profile import profile_bp
    app.register_blueprint(profile_bp, url_prefix='/profile')

    # Settings blueprint
    from routes.settings import settings_bp
    app.register_blueprint(settings_bp, url_prefix='/settings')



def _register_error_handlers(app):
    """Register HTTP error handlers."""

    @app.errorhandler(404)
    def not_found_error(error):
        from flask import render_template
        return render_template('errors/404.html', error=error), 404

    @app.errorhandler(500)
    def internal_error(error):
        from flask import render_template
        app.logger.error(f'Server Error: {error}')
        return render_template('errors/500.html', error=error), 500

    @app.errorhandler(403)
    def forbidden_error(error):
        from flask import render_template
        return render_template('errors/403.html', error=error), 403

    @app.errorhandler(413)
    def too_large_error(error):
        from flask import jsonify
        return jsonify({'success': False, 'message': 'File too large. Maximum size is 16MB.'}), 413


def _register_context_processors(app):
    """Register template context processors."""

    @app.context_processor
    def inject_current_user():
        """Inject current user into all templates."""
        from flask import session
        from controllers.helpers import get_current_user
        user = None
        if 'user_id' in session:
            try:
                user = get_current_user()
            except Exception:
                user = None
        return {'current_user': user}

    @app.context_processor
    def inject_app_info():
        """Inject application info into all templates."""
        return {
            'app_name': app.config.get('APP_NAME', 'Expense Tracker'),
            'app_version': app.config.get('APP_VERSION', '1.0.0')
        }

    @app.context_processor
    def inject_utility_functions():
        """Inject utility functions into templates."""
        from controllers.helpers import format_currency, get_month_name
        return {
            'format_currency': format_currency,
            'get_month_name': get_month_name
        }


if __name__ == '__main__':
    app = create_app('development')
    app.run(debug=True, host='0.0.0.0', port=5000)
