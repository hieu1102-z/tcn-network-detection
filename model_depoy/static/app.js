'use strict';

const $ = (id) => document.getElementById(id);
const format = new Intl.NumberFormat('vi-VN');
const state = { catalog: null, file: null, busy: false, jobId: null, page: 1, pageSize: 25, total: 0, pageRequest: 0, csvFilters: emptyFilters(), filterLabelKeys: {}, modelName: '', datasetName: '', environment: null, checkingEnvironment: false, interfaces: [], environmentTimer: null, live: { id: null, active: false, cursor: 0, rows: [], total: 0, filters: emptyFilters(), timer: null, polling: false } };

function emptyFilters() {
  return { source_ip: '', destination_ip: '', predicted_label: '' };
}

function populateFilterLabels(mode, datasetId) {
  const dataset = state.catalog?.datasets.find((item) => item.id === datasetId);
  if (!dataset) return;
  const labels = dataset.labels || [];
  const key = JSON.stringify([datasetId, labels]);
  if (state.filterLabelKeys[mode] === key) return;
  const select = $(`${mode}-filter-label`);
  select.replaceChildren();
  select.add(new Option('Tất cả', ''));
  for (const label of labels) select.add(new Option(label, label));
  select.value = '';
  state.filterLabelKeys[mode] = key;
}

function resetResultFilters(mode, datasetId) {
  $(`${mode}-filter-source`).value = '';
  $(`${mode}-filter-destination`).value = '';
  populateFilterLabels(mode, datasetId);
  $(`${mode}-filter-label`).value = '';
  if (mode === 'csv') {
    state.csvFilters = emptyFilters();
    state.page = 1;
    state.pageRequest += 1;
  } else state.live.filters = emptyFilters();
}

async function applyResultFilters(mode, clear = false) {
  if (clear) {
    $(`${mode}-filter-source`).value = '';
    $(`${mode}-filter-destination`).value = '';
    $(`${mode}-filter-label`).value = '';
  }
  const source = $(`${mode}-filter-source`);
  const destination = $(`${mode}-filter-destination`);
  source.value = source.value.trim();
  destination.value = destination.value.trim();
  const filters = { source_ip: source.value, destination_ip: destination.value,
    predicted_label: $(`${mode}-filter-label`).value };
  if (mode === 'live') {
    state.live.filters = filters;
    renderLiveRows([]);
  } else {
    state.csvFilters = filters;
    state.page = 1;
    error('');
    try { await loadPage(); } catch (cause) { error(cause.message); }
  }
}

function matchesFilters(row, filters) {
  return (!filters.source_ip || (row.source_ip ?? row['Source IP']) === filters.source_ip)
    && (!filters.destination_ip || (row.destination_ip ?? row['Destination IP']) === filters.destination_ip)
    && (!filters.predicted_label || row.predicted_label === filters.predicted_label);
}

function emptyResultRow(body, columns) {
  const tr = document.createElement('tr');
  const td = document.createElement('td');
  td.colSpan = columns;
  td.className = 'empty-results';
  td.textContent = 'Không có flow phù hợp với bộ lọc';
  tr.append(td);
  body.append(tr);
}

function error(message) {
  $('global-error').textContent = message;
  $('global-error').hidden = !message;
}

async function api(url, options) {
  const response = await fetch(url, { cache: 'no-store', ...options });
  let data;
  try { data = await response.json(); } catch (_) { throw new Error('Máy chủ trả về phản hồi không hợp lệ.'); }
  if (!response.ok) throw new Error(data.error || data.message || `Yêu cầu thất bại (${response.status}).`);
  return data;
}

function currentDataset() {
  return state.catalog?.datasets.find((item) => item.id === $('dataset').value);
}

function updateRunButton() {
  $('run-button').disabled = state.busy || state.live.active || !state.environment?.model?.ready || !state.file || !currentDataset() || !$('model').value;
}

function setBusy(busy) {
  state.busy = busy;
  $('dataset').disabled = busy || state.live.active || !state.catalog;
  $('model').disabled = busy || state.live.active || !state.catalog;
  $('csv-file').disabled = busy || state.live.active;
  $('use-sample').disabled = busy || state.live.active || !state.catalog;
  $('dropzone').classList.toggle('busy', busy || state.live.active);
  $('run-button').textContent = busy ? 'Đang phân tích…' : '▶  Bắt đầu phân tích';
  updateRunButton();
  updateLiveControls();
}

function chooseFile(file) {
  if (state.busy || state.live.active || !file) return;
  error('');
  if (!file.name.toLowerCase().endsWith('.csv')) {
    error('Vui lòng chọn file có phần mở rộng .csv.');
    return;
  }
  const maximum = state.catalog?.limits?.max_bytes || 104857600;
  if (!file.size || file.size > maximum) {
    error(!file.size ? 'File CSV đang trống. Vui lòng chọn file có dữ liệu.' : `File vượt giới hạn ${format.format(Math.round(maximum / 1048576))} MB.`);
    return;
  }
  state.file = file;
  $('file-label').textContent = file.name;
  const sizeLabel = file.size < 1048576 ? `${(file.size / 1024).toLocaleString('vi-VN', { maximumFractionDigits: 1 })} KiB` : `${(file.size / 1048576).toLocaleString('vi-VN', { maximumFractionDigits: 2 })} MiB`;
  $('file-detail').textContent = `${sizeLabel} · Bấm để chọn file khác`;
  $('dropzone').classList.add('selected');
  updateRunButton();
}

