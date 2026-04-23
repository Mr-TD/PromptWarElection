"""
Real-time event handling with WebSockets
Provides live updates for election events and timeline changes
"""

from flask_socketio import emit, join_room, leave_room
from app.models import TimelineEvent, db
from datetime import datetime

# Connected clients tracker
connected_clients = {}

def handle_client_connected(sid, data=None):
    """Handle new client connection"""
    connected_clients[sid] = {
        'connected_at': datetime.now().isoformat(),
        'watching': 'all'
    }
    emit('connection_established', {
        'message': 'Connected to election updates',
        'client_id': sid,
        'timestamp': datetime.now().isoformat()
    })

def handle_client_disconnected(sid):
    """Handle client disconnection"""
    if sid in connected_clients:
        del connected_clients[sid]

def broadcast_timeline_update(event_id, status, details=None):
    """Broadcast timeline event update to all connected clients"""
    from flask import current_app
    
    event = TimelineEvent.query.get(event_id)
    if event:
        update_data = {
            'event_id': event_id,
            'status': status,
            'event': event.to_dict(),
            'timestamp': datetime.now().isoformat(),
            'type': 'timeline_update',
            'connected_users': len(connected_clients)
        }
        if details:
            update_data['details'] = details
        
        # Broadcast to all connected clients
        from flask_socketio import emit
        emit('timeline_update', update_data, broadcast=True)

def broadcast_event_status(event_id, old_status, new_status):
    """Broadcast status change of an event"""
    try:
        event = TimelineEvent.query.get(event_id)
        if event:
            emit('event_status_changed', {
                'event_id': event_id,
                'event_title': event.title,
                'old_status': old_status,
                'new_status': new_status,
                'timestamp': datetime.now().isoformat(),
                'type': 'status_change'
            }, broadcast=True)
    except Exception:
        # No SocketIO context (e.g. during tests or REST-only calls)
        pass

def get_live_stats():
    """Get current live statistics"""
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
        'timestamp': datetime.now().isoformat()
    }

def stream_timeline_events():
    """Stream timeline events in real-time order"""
    events = TimelineEvent.query.order_by(TimelineEvent.event_date).all()
    return [event.to_dict() for event in events]
