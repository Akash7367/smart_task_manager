/* ═══════════════════════════════════════
   dashboard.js  —  Task CRUD + Analytics
   ═══════════════════════════════════════ */

let allTasks = [];
let deleteTargetId = null;

/* ═══════════════════
   TASK LIST
═══════════════════ */
async function loadTasks(showLoader = true) {
  const tbody = document.getElementById('taskTableBody');
  if (showLoader && tbody) {
    tbody.innerHTML = `<tr><td colspan="5" class="table-loading">
      <i class="fas fa-spinner fa-spin"></i> Loading tasks…</td></tr>`;
  }
  try {
    const res  = await fetch('/api/tasks/');
    const data = await res.json();
    if (data.success) {
      allTasks = data.tasks;
      renderTasks(allTasks);
    }
  } catch (e) {
    if (tbody) tbody.innerHTML = `<tr><td colspan="5" class="table-loading">
      <i class="fas fa-exclamation-circle"></i> Failed to load tasks.</td></tr>`;
  }
}

function renderTasks(tasks) {
  const tbody = document.getElementById('taskTableBody');
  if (!tbody) return;
  if (!tasks.length) {
    tbody.innerHTML = `<tr><td colspan="5" class="table-loading">
      <i class="fas fa-inbox"></i> No tasks found. Create your first task!</td></tr>`;
    return;
  }
  tbody.innerHTML = tasks.map(t => `
    <tr data-id="${t.id}" data-status="${t.status}" data-priority="${t.priority}">
      <td>
        <div class="task-title-cell">
          <div>${escHtml(t.title)}</div>
          ${t.description ? `<div class="task-desc">${escHtml(t.description)}</div>` : ''}
        </div>
      </td>
      <td><span class="badge badge-${t.priority}">${priorityIcon(t.priority)} ${t.priority}</span></td>
      <td><span class="badge badge-${t.status}">${statusIcon(t.status)} ${t.status.replace('_',' ')}</span></td>
      <td style="font-size:12px;color:var(--text-3)">${formatDate(t.created_at)}</td>
      <td>
        <div class="action-btns">
          ${t.status !== 'completed' ? `
          <button class="action-btn action-btn-done" title="Mark complete"
            onclick="quickComplete(${t.id})"><i class="fas fa-check"></i></button>` : ''}
          <button class="action-btn action-btn-edit" title="Edit"
            onclick="openEditModal(${t.id})"><i class="fas fa-pen"></i></button>
          <button class="action-btn action-btn-del" title="Delete"
            onclick="openDeleteModal(${t.id}, '${escHtml(t.title)}')"><i class="fas fa-trash"></i></button>
        </div>
      </td>
    </tr>`).join('');
}

function filterTasks() {
  const q       = (document.getElementById('taskSearch')?.value || '').toLowerCase();
  const status  = document.getElementById('filterStatus')?.value  || '';
  const priority= document.getElementById('filterPriority')?.value|| '';
  const filtered = allTasks.filter(t => {
    const matchQ  = !q || t.title.toLowerCase().includes(q) || (t.description||'').toLowerCase().includes(q);
    const matchS  = !status   || t.status   === status;
    const matchP  = !priority || t.priority === priority;
    return matchQ && matchS && matchP;
  });
  renderTasks(filtered);
}

/* ═══════════════════
   ADD / EDIT TASK
═══════════════════ */
function openModal_add() {
  document.getElementById('modalTitle').innerHTML = '<i class="fas fa-plus-circle"></i> Add New Task';
  document.getElementById('editTaskId').value  = '';
  document.getElementById('taskTitle').value   = '';
  document.getElementById('taskDescription').value = '';
  document.getElementById('taskPriority').value = 'medium';
  document.getElementById('taskStatus').value   = 'pending';
  document.getElementById('taskDueDate').value  = '';
  openModal('taskModal');
}

// Override the "New Task" button in HTML
document.addEventListener('DOMContentLoaded', () => {
  const newBtn = document.querySelector('[onclick="openModal(\'taskModal\')"]');
  if (newBtn) newBtn.setAttribute('onclick', "openModal_add()");
});

