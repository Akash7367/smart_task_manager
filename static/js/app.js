/* ═══════════════════════════════════════
   app.js  —  Global utilities & WebSocket
   ═══════════════════════════════════════ */

let socket = null;
let notifCount = 0;
let notifItems = [];

/* ── WebSocket Init ─────────────────── */
function initWebSocket(userId) {
  socket = io({ transports: ['websocket', 'polling'] });

  socket.on('connect', () => {
    socket.emit('join', { user_id: userId });
    setWsStatus('online', 'Live');
  });

  socket.on('disconnect', () => setWsStatus('offline', 'Offline'));
  socket.on('connect_error', () => setWsStatus('offline', 'Error'));

  socket.on('connected', (data) => {
    console.log('[WS] Connected:', data.message);
  });

  socket.on('task_update', (data) => {
    handleTaskUpdate(data);
  });

  socket.on('pong_server', () => console.log('[WS] Server alive'));
}

function setWsStatus(state, label) {
  const dot = document.getElementById('wsDot');
  const lbl = document.getElementById('wsLabel');
  if (!dot) return;
  dot.className = 'ws-dot ' + state;
  if (lbl) lbl.textContent = label;
}

function handleTaskUpdate(data) {
  const icons = { task_created: '✅', task_updated: '✏️', task_deleted: '🗑️' };
  const msgs  = {
    task_created: `New task created: "${data.task?.title}"`,
    task_updated: `Task updated: "${data.task?.title}"`,
    task_deleted: `Task deleted: "${data.task?.title}"`
  };
  const toastTypes = { task_created: 'success', task_updated: 'info', task_deleted: 'warn' };

  addNotification(icons[data.event] + ' ' + (msgs[data.event] || 'Task changed'));
  showToast(msgs[data.event] || 'Task changed', toastTypes[data.event] || 'info');

  // Refresh task list & analytics if on dashboard
  if (typeof loadTasks === 'function')     loadTasks(false);
  if (typeof loadAnalytics === 'function') loadAnalytics();
}

/* ── Notifications ──────────────────── */
function addNotification(msg) {
  notifCount++;
  notifItems.unshift({ msg, time: new Date() });

  const badge = document.getElementById('notifBadge');
  const list  = document.getElementById('notifList');
  if (badge) { badge.textContent = notifCount; badge.classList.remove('hidden'); }
  if (list) {
    const empty = list.querySelector('.notif-empty');
    if (empty) empty.remove();
    const li = document.createElement('li');
    li.className = 'notif-item-new';
    li.textContent = msg;
    list.prepend(li);
  }
}

function clearNotifications() {
  notifCount = 0;
  notifItems = [];
  const badge = document.getElementById('notifBadge');
  const list  = document.getElementById('notifList');
  if (badge) { badge.textContent = '0'; badge.classList.add('hidden'); }
  if (list)  { list.innerHTML = '<li class="notif-empty">No new notifications</li>'; }
}

/* ── Toast ──────────────────────────── */
function showToast(msg, type = 'info', duration = 3500) {
  const container = document.getElementById('toastContainer');
  if (!container) return;
  const icons = { success: 'fa-check-circle', error: 'fa-times-circle', info: 'fa-info-circle', warn: 'fa-exclamation-triangle' };
  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.innerHTML = `<i class="fas ${icons[type] || icons.info}"></i> ${msg}`;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(20px)';
    toast.style.transition = 'opacity .3s, transform .3s';
    setTimeout(() => toast.remove(), 300);
  }, duration);
}

/* ── Modal helpers ──────────────────── */
function openModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.add('open');
}
function closeModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.remove('open');
}
function closeModalOnOverlay(e, id) {
  if (e.target === document.getElementById(id)) closeModal(id);
}

/* ── Button loading state ───────────── */
function setButtonLoading(btn, loading) {
  const text   = btn.querySelector('.btn-text');
  const loader = btn.querySelector('.btn-loader');
  btn.disabled = loading;
  if (text)   text.classList.toggle('hidden', loading);
  if (loader) loader.classList.toggle('hidden', !loading);
}

/* ── Password toggle ────────────────── */
function togglePassword(fieldId) {
  const input = document.getElementById(fieldId);
  const icon  = document.getElementById(fieldId + '-eye');
  if (!input) return;
  if (input.type === 'password') {
    input.type = 'text';
    if (icon) { icon.classList.remove('fa-eye'); icon.classList.add('fa-eye-slash'); }
  } else {
    input.type = 'password';
    if (icon) { icon.classList.remove('fa-eye-slash'); icon.classList.add('fa-eye'); }
  }
}

/* ── Auto-dismiss flash messages ────── */
document.addEventListener('DOMContentLoaded', () => {
  setTimeout(() => {
    document.querySelectorAll('.flash').forEach(f => {
      f.style.opacity = '0';
      f.style.transition = 'opacity .5s';
      setTimeout(() => f.remove(), 500);
    });
  }, 5000);
});
