'use strict';

// History reads saved files independently of the active capture and model state.
const historyState = { listPage: 1, listPageSize: 25, listTotal: 0, listRequest: 0,
  id: null, detail: null, page: 1, pageSize: 25, total: 0, request: 0,
  loading: false, filters: emptyFilters(), labelsKey: null };

function historyError(id, message) {
  $(id).textContent = message;
  $(id).hidden = !message;
}

function historyTime(value) {
  if (!value) return '—';
  const time = new Date(value);
  return Number.isNaN(time.getTime()) ? String(value) : time.toLocaleString('vi-VN');
}

function historyDataset(value) {
  return { cicids2017: 'CICIDS2017', cicddos2019: 'CICDDoS2019' }[value] || value || 'Chưa xác định dataset';
}

function historyStatus(value) {
  return { completed: 'Đã hoàn tất', failed: 'Gặp lỗi', incomplete: 'Chưa hoàn tất',
    running: 'Đang capture', starting: 'Đang mở capture', queued: 'Đang chuẩn bị',
    stopping: 'Đang dừng / ghi file', unfinished: 'Chưa hoàn tất', unknown: 'Chưa xác định' }[value] || 'Chưa xác định';
}

function historyQuality(value) {
  return { no_reported_loss: 'Không có mất dữ liệu được báo', degraded: 'Có cảnh báo dữ liệu',
    incomplete: 'Dữ liệu không đầy đủ', provisional: 'Chưa kết thúc' }[value] || 'Chưa xác định';
}

function historyCell(row, value) {
  const cell = document.createElement('td');
  cell.textContent = value == null || value === '' ? '—' : String(value);
  row.append(cell);
  return cell;
}

async function loadHistoryList(page = historyState.listPage) {
  const request = ++historyState.listRequest;
  $('history-refresh').disabled = true;
  $('history-list-previous').disabled = true;
  $('history-list-next').disabled = true;
  $('history-list-count').textContent = 'Đang đọc các phiên đã lưu…';
  historyError('history-list-error', '');
  try {
    const result = await api(`/api/history/live?page=${page}&page_size=${historyState.listPageSize}`);
    if (request !== historyState.listRequest) return;
    historyState.listPage = Number(result.page) || page;
    historyState.listTotal = Number(result.total) || 0;
    const body = $('history-list-body');
    body.replaceChildren();
    for (const session of result.sessions || []) {
      const row = document.createElement('tr');
      historyCell(row, session.id);
      historyCell(row, `${historyTime(session.started_at)}${session.estimated_time ? ' (ước tính)' : ''}`);
      historyCell(row, `${historyDataset(session.dataset)} · ${session.model || 'Chưa xác định model'}`);
      historyCell(row, historyStatus(session.status));
      historyCell(row, historyQuality(session.session_quality));
      historyCell(row, session.prediction_count == null ? '—' : format.format(session.prediction_count));
      const actions = document.createElement('td');
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'secondary-button';
      button.textContent = 'Xem kết quả';
      button.setAttribute('aria-label', `Xem kết quả phiên ${session.id}`);
      button.addEventListener('click', () => openHistorySession(session.id));
      actions.append(button);
      row.append(actions);
      body.append(row);
    }
    if (!(result.sessions || []).length) {
      const row = document.createElement('tr');
      const cell = historyCell(row, 'Chưa có phiên Live đã lưu trong runtime/live.');
      cell.colSpan = 7;
      cell.className = 'empty-results';
      body.append(row);
    }
    const pages = Math.max(1, Math.ceil(historyState.listTotal / historyState.listPageSize));
    $('history-list-count').textContent = `${format.format(historyState.listTotal)} phiên đã lưu`;
    $('history-list-description').textContent = 'Chỉ đọc file đã lưu; không mở capture hoặc chạy lại model.';
    $('history-list-page').textContent = `${historyState.listPage} / ${pages}`;
  } catch (cause) {
    if (request !== historyState.listRequest) return;
    $('history-list-count').textContent = 'Chưa đọc được lịch sử';
    historyError('history-list-error', cause.message);
  } finally {
    if (request === historyState.listRequest) {
      $('history-refresh').disabled = false;
      $('history-list-previous').disabled = historyState.listPage <= 1;
      $('history-list-next').disabled = historyState.listPage >= Math.max(1, Math.ceil(historyState.listTotal / historyState.listPageSize));
    }
  }
}

