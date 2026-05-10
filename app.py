"""
Smart Task Management System
Main Application Entry Point
"""
import os, sys
os.environ.setdefault('PYTHONIOENCODING', 'utf-8')
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from flask import Flask
from flask_socketio import SocketIO
from config import Config
from extensions import db, login_manager
from routes.auth import auth_bp
from routes.tasks import tasks_bp
from routes.analytics import analytics_bp
from routes.main import main_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'

    # Register blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(tasks_bp, url_prefix='/api/tasks')
    app.register_blueprint(analytics_bp, url_prefix='/api/analytics')

    # Create database tables (graceful fallback if DB not yet running)
    with app.app_context():
        try:
            db.create_all()
            print("[OK] Database tables created / verified.")
        except Exception as e:
            print(f"[WARN] Database not reachable. Start PostgreSQL and update .env.")
            print(f"       Error: {str(e)[:120]}")

    return app


# Initialize SocketIO
app = create_app()
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Import socket events after socketio is created
from socket_events import register_socket_events
register_socket_events(socketio)


if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000,
                 use_reloader=False, allow_unsafe_werkzeug=True)
