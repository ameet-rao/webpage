/**
 * Daily Dump — Google Apps Script backend.
 *
 * Deploy: Extensions ▸ Apps Script (or script.google.com ▸ New project), paste this file,
 * run `setup` once, then Deploy ▸ New deployment ▸ Web app
 *   Execute as: Me · Who has access: Anyone
 *
 * Storage (all in your own Drive, private):
 *   Daily Dump/
 *     Daily Dump DB          (Sheet: inbox / results / notes)
 *     Daily Dump Thumbs      (Sheet: small preview images, kept out of the DB so the agent never reads them)
 *     screenshots/YYYY-MM-DD/ (full-size uploads)
 *     agent/queue.json       (written every 5 min: what the evening agent should process)
 *     outbox/                (the agent drops run-*.json files here; imported every 5 min)
 */

const TZ = 'America/New_York';
const MAX_QUEUE = 40;
const TABS = {
  inbox: ['id', 'date', 'created_at', 'type', 'content', 'intent', 'status', 'error'],
  results: ['id', 'inbox_id', 'date', 'title', 'url', 'category', 'rating', 'bullets', 'sources', 'confidence', 'done'],
  notes: ['date', 'raw_notes', 'summary', 'events_created', 'processed_at', 'updated_at'],
};

/* ------------------------------------------------------------------ setup */

function setup() {
  const p = props_();
  const root = folder_('ROOT_ID', () => {
    const it = DriveApp.getFoldersByName('Daily Dump');
    return it.hasNext() ? it.next() : DriveApp.createFolder('Daily Dump');
  });
  const sub = (key, name, parent) => folder_(key, () => {
    const it = parent.getFoldersByName(name);
    return it.hasNext() ? it.next() : parent.createFolder(name);
  });
  sub('SHOTS_ID', 'screenshots', root);
  sub('AGENT_ID', 'agent', root);
  const outbox = sub('OUTBOX_ID', 'outbox', root);
  sub('IMPORTED_ID', 'imported', outbox);

  if (!p.getProperty('SHEET_ID')) {
    const ss = SpreadsheetApp.create('Daily Dump DB');
    DriveApp.getFileById(ss.getId()).moveTo(root);
    p.setProperty('SHEET_ID', ss.getId());
  }
  const ss = SpreadsheetApp.openById(p.getProperty('SHEET_ID'));
  Object.keys(TABS).forEach((name) => {
    const sh = ss.getSheetByName(name) || ss.insertSheet(name);
    sh.getRange('A:Z').setNumberFormat('@'); // keep dates & booleans as plain text
    if (sh.getLastRow() === 0) {
      sh.appendRow(TABS[name]);
      sh.setFrozenRows(1);
      sh.getRange(1, 1, 1, TABS[name].length).setFontWeight('bold');
    }
  });
  const def = ss.getSheetByName('Sheet1');
  if (def && ss.getSheets().length > 1) ss.deleteSheet(def);

  if (!p.getProperty('THUMBS_ID')) {
    const t = SpreadsheetApp.create('Daily Dump Thumbs');
    DriveApp.getFileById(t.getId()).moveTo(root);
    const sh = t.getSheets()[0].setName('thumbs');
    sh.getRange('A:C').setNumberFormat('@');
    sh.appendRow(['id', 'date', 'thumb']);
    p.setProperty('THUMBS_ID', t.getId());
  }

  if (!p.getProperty('KEY')) {
    p.setProperty('KEY', (Utilities.getUuid() + Utilities.getUuid()).replace(/-/g, ''));
  }

  ScriptApp.getProjectTriggers()
    .filter((t) => t.getHandlerFunction() === 'tick')
    .forEach((t) => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('tick').timeBased().everyMinutes(5).create();
  tick();

  Logger.log('✅ Daily Dump is set up.');
  Logger.log('Secret key (paste into the app + iOS Shortcut): ' + p.getProperty('KEY'));
  Logger.log('Outbox folder ID (for the agent prompt): ' + p.getProperty('OUTBOX_ID'));
  Logger.log('Root folder: https://drive.google.com/drive/folders/' + p.getProperty('ROOT_ID'));
}

/** Runs every 5 minutes: import the agent's results, then refresh agent/queue.json. */
function tick() {
  withLock_(() => {
    importOutbox_();
    exportQueue_();
  });
}

/* ------------------------------------------------------------------ http */

function doGet(e) {
  return handle_(() => {
    const q = e.parameter || {};
    auth_(q.key);
    switch (q.action) {
      case 'ping': return { ok: true };
      case 'day': return day_(q.date || today_());
      case 'days': return { ok: true, days: days_() };
      default: throw new Error('unknown action');
    }
  });
}

function doPost(e) {
  return handle_(() => {
    let b = {};
    try { b = JSON.parse((e.postData && e.postData.contents) || '{}'); } catch (err) { b = {}; }
    b = Object.assign({}, e.parameter || {}, b);
    auth_(b.key);
    if (b.action === 'process') return process_();
    return withLock_(() => {
      switch (b.action || 'add') {
        case 'add': return add_(b);
        case 'update': return update_(b);
        case 'delete': return remove_(b);
        case 'notes': return notes_(b);
        case 'check': return check_(b);
        case 'ping': return { ok: true };
        default: throw new Error('unknown action');
      }
    });
  });
}

function handle_(fn) {
  let out;
  try { out = fn(); } catch (err) { out = { ok: false, error: String(err && err.message || err) }; }
  return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON);
}