function tags(id, items) {
  $(id).replaceChildren();
  for (const value of items || []) {
    const span = document.createElement('span');
    span.textContent = typeof value === 'string' ? value : value.name || String(value);
    $(id).append(span);
  }
}

function updateModel() {
  const model = currentDataset()?.models.find((item) => item.id === $('model').value);
  const id = model?.id || '';
  $('model-description').textContent = id.includes('A2') ? 'Attention pooling + last state · Weighted CE' : id.includes('A1') ? 'Last state · Weighted CE' : 'Last state · Cross-entropy';
  const metric = Number(model?.validation_macro_f1);
  $('validation-score').textContent = model?.validation_macro_f1 != null && Number.isFinite(metric) ? `Validation Macro-F1: ${(metric * 100).toFixed(2)}%` : '';
  updateRunButton();
}

function updateDataset() {
  const dataset = currentDataset();
  $('model').replaceChildren();
  for (const model of dataset?.models || []) {
    $('model').add(new Option(model.name || model.id, model.id));
  }
  const attention = dataset?.models.find((model) => model.id.startsWith('A2'));
  if (attention) $('model').value = attention.id;
  tags('feature-list', dataset?.features);
  tags('metadata-list', dataset?.metadata_columns);
  $('timestamp-hint').textContent = dataset?.timestamp_hint || '';
  $('timestamp-hint').hidden = !dataset?.timestamp_hint;
  $('sample-link').href = `/api/sample?dataset=${encodeURIComponent(dataset?.id || '')}`;
  updateModel();
}

function progress(value, stage) {
  const percent = Math.max(0, Math.min(100, Number(value) || 0));
  $('progress-section').hidden = false;
  $('progress-value').textContent = `${Math.round(percent)}%`;
  $('progress-fill').style.width = `${percent}%`;
  $('progressbar').setAttribute('aria-valuenow', String(percent));
  $('progress-stage').textContent = stage || 'Đang xử lý…';
}

async function run() {
  if (state.busy || state.live.active || !state.environment?.model?.ready || !state.file) return;
  error('');
  const datasetId = $('dataset').value;
  const modelId = $('model').value;
  state.datasetName = currentDataset().name || datasetId;
  state.modelName = $('model').selectedOptions[0]?.textContent || modelId;
  state.jobId = null;
  resetResultFilters('csv', datasetId);
  $('results').hidden = true;
  $('empty-state').hidden = true;
  $('progress-title').textContent = 'Đang xử lý dữ liệu';
  progress(0, 'Đang gửi file CSV đến máy chủ local…');
  setBusy(true);
  try {
    const result = await api(`/api/jobs?dataset=${encodeURIComponent(datasetId)}&model=${encodeURIComponent(modelId)}`, {
      method: 'POST', headers: { 'Content-Type': 'application/octet-stream', 'X-Filename': encodeURIComponent(state.file.name) }, body: state.file
    });
    state.jobId = result.id;
    while (true) {
      const job = await api(`/api/jobs/${encodeURIComponent(state.jobId)}`);
      progress(job.progress, job.stage);
      if (job.status === 'failed') throw new Error(job.error || 'Không thể phân tích CSV.');
      if (job.status === 'completed') {
        renderSummary(job.summary || {});
        state.page = 1;
        await loadPage();
        progress(100, 'Đã hoàn tất tiền xử lý và dự đoán.');
        $('progress-title').textContent = 'Phân tích hoàn tất';
        $('results').hidden = false;
        break;
      }
      await new Promise((resolve) => setTimeout(resolve, 700));
    }
  } catch (cause) {
    error(cause.message || String(cause));
    $('progress-title').textContent = 'Phân tích chưa hoàn tất';
    $('progress-stage').textContent = 'Kiểm tra thông báo lỗi, điều chỉnh file và thử lại.';
    $('empty-state').hidden = false;
  } finally {
    setBusy(false);
  }
}

