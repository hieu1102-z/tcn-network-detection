'use strict';
// Uses existing Node only for development tests; the app needs no Node runtime.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const nodes = new Map();
function element(tagName = 'div') {
  return { tagName, value: '', disabled: false, hidden: false, children: [], options: [],
    selectedOptions: [], style: {}, attributes: {}, handlers: new Map(), ownText: '',
    get textContent() { return this.ownText + this.children.map((child) => child.textContent || '').join(''); },
    set textContent(value) { this.ownText = String(value); this.children = []; },
    classList: { toggle() {}, add() {}, remove() {} },
    addEventListener(type, handler) {
      if (!this.handlers.has(type)) this.handlers.set(type, []);
      this.handlers.get(type).push(handler);
    },
    dispatch(type, event = {}) { for (const handler of this.handlers.get(type) || []) handler(event); },
    setAttribute(name, value) { this.attributes[name] = value; },
    append(...children) { this.children.push(...children); },
    replaceChildren(...children) { this.children = children; this.options = []; this.ownText = ''; },
    add(option) { this.options.push(option); }, focus() {} };
}
const context = vm.createContext({ console, Intl, Number, String, Boolean, JSON, Map, URLSearchParams,
  document: { getElementById(id) { if (!nodes.has(id)) nodes.set(id, element()); return nodes.get(id); },
    createElement: element },
  window: { addEventListener() {} }, Option: function (text, value) { this.textContent = text; this.value = value; },
  setTimeout, clearTimeout });
const source = fs.readFileSync(path.join(__dirname, '..', 'static', 'app.js'), 'utf8').replace(/\ninitialize\(\);\s*$/, '\n');
vm.runInContext(source, context);
const run = (code) => vm.runInContext(code, context);
const json = (code) => JSON.parse(run(`JSON.stringify(${code})`));
const bodyTexts = (id) => nodes.get(id).children.map((row) => row.textContent);
const tick = () => new Promise((resolve) => setImmediate(resolve));
run(`state.environment = {model:{ready:true}, writable:true, platform:{system:'Windows',machine:'AMD64'},
  capture:{available:true,backend:'npcap',permission:'not_restricted'}};
  state.catalog = {datasets:[]}; $('live-dataset').value='cicids2017';
  $('live-interface').value='selected-interface'; $('live-model').value='A2_tcn_attention'; updateLiveControls();`);
assert.equal(nodes.get('live-start').disabled, false, 'Start requires model/capture readiness and selected interface');
run("state.environment.platform.system='Linux'; state.environment.capture.backend='libpcap'; updateLiveControls();");
assert.equal(nodes.get('live-start').disabled, false, 'Linux/libpcap can start with existing capture rights');
run("state.environment.capture.permission='denied'; updateLiveControls();");
assert.equal(nodes.get('live-start').disabled, true, 'Linux without capture rights must remain blocked');
run("state.environment.capture.permission='not_restricted'; state.environment.platform.system='Windows'; state.environment.capture.backend='npcap'; updateLiveControls();");
assert.equal(nodes.has('parity-status'), false);
run(`state.jobId='20261120-a3f47b12c9d0'; state.file={name:'sample.csv'};
  state.datasetName='CICDDoS2019'; state.modelName='A2'; renderSummary({});`);
assert.match(nodes.get('result-context').textContent, /Phiên 20261120-a3f47b12c9d0/);
assert.equal(nodes.get('download-link').href, '/api/jobs/20261120-a3f47b12c9d0/download');
run("$('live-dataset').value='cicddos2019'; updateLiveControls();");
assert.equal(nodes.get('live-start').disabled, false, 'CICDDoS2019 Live must also be available');
for (const change of [
  "state.environment.capture.permission='unknown'",
  "state.environment.platform.system='Linux'",
  "$('live-dataset').value='unknown'",
  "state.environment.model.ready=false",
  "state.environment.writable=false",
  "$('live-interface').value=''",
  "state.busy=true",
]) {
  run(`state.environment.capture.permission='not_restricted'; state.environment.platform.system='Windows';
    $('live-dataset').value='cicids2017'; state.environment.model.ready=true; state.environment.writable=true;
    $('live-interface').value='selected-interface'; state.busy=false; ${change}; updateLiveControls();`);
  assert.equal(nodes.get('live-start').disabled, true, change);
}
run(`state.busy=false; state.environment.writable=true; $('live-interface').value='selected-interface';
  state.live.active=true; updateLiveControls();`);
