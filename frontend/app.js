/* ============================================================
   Smart BioSample AI — Sprint 1 · app.js
   ============================================================ */

const API_BASE = 'http://localhost:8000';

// ── File input & drag-drop ──────────────────────────────────

const fileInput  = document.getElementById('fileInput');
const selectedEl = document.getElementById('selectedFile');
const dropZone   = document.getElementById('dropZone');

fileInput.addEventListener('change', () => {
  if (fileInput.files.length) {
    selectedEl.textContent = fileInput.files[0].name;
    selectedEl.style.display = 'block';
  }
});

dropZone.addEventListener('dragover', e => {
  e.preventDefault();
  dropZone.classList.add('drag-over');
});

dropZone.addEventListener('dragleave', () => {
  dropZone.classList.remove('drag-over');
});

dropZone.addEventListener('drop', e => {
  e.preventDefault();
  dropZone.classList.remove('drag-over');
  if (e.dataTransfer.files.length) {
    const dt = new DataTransfer();
    dt.items.add(e.dataTransfer.files[0]);
    fileInput.files = dt.files;
    selectedEl.textContent = e.dataTransfer.files[0].name;
    selectedEl.style.display = 'block';
  }
});

// ── Log helpers ─────────────────────────────────────────────

function clearLog() {
  document.getElementById('uploadResult').innerHTML = '';
}

function log(msg, type = '') {
  const el = document.getElementById('uploadResult');
  const line = document.createElement('span');
  line.className = `log-line ${type}`.trim();
  line.textContent = msg;
  el.appendChild(line);
  el.appendChild(document.createTextNode('\n'));
  el.scrollTop = el.scrollHeight;
}

// ── Upload ───────────────────────────────────────────────────

async function uploadFile() {
  if (!fileInput.files.length) {
    clearLog();
    log('// no file selected', 'warn');
    return;
  }

  const file    = fileInput.files[0];
  const isImage = /\.(png|jpg|jpeg|gif|tiff)$/i.test(file.name);

  clearLog();
  log(`// uploading: ${file.name}`, 'info');
  if (isImage) log('// OCR mode — scanning image form...', 'info');

  const formData = new FormData();
  formData.append('file', file);

  try {
    const response = await fetch(`${API_BASE}/upload/`, {
      method: 'POST',
      body: formData,
    });
    const data = await response.json();
    log(`// status: ${response.status} ${response.ok ? 'OK' : 'ERROR'}`, response.ok ? '' : 'err');
    log(JSON.stringify(data, null, 2));
    await loadSamples();
  } catch (e) {
    log(`// error: ${e.message}`, 'err');
    log('// backend not reachable — showing demo data', 'warn');
    loadDemoSamples();
  }
}

// ── Status update ─────────────────────────────────────────────

async function updateStatus(id, status) {
  const comment =
    status === 'rejected'
      ? (prompt('Rejection reason (optional):') || '')
      : '';

  try {
    await fetch(`${API_BASE}/samples/${id}/status`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status, comment }),
    });
    await loadSamples();
  } catch {
    updateDemoStatus(id, status, comment);
  }
}

// ── Demo data ─────────────────────────────────────────────────

let demoSamples = [
  {
    id: 1,
    sample_code: 'BS-2024-001',
    sample_type: 'Serum',
    source: 'Patient A',
    collection_date: '2024-01-14',
    value: '7.4',
    unit: 'pH',
    status: 'pending',
    validation_errors: ['Missing batch ID'],
    rejection_comment: null,
  },
  {
    id: 2,
    sample_code: 'BS-2024-002',
    sample_type: 'Plasma',
    source: 'Patient B',
    collection_date: '2024-01-15',
    value: '98.6',
    unit: 'F',
    status: 'approved',
    validation_errors: [],
    rejection_comment: null,
  },
  {
    id: 3,
    sample_code: 'BS-2024-003',
    sample_type: 'Urine',
    source: 'Patient C',
    collection_date: null,
    value: null,
    unit: null,
    status: 'rejected',
    validation_errors: ['Missing date', 'No value'],
    rejection_comment: 'Incomplete submission',
  },
];

function updateDemoStatus(id, status, comment) {
  const s = demoSamples.find(x => x.id === id);
  if (s) {
    s.status = status;
    if (comment) s.rejection_comment = comment;
  }
  renderSamples(demoSamples);
}

function loadDemoSamples() {
  renderSamples(demoSamples);
}

// ── Load samples from API ─────────────────────────────────────

async function loadSamples() {
  try {
    const response = await fetch(`${API_BASE}/samples/`);
    const samples  = await response.json();
    renderSamples(samples);
  } catch {
    renderSamples(demoSamples);
  }
}

// ── Render ────────────────────────────────────────────────────