function auth_(key) {
  const real = props_().getProperty('KEY');
  if (!real || !key || String(key) !== real) throw new Error('unauthorized');
}

/* ------------------------------------------------------------------ routes */

function day_(date) {
  try { importOutbox_(); } catch (err) { /* never block reads */ }
  const inbox = rows_(sheet_('inbox')).filter((r) => r.date === date);
  const results = rows_(sheet_('results')).filter((r) => r.date === date);
  const note = rows_(sheet_('notes')).find((r) => r.date === date) || null;
  const thumbs = thumbsFor_(date);

  // Images added by the iOS Shortcut arrive without a thumbnail: backfill a couple per request.
  let budget = 2;
  inbox.forEach((r) => {
    if (r.type === 'image' && !thumbs[r.id] && budget-- > 0) {
      try {
        const blob = DriveApp.getFileById(r.content).getThumbnail();
        if (blob) {
          const t = 'data:image/png;base64,' + Utilities.base64Encode(blob.getBytes());
          if (t.length < 49000) { saveThumb_(r.id, date, t); thumbs[r.id] = t; }
        }
      } catch (err) { /* thumbnail not ready yet */ }
    }
  });

  return {
    ok: true,
    date: date,
    inbox: inbox.map((r) => ({
      id: r.id, date: r.date, created_at: r.created_at, type: r.type, content: r.content,
      intent: r.intent, status: r.status || 'new', error: r.error, thumb: thumbs[r.id] || '',
    })),
    results: results.map((r) => ({
      id: r.id, inbox_id: r.inbox_id, date: r.date, title: r.title, url: r.url, category: r.category,
      rating: r.rating, bullets: r.bullets, sources: r.sources, confidence: r.confidence || 'high',
      done: bool_(r.done),
    })),
    notes: note && {
      date: note.date, raw_notes: note.raw_notes, summary: note.summary,
      events_created: note.events_created, processed_at: note.processed_at,
    },
  };
}

function days_() {
  const map = {};
  const get = (d) => (map[d] = map[d] || { date: d, items: 0, results: 0, done: 0, notes: false, processed: false });
  rows_(sheet_('inbox')).forEach((r) => { if (r.date) get(r.date).items++; });
  rows_(sheet_('results')).forEach((r) => {
    if (!r.date) return;
    const d = get(r.date); d.results++; if (bool_(r.done)) d.done++;
  });
  rows_(sheet_('notes')).forEach((r) => {
    if (!r.date) return;
    const d = get(r.date); d.notes = !!r.raw_notes; d.processed = !!r.processed_at;
  });
  return Object.keys(map).sort().reverse().map((k) => map[k]);
}