for (const id of ['live-start', 'live-dataset', 'live-model', 'live-interface']) assert.equal(nodes.get(id).disabled, true, id);
run(`state.busy=false; state.live.id='20261120-a3f47b12c9d0';
  renderLiveSnapshot({status:'running', session_quality:'degraded', skipped_flows:2,
    counters:{drops:316,prediction_count:3}, drop_statistics:{available:true},
    last_warning:{message:'Đã bỏ flow lỗi'}});`);
assert.equal(nodes.get('live-stop').disabled, false);
assert.match(nodes.get('live-session-heading').textContent, /Đang capture/);
assert.match(nodes.get('live-drops').textContent, /316/);
assert.match(nodes.get('live-skipped').textContent, /2 flow/);
run(`renderLiveSnapshot({status:'completed',session_quality:'degraded',skipped_flows:2});`);
assert.equal(nodes.get('live-rejected-download').hidden, false);
assert.equal(nodes.get('live-rejected-download').href, '/api/live/20261120-a3f47b12c9d0/download?kind=rejected');
const datasets = ['cicids2017', 'cicddos2019'].map((id) => ({ id,
  labels: Object.keys(JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'bundles', id, 'label_mapping.json'), 'utf8').replace(/^\uFEFF/, ''))),
  models: [{ id: 'A2_tcn_attention', name: 'A2' }] }));
context.fixtureCatalog = { datasets };
run('state.catalog=fixtureCatalog; state.live.active=false;');
const flow = (id, source_ip = '192.168.1.11', destination_ip = '10.0.0.1', predicted_label = 'BENIGN') => ({
  flow_id: id, source_row: id, source_ip, destination_ip, predicted_label, score: .8, valid_length: 1,
});
context.fixtureRows = [flow('one'), flow('two', '192.168.1.110'), flow('three', '192.168.1.11', '10.0.0.2', 'DDoS')];

