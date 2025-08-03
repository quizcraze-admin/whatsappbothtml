"""
WhatsApp Bot Dashboard - Main Application
Modular and professional Flask application
"""
import sys
import os
from flask import Flask, render_template
from flask_socketio import SocketIO, emit
from flask_cors import CORS

# Add project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import configuration
from config.settings import Config

# Import API route blueprints
from api.connection_routes import connection_bp
from api.routes.templates_routes import templates_bp
from api.routes.campaigns_routes import campaigns_bp
from api.routes.profiles_routes import profiles_bp
from api.routes.numbers_routes import numbers_bp
from api.routes.analytics_routes import analytics_bp
from api.routes.system_routes import system_bp, register_system_blueprints
from api.routes.webhook_routes import webhook_bp
from api.routes.messages_routes import messages_bp
from api.routes.proxy_routes import proxy_bp
from api.routes.activity_routes import activity_bp
from api.routes.template_categories_routes import template_categories_bp
from api.routes.ai_routes import ai_bp

# Import services
from services.connection_service import ConnectionService

def create_app():
    """Application factory pattern"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Enable CORS
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # Initialize SocketIO
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')
    
    # Initialize services
    connection_service = ConnectionService()
    
    # Register blueprints
    app.register_blueprint(connection_bp)
    app.register_blueprint(templates_bp)
    app.register_blueprint(campaigns_bp)
    app.register_blueprint(profiles_bp)
    app.register_blueprint(numbers_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(webhook_bp)
    app.register_blueprint(messages_bp)
    app.register_blueprint(proxy_bp)
    app.register_blueprint(activity_bp)
    app.register_blueprint(template_categories_bp)
    app.register_blueprint(ai_bp)
    
    # Register modular system blueprints
    register_system_blueprints(app)
    
    # Register page routes
    register_page_routes(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Register Socket.IO events
    register_socketio_events(socketio)
    
    return app, socketio

def register_page_routes(app):
    """Register page routes"""
    
    @app.route('/')
    def index():
        """Dashboard home page"""
        return render_template('dashboard.html')
    
    @app.route('/campaigns')
    def campaigns():
        """Campaigns page"""
        return render_template('campaigns.html')
    
    @app.route('/messages')
    def messages():
        """Messages page"""
        return render_template('messages.html')
    
    @app.route('/profiles')
    def profiles():
        """Profiles page"""
        return render_template('profiles.html')
    
    @app.route('/numbers')
    def numbers():
        """Numbers page"""
        return render_template('numbers.html')
    
    @app.route('/analytics')
    def analytics():
        """Analytics page"""
        return render_template('analytics.html')
    
    @app.route('/settings')
    def settings():
        """Settings page"""
        return render_template('settings.html')

def register_error_handlers(app):
    """Register error handlers"""
    
    @app.errorhandler(404)
    def not_found(error):
        """404 error handler"""
        return render_template('404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """500 error handler"""
        return render_template('500.html'), 500

def register_socketio_events(socketio):
    """Register Socket.IO events"""
    
    @socketio.on('connect')
    def handle_connect():
        """Handle client connection"""
        print('Client connected')
        emit('status', {'msg': 'Connected to server'})
    
    @socketio.on('disconnect')
    def handle_disconnect():
        """Handle client disconnection"""
        print('Client disconnected')
    
    @socketio.on('whatsapp_message')
    def handle_whatsapp_message(data):
        """Handle incoming WhatsApp messages"""
        print(f'WhatsApp message received: {data}')
        # Broadcast to all connected clients
        socketio.emit('whatsapp_message', data)
    
    @socketio.on('new_incoming_message')
    def handle_new_message(data):
        """Handle new incoming messages"""
        print(f'New message received: {data}')
        # Broadcast to all connected clients
        socketio.emit('new_incoming_message', data)

def main():
    """Main application entry point"""
    print("🚀 Starting WhatsApp Bot Dashboard...")
    print(f"📊 Server will run on http://{Config.HOST}:{Config.PORT}")
    print("🔧 Modular architecture loaded")
    print("📁 API routes organized by feature")
    print("⚡ Ready for production deployment")
    
    # Create application
    app, socketio = create_app()
    
    # Run the application
    socketio.run(
        app, 
        debug=Config.DEBUG, 
        host=Config.HOST, 
        port=Config.PORT
    )

if __name__ == '__main__':
    main() 