function openEditModal(id) {
  const task = allTasks.find(t => t.id === id);
  if (!task) return;
  document.getElementById('modalTitle').innerHTML = '<i class="fas fa-pen"></i> Edit Task';
  document.getElementById('editTaskId').value      = task.id;
  document.getElementById('taskTitle').value       = task.title;
  document.getElementById('taskDescription').value = task.description || '';
  document.getElementById('taskPriority').value    = task.priority;
  document.getElementById('taskStatus').value      = task.status;
  document.getElementById('taskDueDate').value     = task.due_date
    ? task.due_date.slice(0,16) : '';
  openModal('taskModal');
}

async function saveTask() {
  const btn    = document.getElementById('saveTaskBtn');
  const editId = document.getElementById('editTaskId').value;
  const title  = document.getElementById('taskTitle').value.trim();
  if (!title) { showToast('Task title is required.', 'error'); return; }

  const payload = {
    title,
    description: document.getElementById('taskDescription').value.trim(),
    priority:    document.getElementById('taskPriority').value,
    status:      document.getElementById('taskStatus').value,
    due_date:    document.getElementById('taskDueDate').value || null
  };

  btn.disabled = true;
  btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Saving…';

  try {
    const url    = editId ? `/api/tasks/${editId}` : '/api/tasks/';
    const method = editId ? 'PUT' : 'POST';
    const res    = await fetch(url, {
      method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    if (data.success) {
      closeModal('taskModal');
      showToast(editId ? 'Task updated!' : 'Task created!', 'success');
      loadTasks(false);
      loadAnalytics();
    } else {
      showToast(data.message || 'Error saving task.', 'error');
    }
  } catch (e) {
    showToast('Network error. Please try again.', 'error');
  } finally {
    btn.disabled = false;
    btn.innerHTML = '<i class="fas fa-save"></i> Save Task';
  }
}

/* ═══════════════════
   DELETE
═══════════════════ */
function openDeleteModal(id, name) {
  deleteTargetId = id;
  const el = document.getElementById('deleteTaskName');
  if (el) el.textContent = name;
  openModal('deleteModal');
}

async function confirmDelete() {
  if (!deleteTargetId) return;
  const btn = document.getElementById('confirmDeleteBtn');
  btn.disabled = true;
  btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Deleting…';
  try {
    const res  = await fetch(`/api/tasks/${deleteTargetId}`, { method: 'DELETE' });
    const data = await res.json();
    if (data.success) {
      closeModal('deleteModal');
      showToast('Task deleted.', 'warn');
      loadTasks(false);
      loadAnalytics();
    } else {
      showToast(data.message || 'Error deleting.', 'error');
    }
  } catch (e) {
    showToast('Network error.', 'error');
  } finally {
    btn.disabled = false;
    btn.innerHTML = '<i class="fas fa-trash-alt"></i> Delete';
    deleteTargetId = null;
  }
}

/* ═══════════════════
   QUICK COMPLETE
═══════════════════ */
async function quickComplete(id) {
  try {
    const res  = await fetch(`/api/tasks/${id}/status`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status: 'completed' })
    });
    const data = await res.json();
    if (data.success) {
      showToast('Task marked as completed! 🎉', 'success');
      loadTasks(false);
      loadAnalytics();
    }
  } catch (e) {
    showToast('Network error.', 'error');
  }
}

/* ═══════════════════
   ANALYTICS
═══════════════════ */
async function loadAnalytics() {
  const icon = document.getElementById('analyticsRefreshIcon');
  if (icon) icon.classList.add('fa-spin');
  try {
    const res  = await fetch('/api/analytics/summary');
    const data = await res.json();
    if (data.success) renderAnalytics(data.analytics);
  } catch (e) {
    console.warn('Analytics load failed:', e);
  } finally {
    if (icon) icon.classList.remove('fa-spin');
  }
}

