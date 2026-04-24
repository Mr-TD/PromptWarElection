"""
Main entry point for the Election Assistant application.
Use this file to start the Flask-SocketIO development server.
"""

import os
from app import create_app, socketio
from flask import Flask

# Create the application using the environment-specific config
env: str = os.getenv('FLASK_ENV', 'development')
app: Flask = create_app(env)

if __name__ == '__main__':
    # Run with SocketIO support for real-time features
    # Use eventlet if available, otherwise fallback to standard threading
    host: str = os.getenv('HOST', '127.0.0.1')
    port: int = int(os.getenv('PORT', 5000))
    
    socketio.run(
        app,
        host=host,
        port=port,
        debug=(env == 'development'),
        allow_unsafe_werkzeug=True
    )