function updateHistoryControls() {
  const ready = Boolean(historyState.detail?.readable);
  const pages = Math.max(1, Math.ceil(historyState.total / historyState.pageSize));
  $('history-previous').disabled = !ready || historyState.loading || historyState.page <= 1;
  $('history-next').disabled = !ready || historyState.loading || historyState.page >= pages;
  $('history-go-button').disabled = !ready;
  $('history-go-page').disabled = !ready;
  $('history-go-page').max = String(pages);
  $('history-page-size').disabled = !ready;
  for (const id of ['history-filter-source', 'history-filter-destination', 'history-filter-label',
    'history-apply-filters', 'history-clear-filters']) $(id).disabled = !ready;
  $('history-results-body').setAttribute('aria-busy', String(historyState.loading));
}

function renderHistoryTotals(distribution, total) {
  const entries = Object.entries(distribution || {}).sort((left, right) => Number(right[1]) - Number(left[1]));
  const benign = entries.reduce((sum, [label, count]) => sum + (label === 'BENIGN' ? Number(count) || 0 : 0), 0);
  const attacks = entries.reduce((sum, [label, count]) => sum + (label !== 'BENIGN' ? Number(count) || 0 : 0), 0);
  $('history-stat-total').textContent = total == null ? '—' : format.format(total);
  $('history-stat-benign').textContent = entries.length || total === 0 ? format.format(benign) : '—';
  $('history-stat-attack').textContent = entries.length || total === 0 ? format.format(attacks) : '—';
  const container = $('history-distribution');
  container.replaceChildren();
  if (!entries.length) {
    const empty = document.createElement('p');
    empty.className = 'muted';
    empty.textContent = 'Chưa có phân bố nhãn đã lưu.';
    container.append(empty);
  }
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

function renderHistoryDetail(detail) {
  historyState.detail = detail;
  const summary = detail.summary || {};
  $('history-detail-title').textContent = `Phiên ${historyState.id}`;
  $('history-context').textContent = [historyDataset(detail.dataset), detail.model || 'Chưa xác định model',
    summary.feature_contract, historyQuality(detail.session_quality)].filter(Boolean).join(' · ');
  $('history-times').textContent = `Bắt đầu: ${historyTime(detail.started_at)}${detail.estimated_time ? ' (ước tính từ file)' : ''} · Kết thúc: ${historyTime(detail.ended_at)}`;
  statusPill('history-status', historyStatus(detail.status), detail.status === 'completed' && detail.session_quality !== 'degraded' ? 'ready' : 'pending');
  const warnings = [...(detail.metadata_warnings || [])];
  if (summary.reason && (detail.status !== 'completed' || detail.session_quality === 'degraded')) warnings.push(summary.reason);
  $('history-metadata-warning').textContent = warnings.join('\n');
  $('history-metadata-warning').hidden = !warnings.length;
  const skipped = summary.skipped_flows ?? summary.counters?.skipped_flows;
  $('history-stat-skipped').textContent = skipped == null ? '—' : format.format(skipped);
  const drops = summary.drops ?? summary.counters?.drops;
  $('history-drops').textContent = summary.drop_statistics?.available && drops != null ? `${format.format(drops)} drops được backend báo` : 'Drops: chưa có thống kê';
  renderHistoryTotals(summary.distribution, detail.prediction_count);
  const writing = ['starting', 'queued', 'running', 'stopping'].includes(detail.status);
  for (const kind of ['predictions', 'flows', 'rejected', 'health']) {
    const link = $(`history-download-${kind}`);
    link.hidden = writing || !detail.files?.[kind];
    link.href = `/api/history/live/${encodeURIComponent(historyState.id)}/download?kind=${kind}`;
  }
  updateHistoryControls();
}

async function openHistorySession(id) {
  const request = ++historyState.request;
  historyState.id = id;
  historyState.detail = null;
  historyState.page = 1;
  historyState.total = 0;
  historyState.filters = emptyFilters();
  historyState.labelsKey = null;
  historyState.loading = true;
  $('history-filter-source').value = '';
  $('history-filter-destination').value = '';
  $('history-filter-label').replaceChildren(new Option('Tất cả', ''));
  $('history-filter-label').value = '';
  $('history-go-page').value = '1';
  $('history-detail').hidden = false;
  $('history-detail-title').textContent = `Phiên ${id}`;
  $('history-context').textContent = 'Đang đọc thông tin phiên…';
  $('history-times').textContent = '';
  $('history-status').textContent = '';
  $('history-metadata-warning').hidden = true;
  $('history-results-body').replaceChildren();
  $('history-table-count').textContent = '';
  $('history-page-number').textContent = '';
  $('history-page-description').textContent = 'Đang đọc kết quả đã lưu…';
  $('history-stat-skipped').textContent = '—';
  $('history-drops').textContent = 'Drops: chưa có thống kê';
  renderHistoryTotals({}, null);
  for (const kind of ['predictions', 'flows', 'rejected', 'health']) $(`history-download-${kind}`).hidden = true;
  historyError('history-detail-error', '');
  updateHistoryControls();
  $('history-detail').scrollIntoView({ block: 'start' });
  try {
    const detail = await api(`/api/history/live/${encodeURIComponent(id)}`);
    if (request !== historyState.request || id !== historyState.id) return;
    renderHistoryDetail(detail);
    if (detail.readable) await loadHistoryResults();
    else {
      $('history-page-description').textContent = 'Kết quả chưa sẵn sàng để đọc. Xem thông tin và cảnh báo phiên.';
      emptyResultRow($('history-results-body'), 9);
    }
  } catch (cause) {
    if (request === historyState.request && id === historyState.id) {
      historyError('history-detail-error', cause.message);
      $('history-page-description').textContent = 'Chưa đọc được kết quả phiên.';
    }
  } finally {
    if (id === historyState.id && (request === historyState.request || historyState.detail)) {
      // loadHistoryResults owns its loading flag after a successful detail read.
      if (request === historyState.request) historyState.loading = false;
      updateHistoryControls();
    }
  }
}

function historyLabels(labels) {
  const key = JSON.stringify(labels || []);
  if (historyState.labelsKey === key) return;
  const select = $('history-filter-label');
  const selected = select.value;
  select.replaceChildren(new Option('Tất cả', ''));
  for (const label of labels || []) select.add(new Option(label, label));
  select.value = (labels || []).includes(selected) ? selected : '';
  historyState.labelsKey = key;
}

async function loadHistoryResults(page = historyState.page) {
  if (!historyState.id || !historyState.detail?.readable) return;
  const id = historyState.id;
  const request = ++historyState.request;
  const size = historyState.pageSize;
  const query = new URLSearchParams({ page: String(page), page_size: String(size) });
  for (const [key, value] of Object.entries(historyState.filters)) if (value) query.set(key, value);
  historyState.loading = true;
  $('history-page-description').textContent = 'Đang đọc và lọc toàn bộ file…';
  historyError('history-detail-error', '');
  updateHistoryControls();
  try {
    const result = await api(`/api/history/live/${encodeURIComponent(id)}/results?${query}`);
    if (request !== historyState.request || id !== historyState.id) return;
    historyState.page = Number(result.page) || page;
    historyState.total = Number(result.total) || 0;
    historyLabels(result.labels);
    renderHistoryTotals(result.distribution, Number(result.unfiltered_total) || 0);
    const body = $('history-results-body');
    body.replaceChildren();
    (result.rows || []).forEach((record, index) => {
      const row = document.createElement('tr');
      const score = record.score == null || record.score === '' || !Number.isFinite(Number(record.score)) ? '—' : Number(record.score).toFixed(4);
      const length = record.valid_length == null || record.valid_length === '' ? '—' : `${record.valid_length}/16`;
      const values = [record.cursor || (historyState.page - 1) * size + index + 1, record.flow_id,
        record.source_ip, record.destination_ip, record.event_time, record.predicted_label, score, length, record.close_reason];
      values.forEach((value, column) => {
        if (column === 5) {
          const cell = document.createElement('td');
          const pill = document.createElement('span');
          pill.className = `label-pill${value === 'BENIGN' ? ' benign' : ''}`;
          pill.textContent = String(value || '—');
          cell.append(pill); row.append(cell);
        } else historyCell(row, value);
      });
      body.append(row);
    });
    if (!(result.rows || []).length) emptyResultRow(body, 9);
    const pages = Math.max(1, Math.ceil(historyState.total / size));
    $('history-table-count').textContent = `${format.format(historyState.total)} flow khớp / ${format.format(result.unfiltered_total)} flow đã lưu`;
    $('history-page-number').textContent = `${historyState.page} / ${pages}`;
    $('history-go-page').value = String(historyState.page);
    $('history-page-description').textContent = historyState.total ? `${format.format((historyState.page - 1) * size + 1)}–${format.format((historyState.page - 1) * size + (result.rows || []).length)} / ${format.format(historyState.total)} flow khớp` : 'Không có flow phù hợp với bộ lọc';
  } catch (cause) {
    if (request !== historyState.request || id !== historyState.id) return;
    historyError('history-detail-error', cause.message);
    $('history-page-description').textContent = 'Chưa đọc được trang kết quả. Có thể thử lại hoặc chọn phiên khác.';
  } finally {
    if (request === historyState.request && id === historyState.id) {
      historyState.loading = false;
      updateHistoryControls();
    }
  }
}

async function applyHistoryFilters(clear = false) {
  if (!historyState.detail?.readable) return;
  if (clear) for (const field of ['source', 'destination', 'label']) $(`history-filter-${field}`).value = '';
  $('history-filter-source').value = $('history-filter-source').value.trim();
  $('history-filter-destination').value = $('history-filter-destination').value.trim();
  historyState.filters = { source_ip: $('history-filter-source').value,
    destination_ip: $('history-filter-destination').value, predicted_label: $('history-filter-label').value };
  historyState.page = 1;
  await loadHistoryResults();
}

$('history-refresh').addEventListener('click', () => loadHistoryList());
$('history-list-previous').addEventListener('click', () => loadHistoryList(historyState.listPage - 1));
$('history-list-next').addEventListener('click', () => loadHistoryList(historyState.listPage + 1));
$('history-filters').addEventListener('submit', (event) => { event.preventDefault(); applyHistoryFilters(); });
$('history-clear-filters').addEventListener('click', () => applyHistoryFilters(true));
$('history-previous').addEventListener('click', () => loadHistoryResults(historyState.page - 1));
$('history-next').addEventListener('click', () => loadHistoryResults(historyState.page + 1));
$('history-page-size').addEventListener('change', () => {
  historyState.pageSize = Number($('history-page-size').value);
  historyState.page = 1;
  loadHistoryResults();
});
$('history-go-form').addEventListener('submit', (event) => {
  event.preventDefault();
  const page = Number($('history-go-page').value);
  const pages = Math.max(1, Math.ceil(historyState.total / historyState.pageSize));
  if (!Number.isInteger(page) || page < 1 || page > pages) {
    historyError('history-detail-error', `Nhập số trang từ 1 đến ${format.format(pages)}.`);
    return;
  }
  loadHistoryResults(page);
});
