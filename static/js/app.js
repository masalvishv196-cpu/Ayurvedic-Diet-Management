const API = '';

function getToken() { return localStorage.getItem('adm_token'); }
function setToken(t) { localStorage.setItem('adm_token', t); }
function setUser(u) { localStorage.setItem('adm_user', JSON.stringify(u)); }
function getUser() {
  try { return JSON.parse(localStorage.getItem('adm_user') || 'null'); } catch { return null; }
}

function currentRole() {
  const u = getUser();
  return u ? u.role : null;
}
function isAdmin() { return currentRole() === 'admin'; }

async function api(path, method = 'GET', body = null) {
  const opts = { method, headers: { 'Content-Type': 'application/json' } };
  const token = getToken();
  if (token) opts.headers['Authorization'] = `Bearer ${token}`;
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch(API + path, opts);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || res.statusText);
  return data;
}

function homeForRole() {
  return isAdmin() ? '/admin' : '/dashboard';
}

// Base auth check shared by every logged-in page: verifies a token exists,
// reveals the sidebar, and applies role-based nav visibility.
function requireAuth() {
  if (!getToken()) { location.href = '/'; return; }
  const nav = document.getElementById('sidebar-nav');
  if (nav) nav.style.display = 'block';
  const user = getUser();
  const nameEl = document.getElementById('user-name');
  if (nameEl && user) nameEl.textContent = user.full_name;
  applyRoleNav();
  highlightNav();
}

// Use on pages that belong exclusively to the Admin module.
// Regular users get bounced to their own dashboard.
function requireAdmin() {
  requireAuth();
  if (!getToken()) return;
  if (!isAdmin()) location.href = '/dashboard';
}

// Use on pages that belong exclusively to the User (wellness) module.
// Admin accounts get bounced to the Admin panel instead.
function requireUserOnly() {
  requireAuth();
  if (!getToken()) return;
  if (isAdmin()) location.href = '/admin';
}

// Shows/hides sidebar links tagged data-role="admin-only" / data-role="user-only".
function applyRoleNav() {
  const admin = isAdmin();
  document.querySelectorAll('[data-role="admin-only"]').forEach(el => { el.style.display = admin ? '' : 'none'; });
  document.querySelectorAll('[data-role="user-only"]').forEach(el => { el.style.display = admin ? 'none' : ''; });
}

function logout() {
  localStorage.removeItem('adm_token');
  localStorage.removeItem('adm_user');
  location.href = '/';
}

function highlightNav() {
  const path = location.pathname;
  document.querySelectorAll('.sidebar .nav-link').forEach(a => {
    a.classList.toggle('active', a.getAttribute('href') === path);
  });
}

function showAlert(elId, msg, type = 'danger') {
  const el = document.getElementById(elId);
  if (el) el.innerHTML = `<div class="alert alert-${type} alert-dismissible fade show">${msg}<button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>`;
}

function doshaBadge(dosha) {
  const cls = { Vata: 'dosha-vata', Pitta: 'dosha-pitta', Kapha: 'dosha-kapha' };
  return `<span class="dosha-badge ${cls[dosha] || ''}">${dosha || '—'}</span>`;
}

function renderStats(containerId, cards) {
  const el = document.getElementById(containerId);
  if (!el) return;
  el.innerHTML = cards.map(c => `
    <div class="col-md-3 col-6 mb-3">
      <div class="stat-card card-ayur">
        <div class="stat-value">${c.value}</div>
        <div class="stat-label"><i class="bi bi-${c.icon}"></i> ${c.label}</div>
      </div>
    </div>`).join('');
}

function renderLineChart(canvasId, labels, values, label, color = '#2d6a4f') {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  new Chart(ctx, {
    type: 'line',
    data: { labels, datasets: [{ label, data: values, borderColor: color, backgroundColor: color + '22', fill: true, tension: 0.4 }] },
    options: { responsive: true, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true } } },
  });
}

function renderDoughnut(canvasId, labels, values) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{ data: values, backgroundColor: ['#3b82f6', '#ef4444', '#10b981'], borderWidth: 0 }],
    },
    options: { responsive: true, cutout: '65%' },
  });
}

async function downloadAuthFile(url) {
  const res = await fetch(url, { headers: { Authorization: `Bearer ${getToken()}` } });
  if (!res.ok) throw new Error('Download failed');
  const blob = await res.blob();
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'health_report.pdf';
  a.click();
}

if (location.pathname === '/' && getToken()) location.href = homeForRole();