function renderAnalytics(a) {
  // Stat cards
  setText('statTotalVal',    a.total_tasks);
  setText('statCompletedVal',a.completed_tasks);
  setText('statPendingVal',  a.pending_tasks);
  setText('statProgressVal', a.in_progress_tasks);
  setText('statRateVal',     a.completion_percentage + '%');
  setText('statOverdueVal',  a.overdue_tasks);

  // Completion bar
  const pct = a.completion_percentage || 0;
  setText('completionPct', pct + '%');
  const fill = document.getElementById('completionFill');
  if (fill) fill.style.width = pct + '%';

  // Donut chart
  updateDonut(a);

  // Priority bars
  const total = a.total_tasks || 1;
  updatePbar('pbarCritical','pcntCritical', a.priority_breakdown?.critical||0, total);
  updatePbar('pbarHigh',    'pcntHigh',     a.priority_breakdown?.high||0,     total);
  updatePbar('pbarMedium',  'pcntMedium',   a.priority_breakdown?.medium||0,   total);
  updatePbar('pbarLow',     'pcntLow',      a.priority_breakdown?.low||0,      total);

  // Weekly trend
  renderTrend(a.weekly_trend || []);

  // Avg time
  const avgEl = document.getElementById('avgTimeVal');
  if (avgEl) {
    avgEl.textContent = a.avg_completion_time_hours != null
      ? formatHours(a.avg_completion_time_hours)
      : 'N/A';
  }
}

/* Donut chart (pure SVG) */
function updateDonut(a) {
  const circ = 2 * Math.PI * 45; // ≈283
  const total = a.total_tasks || 1;
  const segs = [
    { id: 'donutCompleted', val: a.completed_tasks    || 0 },
    { id: 'donutPending',   val: a.pending_tasks      || 0 },
    { id: 'donutProgress',  val: a.in_progress_tasks  || 0 },
    { id: 'donutCancelled', val: a.cancelled_tasks    || 0 }
  ];
  let offset = 0;
  segs.forEach(s => {
    const el  = document.getElementById(s.id);
    const len = (s.val / total) * circ;
    if (el) {
      el.setAttribute('stroke-dasharray', `${len.toFixed(1)} ${(circ - len).toFixed(1)}`);
      el.setAttribute('stroke-dashoffset', -offset);
    }
    offset += len;
  });
  setText('donutCenterVal', (a.completion_percentage || 0) + '%');
}

function updatePbar(barId, cntId, val, total) {
  const bar = document.getElementById(barId);
  const cnt = document.getElementById(cntId);
  if (bar) bar.style.width = total ? ((val / total) * 100).toFixed(1) + '%' : '0%';
  if (cnt) cnt.textContent = val;
}

function renderTrend(trend) {
  const barsEl   = document.getElementById('trendBars');
  const labelsEl = document.getElementById('trendLabels');
  if (!barsEl || !trend.length) return;
  const max = Math.max(...trend.map(d => d.count), 1);
  barsEl.innerHTML   = trend.map(d =>
    `<div class="trend-bar-item" style="height:${Math.max((d.count/max)*100,4)}%" title="${d.date}: ${d.count} tasks"></div>`
  ).join('');
  labelsEl.innerHTML = trend.map(d =>
    `<span class="trend-label">${new Date(d.date+'T00:00:00').toLocaleDateString('en',{weekday:'short'})}</span>`
  ).join('');
}

/* ═══════════════════
   HELPERS
═══════════════════ */
function setText(id, val) {
  const el = document.getElementById(id);
  if (el) el.textContent = val;
}

function escHtml(str) {
  return String(str).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

function formatDate(iso) {
  if (!iso) return '–';
  return new Date(iso).toLocaleDateString('en', { day:'numeric', month:'short', year:'numeric' });
}

function formatHours(h) {
  if (h < 1)   return Math.round(h * 60) + ' min';
  if (h < 24)  return h.toFixed(1) + ' hrs';
  return (h / 24).toFixed(1) + ' days';
}

function priorityIcon(p) {
  return { critical:'🔴', high:'🟠', medium:'🟡', low:'🟢' }[p] || '';
}
function statusIcon(s) {
  return { pending:'⏳', in_progress:'🔄', completed:'✅', cancelled:'❌' }[s] || '';
}
