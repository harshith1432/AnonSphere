from backend.app import app
from backend.extensions import socketio


if __name__ == '__main__':
    socketio.run(app, debug=True, port=5000)