function renderSamples(samples) {
  // Update metric counters
  document.getElementById('m-total').textContent    = samples.length;
  document.getElementById('m-pending').textContent  = samples.filter(s => s.status === 'pending').length;
  document.getElementById('m-approved').textContent = samples.filter(s => s.status === 'approved').length;
  document.getElementById('m-rejected').textContent = samples.filter(s => s.status === 'rejected').length;

  const container = document.getElementById('samples');

  if (!samples.length) {
    container.innerHTML = `
      <div class="no-samples">
        <div class="no-samples-icon">
          <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
            <rect x="3" y="3" width="12" height="12" rx="2" stroke="#4a6785" stroke-width="1.2"/>
            <path d="M6 9h6M6 12h4" stroke="#4a6785" stroke-width="1.2" stroke-linecap="round"/>
          </svg>
        </div>
        No samples imported yet
      </div>`;
    return;
  }

  container.innerHTML = samples.map(s => {
    const hasErrors = s.validation_errors && s.validation_errors.length > 0;

    const validationIcon = hasErrors
      ? `<svg width="12" height="12" viewBox="0 0 12 12" fill="none" style="flex-shrink:0;margin-top:1px">
           <circle cx="6" cy="6" r="5" stroke="#EF9F27" stroke-width="1.2"/>
           <path d="M6 3.5v3M6 8h.01" stroke="#EF9F27" stroke-width="1.2" stroke-linecap="round"/>
         </svg>`
      : `<svg width="12" height="12" viewBox="0 0 12 12" fill="none" style="flex-shrink:0;margin-top:1px">
           <circle cx="6" cy="6" r="5" stroke="#5DCAA5" stroke-width="1.2"/>
           <path d="M4 6l1.5 1.5L8 4" stroke="#5DCAA5" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>
         </svg>`;

    const commentRow = s.rejection_comment
      ? `<div style="grid-column: span 2">
           <div class="sample-field-label">Note</div>
           <div class="sample-field-val" style="color:var(--text-hint)">${s.rejection_comment}</div>
         </div>`
      : '';

    return `
    <article class="sample-card ${s.status}">
      <div class="sample-top">
        <span class="sample-code">${s.sample_code}</span>
        <span class="status-pill ${s.status}">${s.status}</span>
      </div>

      <div class="sample-grid">
        <div>
          <div class="sample-field-label">Type</div>
          <div class="sample-field-val">${s.sample_type}</div>
        </div>
        <div>
          <div class="sample-field-label">Source</div>
          <div class="sample-field-val">${s.source}</div>
        </div>
        <div>
          <div class="sample-field-label">Date</div>
          <div class="sample-field-val">${s.collection_date ?? '—'}</div>
        </div>
        <div>
          <div class="sample-field-label">Value</div>
          <div class="sample-field-val">${s.value != null ? `${s.value} ${s.unit ?? ''}` : '—'}</div>
        </div>
        ${commentRow}
      </div>

      <div class="validation-row ${hasErrors ? 'warn' : 'ok'}">
        ${validationIcon}
        ${hasErrors ? s.validation_errors.join(' · ') : 'All validation checks passed'}
      </div>

      <div class="actions-row">
  <button class="action-btn approve" onclick="updateStatus(${s.id}, 'approved')">
    <svg width="12" height="12" viewBox="0 0 12 12" fill="none">
      <path d="M2.5 6l2.5 2.5 4.5-4.5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    Approve
  </button>

  <button class="action-btn reject" onclick="updateStatus(${s.id}, 'rejected')">
    <svg width="12" height="12" viewBox="0 0 12 12" fill="none">
      <path d="M3.5 3.5l5 5M8.5 3.5l-5 5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>
    </svg>
    Reject
  </button>

  <button class="action-btn delete" onclick="deleteSample(${s.id})">
    <svg width="12" height="12" viewBox="0 0 12 12" fill="none">
      <path d="M3 4h6M4.5 4V3h3v1M4 4.5v4M6 4.5v4M8 4.5v4M3.5 4h5l-.4 5.5a1 1 0 0 1-1 .9H4.9a1 1 0 0 1-1-.9L3.5 4Z"
            stroke="currentColor" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    Delete
  </button>
</div>
    </article>`;
  }).join('');
}
async function deleteSample(id) {
  const confirmed = confirm(`Are you sure you want to delete sample #${id}?`);

  if (!confirmed) return;

  try {
    const response = await fetch(`${API_BASE}/samples/${id}`, {
      method: 'DELETE',
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || 'Delete failed');
    }

    await loadSamples();
  } catch (e) {
    alert(`Delete error: ${e.message}`);

    // demo fallback if backend is unreachable
    demoSamples = demoSamples.filter(s => s.id !== id);
    renderSamples(demoSamples);
  }
}
// ── Init ───────────────────────────────────────────────────────

document.getElementById('uploadBtn').addEventListener('click', uploadFile);
document.getElementById('refreshBtn').addEventListener('click', loadSamples);

loadSamples();