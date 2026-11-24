'use strict';
// Uses the existing Node runtime only for development checks, not deployment.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const nodes = new Map();
function element(tagName = 'div') {
  return { tagName, value: '', disabled: false, hidden: false, children: [], options: [],
    selectedOptions: [], style: {}, attributes: {}, handlers: new Map(), ownText: '',
    get textContent() { return this.ownText + this.children.map((child) => child.textContent || '').join(''); },
    set textContent(value) { this.ownText = String(value); this.children = []; },
    classList: { toggle() {}, add() {}, remove() {} },
    addEventListener(type, callback) {
      if (!this.handlers.has(type)) this.handlers.set(type, []);
      this.handlers.get(type).push(callback);
    },
    dispatch(type, event = {}) { return Promise.all((this.handlers.get(type) || []).map((callback) => callback(event))); },
    setAttribute(name, value) { this.attributes[name] = value; },
    append(...children) { this.children.push(...children); },
    replaceChildren(...children) { this.children = []; this.options = []; this.ownText = ''; for (const child of children) { this.children.push(child); if (child.tagName === 'option') this.options.push(child); } },
    add(option) { this.options.push(option); },
    focus() { this.focused = true; },
    scrollIntoView() { this.scrolled = true; },
  };
}
const context = vm.createContext({ console, Intl, Number, String, Boolean, JSON, Map, Date, URLSearchParams,
  document: { getElementById(id) { if (!nodes.has(id)) nodes.set(id, element()); return nodes.get(id); }, createElement: element },
  window: { addEventListener() {} },
  Option: function (text, value) { this.tagName = 'option'; this.textContent = text; this.value = value; },
  setTimeout, clearTimeout,
});
const staticRoot = path.join(__dirname, '..', 'static');
const appSource = fs.readFileSync(path.join(staticRoot, 'app.js'), 'utf8').replace(/\ninitialize\(\);\s*$/, '\n');
vm.runInContext(appSource, context);
vm.runInContext(fs.readFileSync(path.join(staticRoot, 'history.js'), 'utf8'), context);
const run = (source) => vm.runInContext(source, context);
const json = (source) => JSON.parse(run(`JSON.stringify(${source})`));
const rowText = (id) => nodes.get(id).children.map((row) => row.textContent);
const settle = async () => { await new Promise((resolve) => setImmediate(resolve)); await new Promise((resolve) => setImmediate(resolve)); };

const current = '20261121-111111111111';
const other = 'a'.repeat(32);
const broken = '20261121-222222222222';
const busy = '20261121-333333333333';
const metadata = (id, extra = {}) => ({ id, started_at: '2026-11-21T08:00:00+07:00',
  ended_at: '2026-11-21T08:03:00+07:00', dataset: 'cicddos2019', model: 'A2_tcn_attention',
  status: 'completed', session_quality: 'degraded', prediction_count: 5007,
  metadata_warnings: [], estimated_time: false, readable: true,
  files: { predictions: true, flows: true, rejected: true, health: true },
  summary: { distribution: { BENIGN: 4291, DrDoS_DNS: 716 }, feature_contract: 'legacy-captured-tail-v1',
    skipped_flows: 2, drops: 316, drop_statistics: { available: true } }, ...extra });
const records = Array.from({ length: 5007 }, (_, index) => ({ cursor: index + 1, flow_id: `saved-${index + 1}`,
  source_ip: index % 2 ? '192.168.1.110' : '192.168.1.11',
  destination_ip: index % 3 ? '10.0.0.1' : '10.0.0.2',
  event_time: '2026-11-21T01:00:00+00:00', predicted_label: index % 7 ? 'BENIGN' : 'DrDoS_DNS',
  score: '0.875', valid_length: '16', close_reason: 'timeout',
}));
const sessions = [metadata(current), metadata(other, { dataset: 'cicids2017', session_quality: 'no_reported_loss' }),
  metadata(broken, { status: 'incomplete', session_quality: 'incomplete', readable: false,
    estimated_time: true, metadata_warnings: ['Thiếu summary.json; metadata chưa đầy đủ.'], summary: {},
    files: { predictions: false, flows: true, rejected: false, health: true } }),
  metadata(busy, { status: 'stopping', readable: false, session_quality: 'provisional',
    metadata_warnings: ['Phiên đang hoàn tất ghi file.'] }),
];
const urls = [];
context.historyFixtureApi = async (address) => {
  urls.push(address);
  const url = new URL(address, 'http://127.0.0.1');
  const parts = url.pathname.split('/');
  if (parts.length === 4) return { sessions, total: 4, page: Number(url.searchParams.get('page') || 1), page_size: 25 };
  const id = parts[4];
  if (parts.length === 5) return sessions.find((session) => session.id === id);
  const filtered = records.filter((record) => ['source_ip', 'destination_ip', 'predicted_label'].every((key) => {
    const value = url.searchParams.get(key) || '';
    return !value || record[key] === value;
  }));
  const page = Number(url.searchParams.get('page') || 1);
  const size = Number(url.searchParams.get('page_size') || 25);
  return { rows: filtered.slice((page - 1) * size, page * size), total: filtered.length,
    unfiltered_total: records.length, page, page_size: size, labels: ['BENIGN', 'DrDoS_DNS'],
    distribution: { BENIGN: 4291, DrDoS_DNS: 716 } };
};
context.fixtureMetadata = sessions;
context.fixtureRecords = records;

