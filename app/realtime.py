"""
Real-time event handling with WebSockets
Provides live updates for election events and timeline changes
"""

from flask_socketio import emit, join_room, leave_room
from app.models import TimelineEvent, db
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any

# Connected clients tracker
connected_clients: Dict[str, Dict[str, str]] = {}

def handle_client_connected(sid: str, data: Optional[Dict[str, Any]] = None) -> None:
    """
    Handle new client connection.
    Stores connection metadata and emits establishment event.
    """
    connected_clients[sid] = {
        'connected_at': datetime.now(timezone.utc).isoformat(),
        'watching': 'all'
    }
    emit('connection_established', {
        'message': 'Connected to election updates',
        'client_id': sid,
        'timestamp': datetime.now(timezone.utc).isoformat()
    })

def handle_client_disconnected(sid: str) -> None:
    """Handle client disconnection and cleanup state."""
    if sid in connected_clients:
        del connected_clients[sid]

def broadcast_timeline_update(event_id: int, status: str, details: Optional[Dict[str, Any]] = None) -> None:
    """Broadcast timeline event update to all connected clients."""
    
    event = TimelineEvent.query.get(event_id)
    if event:
        update_data = {
            'event_id': event_id,
            'status': status,
            'event': event.to_dict(),
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'type': 'timeline_update',
            'connected_users': len(connected_clients)
        }
        if details:
            update_data['details'] = details
        
        # Broadcast to all connected clients
        emit('timeline_update', update_data, broadcast=True)

def broadcast_event_status(event_id: int, old_status: str, new_status: str) -> None:
    """Broadcast status change of an event to all connected clients."""
    try:
        event = TimelineEvent.query.get(event_id)
        if event:
            emit('event_status_changed', {
                'event_id': event_id,
                'event_title': event.title,
                'old_status': old_status,
                'new_status': new_status,
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'type': 'status_change'
            }, broadcast=True)
    except Exception:
        # No SocketIO context (e.g. during tests or REST-only calls)
        pass

def get_live_stats() -> Dict[str, Any]:
    """
    Get current live statistics including event counts and user count.
    """
    total_events = TimelineEvent.query.count()
    completed_events = TimelineEvent.query.filter_by(status='completed').count()
    in_progress_events = TimelineEvent.query.filter_by(status='in-progress').count()
    pending_events = TimelineEvent.query.filter_by(status='pending').count()
    
    return {
        'total_events': total_events,
        'completed': completed_events,
        'in_progress': in_progress_events,
        'pending': pending_events,
        'connected_users': len(connected_clients),
        'timestamp': datetime.now(timezone.utc).isoformat()
    }

def stream_timeline_events() -> List[Dict[str, Any]]:
    """Stream timeline events sorted by date."""
    events = TimelineEvent.query.order_by(TimelineEvent.event_date).all()
    return [event.to_dict() for event in events]
