"""
Analytics Module - Pandas & NumPy powered task statistics
"""

import numpy as np
import pandas as pd
from flask import Blueprint, jsonify
from flask_login import login_required, current_user
from models import Task
from datetime import datetime, timedelta

analytics_bp = Blueprint('analytics', __name__)


def get_task_dataframe(user_id: int) -> pd.DataFrame:
    """
    Fetch user tasks from DB and return as a Pandas DataFrame.
    """
    tasks = Task.query.filter_by(user_id=user_id).all()

    if not tasks:
        return pd.DataFrame(columns=[
            'id', 'title', 'priority', 'status',
            'created_at', 'updated_at', 'completed_at', 'due_date'
        ])

    records = [t.to_dict() for t in tasks]
    df = pd.DataFrame(records)

    # Convert date columns to datetime
    for col in ['created_at', 'updated_at', 'completed_at', 'due_date']:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors='coerce')

    return df


@analytics_bp.route('/summary', methods=['GET'])
@login_required
def get_summary():
    """
    Returns analytics summary using Pandas & NumPy.
    Includes: totals, completion rate, priority breakdown, trends.
    """
    df = get_task_dataframe(current_user.id)

    if df.empty:
        return jsonify({
            'success': True,
            'analytics': {
                'total_tasks': 0,
                'completed_tasks': 0,
                'pending_tasks': 0,
                'in_progress_tasks': 0,
                'cancelled_tasks': 0,
                'completion_percentage': 0.0,
                'priority_breakdown': {},
                'status_breakdown': {},
                'avg_completion_time_hours': None,
                'overdue_tasks': 0,
                'tasks_this_week': 0,
                'priority_scores': {}
            }
        }), 200

    # ── Core Stats (NumPy operations) ──────────────────────────────
    total = len(df)
    status_counts = df['status'].value_counts()

    completed = int(status_counts.get('completed', 0))
    pending = int(status_counts.get('pending', 0))
    in_progress = int(status_counts.get('in_progress', 0))
    cancelled = int(status_counts.get('cancelled', 0))

    # Completion percentage via NumPy
    completion_pct = float(np.round((completed / total) * 100, 2)) if total > 0 else 0.0

    # ── Priority Breakdown (Pandas groupby) ────────────────────────
    priority_breakdown = df['priority'].value_counts().to_dict()
    priority_breakdown = {k: int(v) for k, v in priority_breakdown.items()}

    status_breakdown = {k: int(v) for k, v in status_counts.to_dict().items()}

    # ── Average Completion Time (NumPy mean) ───────────────────────
    avg_hours = None
    completed_df = df[df['status'] == 'completed'].copy()
    if not completed_df.empty and completed_df['completed_at'].notna().any():
        completed_df = completed_df.dropna(subset=['completed_at', 'created_at'])
        if not completed_df.empty:
            durations = (completed_df['completed_at'] - completed_df['created_at'])
            hours = durations.dt.total_seconds() / 3600
            avg_hours = float(np.round(np.mean(hours.values), 2))

    # ── Overdue Tasks ──────────────────────────────────────────────
    now = pd.Timestamp.utcnow().tz_localize(None)
    overdue = 0
    if 'due_date' in df.columns:
        active_df = df[df['status'].isin(['pending', 'in_progress'])].copy()
        active_df['due_date'] = active_df['due_date'].dt.tz_localize(None) \
            if active_df['due_date'].dt.tz is not None else active_df['due_date']
        overdue = int(active_df['due_date'].dropna().lt(now).sum())

    # ── Tasks Created This Week ────────────────────────────────────
    week_ago = now - timedelta(days=7)
    created_col = df['created_at'].copy()
    if created_col.dt.tz is not None:
        created_col = created_col.dt.tz_localize(None)
    tasks_this_week = int((created_col >= week_ago).sum())

    # ── Priority Score (weighted completion rate) ──────────────────
    priority_weights = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
    priority_scores = {}
    for priority, weight in priority_weights.items():
        p_df = df[df['priority'] == priority]
        if not p_df.empty:
            p_completed = (p_df['status'] == 'completed').sum()
            score = float(np.round((p_completed / len(p_df)) * 100 * weight, 2))
            priority_scores[priority] = score

    # ── Weekly Trend (last 7 days) ─────────────────────────────────
    df['created_date'] = created_col.dt.date
    last_7 = [(now - timedelta(days=i)).date() for i in range(6, -1, -1)]
    weekly_trend = []
    for d in last_7:
        count = int((df['created_date'] == d).sum())
        weekly_trend.append({'date': str(d), 'count': count})

    # ── Completion Rate by Priority ────────────────────────────────
    completion_by_priority = {}
    for p in df['priority'].unique():
        p_df = df[df['priority'] == p]
        rate = float(np.round(((p_df['status'] == 'completed').sum() / len(p_df)) * 100, 1))
        completion_by_priority[p] = rate

    return jsonify({
        'success': True,
        'analytics': {
            'total_tasks': total,
            'completed_tasks': completed,
            'pending_tasks': pending,
            'in_progress_tasks': in_progress,
            'cancelled_tasks': cancelled,
            'completion_percentage': completion_pct,
            'priority_breakdown': priority_breakdown,
            'status_breakdown': status_breakdown,
            'avg_completion_time_hours': avg_hours,
            'overdue_tasks': overdue,
            'tasks_this_week': tasks_this_week,
            'priority_scores': priority_scores,
            'weekly_trend': weekly_trend,
            'completion_by_priority': completion_by_priority
        }
    }), 200


@analytics_bp.route('/export', methods=['GET'])
@login_required
def export_tasks():
    """Export tasks as JSON with computed statistics"""
    df = get_task_dataframe(current_user.id)
    if df.empty:
        return jsonify({'success': True, 'data': [], 'stats': {}})

    # Compute extra stats
    stats = {
        'total': len(df),
        'mean_priority_encoded': float(np.mean(
            df['priority'].map({'low': 1, 'medium': 2, 'high': 3, 'critical': 4}).fillna(0).values
        )),
        'std_priority': float(np.std(
            df['priority'].map({'low': 1, 'medium': 2, 'high': 3, 'critical': 4}).fillna(0).values
        ))
    }

    return jsonify({
        'success': True,
        'data': df.fillna('').to_dict(orient='records'),
        'stats': stats
    }), 200