(async () => {
  // Opening the third tab and navigating it never changes the active capture.
  run(`api=historyFixtureApi; state.catalog=null; state.environment={model:{ready:false}};
    state.live.id='active-live'; state.live.active=true; state.live.cursor=42;
    state.live.rows=[{flow_id:'active-row'}]; state.live.filters={source_ip:'1.2.3.4'};
    $('live-dataset').value='cicids2017'; $('live-model').value='A2_tcn_attention';
    $('live-interface').value='selected-card';`);
  const activeBefore = json('state.live');
  await nodes.get('live-tab').dispatch('keydown', { key: 'ArrowRight', preventDefault() {} });
  await settle();
  assert.equal(nodes.get('history-tab').attributes['aria-selected'], 'true');
  assert.equal(nodes.get('history-panel').hidden, false);
  assert.equal(nodes.get('live-panel').hidden, true);
  assert.deepEqual(json('state.live'), activeBefore);
  assert.equal(nodes.get('live-dataset').value, 'cicids2017');
  assert.equal(nodes.get('live-model').value, 'A2_tcn_attention');
  assert.equal(nodes.get('live-interface').value, 'selected-card');
  assert.equal(nodes.get('history-list-count').textContent, '4 phiên đã lưu');
  assert.equal(nodes.get('history-list-body').children.length, 4);
  assert.match(rowText('history-list-body')[0], /CICDDoS2019.*A2_tcn_attention/);
  assert.match(rowText('history-list-body')[2], /ước tính/);
  for (const [origin, key, destination] of [['history', 'ArrowRight', 'csv'], ['csv', 'ArrowLeft', 'history'],
    ['history', 'Home', 'csv'], ['csv', 'End', 'history'], ['history', 'ArrowLeft', 'live']]) {
    await nodes.get(`${origin}-tab`).dispatch('keydown', { key, preventDefault() {} });
    await settle();
    assert.equal(nodes.get(`${destination}-tab`).attributes['aria-selected'], 'true', `${origin} ${key}`);
  }
  assert.deepEqual(json('state.live'), activeBefore);

  // A real saved result page renders at most its page, even for >5000 rows.
  await run(`openHistorySession('${current}')`);
  assert.equal(nodes.get('history-detail').hidden, false);
  assert.equal(nodes.get('history-detail').scrolled, true);
  assert.equal(nodes.get('history-results-body').children.length, 25);
  assert.equal(nodes.get('history-page-number').textContent, '1 / 201');
  assert.equal(nodes.get('history-table-count').textContent, '5.007 flow khớp / 5.007 flow đã lưu');
  assert.equal(nodes.get('history-stat-total').textContent, '5.007');
  assert.equal(nodes.get('history-stat-attack').textContent, '716');
  assert.equal(nodes.get('history-stat-benign').textContent, '4.291');
  assert.equal(nodes.get('history-stat-skipped').textContent, '2');
  assert.equal(nodes.get('history-drops').textContent, '316 drops được backend báo');
  assert.equal(nodes.get('history-next').disabled, false);
  assert.deepEqual(nodes.get('history-filter-label').options.map((option) => option.value), ['', 'BENIGN', 'DrDoS_DNS']);
  assert.equal(nodes.get('history-status').textContent, 'Đã hoàn tất');
  assert.match(nodes.get('history-context').textContent, /Có cảnh báo dữ liệu/);
  for (const kind of ['predictions', 'flows', 'rejected', 'health']) {
    assert.equal(nodes.get(`history-download-${kind}`).hidden, false);
    assert.equal(nodes.get(`history-download-${kind}`).href, `/api/history/live/${current}/download?kind=${kind}`);
  }
  await run('loadHistoryResults(81)');
  assert.match(rowText('history-results-body')[0], /^2001saved-2001/);
  assert.equal(nodes.get('history-page-description').textContent, '2.001–2.025 / 5.007 flow khớp');
  nodes.get('history-go-page').value = '201';
  let prevented = false;
  await nodes.get('history-go-form').dispatch('submit', { preventDefault() { prevented = true; } });
  await settle();
  assert.equal(prevented, true);
  assert.equal(nodes.get('history-results-body').children.length, 7);
  assert.match(rowText('history-results-body')[0], /^5001saved-5001/);
  assert.match(rowText('history-results-body').at(-1), /^5007saved-5007/);
  assert.equal(nodes.get('history-next').disabled, true);
  const callsBeforeInvalid = urls.length;
  nodes.get('history-go-page').value = '202';
  await nodes.get('history-go-form').dispatch('submit', { preventDefault() {} });
  assert.equal(urls.length, callsBeforeInvalid);
  assert.match(nodes.get('history-detail-error').textContent, /1 đến 201/);
  for (const size of [50, 100, 25]) {
    nodes.get('history-page-size').value = String(size);
    await nodes.get('history-page-size').dispatch('change');
    await settle();
    assert.equal(run('historyState.page'), 1);
    assert.equal(nodes.get('history-results-body').children.length, size);
    assert.equal(new URL(urls.at(-1), 'http://localhost').searchParams.get('page_size'), String(size));
  }

  // Criteria are trimmed, combined and sent to the full-file endpoint, not local cached rows.
  nodes.get('history-filter-source').value = ' 192.168.1.11 ';
  nodes.get('history-filter-destination').value = ' 10.0.0.1 ';
  nodes.get('history-filter-label').value = 'DrDoS_DNS';
  await nodes.get('history-filters').dispatch('submit', { preventDefault() {} });
  await settle();
  let query = new URL(urls.at(-1), 'http://localhost').searchParams;
  assert.equal(query.get('source_ip'), '192.168.1.11');
  assert.equal(query.get('destination_ip'), '10.0.0.1');
  assert.equal(query.get('predicted_label'), 'DrDoS_DNS');
  assert.equal(query.get('page'), '1');
  assert.equal(nodes.get('history-filter-source').value, '192.168.1.11');
  assert.equal(nodes.get('history-filter-destination').value, '10.0.0.1');
  assert.equal(nodes.get('history-filter-label').value, 'DrDoS_DNS');
  assert.equal(nodes.get('history-stat-total').textContent, '5.007');
  assert.equal(nodes.get('history-stat-attack').textContent, '716');
  assert.equal(nodes.get('history-download-predictions').href, `/api/history/live/${current}/download?kind=predictions`);
  assert.ok(rowText('history-results-body').every((text) => text.includes('192.168.1.11') && !text.includes('192.168.1.110')));
  nodes.get('history-filter-source').value = '192.168.';
  await run('applyHistoryFilters()');
  assert.equal(nodes.get('history-table-count').textContent, '0 flow khớp / 5.007 flow đã lưu');
  assert.equal(rowText('history-results-body')[0], 'Không có flow phù hợp với bộ lọc');
  assert.equal(nodes.get('history-results-body').children[0].children[0].colSpan, 9);
  await nodes.get('history-clear-filters').dispatch('click');
  await settle();
  assert.deepEqual(json('historyState.filters'), { source_ip: '', destination_ip: '', predicted_label: '' });
  query = new URL(urls.at(-1), 'http://localhost').searchParams;
  for (const field of ['source_ip', 'destination_ip', 'predicted_label']) assert.equal(query.has(field), false);
  assert.equal(nodes.get('history-results-body').children.length, 25);
  assert.equal(nodes.get('history-page-number').textContent, '1 / 201');

  // Opening another saved session clears criteria; missing/busy data remains isolated.
  run(`historyState.page=80; $('history-filter-source').value='stale';
    historyState.filters={source_ip:'stale'};`);
  await run(`openHistorySession('${other}')`);
  assert.equal(run('historyState.page'), 1);
  assert.equal(nodes.get('history-filter-source').value, '');
  assert.deepEqual(json('historyState.filters'), { source_ip: '', destination_ip: '', predicted_label: '' });
  assert.match(nodes.get('history-context').textContent, /CICIDS2017/);
  await run(`openHistorySession('${broken}')`);
  assert.equal(nodes.get('history-metadata-warning').hidden, false);
  assert.match(nodes.get('history-metadata-warning').textContent, /Thiếu summary/);
  assert.match(nodes.get('history-times').textContent, /ước tính/);
  assert.equal(nodes.get('history-status').textContent, 'Chưa hoàn tất');
  assert.equal(nodes.get('history-filter-source').disabled, true);
  assert.equal(nodes.get('history-go-button').disabled, true);
  assert.equal(nodes.get('history-download-predictions').hidden, true);
  assert.equal(nodes.get('history-download-flows').hidden, false);
  const beforeBusy = urls.length;
  await run(`openHistorySession('${busy}')`);
  assert.equal(urls.length, beforeBusy + 1, 'Busy sessions must not request results');
  for (const kind of ['predictions', 'flows', 'rejected', 'health']) assert.equal(nodes.get(`history-download-${kind}`).hidden, true);
  assert.equal(nodes.get('history-status').textContent, 'Đang dừng / ghi file');
  assert.deepEqual(json('state.live'), activeBefore, 'History must never modify active capture state');

  // Isolated errors/empty lists do not erase the other panels or strand buttons disabled.
  run('api=async()=>({sessions:[],total:0,page:1,page_size:25});');
  await run('loadHistoryList(1)');
  assert.match(rowText('history-list-body')[0], /Chưa có phiên Live/);
  assert.equal(nodes.get('history-list-body').children[0].children[0].colSpan, 7);
  run("api=async()=>{throw new Error('Không đọc được thư mục runtime/live');};");
  await run('loadHistoryList(1)');
  assert.match(nodes.get('history-list-error').textContent, /Không đọc được thư mục/);
  assert.equal(nodes.get('history-refresh').disabled, false);
  assert.deepEqual(json('state.live'), activeBefore);

  // List races preserve only the newest response, including stale failures.
  run('globalThis.pending=[]; api=(url)=>new Promise((resolve,reject)=>pending.push({url,resolve,reject}));');
  const oldList = run('loadHistoryList(1)');
  const newList = run('loadHistoryList(2)');
  context.pending[1].resolve({ sessions: [sessions[1]], total: 30, page: 2, page_size: 25 });
  await newList;
  context.pending[0].reject(new Error('stale list error'));
  await oldList;
  assert.equal(nodes.get('history-list-page').textContent, '2 / 2');
  assert.equal(nodes.get('history-list-error').hidden, true);
  assert.match(rowText('history-list-body')[0], new RegExp(other));

  // A previous session's late detail or page response cannot overwrite a newer session.
  const oldDetail = run(`openHistorySession('${current}')`);
  const newDetail = run(`openHistorySession('${other}')`);
  context.pending[3].resolve(sessions[1]);
  await settle();
  context.pending[4].resolve({ rows: [records[5006]], total: 1, unfiltered_total: 5007, page: 1,
    page_size: 25, labels: ['BENIGN'], distribution: { BENIGN: 5007 } });
  await newDetail;
  const expectedTitle = nodes.get('history-detail-title').textContent;
  const expectedRows = rowText('history-results-body');
  context.pending[2].resolve(sessions[0]);
  await oldDetail;
  assert.equal(nodes.get('history-detail-title').textContent, expectedTitle);
  assert.deepEqual(rowText('history-results-body'), expectedRows);
  assert.equal(nodes.get('history-detail-error').hidden, true);

  const oldPage = run('loadHistoryResults(2)');
  const latestPage = run('loadHistoryResults(1)');
  context.pending[6].resolve({ rows: [records[1]], total: 1, unfiltered_total: 5007, page: 1,
    labels: ['BENIGN'], distribution: { BENIGN: 5007 } });
  await latestPage;
  const latestRows = rowText('history-results-body');
  context.pending[5].reject(new Error('stale page error'));
  await oldPage;
  assert.deepEqual(rowText('history-results-body'), latestRows);
  assert.equal(nodes.get('history-detail-error').hidden, true);
  assert.equal(run('historyState.loading'), false);

  const previousSessionPage = run('loadHistoryResults(2)');
  const newestSession = run(`openHistorySession('${current}')`);
  context.pending[8].resolve(sessions[0]);
  await settle();
  context.pending[9].resolve({ rows: [records[0]], total: 5007, unfiltered_total: 5007, page: 1,
    labels: ['BENIGN', 'DrDoS_DNS'], distribution: { BENIGN: 4291, DrDoS_DNS: 716 } });
  await newestSession;
  const newestRows = rowText('history-results-body');
  context.pending[7].resolve({ rows: [records[4000]], total: 5007, page: 2 });
  await previousSessionPage;
  assert.deepEqual(rowText('history-results-body'), newestRows);
  assert.equal(nodes.get('history-detail-title').textContent, `Phiên ${current}`);
  assert.equal(nodes.get('history-page-number').textContent, '1 / 201');
  assert.equal(nodes.get('history-download-predictions').href, `/api/history/live/${current}/download?kind=predictions`);
  assert.deepEqual(json('state.live'), activeBefore);

  const html = fs.readFileSync(path.join(staticRoot, 'index.html'), 'utf8');
  assert.match(html, /src="\/static\/history\.js"/);
  assert.match(html, /id="history-tab"[^>]*>Lịch sử Live</);
  assert.match(html, /không giới hạn 2\.000 dòng/);
  assert.match(html, /id="history-go-form"/);
  console.log('Live history frontend: tabs, saved metadata, full pagination >5000, filters, races, downloads and capture isolation: PASS');
})().catch((error) => { console.error(error); process.exitCode = 1; });
