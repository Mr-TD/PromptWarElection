"""
Utility functions for the Election Assistant application.
Provides API response builders, date formatting, and common helpers.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
from flask import jsonify, Response
from datetime import datetime, timezone

def success_response(data: Any, message: str = "Success", status_code: int = 200, headers: Optional[Dict[str, str]] = None) -> Tuple[Response, int]:
    """
    Build a standard successful API response.
    """
    response_data = {
        "status": "success",
        "message": message,
        "data": data,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    resp = jsonify(response_data)
    if headers:
        for key, value in headers.items():
            resp.headers[key] = value
    return resp, status_code

def error_response(message: str, error_code: str = "ERROR", status_code: int = 400, details: Any = None) -> Tuple[Response, int]:
    """
    Build a standard error API response.
    """
    response_data = {
        "status": "error",
        "error_code": error_code,
        "message": message,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    if details:
        response_data["details"] = details
    return jsonify(response_data), status_code

def format_date(dt: Optional[datetime]) -> Optional[str]:
    """Format a datetime object to ISO string safely."""
    if not dt:
        return None
    return dt.isoformat()

def paginate_list(items: List[Any], page: int = 1, per_page: int = 10) -> Dict[str, Any]:
    """
    Paginate a list of items.
    """
    total = len(items)
    start = (page - 1) * per_page
    end = start + per_page
    
    return {
        "items": items[start:end],
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page
    }

def get_current_utc() -> datetime:
    """Return the current UTC time."""
    return datetime.now(timezone.utc)
