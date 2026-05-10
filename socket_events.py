"""
WebSocket Event Handlers - Real-time task notifications
"""

from flask_socketio import join_room, leave_room, emit
from flask_login import current_user
from flask import request


def register_socket_events(socketio):
    """Register all WebSocket event handlers"""

    @socketio.on('connect')
    def handle_connect():
        """Client connected - join their personal room"""
        if current_user.is_authenticated:
            room = f'user_{current_user.id}'
            join_room(room)
            emit('connected', {
                'status': 'connected',
                'message': f'Welcome {current_user.username}! Real-time updates are active.',
                'user_id': current_user.id,
                'room': room
            })
        else:
            # Allow connection for anonymous users (show notification only)
            emit('connected', {'status': 'connected', 'message': 'Connected to server.'})

    @socketio.on('disconnect')
    def handle_disconnect():
        """Client disconnected"""
        if current_user.is_authenticated:
            room = f'user_{current_user.id}'
            leave_room(room)

    @socketio.on('join')
    def handle_join(data):
        """Explicitly join a room"""
        if current_user.is_authenticated:
            room = f'user_{current_user.id}'
            join_room(room)
            emit('joined', {'room': room, 'status': 'ok'})

    @socketio.on('ping_server')
    def handle_ping(data):
        """Heartbeat / connectivity check"""
        emit('pong_server', {
            'status': 'alive',
            'message': 'Server is running.'
        })

    @socketio.on('notification_read')
    def handle_notification_read(data):
        """Mark a notification as read"""
        emit('notification_ack', {
            'status': 'acknowledged',
            'notification_id': data.get('notification_id')
        })

    @socketio.on('request_analytics_refresh')
    def handle_analytics_refresh(data):
        """Client requesting fresh analytics push"""
        if current_user.is_authenticated:
            emit('analytics_refresh_ack', {
                'status': 'refreshing',
                'message': 'Analytics data refreshing...'
            })