function renderSummary(summary) {
  const total = Number(summary.processed_rows) || 0;
  const attack = Number(summary.attack_rows) || 0;
  const benign = Number(summary.benign_rows) || 0;
  $('stat-total').textContent = format.format(total);
  $('stat-input').textContent = `${format.format(summary.input_rows || 0)} dòng đầu vào · ${format.format(summary.rejected_rows || 0)} bị loại`;
  $('stat-attack').textContent = format.format(attack);
  $('stat-benign').textContent = format.format(benign);
  $('stat-attack-share').textContent = `${total ? (attack / total * 100).toFixed(1) : '0'}% flow đã phân tích`;
  $('stat-benign-share').textContent = `${total ? (benign / total * 100).toFixed(1) : '0'}% flow đã phân tích`;
  $('stat-time').textContent = `${Number(summary.processing_seconds || 0).toFixed(2)} s`;
  $('result-context').textContent = `Phiên ${state.jobId} · ${state.file.name} · ${state.datasetName} · ${state.modelName}`;
  $('download-link').href = `/api/jobs/${encodeURIComponent(state.jobId)}/download`;
  $('rejected-link').href = `/api/jobs/${encodeURIComponent(state.jobId)}/rejected`;
  $('rejected-link').hidden = !Number(summary.rejected_rows);
  const warnings = summary.warnings || [];
  $('result-warnings').hidden = !warnings.length;
  $('result-warnings').textContent = warnings.join('\n');
  const distribution = Object.entries(summary.distribution || {}).sort((left, right) => Number(right[1]) - Number(left[1]));
  $('distribution').replaceChildren();
  for (const [label, count] of distribution) {
    const row = document.createElement('div'); row.className = 'distribution-row';
    const header = document.createElement('div'); header.className = 'distribution-label';
    const name = document.createElement('span'); name.textContent = label;
    const value = document.createElement('span'); value.textContent = `${format.format(count)} · ${total ? (count / total * 100).toFixed(1) : '0'}%`;
    header.append(name, value);
    const track = document.createElement('div'); track.className = 'distribution-track';
    const bar = document.createElement('div'); bar.className = `distribution-bar${label.toUpperCase() === 'BENIGN' ? ' benign' : ''}`;
    bar.style.width = `${total ? count / total * 100 : 0}%`;
    track.append(bar); row.append(header, track); $('distribution').append(row);
  }
  const metrics = summary.metrics;
  $('evaluation').hidden = !metrics || !metrics.labeled_rows;
  if (metrics && metrics.labeled_rows) {
    $('accuracy').textContent = `${(Number(metrics.accuracy) * 100).toFixed(2)}%`;
    $('macro-f1').textContent = Number(metrics.macro_f1).toFixed(4);
    $('evaluation-note').textContent = `${format.format(metrics.labeled_rows)} flow có nhãn hợp lệ. ${format.format(metrics.unknown_label_rows || 0)} nhãn ngoài mapping không được tính.`;
  }
  renderConfusion(metrics);
}

function renderConfusion(metrics) {
  const matrix = metrics?.confusion_matrix;
  const labels = matrix?.labels || metrics?.labels || metrics?.class_labels || [];
  const counts = Array.isArray(matrix) ? matrix : matrix?.counts || [];
  const show = Boolean(metrics?.labeled_rows && labels.length && counts.length === labels.length);
  $('confusion-section').hidden = !show;
  $('confusion-matrix').replaceChildren();
  if (!show) return;
  const table = document.createElement('table');
  const thead = document.createElement('thead');
  const header = document.createElement('tr');
  const corner = document.createElement('th'); corner.textContent = 'Thực tế / Dự đoán'; header.append(corner);
  for (const label of labels) { const th = document.createElement('th'); th.textContent = label; th.scope = 'col'; header.append(th); }
  thead.append(header);
  const tbody = document.createElement('tbody');
  const max = Math.max(1, ...counts.flat().map(Number));
  counts.forEach((values, rowIndex) => {
    const tr = document.createElement('tr');
    const th = document.createElement('th'); th.textContent = labels[rowIndex]; th.scope = 'row'; tr.append(th);
    values.forEach((value, columnIndex) => {
      const td = document.createElement('td'); td.textContent = format.format(value);
      td.style.background = `rgba(8, 125, 121, ${Number(value) / max * 0.22})`;
      if (rowIndex === columnIndex) td.className = 'matrix-diagonal';
      tr.append(td);
    });
    tbody.append(tr);
  });
  table.append(thead, tbody); $('confusion-matrix').append(table);
}

async function useSample() {
  if (state.busy || state.live.active || !currentDataset()) return;
  error('');
  setBusy(true);
  try {
    const dataset = currentDataset().id;
    const response = await fetch(`/api/sample?dataset=${encodeURIComponent(dataset)}`, { cache: 'no-store' });
    if (!response.ok) {
      const body = await response.json().catch(() => ({}));
      throw new Error(body.error || 'Không thể tải CSV mẫu.');
    }
    const blob = await response.blob();
    setBusy(false);
    chooseFile(new File([blob], `${dataset}_sample.csv`, { type: 'text/csv' }));
  } catch (cause) { error(cause.message); }
  finally { setBusy(false); }
}

async function loadPage(page = state.page) {
  if (!state.jobId) return;
  const jobId = state.jobId;
  const request = ++state.pageRequest;
  const query = new URLSearchParams({ page: String(page), page_size: String(state.pageSize) });
  for (const [key, value] of Object.entries(state.csvFilters)) if (value) query.set(key, value);
  $('previous-page').disabled = true;
  $('next-page').disabled = true;
  let data;
  try {
    data = await api(`/api/jobs/${encodeURIComponent(jobId)}/results?${query}`);
  } catch (cause) {
    if (request !== state.pageRequest || jobId !== state.jobId) return;
    $('previous-page').disabled = state.page <= 1;
    $('next-page').disabled = state.page >= Math.max(1, Math.ceil(state.total / state.pageSize));
    throw cause;
  }
  if (request !== state.pageRequest || jobId !== state.jobId) return;
  state.page = page;
  state.total = Number(data.total) || 0;
  const rows = data.rows || [];
  $('results-body').replaceChildren();
  for (const row of rows) {
    const tr = document.createElement('tr');
    const values = [row.source_row, row.source_ip, row.destination_ip, row.event_time, row.predicted_label, row.score == null ? '—' : Number(row.score).toFixed(4), row.valid_length == null ? '—' : `${row.valid_length}/16`, row.actual_label];
    values.forEach((value, index) => {
      const td = document.createElement('td');
      if (index === 4) {
        const pill = document.createElement('span');
        pill.className = `label-pill${String(value).toUpperCase() === 'BENIGN' ? ' benign' : ''}`;
        pill.textContent = String(value ?? '—'); td.append(pill);
      } else td.textContent = value == null || value === '' ? '—' : String(value);
      tr.append(td);
    });
    $('results-body').append(tr);
  }
  if (!rows.length) emptyResultRow($('results-body'), 8);
  const pages = Math.max(1, Math.ceil(state.total / state.pageSize));
  $('table-count').textContent = `${format.format(state.total)} flow khớp / ${format.format(data.unfiltered_total ?? state.total)} flow`;
  $('page-description').textContent = state.total ? `${format.format((state.page - 1) * state.pageSize + 1)}–${format.format((state.page - 1) * state.pageSize + rows.length)} / ${format.format(state.total)} flow khớp` : 'Không có flow phù hợp với bộ lọc';
  $('page-number').textContent = `${state.page} / ${pages}`;
  $('previous-page').disabled = state.page <= 1;
  $('next-page').disabled = state.page >= pages;
}

