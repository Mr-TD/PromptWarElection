"""
Flask routes for the Election Assistant
Covers page rendering, REST API, Google service endpoints, and real-time updates.
"""

from flask import Blueprint, render_template, jsonify, request
from app.models import ElectionProcess, ProcessStep, TimelineEvent, FAQ
from app import db
from app.security import rate_limit, write_limiter, sanitize_json_input

main_bp = Blueprint('main', __name__)
api_bp = Blueprint('api', __name__)


# ── Page routes ──────────────────────────────────────────────

@main_bp.route('/')
def index():
    """Home page with countdown and feature overview."""
    return render_template('index.html')


@main_bp.route('/process')
def process_guide():
    """Step-by-step election process guide."""
    return render_template('process.html')


@main_bp.route('/timeline')
def timeline():
    """Interactive election timeline with live updates."""
    return render_template('timeline.html')


@main_bp.route('/faq')
def faq_page():
    """Frequently asked questions with category filtering."""
    return render_template('faq.html')


@main_bp.route('/resources')
def resources():
    """Official election resources and polling station map."""
    return render_template('resources.html')


# ── REST API routes ──────────────────────────────────────────

@api_bp.route('/election-process', methods=['GET'])
def get_election_process():
    """Get the main election process with all related data."""
    try:
        process = ElectionProcess.query.first()
        if not process:
            return jsonify({'error': 'Not found'}), 404
        response = jsonify(process.to_dict())
        response.headers['Cache-Control'] = 'public, max-age=300'
        return response, 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/steps', methods=['GET'])
def get_steps():
    """Get all process steps ordered by step number."""
    try:
        steps = ProcessStep.query.order_by(ProcessStep.step_number).all()
        response = jsonify([s.to_dict() for s in steps])
        response.headers['Cache-Control'] = 'public, max-age=300'
        return response, 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/timeline', methods=['GET'])
def get_timeline():
    """Get all timeline events ordered by date."""
    try:
        events = TimelineEvent.query.order_by(TimelineEvent.event_date).all()
        response = jsonify([e.to_dict() for e in events])
        response.headers['Cache-Control'] = 'public, max-age=60'
        return response, 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/faq', methods=['GET'])
def get_faqs():
    """Get FAQs, optionally filtered by category."""
    try:
        category = request.args.get('category', '').strip()
        query = FAQ.query.order_by(FAQ.order)
        if category:
            query = query.filter_by(category=category)
        response = jsonify([f.to_dict() for f in query.all()])
        response.headers['Cache-Control'] = 'public, max-age=300'
        return response, 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/faq/categories', methods=['GET'])
def get_faq_categories():
    """Return distinct FAQ categories."""
    try:
        rows = db.session.query(FAQ.category).distinct().order_by(FAQ.category).all()
        response = jsonify([r[0] for r in rows if r[0]])
        response.headers['Cache-Control'] = 'public, max-age=600'
        return response, 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/health', methods=['GET'])
def health_check():
    """Application health check endpoint."""
    return jsonify({'status': 'healthy', 'service': 'election-assistant'}), 200


# ── Real-time event status API ───────────────────────────────

@api_bp.route('/timeline/<int:event_id>/status', methods=['PUT'])
@rate_limit(write_limiter)
def update_event_status(event_id):
    """Update event status and broadcast via WebSocket (rate-limited)."""
    try:
        raw_data = request.get_json(silent=True)
        if not raw_data or not isinstance(raw_data, dict):
            return jsonify({'error': 'Missing or invalid JSON body'}), 400

        data = sanitize_json_input(raw_data, allowed_keys={'status', 'details'})
        new_status = data.get('status')

        if new_status not in ('pending', 'in-progress', 'completed'):
            return jsonify({'error': 'Invalid status value'}), 400

        event = TimelineEvent.query.get(event_id)
        if not event:
            return jsonify({'error': 'Event not found'}), 404

        old_status = event.status
        event.status = new_status
        if 'details' in data:
            event.details = data['details']
        db.session.commit()

        from app.realtime import broadcast_event_status
        broadcast_event_status(event_id, old_status, new_status)

        return jsonify({
            'message': 'Status updated',
            'event': event.to_dict(),
            'old_status': old_status,
            'new_status': new_status,
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/live/stats', methods=['GET'])
def get_live_stats():
    """Get real-time election statistics."""
    try:
        from app.realtime import get_live_stats as _stats
        return jsonify(_stats()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/events/by-status/<status>', methods=['GET'])
def get_events_by_status(status):
    """Get timeline events filtered by status."""
    try:
        if status not in ('pending', 'in-progress', 'completed'):
            return jsonify({'error': 'Invalid status'}), 400
        events = TimelineEvent.query.filter_by(status=status).order_by(
            TimelineEvent.event_date
        ).all()
        return jsonify([e.to_dict() for e in events]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/timeline/upcoming', methods=['GET'])
def get_upcoming_events():
    """Get the next 5 upcoming pending events."""
    try:
        from datetime import datetime
        events = (
            TimelineEvent.query
            .filter(TimelineEvent.status == 'pending',
                    TimelineEvent.event_date > datetime.utcnow())
            .order_by(TimelineEvent.event_date)
            .limit(5)
            .all()
        )
        return jsonify([e.to_dict() for e in events]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ── Google Services API ──────────────────────────────────────

@api_bp.route('/google/config', methods=['GET'])
def get_google_config():
    """Return public Google service configuration for the frontend."""
    from app.google_services import get_google_config
    config = get_google_config()
    response = jsonify(config)
    response.headers['Cache-Control'] = 'public, max-age=600'
    return response, 200


@api_bp.route('/calendar-link/<int:event_id>', methods=['GET'])
def get_calendar_link(event_id):
    """Generate a Google Calendar URL for a timeline event."""
    try:
        event = TimelineEvent.query.get(event_id)
        if not event:
            return jsonify({'error': 'Event not found'}), 404

        from app.google_services import build_calendar_url
        url = build_calendar_url(
            title=f"🗳️ {event.title}",
            start_date=event.event_date,
            description=event.description or '',
            location='India',
        )
        return jsonify({'calendar_url': url, 'event_title': event.title}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