function add_(b) {
  const sh = sheet_('inbox');
  const id = b.id || Utilities.getUuid();
  if (findRow_(sh, 'id', id)) return { ok: true, id: id, duplicate: true };

  const date = b.date || today_();
  let type = b.type || detect_(b.content || b.url || b.text || '');
  let content = String(b.content || b.url || b.text || '').trim();

  if (type === 'image') {
    const b64 = content.replace(/^data:[^,]+,/, '');
    const mime = b.mime || 'image/jpeg';
    const blob = Utilities.newBlob(Utilities.base64Decode(b64), mime, id + (mime === 'image/png' ? '.png' : '.jpg'));
    const file = dateFolder_(date).createFile(blob);
    content = file.getId();
    if (b.thumb && String(b.thumb).length < 49000) saveThumb_(id, date, b.thumb);
  } else if (type === 'link' && !/^https?:\/\//i.test(content)) {
    content = 'https://' + content;
  }

  const row = {
    id: id, date: date, created_at: b.created_at || new Date().toISOString(),
    type: type, content: content, intent: b.intent || '', status: 'new', error: '',
  };
  sh.appendRow(TABS.inbox.map((c) => row[c]));
  return { ok: true, id: id, content: content };
}

function update_(b) {
  const sh = sheet_('inbox');
  const r = findRow_(sh, 'id', b.id);
  if (!r) throw new Error('not found');
  if ('intent' in b) setCell_(sh, r, 'inbox', 'intent', b.intent || '');
  return { ok: true };
}

function remove_(b) {
  const sh = sheet_('inbox');
  const r = findRow_(sh, 'id', b.id);
  if (r) sh.deleteRow(r);
  return { ok: true };
}

function notes_(b) {
  const sh = sheet_('notes');
  const date = b.date || today_();
  const now = new Date().toISOString();
  const r = findRow_(sh, 'date', date);
  if (r) {
    setCell_(sh, r, 'notes', 'raw_notes', b.raw_notes || '');
    setCell_(sh, r, 'notes', 'updated_at', now);
  } else {
    const row = { date: date, raw_notes: b.raw_notes || '', summary: '', events_created: '', processed_at: '', updated_at: now };
    sh.appendRow(TABS.notes.map((c) => row[c]));
  }
  return { ok: true };
}

function check_(b) {
  const sh = sheet_('results');
  const r = findRow_(sh, 'id', b.result_id);
  if (!r) throw new Error('not found');
  setCell_(sh, r, 'results', 'done', bool_(b.done) ? 'TRUE' : 'FALSE');
  return { ok: true };
}

/* ------------------------------------------------------------------ process now */

/**
 * "Process now": refresh agent/queue.json, then fire the Claude scheduled task through its API trigger.
 * Needs two Script Properties (Project Settings ▸ Script properties):
 *   FIRE_URL   = https://api.anthropic.com/v1/claude_code/routines/trig_…/fire
 *   FIRE_TOKEN = the token shown once when you add the API trigger
 */
function process_() {
  tick();
  const p = props_();
  const url = p.getProperty('FIRE_URL');
  const token = p.getProperty('FIRE_TOKEN');
  if (!url || !token) return { ok: true, fired: false, reason: 'not_configured' };
  const res = UrlFetchApp.fetch(url, {
    method: 'post',
    contentType: 'application/json',
    headers: {
      Authorization: 'Bearer ' + token,
      'anthropic-beta': 'experimental-cc-routine-2026-04-01',
      'anthropic-version': '2023-06-01',
    },
    payload: JSON.stringify({ text: 'Manual "Process now" from the Daily Dump app. queue.json was just refreshed.' }),
    muteHttpExceptions: true,
  });
  const code = res.getResponseCode();
  if (code === 429) throw new Error('Claude is rate-limiting runs, try again in a bit');
  if (code === 401 || code === 403) throw new Error('FIRE_TOKEN was rejected, regenerate it');
  if (code >= 300) throw new Error('Claude returned ' + code);
  let j = {};
  try { j = JSON.parse(res.getContentText()); } catch (err) { /* ignore */ }
  return { ok: true, fired: true, session_url: j.claude_code_session_url || '' };
}

/** Run this once from the editor after adding FIRE_URL / FIRE_TOKEN: approves the new permission and fires a test run. */
function testProcess() {
  Logger.log(JSON.stringify(process_()));
}

/* ------------------------------------------------------------------ agent bridge */