async function turnPage(change) {
  try { await loadPage(state.page + change); } catch (cause) { error(cause.message); }
}

for (const mode of ['csv', 'live']) {
  $(`${mode}-filters`).addEventListener('submit', (event) => {
    event.preventDefault();
    applyResultFilters(mode);
  });
  $(`${mode}-clear-filters`).addEventListener('click', () => applyResultFilters(mode, true));
}

$('csv-file').addEventListener('change', (event) => chooseFile(event.target.files[0]));
for (const type of ['dragenter', 'dragover']) $('dropzone').addEventListener(type, (event) => { event.preventDefault(); if (!state.busy && !state.live.active) $('dropzone').classList.add('dragging'); });
for (const type of ['dragleave', 'drop']) $('dropzone').addEventListener(type, (event) => { event.preventDefault(); $('dropzone').classList.remove('dragging'); });
$('dropzone').addEventListener('drop', (event) => chooseFile(event.dataTransfer.files[0]));
$('dataset').addEventListener('change', updateDataset);
$('model').addEventListener('change', updateModel);
$('run-button').addEventListener('click', run);
$('use-sample').addEventListener('click', useSample);
$('previous-page').addEventListener('click', () => turnPage(-1));
$('next-page').addEventListener('click', () => turnPage(1));

async function initialize() {
  refreshEnvironment();
  try {
    const catalog = await api('/api/models');
    if (!catalog.datasets?.length) throw new Error('Không tìm thấy bundle model hợp lệ. Kiểm tra thông báo của máy chủ.');
    state.catalog = catalog;
    $('dataset').replaceChildren();
    for (const dataset of catalog.datasets) $('dataset').add(new Option(dataset.name || dataset.id, dataset.id));
    if (catalog.datasets.some((dataset) => dataset.id === 'cicids2017')) $('dataset').value = 'cicids2017';
    const limits = catalog.limits || {};
    $('file-hint').textContent = `CSV · tối đa ${format.format(Math.round((limits.max_bytes || 104857600) / 1048576))} MB / ${format.format(limits.max_rows || 200000)} dòng`;
    updateDataset();
    $('live-dataset').replaceChildren();
    for (const dataset of catalog.datasets) $('live-dataset').add(new Option(dataset.name || dataset.id, dataset.id));
    if (catalog.datasets.some((dataset) => dataset.id === 'cicids2017')) $('live-dataset').value = 'cicids2017';
    updateLiveDataset();
    if (state.live.snapshot) restoreLiveSelection(state.live.snapshot);
    setBusy(false);
  } catch (cause) { error(`Không thể khởi tạo ứng dụng. ${cause.message}`); }
}

function statusPill(id, text, variant) {
  $(id).textContent = text;
  $(id).className = `status-pill ${variant}`;
}

function renderEnvironment() {
  const env = state.environment;
  if (!env) return;
  const platform = env.platform || {};
  $('environment-platform').textContent = [platform.system, platform.machine, platform.python ? `Python ${platform.python}` : ''].filter(Boolean).join(' · ') || 'Máy hiện tại';
  const model = env.model || {};
  const capture = env.capture || {};
  const checking = model.status === 'checking';
  statusPill('model-status', model.ready ? 'Sẵn sàng dự đoán' : checking ? 'Đang kiểm tra' : 'Chưa sẵn sàng', model.ready ? 'ready' : checking ? 'pending' : 'blocked');
  $('model-reason').textContent = model.reason || (model.ready ? 'Thư viện và bundle model đã được kiểm tra.' : 'Không tự cài hoặc nâng cấp package.');
  statusPill('capture-status', capture.available ? 'Backend sẵn có' : 'Chưa khả dụng', capture.available ? 'ready' : 'blocked');
  $('capture-reason').textContent = [capture.backend, capture.reason || 'Chưa mở interface; đây chưa phải bằng chứng capture hoạt động.'].filter(Boolean).join(' · ');
  const detail = $('environment-details');
  detail.replaceChildren();
  const append = (label, value) => {
    const row = document.createElement('div'); row.className = 'environment-detail-row';
    const name = document.createElement('strong'); name.textContent = label;
    const text = document.createElement('span'); text.textContent = String(value ?? 'Chưa xác định');
    row.append(name, text); detail.append(row);
  };
  append('Thư mục đầu ra', env.writable === true ? 'Có quyền ghi' : env.writable === false ? 'Không có quyền ghi' : 'Chưa kiểm tra');
  append('Backend capture', capture.backend || 'Chưa xác định');
  append('Quyền capture', capture.permission || 'Chưa xác nhận bằng việc mở interface');
  for (const [name, info] of Object.entries(model.packages || {})) {
    const value = typeof info === 'object' && info !== null ? [info.version, info.error || info.reason || info.status].filter(Boolean).join(' · ') : info;
    append(name, value || 'Chưa xác định');
  }
  if (Array.isArray(env.warnings)) for (const [index, warning] of env.warnings.entries()) append(`Lưu ý ${index + 1}`, warning);
  updateRunButton();
  updateLiveControls();
}

