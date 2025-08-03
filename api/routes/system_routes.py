"""
System API Routes - Modular Version
Main system routes that imports and registers all modular system blueprints
"""
from flask import Blueprint

# Import modular system blueprints
from api.routes.system.notifications import notifications_bp
from api.routes.system.info import info_bp
from api.routes.system.settings import settings_bp
from api.routes.system.backup import backup_bp
from api.routes.system.logs import logs_bp

# Create main system blueprint
system_bp = Blueprint('system', __name__, url_prefix='/api')

# Register all modular blueprints
def register_system_blueprints(app):
    """Register all system blueprints with the Flask app"""
    app.register_blueprint(notifications_bp)
    app.register_blueprint(info_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(backup_bp)
    app.register_blueprint(logs_bp)
    
    # Also register the main system blueprint for any additional routes
    app.register_blueprint(system_bp)

# Note: All actual routes are now handled by the modular blueprints above
# This main file serves as a central registration point for all system routes 