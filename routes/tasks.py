"""
Task REST API Routes
Endpoints: GET, POST, PUT, DELETE for tasks
"""

from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import Task

tasks_bp = Blueprint('tasks', __name__)


def broadcast_task_update(event_type, task_data):
    """Emit WebSocket event for real-time updates"""
    try:
        from app import socketio
        socketio.emit('task_update', {
            'event': event_type,
            'task': task_data,
            'timestamp': datetime.utcnow().isoformat()
        }, room=f'user_{task_data["user_id"]}')
    except Exception:
        pass  # Don't fail if WebSocket unavailable


# ──────────────────────────────────────────
# GET /api/tasks/   — Retrieve all tasks
# ──────────────────────────────────────────
@tasks_bp.route('/', methods=['GET'])
@login_required
def get_tasks():
    """
    Get all tasks for the authenticated user.
    Supports filtering by status and priority.
    """
    status_filter = request.args.get('status')
    priority_filter = request.args.get('priority')
    sort_by = request.args.get('sort', 'created_at')
    order = request.args.get('order', 'desc')

    query = Task.query.filter_by(user_id=current_user.id)

    if status_filter and status_filter in Task.VALID_STATUSES:
        query = query.filter_by(status=status_filter)

    if priority_filter and priority_filter in Task.VALID_PRIORITIES:
        query = query.filter_by(priority=priority_filter)

    # Sorting
    sort_col = getattr(Task, sort_by, Task.created_at)
    query = query.order_by(sort_col.desc() if order == 'desc' else sort_col.asc())

    tasks = query.all()
    return jsonify({
        'success': True,
        'tasks': [t.to_dict() for t in tasks],
        'total': len(tasks)
    }), 200


# ──────────────────────────────────────────
# GET /api/tasks/<id>  — Get single task
# ──────────────────────────────────────────
@tasks_bp.route('/<int:task_id>', methods=['GET'])
@login_required
def get_task(task_id):
    """Get a single task by ID"""
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
    if not task:
        return jsonify({'success': False, 'message': 'Task not found.'}), 404
    return jsonify({'success': True, 'task': task.to_dict()}), 200


# ──────────────────────────────────────────
# POST /api/tasks/   — Create a new task
# ──────────────────────────────────────────
@tasks_bp.route('/', methods=['POST'])
@login_required
def add_task():
    """
    Add a new task.
    Required: title
    Optional: description, priority, status, due_date
    """
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No data provided.'}), 400

    title = data.get('title', '').strip()
    if not title:
        return jsonify({'success': False, 'message': 'Task title is required.'}), 400

    priority = data.get('priority', Task.PRIORITY_MEDIUM)
    status = data.get('status', Task.STATUS_PENDING)

    if priority not in Task.VALID_PRIORITIES:
        return jsonify({'success': False, 'message': f'Invalid priority. Choose from: {Task.VALID_PRIORITIES}'}), 400

    if status not in Task.VALID_STATUSES:
        return jsonify({'success': False, 'message': f'Invalid status. Choose from: {Task.VALID_STATUSES}'}), 400

    # Parse due_date
    due_date = None
    if data.get('due_date'):
        try:
            due_date = datetime.fromisoformat(data['due_date'])
        except ValueError:
            return jsonify({'success': False, 'message': 'Invalid due_date format. Use ISO 8601.'}), 400

    task = Task(
        title=title,
        description=data.get('description', '').strip(),
        priority=priority,
        status=status,
        due_date=due_date,
        user_id=current_user.id
    )

    if status == Task.STATUS_COMPLETED:
        task.completed_at = datetime.utcnow()

    db.session.add(task)
    db.session.commit()

    broadcast_task_update('task_created', task.to_dict())

    return jsonify({
        'success': True,
        'message': 'Task created successfully.',
        'task': task.to_dict()
    }), 201


# ──────────────────────────────────────────
# PUT /api/tasks/<id>  — Update a task
# ──────────────────────────────────────────
@tasks_bp.route('/<int:task_id>', methods=['PUT'])
@login_required
def update_task(task_id):
    """Update an existing task"""
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
    if not task:
        return jsonify({'success': False, 'message': 'Task not found.'}), 404

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No data provided.'}), 400

    # Update fields if present
    if 'title' in data:
        title = data['title'].strip()
        if not title:
            return jsonify({'success': False, 'message': 'Title cannot be empty.'}), 400
        task.title = title

    if 'description' in data:
        task.description = data['description'].strip()

    if 'priority' in data:
        if data['priority'] not in Task.VALID_PRIORITIES:
            return jsonify({'success': False, 'message': f'Invalid priority.'}), 400
        task.priority = data['priority']

    if 'status' in data:
        if data['status'] not in Task.VALID_STATUSES:
            return jsonify({'success': False, 'message': f'Invalid status.'}), 400
        old_status = task.status
        task.status = data['status']
        # Mark completed_at timestamp
        if data['status'] == Task.STATUS_COMPLETED and old_status != Task.STATUS_COMPLETED:
            task.completed_at = datetime.utcnow()
        elif data['status'] != Task.STATUS_COMPLETED:
            task.completed_at = None

    if 'due_date' in data:
        if data['due_date']:
            try:
                task.due_date = datetime.fromisoformat(data['due_date'])
            except ValueError:
                return jsonify({'success': False, 'message': 'Invalid due_date format.'}), 400
        else:
            task.due_date = None

    task.updated_at = datetime.utcnow()
    db.session.commit()

    broadcast_task_update('task_updated', task.to_dict())

    return jsonify({
        'success': True,
        'message': 'Task updated successfully.',
        'task': task.to_dict()
    }), 200


# ──────────────────────────────────────────
# DELETE /api/tasks/<id>  — Delete a task
# ──────────────────────────────────────────
@tasks_bp.route('/<int:task_id>', methods=['DELETE'])
@login_required
def delete_task(task_id):
    """Delete a task by ID"""
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
    if not task:
        return jsonify({'success': False, 'message': 'Task not found.'}), 404

    task_data = task.to_dict()
    db.session.delete(task)
    db.session.commit()

    broadcast_task_update('task_deleted', task_data)

    return jsonify({
        'success': True,
        'message': 'Task deleted successfully.'
    }), 200


# ──────────────────────────────────────────
# PATCH /api/tasks/<id>/status  — Quick status change
# ──────────────────────────────────────────
@tasks_bp.route('/<int:task_id>/status', methods=['PATCH'])
@login_required
def update_task_status(task_id):
    """Quick status update endpoint"""
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
    if not task:
        return jsonify({'success': False, 'message': 'Task not found.'}), 404

    data = request.get_json()
    new_status = data.get('status')

    if new_status not in Task.VALID_STATUSES:
        return jsonify({'success': False, 'message': 'Invalid status.'}), 400

    old_status = task.status
    task.status = new_status
    task.updated_at = datetime.utcnow()

    if new_status == Task.STATUS_COMPLETED and old_status != Task.STATUS_COMPLETED:
        task.completed_at = datetime.utcnow()
    elif new_status != Task.STATUS_COMPLETED:
        task.completed_at = None

    db.session.commit()
    broadcast_task_update('task_updated', task.to_dict())

    return jsonify({
        'success': True,
        'message': f'Task status updated to {new_status}.',
        'task': task.to_dict()
    }), 200