async function refreshEnvironment(force = false) {
  if (state.checkingEnvironment) return;
  clearTimeout(state.environmentTimer);
  state.checkingEnvironment = true;
  $('refresh-environment').disabled = true;
  try {
    if (force) await api('/api/environment/check', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
    state.environment = await api('/api/environment');
    renderEnvironment();
    if (state.environment.active_live?.id) attachLive(state.environment.active_live);
    if (!state.live.active) await refreshInterfaces();
  } catch (cause) {
    state.environment = null;
    statusPill('model-status', 'Chưa xác định', 'blocked');
    statusPill('capture-status', 'Chưa xác định', 'blocked');
    $('model-reason').textContent = `Không đọc được trạng thái máy chủ: ${cause.message}`;
    $('capture-reason').textContent = 'Không mở capture khi chưa xác nhận điều kiện chạy.';
    updateRunButton();
    updateLiveControls();
  } finally {
    state.checkingEnvironment = false;
    $('refresh-environment').disabled = false;
    if (state.environment?.model?.status === 'checking') state.environmentTimer = setTimeout(refreshEnvironment, 1000);
  }
}

async function refreshInterfaces() {
  if (state.live.active) return;
  const previous = $('live-interface').value;
  $('refresh-interfaces').disabled = true;
  try {
    const data = await api('/api/interfaces');
    state.interfaces = data.interfaces || [];
    $('live-interface').replaceChildren(new Option('Chọn card mạng…', ''));
    for (const item of state.interfaces) {
      const addresses = item.ipv4 || [];
      const option = new Option(`${item.description || item.name || item.id}${addresses.length ? ` · ${addresses.join(', ')}` : ''}`, item.id);
      option.disabled = item.supported === false || Boolean(item.loopback) || !addresses.length;
      if (option.disabled) option.textContent += ` · ${item.reason || 'Ngoài phạm vi IPv4 Ethernet/Wi-Fi'}`;
      $('live-interface').add(option);
    }
    if (state.interfaces.some((item) => item.id === previous && item.supported !== false && !item.loopback && item.ipv4?.length)) $('live-interface').value = previous;
    if (data.capture && state.environment) {
      state.environment.capture = data.capture;
      renderEnvironment();
    }
    renderInterface();
  } catch (cause) {
    state.interfaces = [];
    $('live-interface').replaceChildren(new Option('Không đọc được card mạng', ''));
    $('interface-detail').textContent = cause.message;
  } finally {
    $('refresh-interfaces').disabled = state.live.active;
    updateLiveControls();
  }
}

function renderInterface() {
  const item = state.interfaces.find((candidate) => candidate.id === $('live-interface').value);
  $('interface-detail').textContent = item ? [item.description || item.name || item.id, `IPv4: ${(item.ipv4 || []).join(', ')}`].filter(Boolean).join(' · ') : state.interfaces.length ? 'Chọn card mạng bạn muốn quan sát; ứng dụng không tự chọn thay bạn.' : 'Chưa có interface phù hợp hoặc backend chưa khả dụng.';
  updateLiveControls();
}

function updateLiveDataset() {
  const dataset = state.catalog?.datasets.find((item) => item.id === $('live-dataset').value);
  $('live-model').replaceChildren();
  for (const model of dataset?.models || []) $('live-model').add(new Option(model.name || model.id, model.id));
  const attention = dataset?.models.find((model) => model.id.startsWith('A2'));
  if (attention) $('live-model').value = attention.id;
  updateLiveControls();
}

function updateLiveControls() {
  const env = state.environment;
  const reasons = [];
  if (!env?.model?.ready) reasons.push(env?.model?.reason || 'Model chưa sẵn sàng hoặc đang kiểm tra.');
  if (!env?.capture?.available) reasons.push(env?.capture?.reason || 'Backend capture chưa khả dụng.');
  else if (env.capture.permission !== 'not_restricted') reasons.push('Chưa xác nhận quyền capture. Ứng dụng không tự nâng quyền.');
  const expectedBackend = { Windows: 'npcap', Linux: 'libpcap' }[env?.platform?.system];
  if (!expectedBackend || !['amd64', 'x86_64'].includes((env?.platform?.machine || '').toLowerCase()) || env?.capture?.backend !== expectedBackend) reasons.push('Live cần Windows x64/Npcap hoặc Linux x86_64/libpcap.');
  if (!['cicids2017', 'cicddos2019'].includes($('live-dataset').value)) reasons.push('Hãy chọn CICIDS2017 hoặc CICDDoS2019 cho Live.');
  if (env?.writable !== true) reasons.push('Chưa xác nhận quyền ghi thư mục đầu ra.');
  if (!$('live-interface').value) reasons.push('Chưa chọn card mạng.');
  if (state.busy) reasons.push('Đang xử lý CSV. Hãy chờ lượt hiện tại kết thúc.');
  if (state.live.active) reasons.length = 0;
  $('live-gate').textContent = state.live.active ? 'Phiên đang hoạt động. Cấu hình đã khóa; bấm Dừng phiên để kết thúc và xử lý flow còn lại.' : reasons.length ? reasons.join('\n') : 'Sẵn sàng chạy Live predict. Quyền mở interface được kiểm tra khi bắt đầu.';
  $('live-gate').className = `notice ${reasons.length ? 'warning' : 'info'}`;
  $('live-start').disabled = Boolean(state.live.active || state.busy || reasons.length || !$('live-model').value);
  $('live-stop').disabled = !state.live.active || state.live.snapshot?.status === 'stopping';
  $('live-interface').disabled = state.live.active || state.busy || !state.interfaces.length;
  $('live-dataset').disabled = state.live.active || state.busy || !state.catalog;
  $('live-model').disabled = state.live.active || state.busy || !state.catalog;
  $('refresh-interfaces').disabled = state.live.active;
}

function showLiveError(message) {
  $('live-error').textContent = message;
  $('live-error').hidden = !message;
}

function restoreLiveSelection(snapshot) {
  if (state.catalog?.datasets.some((item) => item.id === snapshot.dataset)) {
    $('live-dataset').value = snapshot.dataset;
    updateLiveDataset();
    if ([...$('live-model').options].some((item) => item.value === snapshot.model)) $('live-model').value = snapshot.model;
  }
  if (snapshot.interface_id) {
    if (![...$('live-interface').options].some((item) => item.value === snapshot.interface_id)) $('live-interface').add(new Option(snapshot.interface || snapshot.interface_id, snapshot.interface_id));
    $('live-interface').value = snapshot.interface_id;
    $('interface-detail').textContent = `${snapshot.interface || snapshot.interface_id} · Interface của phiên hiện tại`;
  }
  const dataset = state.catalog?.datasets.find((item) => item.id === snapshot.dataset);
  const model = dataset?.models.find((item) => item.id === snapshot.model);
  $('live-context').textContent = ['Live predict', snapshot.id ? `Phiên ${snapshot.id}` : '', snapshot.interface || snapshot.interface_id, dataset?.name || snapshot.dataset, model?.name || snapshot.model, snapshot.feature_contract].filter(Boolean).join(' · ');
  populateFilterLabels('live', snapshot.dataset);
  updateLiveControls();
}

function attachLive(snapshot) {
  if (!snapshot.id) return;
  const changed = state.live.id !== snapshot.id;
  if (changed) {
    clearTimeout(state.live.timer);
    state.live.id = snapshot.id;
    state.live.cursor = Math.max(0, Number(snapshot.total || snapshot.prediction_count || 0) - 2000);
    state.live.rows = [];
    state.live.total = Number(snapshot.total || snapshot.prediction_count || 0);
    resetResultFilters('live', snapshot.dataset);
    $('live-results-body').replaceChildren();
  }
  state.live.snapshot = snapshot;
  $('live-session').hidden = false;
  renderLiveSnapshot(snapshot);
  restoreLiveSelection(snapshot);
  if (changed) pollLive();
}

async function startLive() {
  if ($('live-start').disabled) return;
  showLiveError('');
  state.live.active = true;
  state.live.id = null;
  state.live.cursor = 0;
  state.live.rows = [];
  state.live.total = 0;
  resetResultFilters('live', $('live-dataset').value);
  $('live-results-body').replaceChildren();
  $('live-session').hidden = true;
  $('live-download').hidden = true;
  $('live-flows-download').hidden = true;
  setBusy(state.busy);
  $('live-stop').disabled = true;
  try {
    const snapshot = await api('/api/live', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ mode: 'predict_experimental', dataset: $('live-dataset').value, model: $('live-model').value, interface_id: $('live-interface').value }) });
    if (!snapshot.id) throw new Error('Máy chủ không trả về mã phiên capture.');
    state.live.id = snapshot.id;
    $('live-context').textContent = `${$('live-interface').selectedOptions[0]?.textContent || ''} · ${$('live-dataset').selectedOptions[0]?.textContent || ''} · ${$('live-model').selectedOptions[0]?.textContent || ''}`;
    $('live-session').hidden = false;
    renderLiveSnapshot(snapshot);
    restoreLiveSelection(snapshot);
    await pollLive();
  } catch (cause) {
    state.live.active = false;
    showLiveError(cause.message || String(cause));
    setBusy(state.busy);
  }
}

