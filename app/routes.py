"""
Flask routes for the Election Assistant
Covers page rendering, REST API, Google service endpoints, and real-time updates.
"""

import logging
from typing import Any, Dict, List, Tuple, Union
from flask import Blueprint, render_template, Response, request, current_app
from app.models import ElectionProcess, ProcessStep, TimelineEvent, FAQ
from app import db
from app.security import rate_limit, write_limiter, sanitize_json_input, sanitize_string
from app.utils import success_response, error_response

logger = logging.getLogger(__name__)
main_bp = Blueprint('main', __name__)
api_bp = Blueprint('api', __name__)


# ── Page routes ──────────────────────────────────────────────

@main_bp.route('/')
def index() -> str:
    """Home page with countdown and feature overview."""
    return render_template('index.html')


@main_bp.route('/process')
def process_guide() -> str:
    """Step-by-step election process guide."""
    return render_template('process.html')


@main_bp.route('/timeline')
def timeline() -> str:
    """Interactive election timeline with live updates."""
    return render_template('timeline.html')


@main_bp.route('/faq')
def faq_page() -> str:
    """Frequently asked questions with category filtering."""
    return render_template('faq.html')


@main_bp.route('/resources')
def resources() -> str:
    """Official election resources and polling station map."""
    return render_template('resources.html')


# ── REST API routes ──────────────────────────────────────────

@api_bp.route('/election-process', methods=['GET'])
def get_election_process() -> Tuple[Response, int]:
    """Get the main election process with all related data."""
    try:
        process = ElectionProcess.query.first()
        if not process:
            return error_response('Election process data not found', 'NOT_FOUND', 404)
        return success_response(process.to_dict(), headers={'Cache-Control': 'public, max-age=300'})
    except Exception as e:
        logger.error(f"Error fetching election process: {e}")
        return error_response(str(e), 'SERVER_ERROR', 500)


@api_bp.route('/steps', methods=['GET'])
def get_steps() -> Tuple[Response, int]:
    """Get all process steps ordered by step number."""
    try:
        steps = ProcessStep.query.order_by(ProcessStep.step_number).all()
        return success_response([s.to_dict() for s in steps], headers={'Cache-Control': 'public, max-age=300'})
    except Exception as e:
        logger.error(f"Error fetching steps: {e}")
        return error_response(str(e), 'SERVER_ERROR', 500)


@api_bp.route('/timeline', methods=['GET'])
def get_timeline() -> Tuple[Response, int]:
    """Get all timeline events ordered by date."""
    try:
        events = TimelineEvent.query.order_by(TimelineEvent.event_date).all()
        return success_response([e.to_dict() for e in events], headers={'Cache-Control': 'public, max-age=60'})
    except Exception as e:
        logger.error(f"Error fetching timeline: {e}")
        return error_response(str(e), 'SERVER_ERROR', 500)


@api_bp.route('/faq', methods=['GET'])
def get_faqs() -> Tuple[Response, int]:
    """Get FAQs, optionally filtered by category."""
    try:
        category = request.args.get('category', '').strip()
        query = FAQ.query.order_by(FAQ.order)
        if category:
            query = query.filter_by(category=category)
        return success_response([f.to_dict() for f in query.all()], headers={'Cache-Control': 'public, max-age=300'})
    except Exception as e:
        logger.error(f"Error fetching FAQs: {e}")
        return error_response(str(e), 'SERVER_ERROR', 500)


@api_bp.route('/faq/categories', methods=['GET'])
def get_faq_categories() -> Tuple[Response, int]:
    """Return distinct FAQ categories."""
    try:
        rows = db.session.query(FAQ.category).distinct().order_by(FAQ.category).all()
        categories = [r[0] for r in rows if r[0]]
        return success_response(categories, headers={'Cache-Control': 'public, max-age=600'})
    except Exception as e:
        logger.error(f"Error fetching categories: {e}")
        return error_response(str(e), 'SERVER_ERROR', 500)


@api_bp.route('/health', methods=['GET'])
def health_check() -> Tuple[Response, int]:
    """Application health check endpoint."""
    return success_response({'status': 'healthy', 'service': 'election-assistant'})


# ── Real-time event status API ───────────────────────────────