/** Writes agent/queue.json with everything the evening run should look at. */
function exportQueue_() {
  const items = rows_(sheet_('inbox'))
    .filter((r) => !r.status || r.status === 'new')
    .slice(0, MAX_QUEUE)
    .map((r) => ({
      id: r.id, date: r.date, created_at: r.created_at, type: r.type, intent: r.intent || '',
      content: r.type === 'image' ? '' : r.content,
      image_file_id: r.type === 'image' ? r.content : undefined,
    }));
  const notes = rows_(sheet_('notes'))
    .filter((n) => n.raw_notes && (!n.processed_at || (n.updated_at && n.updated_at > n.processed_at)))
    .map((n) => ({ date: n.date, raw_notes: n.raw_notes, events_created: n.events_created || '[]', processed_at: n.processed_at || '' }));

  const payload = {
    timezone: TZ,
    today: today_(),
    outbox_folder_id: props_().getProperty('OUTBOX_ID'),
    pending_outbox_files: listFiles_(DriveApp.getFolderById(props_().getProperty('OUTBOX_ID')))
      .filter((f) => !/^ERROR/.test(f.getName())).map((f) => f.getName()),
    items: items,
    notes: notes,
  };
  const body = JSON.stringify(payload, null, 2);
  const hash = Utilities.base64Encode(Utilities.computeDigest(Utilities.DigestAlgorithm.MD5, body.replace(/"today": "[^"]+"/, '')));
  const p = props_();
  if (p.getProperty('QUEUE_HASH') === hash && p.getProperty('QUEUE_DAY') === today_()) return;

  const folder = DriveApp.getFolderById(p.getProperty('AGENT_ID'));
  const it = folder.getFilesByName('queue.json');
  if (it.hasNext()) it.next().setContent(body);
  else folder.createFile('queue.json', body, MimeType.PLAIN_TEXT);
  p.setProperty('QUEUE_HASH', hash);
  p.setProperty('QUEUE_DAY', today_());
}

/** Imports every run-*.json the agent dropped in outbox/, then moves it to outbox/imported/. */
function importOutbox_() {
  const p = props_();
  const outbox = DriveApp.getFolderById(p.getProperty('OUTBOX_ID'));
  const imported = DriveApp.getFolderById(p.getProperty('IMPORTED_ID'));
  listFiles_(outbox).forEach((f) => {
    if (/^ERROR/.test(f.getName())) return;
    try {
      const text = f.getMimeType() === MimeType.GOOGLE_DOCS
        ? DocumentApp.openById(f.getId()).getBody().getText()
        : f.getBlob().getDataAsString();
      const json = JSON.parse(text.replace(/^\s*```(?:json)?/i, '').replace(/```\s*$/, '').trim());
      applyRun_(json);
      f.moveTo(imported);
    } catch (err) {
      f.setName('ERROR - ' + f.getName() + ' - ' + String(err.message || err).slice(0, 80));
    }
  });
}

function applyRun_(run) {
  const inboxSh = sheet_('inbox');
  const resSh = sheet_('results');
  const inbox = rows_(inboxSh);
  const byId = {};
  inbox.forEach((r) => (byId[r.id] = r));
  const existing = rows_(resSh);
  const seen = {};
  existing.forEach((r) => { seen[r.id] = 1; seen[r.inbox_id + '|' + String(r.title).toLowerCase()] = 1; });

  const list = (v) => (Array.isArray(v) ? v.filter(Boolean).join('\n') : String(v || ''));
  const out = [];
  (run.results || []).forEach((r) => {
    const src = byId[r.inbox_id] || {};
    const id = r.id || Utilities.getUuid();
    const dedupe = r.inbox_id + '|' + String(r.title || '').toLowerCase();
    if (seen[id] || seen[dedupe]) return;
    seen[id] = seen[dedupe] = 1;
    const row = {
      id: id, inbox_id: r.inbox_id || '', date: r.date || src.date || run.date || today_(),
      title: r.title || '', url: r.url || '', category: r.category || 'Other', rating: r.rating || '',
      bullets: list(r.bullets).split('\n').slice(0, 3).join('\n'), sources: list(r.sources),
      confidence: r.confidence === 'low' ? 'low' : 'high', done: 'FALSE',
    };
    out.push(TABS.results.map((c) => row[c]));
  });
  if (out.length) resSh.getRange(resSh.getLastRow() + 1, 1, out.length, TABS.results.length).setValues(out);

  const status = run.inbox_status || {};
  Object.keys(status).forEach((id) => {
    const r = byId[id];
    if (!r) return;
    const v = typeof status[id] === 'string' ? { status: status[id] } : status[id];
    setCell_(inboxSh, r._row, 'inbox', 'status', v.status || 'processed');
    if (v.error || v.reason) setCell_(inboxSh, r._row, 'inbox', 'error', v.error || v.reason);
  });

  const notes = Array.isArray(run.notes) ? run.notes : run.notes ? [run.notes] : [];
  const nSh = sheet_('notes');
  notes.forEach((n) => {
    const date = n.date || run.date || today_();
    let r = findRow_(nSh, 'date', date);
    if (!r) { nSh.appendRow(TABS.notes.map((c) => (c === 'date' ? date : ''))); r = nSh.getLastRow(); }
    if (n.summary != null) setCell_(nSh, r, 'notes', 'summary', n.summary);
    if (n.events_created != null) setCell_(nSh, r, 'notes', 'events_created',
      typeof n.events_created === 'string' ? n.events_created : JSON.stringify(n.events_created));
    setCell_(nSh, r, 'notes', 'processed_at', n.processed_at || new Date().toISOString());
  });
}

/* ------------------------------------------------------------------ helpers */

function props_() { return PropertiesService.getScriptProperties(); }

function folder_(key, make) {
  const p = props_();
  const id = p.getProperty(key);
  if (id) { try { return DriveApp.getFolderById(id); } catch (err) { /* recreate */ } }
  const f = make();
  p.setProperty(key, f.getId());
  return f;
}

function sheet_(name) {
  const ss = SpreadsheetApp.openById(props_().getProperty('SHEET_ID'));
  return ss.getSheetByName(name);
}

function rows_(sh) {
  const values = sh.getDataRange().getValues();
  const head = values.shift() || [];
  return values.map((r, i) => {
    const o = { _row: i + 2 };
    head.forEach((k, j) => {
      let v = r[j];
      if (v instanceof Date) v = k === 'date' ? Utilities.formatDate(v, TZ, 'yyyy-MM-dd') : v.toISOString();
      o[k] = v === null || v === undefined ? '' : (typeof v === 'boolean' ? (v ? 'TRUE' : 'FALSE') : String(v));
    });
    return o;
  }).filter((o) => o.id || o.date);
}

function findRow_(sh, col, value) {
  if (!value) return 0;
  const head = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
  const c = head.indexOf(col) + 1;
  if (!c || sh.getLastRow() < 2) return 0;
  const hit = sh.getRange(2, c, sh.getLastRow() - 1, 1).createTextFinder(String(value)).matchEntireCell(true).findNext();
  return hit ? hit.getRow() : 0;
}

function setCell_(sh, row, tab, col, value) {
  sh.getRange(row, TABS[tab].indexOf(col) + 1).setValue(value);
}

function thumbsSheet_() { return SpreadsheetApp.openById(props_().getProperty('THUMBS_ID')).getSheetByName('thumbs'); }

function thumbsFor_(date) {
  const sh = thumbsSheet_();
  const out = {};
  if (sh.getLastRow() < 2) return out;
  sh.getRange(2, 2, sh.getLastRow() - 1, 1).createTextFinder(date).matchEntireCell(true).findAll().forEach((cell) => {
    const v = sh.getRange(cell.getRow(), 1, 1, 3).getValues()[0];
    out[v[0]] = v[2];
  });
  return out;
}

function saveThumb_(id, date, thumb) { thumbsSheet_().appendRow([id, date, thumb]); }

function dateFolder_(date) {
  const shots = DriveApp.getFolderById(props_().getProperty('SHOTS_ID'));
  const it = shots.getFoldersByName(date);
  return it.hasNext() ? it.next() : shots.createFolder(date);
}

function listFiles_(folder) {
  const out = [];
  const it = folder.getFiles();
  while (it.hasNext()) out.push(it.next());
  return out;
}

function withLock_(fn) {
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try { return fn(); } finally { lock.releaseLock(); }
}

function today_() { return Utilities.formatDate(new Date(), TZ, 'yyyy-MM-dd'); }
function bool_(v) { return v === true || String(v).toUpperCase() === 'TRUE'; }

function detect_(s) {
  s = String(s).trim();
  if (/github\.com\/[^/\s]+\/[^/\s]+/i.test(s) || /^[\w.-]+\/[\w.-]+$/.test(s)) return 'repo';
  if (/^https?:\/\//i.test(s) || /^(www\.)?[\w-]+(\.[\w-]+)+(\/\S*)?$/i.test(s)) return 'link';
  return 'text';
}