async function stopLive() {
  if (!state.live.id || !state.live.active) return;
  $('live-stop').disabled = true;
  showLiveError('');
  try {
    const snapshot = await api(`/api/live/${encodeURIComponent(state.live.id)}/stop`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
    renderLiveSnapshot(snapshot);
    $('live-stop').disabled = true;
  } catch (cause) {
    showLiveError(`Chưa xác nhận dừng phiên: ${cause.message}. Hãy thử lại; phiên vẫn được theo dõi.`);
    $('live-stop').disabled = !state.live.active;
  }
}

function renderLiveSnapshot(snapshot) {
  state.live.snapshot = snapshot;
  const status = snapshot.status || 'running';
  const degraded = snapshot.session_quality === 'degraded';
  state.live.active = ['running', 'starting', 'queued', 'stopping'].includes(status);
  const statusNames = { running: 'Đang capture', starting: 'Đang mở capture', queued: 'Đang chuẩn bị', stopping: 'Đang dừng / flush', completed: 'Đã hoàn tất', incomplete: 'Dữ liệu không đầy đủ', failed: 'Không thể chạy', idle: 'Chưa hoạt động' };
  statusPill('live-session-status', degraded && status === 'running' ? 'Đang capture — có cảnh báo dữ liệu' : degraded && status === 'completed' ? 'Đã hoàn tất — có cảnh báo dữ liệu' : statusNames[status] || status, degraded ? 'pending' : status === 'completed' ? 'ready' : ['failed', 'incomplete'].includes(status) ? 'blocked' : 'pending');
  $('live-session-heading').textContent = status === 'completed' ? 'Phiên capture đã hoàn tất' : status === 'incomplete' ? 'Phiên đã dừng do lỗi vận hành' : status === 'failed' ? 'Phiên capture gặp lỗi' : degraded ? 'Đang capture — có cảnh báo dữ liệu' : 'Đang theo dõi lưu lượng';
  const counters = snapshot.counters || {};
  const pick = (...keys) => { for (const key of keys) if (counters[key] != null) return Number(counters[key]) || 0; return 0; };
  $('live-packets').textContent = format.format(pick('packet_count', 'packets_received', 'packet_received', 'packets', 'received'));
  $('live-drops').textContent = snapshot.drop_statistics?.available ? `${format.format(pick('dropped_packets', 'packet_drops', 'drops', 'capture_drops'))} drops được backend báo` : 'Drops: chưa có thống kê';
  $('live-active-flows').textContent = format.format(pick('active_flows', 'open_flows'));
  $('live-queue').textContent = `Queue + reorder: ${((pick('queue_bytes', 'packet_queue_bytes') + pick('reorder_bytes')) / 1048576).toFixed(2)} MiB · lag ${pick('queue_lag_ms').toFixed(0)} ms`;
  const distribution = snapshot.distribution || snapshot.summary?.distribution || counters.distribution || {};
  const predicted = Number(snapshot.processed_rows ?? snapshot.summary?.processed_rows ?? counters.prediction_count ?? counters.predicted_flows ?? counters.predictions ?? 0);
  $('live-predicted').textContent = format.format(predicted);
  $('live-skipped').textContent = `${format.format(snapshot.skipped_flows || 0)} flow bị bỏ qua`;
  const attacks = Object.entries(distribution).reduce((sum, [label, count]) => sum + (label === 'BENIGN' ? 0 : Number(count) || 0), 0);
  $('live-attack').textContent = format.format(attacks);
  $('live-pending').textContent = state.live.active ? `${format.format(pick('pending_flows'))} flow chờ · watermark ~121 giây` : 'Đã kết thúc phiên';
  const reason = [snapshot.reason || snapshot.error || '', snapshot.last_warning?.message].filter(Boolean).join(' · ');
  $('live-session-reason').textContent = reason;
  $('live-session-reason').hidden = !reason;
  const qualityNames = { provisional: 'Tạm thời — phiên còn chạy', no_reported_loss: 'Đã xử lý xong — không có drops được báo', degraded: state.live.active ? 'Có mất/bỏ dữ liệu — tiếp tục xử lý flow hợp lệ' : 'Đã xử lý xong — có mất/bỏ dữ liệu', incomplete: 'Dừng do lỗi vận hành — xem nguyên nhân phiên' };
  $('live-quality').textContent = ['Chất lượng phiên', qualityNames[snapshot.session_quality] || 'Chưa xác định chất lượng', `${format.format(pick('large_packets'))} packet lớn`, `${format.format(pick('captured_tail_bytes'))} byte ngoài IP`, `${format.format(pick('reordered_packets'))} packet được sắp lại (tối đa ${pick('max_reorder_us')} us)`, snapshot.quality_note].filter(Boolean).join(' · ');
  renderLiveDistribution(distribution, predicted);
  $('live-download').hidden = state.live.active;
  $('live-download').href = `/api/live/${encodeURIComponent(state.live.id)}/download`;
  $('live-flows-download').hidden = state.live.active;
  $('live-flows-download').href = `/api/live/${encodeURIComponent(state.live.id)}/download?kind=flows`;
  $('live-rejected-download').hidden = state.live.active;
  $('live-rejected-download').href = `/api/live/${encodeURIComponent(state.live.id)}/download?kind=rejected`;
  setBusy(state.busy);
  if (status === 'stopping') $('live-stop').disabled = true;
}

function renderLiveDistribution(distribution, total) {
  const container = $('live-distribution');
  container.replaceChildren();
  const entries = Object.entries(distribution).sort((left, right) => Number(right[1]) - Number(left[1]));
  if (!entries.length) { const empty = document.createElement('p'); empty.className = 'muted'; empty.textContent = 'Chưa có flow đủ điều kiện dự đoán.'; container.append(empty); }
  for (const [label, count] of entries) {
    const row = document.createElement('div'); row.className = 'distribution-row';
    const header = document.createElement('div'); header.className = 'distribution-label';
    const name = document.createElement('span'); name.textContent = label;
    const value = document.createElement('span'); value.textContent = `${format.format(count)} · ${total ? (Number(count) / total * 100).toFixed(1) : '0'}%`;
    header.append(name, value);
    const track = document.createElement('div'); track.className = 'distribution-track';
    const bar = document.createElement('div'); bar.className = `distribution-bar${label === 'BENIGN' ? ' benign' : ''}`;
    bar.style.width = `${total ? Math.min(100, Number(count) / total * 100) : 0}%`;
    track.append(bar); row.append(header, track); container.append(row);
  }
}

function renderLiveRows(rows, total) {
  if (total != null) state.live.total = Number(total) || 0;
  if (rows.length) state.live.rows.push(...rows);
  if (state.live.rows.length > 2000) state.live.rows = state.live.rows.slice(-2000);
  const visible = state.live.rows.filter((row) => matchesFilters(row, state.live.filters));
  const body = $('live-results-body');
  body.replaceChildren();
  for (const row of visible.slice().reverse()) {
    const tr = document.createElement('tr');
    const values = [row.flow_id, row.source_ip ?? row['Source IP'], row.destination_ip ?? row['Destination IP'], row.event_time, row.predicted_label, row.score == null ? '—' : Number(row.score).toFixed(4), row.valid_length == null ? '—' : `${row.valid_length}/16`];
    for (const [index, value] of values.entries()) {
      const td = document.createElement('td');
      if (index === 4) {
        const pill = document.createElement('span'); pill.className = `label-pill${value === 'BENIGN' ? ' benign' : ''}`; pill.textContent = String(value ?? '—'); td.append(pill);
      } else td.textContent = value == null || value === '' ? '—' : String(value);
      tr.append(td);
    }
    body.append(tr);
  }
  if (!visible.length) emptyResultRow(body, 7);
  $('live-table-count').textContent = `${format.format(visible.length)} khớp / ${format.format(state.live.rows.length)} trên web / ${format.format(state.live.total)} toàn phiên`;
}

async function pollLive() {
  if (state.live.polling || !state.live.id) return;
  clearTimeout(state.live.timer);
  state.live.polling = true;
  try {
    const id = encodeURIComponent(state.live.id);
    const snapshot = await api(`/api/live/${id}`);
    renderLiveSnapshot(snapshot);
    const latestStart = Math.max(0, Number(snapshot.total || snapshot.prediction_count || 0) - 2000);
    if (state.live.cursor < latestStart) state.live.cursor = latestStart;
    const newRows = [];
    let result = {};
    for (let page = 0; page < 4; page += 1) {
      result = await api(`/api/live/${id}/results?after=${encodeURIComponent(state.live.cursor)}&limit=500`);
      const rows = result.rows || [];
      if (result.truncated) showLiveError('Kết quả trên web đã vượt phạm vi lưu gần nhất. File CSV chứa toàn bộ dự đoán của phiên.');
      newRows.push(...rows);
      state.live.cursor = result.next_cursor ?? result.cursor ?? (rows.length ? rows[rows.length - 1].cursor ?? state.live.cursor + rows.length : state.live.cursor);
      if (!rows.length || state.live.cursor >= Number(result.total || 0)) break;
    }
    renderLiveRows(newRows, result.total);
  } catch (cause) {
    showLiveError(`Không cập nhật được phiên: ${cause.message}. Đang giữ trạng thái cuối và thử lại.`);
  } finally {
    state.live.polling = false;
    if (state.live.active) state.live.timer = setTimeout(pollLive, 1000);
  }
}

function selectMode(mode, focus = false) {
  for (const item of ['csv', 'live', 'history']) {
    const selected = item === mode;
    $(`${item}-tab`).setAttribute('aria-selected', String(selected));
    $(`${item}-tab`).tabIndex = selected ? 0 : -1;
    $(`${item}-panel`).hidden = !selected;
  }
  if (focus) $(`${mode}-tab`).focus();
  if (mode === 'history') loadHistoryList();
}

for (const mode of ['csv', 'live', 'history']) {
  $(`${mode}-tab`).addEventListener('click', () => selectMode(mode));
  $(`${mode}-tab`).addEventListener('keydown', (event) => {
    if (['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) {
      event.preventDefault();
      const modes = ['csv', 'live', 'history'];
      const offset = event.key === 'ArrowLeft' ? -1 : 1;
      selectMode(event.key === 'Home' ? 'csv' : event.key === 'End' ? 'history' : modes[(modes.indexOf(mode) + offset + modes.length) % modes.length], true);
    }
  });
}
$('refresh-environment').addEventListener('click', () => refreshEnvironment(true));
$('refresh-interfaces').addEventListener('click', refreshInterfaces);
$('live-dataset').addEventListener('change', updateLiveDataset);
$('live-model').addEventListener('change', updateLiveControls);
$('live-interface').addEventListener('change', renderInterface);
$('live-start').addEventListener('click', startLive);
$('live-stop').addEventListener('click', stopLive);

initialize();
