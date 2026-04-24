"""
Error Handling Module
Defines custom error handlers for the application.
"""

import logging
from flask import Flask, request, jsonify, render_template
from typing import Tuple, Union

logger = logging.getLogger(__name__)

def register_error_handlers(app: Flask) -> None:
    """Register custom error handlers with the Flask app."""

    @app.errorhandler(404)
    def not_found_error(error) -> Tuple[Union[str, str], int]:
        if request.path.startswith('/api/'):
            return jsonify({
                "status": "error",
                "error_code": "NOT_FOUND",
                "message": "The requested resource was not found"
            }), 404
        return render_template('index.html'), 404  # Fallback to home with 404 status

    @app.errorhandler(429)
    def ratelimit_error(error) -> Tuple[Union[str, str], int]:
        return jsonify({
            "status": "error",
            "error_code": "RATE_LIMIT_EXCEEDED",
            "message": "Too many requests. Please try again later."
        }), 429

    @app.errorhandler(500)
    def internal_error(error) -> Tuple[Union[str, str], int]:
        logger.error(f"Internal Server Error: {error}")
        if request.path.startswith('/api/'):
            return jsonify({
                "status": "error",
                "error_code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred on the server"
            }), 500
        return "Internal Server Error", 500
