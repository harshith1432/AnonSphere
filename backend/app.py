from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_socketio import SocketIO
from flask_migrate import Migrate
from backend.config import Config
from backend.models import db

from backend.extensions import socketio, limiter

def create_app():
    app = Flask(__name__, 
                static_folder='../frontend/static', 
                template_folder='../frontend/templates')
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    migrate = Migrate(app, db)
    jwt = JWTManager(app)
    CORS(app)
    socketio.init_app(app)
    limiter.init_app(app)

    # Register Blueprints
    from backend.routes.auth import auth_bp
    from backend.routes.groups import groups_bp
    from backend.routes.main import main_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(groups_bp, url_prefix='/api/groups')
    app.register_blueprint(main_bp)

    # Import socket events
    import backend.sockets.chat

    return app

app = create_app()

if __name__ == '__main__':
    socketio.run(app, debug=True, port=Config.PORT if hasattr(Config, 'PORT') else 5000)