(async () => {
  // Menus belong to the result dataset and do not change with the setup selector.
  run("resetResultFilters('csv','cicids2017'); $('dataset').value='cicddos2019'; updateDataset();");
  assert.deepEqual(nodes.get('csv-filter-label').options.map((option) => option.value), ['', ...datasets[0].labels]);
  assert.equal(nodes.get('csv-filter-label').options[0].textContent, 'Tất cả');
  run("resetResultFilters('live','cicddos2019');");
  assert.deepEqual(nodes.get('live-filter-label').options.map((option) => option.value), ['', ...datasets[1].labels]);
  run("$('live-filter-label').value='DrDoS_DNS'; populateFilterLabels('live','cicddos2019');");
  assert.equal(nodes.get('live-filter-label').value, 'DrDoS_DNS');

  assert.equal(run("matchesFilters(fixtureRows[0],{source_ip:'192.168.1.11'})"), true);
  assert.equal(run("matchesFilters(fixtureRows[1],{source_ip:'192.168.1.11'})"), false);
  assert.equal(run("matchesFilters(fixtureRows[0],{source_ip:'192.168.'})"), false);
  assert.equal(run("matchesFilters(fixtureRows[2],{destination_ip:'10.0.0.2',predicted_label:'DDoS'})"), true);
  assert.equal(run("matchesFilters(fixtureRows[2],{source_ip:'192.168.1.11',destination_ip:'10.0.0.1',predicted_label:'DDoS'})"), false);
  assert.equal(run("matchesFilters({'Source IP':'1.2.3.4','Destination IP':'5.6.7.8'},{source_ip:'1.2.3.4',destination_ip:'5.6.7.8'})"), true);

  // CSV submits trimmed criteria and resets to page 1 while leaving downloads untouched.
  run(`globalThis.urls=[]; api=async(url)=>{ urls.push(url); return {rows:[fixtureRows[0]],total:1,unfiltered_total:80}; };
    state.page=4; $('csv-filter-source').value=' 192.168.1.11 ';
    $('csv-filter-destination').value=' 10.0.0.1 '; $('csv-filter-label').value='BENIGN';`);
  await run("applyResultFilters('csv')");
  let query = new URL(context.urls.at(-1), 'http://localhost').searchParams;
  assert.equal(query.get('page'), '1');
  assert.equal(query.get('source_ip'), '192.168.1.11');
  assert.equal(query.get('destination_ip'), '10.0.0.1');
  assert.equal(query.get('predicted_label'), 'BENIGN');
  assert.equal(nodes.get('csv-filter-source').value, '192.168.1.11');
  assert.equal(nodes.get('table-count').textContent, '1 flow khớp / 80 flow');
  assert.equal(nodes.get('next-page').disabled, true);
  assert.equal(nodes.get('page-number').textContent, '1 / 1');
  assert.equal(nodes.get('download-link').href, '/api/jobs/20261120-a3f47b12c9d0/download');
  await run("applyResultFilters('csv',true)");
  query = new URL(context.urls.at(-1), 'http://localhost').searchParams;
  for (const key of ['source_ip', 'destination_ip', 'predicted_label']) assert.equal(query.has(key), false);
  assert.deepEqual(json('state.csvFilters'), { source_ip: '', destination_ip: '', predicted_label: '' });
  let prevented = false;
  nodes.get('csv-filters').dispatch('submit', { preventDefault() { prevented = true; } });
  await tick();
  assert.equal(prevented, true);
  run("api=async()=>({rows:[],total:0,unfiltered_total:80});");
  await run("applyResultFilters('csv')");
  assert.equal(bodyTexts('results-body')[0], 'Không có flow phù hợp với bộ lọc');
  assert.equal(nodes.get('results-body').children[0].children[0].colSpan, 8);
  assert.equal(nodes.get('previous-page').disabled, true);
  assert.equal(nodes.get('next-page').disabled, true);

  // Stale filter/page responses, errors and previous-job results cannot overwrite newer results.
  run('globalThis.requests=[]; api=(url)=>new Promise((resolve,reject)=>requests.push({url,resolve,reject}));');
  const first = run('loadPage(2)');
  const latest = run("$('csv-filter-source').value='192.168.1.110'; applyResultFilters('csv')");
  context.requests[1].resolve({ rows: [context.fixtureRows[1]], total: 1, unfiltered_total: 80 });
  await latest;
  const expectedNew = bodyTexts('results-body');
  context.requests[0].resolve({ rows: [context.fixtureRows[0]], total: 80, unfiltered_total: 80 });
  await first;
  assert.deepEqual(bodyTexts('results-body'), expectedNew);
  assert.equal(run('state.page'), 1);
  const oldError = run('loadPage(2)');
  const newResult = run('loadPage(1)');
  context.requests[3].resolve({ rows: [context.fixtureRows[1]], total: 1, unfiltered_total: 80 });
  await newResult;
  context.requests[2].reject(new Error('stale network failure'));
  await oldError;
  assert.equal(nodes.get('global-error').hidden, true);
  const oldJob = run('loadPage(2)');
  run("state.jobId='20261121-bbbbbbbbbbbb'; resetResultFilters('csv','cicddos2019');");
  const currentJob = run('loadPage()');
  context.requests[5].resolve({ rows: [context.fixtureRows[2]], total: 1, unfiltered_total: 1 });
  await currentJob;
  const expectedJob = bodyTexts('results-body');
  context.requests[4].resolve({ rows: [context.fixtureRows[0]], total: 50 });
  await oldJob;
  assert.deepEqual(bodyTexts('results-body'), expectedJob);
  assert.equal(nodes.get('csv-filter-source').value, '');
  assert.deepEqual(nodes.get('csv-filter-label').options.map((option) => option.value), ['', ...datasets[1].labels]);

  // Live filters retain all cached records and work without new packets.
  run(`state.live.rows=[]; state.live.cursor=3; resetResultFilters('live','cicids2017');
    renderLiveRows(fixtureRows,90); $('live-filter-source').value=' 192.168.1.11 ';
    $('live-filter-destination').value='10.0.0.1'; $('live-filter-label').value='BENIGN';`);
  await run("applyResultFilters('live')");
  assert.equal(nodes.get('live-table-count').textContent, '1 khớp / 3 trên web / 90 toàn phiên');
  assert.equal(bodyTexts('live-results-body').length, 1);
  assert.equal(run('state.live.rows.length'), 3);
  assert.equal(run('state.live.cursor'), 3);
  context.moreRows = [flow('four'), flow('five', '192.168.1.110')];
  run('renderLiveRows(moreRows,92);');
  assert.equal(nodes.get('live-table-count').textContent, '2 khớp / 5 trên web / 92 toàn phiên');
  assert.match(bodyTexts('live-results-body')[0], /^four/);
  nodes.get('live-clear-filters').dispatch('click');
  await tick();
  assert.equal(bodyTexts('live-results-body').length, 5);
  assert.equal(nodes.get('live-table-count').textContent, '5 khớp / 5 trên web / 92 toàn phiên');
  run("$('live-filter-source').value='not-present';");
  await run("applyResultFilters('live')");
  assert.equal(bodyTexts('live-results-body')[0], 'Không có flow phù hợp với bộ lọc');
  assert.equal(nodes.get('live-results-body').children[0].children[0].colSpan, 7);

  // Actual pollLive consumes unfiltered cursor rows and preserves the current filter.
  run(`state.live.id='20261121-cccccccccccc'; state.live.rows=fixtureRows.slice(0,2); state.live.cursor=2;
    state.live.filters={source_ip:'192.168.1.11',destination_ip:'',predicted_label:''};
    globalThis.pollUrls=[]; api=async(url)=>{ pollUrls.push(url);
      return url.includes('/results?') ? {rows:moreRows,total:4,next_cursor:4}
        : {id:state.live.id,status:'running',session_quality:'degraded',total:4,counters:{prediction_count:4},distribution:{BENIGN:4}};
    };`);
  await run('pollLive()');
  run('clearTimeout(state.live.timer);');
  assert.equal(run('state.live.cursor'), 4);
  assert.equal(run('state.live.rows.length'), 4);
  assert.deepEqual(json('state.live.filters'), { source_ip: '192.168.1.11', destination_ip: '', predicted_label: '' });
  assert.equal(nodes.get('live-table-count').textContent, '2 khớp / 4 trên web / 4 toàn phiên');
  assert.match(context.pollUrls[1], /after=2&limit=500$/);
  assert.doesNotMatch(context.pollUrls[1], /source_ip|destination_ip|predicted_label/);
  assert.equal(nodes.get('live-stop').disabled, false);
  run(`api=async(url)=>url.includes('/results?') ? {rows:[],total:4,next_cursor:4}
    : {id:state.live.id,status:'completed',session_quality:'degraded',total:4,counters:{prediction_count:4},distribution:{BENIGN:4}};`);
  await run('pollLive()');
  assert.equal(run('state.live.rows.length'), 4);
  assert.equal(nodes.get('live-stop').disabled, true);
  await run("applyResultFilters('live',true)");
  assert.equal(bodyTexts('live-results-body').length, 4);
  context.manyRows = Array.from({ length: 2005 }, (_, index) => flow(`cap-${index}`));
  run('state.live.rows=[]; renderLiveRows(manyRows,9000);');
  assert.equal(run('state.live.rows.length'), 2000);
  assert.equal(run('state.live.rows[0].flow_id'), 'cap-5');
  assert.equal(nodes.get('live-table-count').textContent, '2.000 khớp / 2.000 trên web / 9.000 toàn phiên');

  run(`globalThis.realPollLive=pollLive; pollLive=async()=>{};
    $('live-filter-source').value='1.2.3.4'; state.live.filters={source_ip:'1.2.3.4'};
    attachLive({id:'20261121-dddddddddddd',dataset:'cicddos2019',model:'A2_tcn_attention',status:'completed',total:0});`);
  assert.equal(nodes.get('live-filter-source').value, '');
  assert.equal(run('state.live.rows.length'), 0);
  assert.deepEqual(json('state.live.filters'), { source_ip: '', destination_ip: '', predicted_label: '' });
  assert.deepEqual(nodes.get('live-filter-label').options.map((option) => option.value), ['', ...datasets[1].labels]);
  for (const id of ['live-context', 'live-quality', 'live-gate']) assert.doesNotMatch(nodes.get(id).textContent, /thử nghiệm|demo/i);
  const html = fs.readFileSync(path.join(__dirname, '..', 'static', 'index.html'), 'utf8');
  assert.doesNotMatch(html, /thử nghiệm|demo môn học|LOCAL DEMO/i);
  assert.match(html, />LOCAL</);
  assert.match(html, />Bắt đầu Live predict</);
  await run(`state.live.active=false; $('live-dataset').value='cicddos2019'; updateLiveControls();
    renderLiveSnapshot = () => {}; restoreLiveSelection = () => {}; pollLive = async () => {};
    api = async (url, options) => { globalThis.posted = JSON.parse(options.body); return {id:'fixture'}; };
    startLive();`);
  assert.equal(context.posted.mode, 'predict_experimental');
  assert.equal(context.posted.interface_id, 'selected-interface');
  assert.equal(context.posted.dataset, 'cicddos2019');
  console.log('Frontend gates, CSV filters/paging/races, Live filters/polling/cache, labels and UI copy: PASS');
})().catch((error) => { console.error(error); process.exitCode = 1; });