@api_bp.route('/timeline/<int:event_id>/status', methods=['PUT'])
@rate_limit(write_limiter)
def update_event_status(event_id: int) -> Tuple[Response, int]:
    """Update event status and broadcast via WebSocket (rate-limited)."""
    try:
        raw_data = request.get_json(silent=True)
        if not raw_data or not isinstance(raw_data, dict):
            return error_response('Missing or invalid JSON body', 'INVALID_INPUT', 400)

        data = sanitize_json_input(raw_data, allowed_keys={'status', 'details'})
        new_status = data.get('status')

        if new_status not in ('pending', 'in-progress', 'completed'):
            return error_response('Invalid status value', 'INVALID_STATUS', 400)

        event = TimelineEvent.query.get(event_id)
        if not event:
            return error_response('Event not found', 'NOT_FOUND', 404)

        old_status = event.status
        event.status = new_status
        if 'details' in data:
            event.details = data['details']
        db.session.commit()

        from app.realtime import broadcast_event_status
        broadcast_event_status(event_id, old_status, new_status)

        return success_response({
            'message': 'Status updated',
            'event': event.to_dict(),
            'old_status': old_status,
            'new_status': new_status,
        })
    except Exception as e:
        logger.error(f"Error updating status for event {event_id}: {e}")
        return error_response(str(e), 'SERVER_ERROR', 500)


@api_bp.route('/live/stats', methods=['GET'])
def get_live_stats() -> Tuple[Response, int]:
    """Get real-time election statistics."""
    try:
        from app.realtime import get_live_stats as _stats
        return success_response(_stats())
    except Exception as e:
        logger.error(f"Error fetching live stats: {e}")
        return error_response(str(e), 'SERVER_ERROR', 500)


@api_bp.route('/events/by-status/<status>', methods=['GET'])
def get_events_by_status(status: str) -> Tuple[Response, int]:
    """Get timeline events filtered by status."""
    try:
        if status not in ('pending', 'in-progress', 'completed'):
            return error_response('Invalid status', 'INVALID_STATUS', 400)
        events = TimelineEvent.query.filter_by(status=status).order_by(
            TimelineEvent.event_date
        ).all()
        return success_response([e.to_dict() for e in events])
    except Exception as e:
        logger.error(f"Error fetching events by status: {e}")
        return error_response(str(e), 'SERVER_ERROR', 500)


@api_bp.route('/timeline/upcoming', methods=['GET'])
def get_upcoming_events() -> Tuple[Response, int]:
    """Get the next 5 upcoming pending events."""
    try:
        from datetime import datetime, timezone
        events = (
            TimelineEvent.query
            .filter(TimelineEvent.status == 'pending',
                    TimelineEvent.event_date > datetime.now(timezone.utc))
            .order_by(TimelineEvent.event_date)
            .limit(5)
            .all()
        )
        return success_response([e.to_dict() for e in events])
    except Exception as e:
        logger.error(f"Error fetching upcoming events: {e}")
        return error_response(str(e), 'SERVER_ERROR', 500)


# ── Google Services API ──────────────────────────────────────

@api_bp.route('/google/config', methods=['GET'])
def get_google_config() -> Tuple[Response, int]:
    """Return public Google service configuration for the frontend."""
    from app.google_services import get_google_config
    config = get_google_config()
    return success_response(config, headers={'Cache-Control': 'public, max-age=600'})


@api_bp.route('/calendar-link/<int:event_id>', methods=['GET'])
def get_calendar_link(event_id: int) -> Tuple[Response, int]:
    """Generate a Google Calendar URL for a timeline event."""
    try:
        event = TimelineEvent.query.get(event_id)
        if not event:
            return error_response('Event not found', 'NOT_FOUND', 404)

        from app.google_services import build_calendar_url
        url = build_calendar_url(
            title=f"🗳️ {event.title}",
            start_date=event.event_date,
            description=event.description or '',
            location='India',
        )
        return success_response({'calendar_url': url, 'event_title': event.title})
    except Exception as e:
        logger.error(f"Error generating calendar link: {e}")
        return error_response(str(e), 'SERVER_ERROR', 500)


@api_bp.route('/google/ask', methods=['POST'])
@rate_limit(write_limiter)
def ask_election_bot() -> Tuple[Response, int]:
    """Ask Google Gemini AI a question about the election."""
    try:
        data = request.get_json(silent=True)
        if not data or 'question' not in data:
            return error_response('Question is required', 'MISSING_FIELD', 400)
        
        question = sanitize_string(data['question'], max_length=280)
        from app.google_services import ask_gemini
        answer = ask_gemini(question)
        return success_response({'answer': answer})
    except Exception as e:
        logger.error(f"Gemini AI error: {e}")
        return error_response(str(e), 'AI_ERROR', 500)


@api_bp.route('/google/sheets/data', methods=['GET'])
def get_sheets_data() -> Tuple[Response, int]:
    """Retrieve constituency data from Google Sheets API."""
    try:
        from app.google_services import get_constituency_data
        data = get_constituency_data()
        return success_response(data)
    except Exception as e:
        logger.error(f"Sheets API error: {e}")
        return error_response(str(e), 'SHEETS_ERROR', 500)
