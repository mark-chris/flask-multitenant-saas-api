"""
Flask application factory for multi-tenant file upload system.
"""
import os
from flask import Flask, session
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_session import Session
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from config import config
from app.models import db, User

# Initialize extensions
migrate = Migrate()
login_manager = LoginManager()
sess = Session()
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"
)


@login_manager.user_loader
def load_user(user_id):
    """Load user by ID for Flask-Login."""
    return User.query.get(int(user_id))


def create_app(config_name='development'):
    """
    Application factory pattern.

    Args:
        config_name: Configuration name (development, production, testing)

    Returns:
        Flask application instance
    """
    app = Flask(__name__)

    # Load configuration
    app.config.from_object(config[config_name])

    # Initialize extensions with app
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    sess.init_app(app)
    limiter.init_app(app)

    # Configure login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'

    # Create upload directories
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['PROCESSED_FOLDER'], exist_ok=True)

    # Register blueprints (will be created in Task 4)
    # Note: These imports will fail until blueprints are created
    try:
        from app.routes.auth import auth_bp
        from app.routes.files import files_bp

        app.register_blueprint(auth_bp)
        app.register_blueprint(files_bp)
    except ImportError:
        # Blueprints not yet created - expected during initial setup
        pass

    return app
