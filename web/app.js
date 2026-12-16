/* Basalt Deck 2.0 — frontend application (no dependencies, offline friendly) */
(() => {
'use strict';

/* ============================================================================
   Icons
   ============================================================================ */
const ICONS = {
  dashboard: '<rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/>',
  cube: '<path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/>',
  gauge: '<path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/>',
  chat: '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/><path d="M8 9h8"/><path d="M8 13h5"/>',
  terminal: '<path d="m4 17 6-6-6-6"/><path d="M12 19h8"/>',
  plug: '<path d="M12 22v-5"/><path d="M9 8V2"/><path d="M15 8V2"/><path d="M18 8v5a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V8Z"/>',
  settings: '<path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/>',
  power: '<path d="M12 2v10"/><path d="M18.4 6.6a9 9 0 1 1-12.77.04"/>',
  moon: '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/>',
  menu: '<path d="M4 6h16"/><path d="M4 12h16"/><path d="M4 18h16"/>',
  play: '<path d="m6 3 14 9-14 9V3Z"/>',
  stop: '<rect x="5" y="5" width="14" height="14" rx="2"/>',
  refresh: '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M3 21v-5h5"/>',
  zap: '<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8Z"/>',
  cpu: '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 1v3"/><path d="M15 1v3"/><path d="M9 20v3"/><path d="M15 20v3"/><path d="M20 9h3"/><path d="M20 14h3"/><path d="M1 9h3"/><path d="M1 14h3"/>',
  memory: '<path d="M6 19v-3"/><path d="M10 19v-3"/><path d="M14 19v-3"/><path d="M18 19v-3"/><path d="M8 11V9"/><path d="M16 11V9"/><path d="M12 11V9"/><path d="M2 15h20"/><path d="M2 7a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v1.1a2 2 0 0 0 0 3.837V17a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-5.1a2 2 0 0 0 0-3.837Z"/>',
  clock: '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
  copy: '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>',
  check: '<path d="M20 6 9 17l-5-5"/>',
  'check-circle': '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
  'alert-triangle': '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
  info: '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
  x: '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
  plus: '<path d="M5 12h14"/><path d="M12 5v14"/>',
  trash: '<path d="M3 6h18"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/><path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><path d="M10 11v6"/><path d="M14 11v6"/>',
  'chevron-down': '<path d="m6 9 6 6 6-6"/>',
  'chevron-right': '<path d="m9 18 6-6-6-6"/>',
  search: '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
  download: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/>',
  folder: '<path d="m6 14 1.5-2.9A2 2 0 0 1 9.24 10H20a2 2 0 0 1 1.94 2.5l-1.54 6a2 2 0 0 1-1.95 1.5H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h3.9a2 2 0 0 1 1.69.9l.81 1.2a2 2 0 0 0 1.67.9H18a2 2 0 0 1 2 2v2"/>',
  shield: '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
  key: '<path d="m15.5 7.5 2.3 2.3a1 1 0 0 0 1.4 0l2.1-2.1a1 1 0 0 0 0-1.4L19 4"/><path d="m21 2-9.6 9.6"/><circle cx="7.5" cy="15.5" r="5.5"/>',
  sparkles: '<path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3Z"/><path d="M5 3v4"/><path d="M3 5h4"/>',
  send: '<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
  bot: '<rect x="3" y="8" width="18" height="12" rx="3"/><path d="M12 8V4"/><circle cx="12" cy="3" r="1"/><path d="M8 14h.01"/><path d="M16 14h.01"/><path d="M9 17h6"/>',
  user: '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
  'arrow-up-right': '<path d="M7 17 17 7"/><path d="M7 7h10v10"/>',
  save: '<path d="M15.2 3a2 2 0 0 1 1.4.6l3.8 3.8a2 2 0 0 1 .6 1.4V19a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/><path d="M17 21v-7a1 1 0 0 0-1-1H8a1 1 0 0 0-1 1v7"/><path d="M7 3v4a1 1 0 0 0 1 1h7"/>',
  eye: '<path d="M2.06 12.35a1 1 0 0 1 0-.7 10.75 10.75 0 0 1 19.88 0 1 1 0 0 1 0 .7 10.75 10.75 0 0 1-19.88 0"/><circle cx="12" cy="12" r="3"/>',
  'eye-off': '<path d="M10.73 5.08A10.43 10.43 0 0 1 12 5c7 0 10 7 10 7a13.16 13.16 0 0 1-1.67 2.68"/><path d="M6.61 6.61A13.53 13.53 0 0 0 2 12s3 7 10 7a9.74 9.74 0 0 0 5.39-1.61"/><path d="M14.12 14.12a3 3 0 1 1-4.24-4.24"/><path d="m2 2 20 20"/>',
  book: '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H19a1 1 0 0 1 1 1v18a1 1 0 0 1-1 1H6.5a1 1 0 0 1 0-5H20"/>',
  code: '<path d="m16 18 6-6-6-6"/><path d="m8 6-6 6 6 6"/>',
  layers: '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
  'hard-drive': '<path d="M22 12H2"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/><path d="M6 16h.01"/><path d="M10 16h.01"/>',
  thermometer: '<path d="M14 4v10.54a4 4 0 1 1-4 0V4a2 2 0 0 1 4 0Z"/>',
  activity: '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
  external: '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
  wifi: '<path d="M12 20h.01"/><path d="M2 8.82a15 15 0 0 1 20 0"/><path d="M5 12.859a10 10 0 0 1 14 0"/><path d="M8.5 16.429a5 5 0 0 1 7 0"/>',
  server: '<rect x="2" y="3" width="20" height="8" rx="2"/><rect x="2" y="13" width="20" height="8" rx="2"/><path d="M6 7h.01"/><path d="M6 17h.01"/>',
  lightbulb: '<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>',
  monitor: '<rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8"/><path d="M12 17v4"/>',
  wand: '<path d="m21.64 3.64-1.28-1.28a1.21 1.21 0 0 0-1.72 0L2.36 18.64a1.21 1.21 0 0 0 0 1.72l1.28 1.28a1.2 1.2 0 0 0 1.72 0L21.64 5.36a1.2 1.2 0 0 0 0-1.72"/><path d="m14 7 3 3"/><path d="M5 6v4"/><path d="M19 14v4"/><path d="M10 2v2"/><path d="M7 8H3"/><path d="M21 16h-4"/>',
  circle: '<circle cx="12" cy="12" r="9"/>',
  square: '<rect x="5" y="5" width="14" height="14" rx="2"/>',
  'rotate-ccw': '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/>',
  filter: '<path d="M22 3H2l8 9.46V19l4 2v-8.54L22 3z"/>',
  maximize: '<path d="M8 3H5a2 2 0 0 0-2 2v3"/><path d="M21 8V5a2 2 0 0 0-2-2h-3"/><path d="M3 16v3a2 2 0 0 0 2 2h3"/><path d="M16 21h3a2 2 0 0 0 2-2v-3"/>',
  'file-text': '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/>',
  link: '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>',
  sliders: '<path d="M4 21v-7"/><path d="M4 10V3"/><path d="M12 21v-9"/><path d="M12 8V3"/><path d="M20 21v-5"/><path d="M20 12V3"/><path d="M2 14h4"/><path d="M10 8h4"/><path d="M18 16h4"/>',
  rocket: '<path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/>',
};
function icon(name, cls = '') {
  const body = ICONS[name] || ICONS.circle;
  return `<svg class="ic ${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;
}
function hydrateIcons(root = document) {
  root.querySelectorAll('[data-ic]').forEach(el => { el.innerHTML = icon(el.dataset.ic); });
}

/* ============================================================================
   Small utilities
   ============================================================================ */
const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const clone = o => JSON.parse(JSON.stringify(o));
const sleep = ms => new Promise(r => setTimeout(r, ms));
const pad2 = n => String(n).padStart(2, '0');

function fmtGB(bytes, digits = 1) {
  if (bytes == null || isNaN(bytes)) return '—';
  return (Number(bytes) / 1073741824).toFixed(digits) + ' GB';
}
function fmtGBm(mib, digits = 1) {
  if (mib == null || isNaN(mib)) return '—';
  return (Number(mib) / 1024).toFixed(digits) + ' GB';
}
function fmtMiB(mib) {
  if (mib == null || isNaN(mib)) return '—';
  return Math.round(Number(mib)).toLocaleString('en-US') + ' MiB';
}
function fmtCtx(n) {
  n = Number(n || 0);
  if (!n) return '—';
  if (n >= 1048576) { const v = n / 1048576; return (Number.isInteger(v) ? v : v.toFixed(1)) + 'M'; }
  if (n >= 1024) { const v = n / 1024; return (Number.isInteger(v) ? v : v.toFixed(1)) + 'K'; }
  return String(n);
}
function fmtNum(n) { return Number(n || 0).toLocaleString('en-US'); }
function fmtDuration(sec) {
  sec = Math.max(0, Math.round(Number(sec || 0)));
  if (sec < 60) return `${sec} 秒`;
  if (sec < 3600) return `${Math.floor(sec / 60)} 分 ${sec % 60} 秒`;
  const h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60);
  return `${h} 小时 ${m} 分`;
}
function fmtTime(ts) {
  if (!ts) return '--:--:--';
  const d = new Date(Number(ts) * 1000);
  return `${pad2(d.getHours())}:${pad2(d.getMinutes())}:${pad2(d.getSeconds())}`;
}
function fmtDateTime(ts) {
  if (!ts) return '';
  const d = new Date(Number(ts) * 1000);
  return `${d.getMonth() + 1}/${d.getDate()} ${pad2(d.getHours())}:${pad2(d.getMinutes())}`;
}
function prettyModelName(stem) {
  let s = String(stem || '模型');
  s = s.replace(/[-_](NVFP4|MXFP8|INT8|FP8|Q8|Q6|Q4|STQ|BF16)$/i, ' · $1');
  return s;
}
function shortGpuName(name) {
  return String(name || 'GPU').replace(/^NVIDIA\s+/i, '').replace(/^GeForce\s+/i, '').replace(/^RTX\s+/i, 'RTX ');
}
function baseName(p) { return String(p || '').split(/[\\/]/).pop(); }
function normPath(p) { return String(p || '').replace(/\//g, '\\').toLowerCase(); }
function uniqueAlias(base, entries) {
  const used = new Set((entries || []).map(e => String(e.alias || '').toLowerCase()));
  let a = base || 'model', n = 2;
  while (used.has(a.toLowerCase())) { a = `${base}-${n}`; n++; }
  return a;
}

/* ============================================================================
   State
   ============================================================================ */
const VIEW_META = {
  dashboard: { title: '总览', sub: '一眼看清引擎、显存、内存和正在跑的模型' },
  models: { title: '模型与预设', sub: '选模型、套预设、加内存策略，剩下的交给 Deck' },
  preflight: { title: '内存预检', sub: '启动前先算清显存、内存和最大上下文，不赌运气' },
  chat: { title: '对话测试', sub: '直接和本地模型聊天，验证速度与回复质量' },
  monitor: { title: '实时监控', sub: '官方看板：预填充速度、请求详情、实时排队与专家分布' },
  logs: { title: '服务日志', sub: 'Basalt 的每一条输出都收在这里，排错不用翻终端' },
  connect: { title: '接入客户端', sub: '把本地模型接到 OpenAI / Anthropic 兼容的任意客户端' },
  settings: { title: '设置', sub: '引擎路径、模型目录、访问密钥与外观' },
};
const STATE_META = {
  stopped: { label: '未启动', tone: 'idle', icon: 'power', sub: '引擎待命中，点击启动即可开始推理' },
  starting: { label: '正在启动', tone: 'warn', icon: 'refresh', sub: '正在拉起 Basalt 服务，马上就好…' },
  loading: { label: '加载模型中', tone: 'warn', icon: 'layers', sub: '权重正在搬进显存与内存' },
  ready: { label: '服务已就绪', tone: 'ok', icon: 'zap', sub: '模型已加载，可以开始对话了' },
  external: { label: '已连接外部服务', tone: 'ok', icon: 'link', sub: '正在监控一个不是由 Deck 启动的 Basalt 服务' },
  stopping: { label: '正在停止', tone: 'warn', icon: 'refresh', sub: '正在释放显存与内存…' },
  error: { label: '启动失败', tone: 'danger', icon: 'alert-triangle', sub: '启动没有成功，看看下面的原因' },
};
const LOCAL_CHAT_KEY = 'bd-chats-v2';
const LOCAL_OPTS_KEY = 'bd-chat-opts-v1';

const S = {
  boot: null,
  status: null,
  draft: null,
  view: 'dashboard',
  preflight: null,
  preflightBusy: false,
  pfForm: null,
  preflightModelIdx: 0,
  doctor: null,
  doctorBusy: false,
  updates: null,
  updatesBusy: false,
  updateBusy: '',
  updateMsg: '',
  monitor: null,
  monitorAt: 0,
  monitorBusy: false,
  monitorReqKey: '',
  memMode: 'auto',
  activeModelIdx: 0,
  modelsExpanded: { 0: true },
  librarySearch: '',
  settingsForm: null,
  settingsDirty: false,
  theme: localStorage.getItem('bd-theme') || 'dark',
  logs: [],
  logsRunId: null,
  logsSeq: 0,
  logsFilter: 'all',
  logsSearch: '',
  logsFollow: true,
  logsLoading: false,
  samples: [],
  speedMemory: null,
  chatStore: null,
  chatStreaming: false,
  chatAbort: null,
  chatStreamTimer: null,
  chatOpts: { temperature: 0.7, maxTokens: 1024, stream: true },
  connectTab: 'openai',
  modal: null,
  previewText: '',
  dismissedChecklist: localStorage.getItem('bd-checklist-dismissed') === '1',
  draftDirty: false,
  draftVersion: 0,
  draftTimer: null,
  saveState: 'idle',
  pollTimer: null,
  pollBusy: false,
  prevState: null,
  keyRevealed: false,
  lastModelsSig: '',
  lastChatAvailability: null,
  initialized: false,
};

/* ============================================================================
   API
   ============================================================================ */
async function api(path, opts = {}) {
  const init = { method: opts.method || 'GET', headers: {} };
  if (opts.body !== undefined) {
    init.headers['Content-Type'] = 'application/json';
    init.body = JSON.stringify(opts.body);
  }
  let res;
  try {
    res = await fetch(path, init);
  } catch (e) {
    const err = new Error('无法连接本地服务，请确认 Basalt Deck 仍在运行');
    err.network = true;
    throw err;
  }
  const ct = res.headers.get('content-type') || '';
  let data = null;
  if (ct.includes('json')) { try { data = await res.json(); } catch (e) { data = null; } }
  else { data = await res.text(); }
  if (!res.ok) {
    const msg = (data && (data.message || (data.error && data.error.message) || (typeof data.error === 'string' ? data.error : ''))) || `请求失败 (${res.status})`;
    const err = new Error(msg);
    err.status = res.status;
    err.data = data;
    throw err;
  }
  return data;
}

/* ============================================================================
   Toasts & modals
   ============================================================================ */
function toast(message, type = 'info', title = '') {
  const root = $('#toastRoot');
  if (!root) return;
  const ic = { ok: 'check-circle', error: 'alert-triangle', warn: 'alert-triangle', info: 'info' }[type] || 'info';
  const el = document.createElement('div');
  el.className = `toast ${type}`;
  el.innerHTML = `<div class="t-ic">${icon(ic)}</div><div class="t-body">${title ? `<div class="t-title">${esc(title)}</div>` : ''}<div class="t-msg">${esc(message)}</div></div><button class="t-close" aria-label="关闭">${icon('x', 'ic-sm')}</button>`;
  root.appendChild(el);
  const remove = () => { el.classList.add('out'); setTimeout(() => el.remove(), 220); };
  el.querySelector('.t-close').addEventListener('click', remove);
  setTimeout(remove, type === 'error' ? 6200 : 3800);
}
async function copyText(text, okMsg = '已复制到剪贴板') {
  try {
    if (navigator.clipboard && window.isSecureContext) await navigator.clipboard.writeText(text);
    else {
      const ta = document.createElement('textarea');
      ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select(); document.execCommand('copy'); ta.remove();
    }
    toast(okMsg, 'ok');
  } catch (e) {
    toast('复制失败，请手动选择文本复制', 'error');
  }
}
function openModal({ title, subtitle = '', body = '', footer = '', wide = false }) {
  S.modal = { title, subtitle, body, footer, wide };
  renderModal();
}
function closeModal() { S.modal = null; const r = $('#modalRoot'); if (r) { r.className = 'modal-root'; r.innerHTML = ''; } }
function renderModal() {
  const root = $('#modalRoot');
  if (!root) return;
  if (!S.modal) { root.className = 'modal-root'; root.innerHTML = ''; return; }
  const m = S.modal;
  root.className = 'modal-root open';
  root.innerHTML = `<div class="modal-backdrop" data-action="close-modal"></div>
    <div class="modal ${m.wide ? 'wide' : ''}" role="dialog" aria-modal="true">
      <div class="modal-head"><div><h3>${esc(m.title)}</h3>${m.subtitle ? `<p>${esc(m.subtitle)}</p>` : ''}</div><button class="icon-btn" data-action="close-modal" aria-label="关闭">${icon('x')}</button></div>
      <div class="modal-body">${m.body}</div>
      ${m.footer ? `<div class="modal-foot">${m.footer}</div>` : ''}
    </div>`;
}

/* ============================================================================
   Theme
   ============================================================================ */
function applyTheme() {
  const actual = S.theme === 'system'
    ? (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')
    : S.theme;
  document.documentElement.dataset.theme = actual;
  const btn = $('#themeToggle');
  if (btn) btn.innerHTML = icon(actual === 'dark' ? 'sun' : 'moon');
}
function setTheme(theme, persist = true) {
  S.theme = theme;
  localStorage.setItem('bd-theme', theme);
  applyTheme();
  if (persist) { api('/api/settings', { method: 'PUT', body: { theme } }).then(res => { if (res && res.settings) S.boot.settings.theme = theme; }).catch(() => {}); }
}

/* ============================================================================
   Bootstrap & status polling
   ============================================================================ */
function applyBootstrap(res, opts = {}) {
  const keepDraft = opts.keepDraft && S.draft;
  S.boot = res;
  if (!keepDraft) {
    S.draft = clone(res.draft);
    const entries = S.draft.models || [];
    const si = entries.findIndex(m => m.alias === S.draft.start_model);
    S.activeModelIdx = si >= 0 ? si : Math.min(S.activeModelIdx || 0, Math.max(0, entries.length - 1));
    S.modelsExpanded = { [S.activeModelIdx]: true };
  }
  S.preflight = res.preflight || null;
  if (!S.draftDirty) S.saveState = 'idle';
  if (!S.settingsDirty) S.settingsForm = clone(res.settings);
}
async function loadBootstrap() {
  const res = await api('/api/bootstrap');
  applyBootstrap(res);
  if (res.settings && res.settings.theme && !localStorage.getItem('bd-theme')) S.theme = res.settings.theme;
  applyTheme();
  hydrateIcons();
}
const SPEED_MEM_KEY = 'bd-speed-v1';
function loadSpeedMem() {
  try {
    const o = JSON.parse(localStorage.getItem(SPEED_MEM_KEY) || 'null');
    if (o && o.last && Number(o.last.tok_s) > 0) S.speedMemory = o;
  } catch (e) {}
}
function saveSpeedMem() {
  try { localStorage.setItem(SPEED_MEM_KEY, JSON.stringify(S.speedMemory)); } catch (e) {}
}
function fmtAgo(sec) {
  const s = Math.max(0, Math.round(Number(sec) || 0));
  if (s < 5) return '刚刚';
  if (s < 60) return `${s} 秒前`;
  if (s < 3600) return `${Math.round(s / 60)} 分钟前`;
  if (s < 86400) return `${Math.round(s / 3600)} 小时前`;
  return `${Math.round(s / 86400)} 天前`;
}
// Speed summary: live while generating, otherwise the last finished request + session average/best.
function speedInfo() {
  const st = S.status || {};
  const live = liveMetrics();
  const totals = (live && live.totals) || {};
  const reqs = Array.isArray(live.requests) ? live.requests : [];
  const now = Number(st.server_time || (Date.now() / 1000));
  const liveTok = Number(live.tok_s || 0);
  const op = isOperational();
  const generating = op && live.state === 'generating' && liveTok > 0.05;
  let last = null, avg = null, best = null, count = 0;
  const lastReq = reqs.find(r => r && Number(r.decode_tok_s) > 0.01);
  if (op && lastReq) {
    last = {
      tok_s: Number(lastReq.decode_tok_s),
      tokens: Number(lastReq.output_tokens || 0),
      ttft_s: lastReq.ttft_s != null ? Number(lastReq.ttft_s) : null,
      prompt: Number(lastReq.prompt_tokens || 0),
      ago: Math.max(0, now - Number(lastReq.time || now)),
      time: Number(lastReq.time || 0),
    };
  }
  if (op) {
    const written = Number(totals.written || 0), decodeMs = Number(totals.decode_ms || 0);
    if (written > 0 && decodeMs > 0) avg = written / (decodeMs / 1000);
    const bd = live.best && live.best.decode;
    if (bd && Number(bd.tok_s) > 0) best = Number(bd.tok_s);
    count = Number(totals.requests || 0);
    if (last) {
      S.speedMemory = { last, avg, best, count, savedAt: Date.now() };
      saveSpeedMem();
    }
  }
  let fromMemory = false;
  if (!last && S.speedMemory && S.speedMemory.last) {
    last = S.speedMemory.last;
    if (avg == null) avg = S.speedMemory.avg;
    if (best == null) best = S.speedMemory.best;
    if (!count) count = S.speedMemory.count || 0;
    fromMemory = true;
  }
  return { liveTok, generating, last, avg, best, count, fromMemory, online: op, state: (live && live.state) || 'offline' };
}
// Short speed suffix for the chat header: live while generating, otherwise last + average.
function chatSpeedText() {
  const sp = speedInfo();
  if (!sp.online) return '';
  if (sp.generating) return ` · 实时 ${Math.round(sp.liveTok)} tok/s`;
  if (sp.last) return ` · 上次 ${Math.round(sp.last.tok_s)} tok/s${sp.avg ? `（平均 ${Math.round(sp.avg)}）` : ''}`;
  return '';
}
function serviceState() { return (S.status && S.status.service && S.status.service.state) || 'stopped'; }
function isOperational() { return ['ready', 'external'].includes(serviceState()); }
function isBusyState() { return ['starting', 'loading', 'stopping'].includes(serviceState()); }
function gpuList() { return (S.status && S.status.hardware && S.status.hardware.gpus) || []; }
function primaryGpu() { return gpuList()[0] || { name: 'GPU', mem_used_mib: 0, mem_total_mib: 0, util_pct: 0, temp_c: 0, power_w: 0 }; }
function liveMetrics() { return (S.status && S.status.live) || {}; }
function serverModels() { return (S.status && S.status.models) || []; }
function activeEntry() { return (S.draft && S.draft.models && S.draft.models[S.activeModelIdx]) || null; }
function startModelAlias() {
  const entries = (S.draft && S.draft.models) || [];
  if (!entries.length) return '';
  const want = String((S.draft && S.draft.start_model) || '');
  const hit = entries.find(m => m.alias === want);
  return hit ? hit.alias : entries[0].alias;
}
function entryByServerId(id) {
  const entries = (S.draft && S.draft.models) || [];
  const low = String(id || '').toLowerCase();
  if (!low) return null;
  let hit = entries.find(m => String(m.alias || '').toLowerCase() === low);
  if (hit) return hit;
  hit = entries.find(m => baseName(m.model).replace(/\.basalt$/i, '').toLowerCase() === low);
  if (hit) return hit;
  hit = entries.find(m => String(m.alias || '') && low.includes(String(m.alias).toLowerCase()));
  return hit || null;
}
function loadedModelAlias() {
  const cur = String((S.status && S.status.service && S.status.service.model) || '');
  const hit = entryByServerId(cur);
  return hit ? hit.alias : startModelAlias();
}
function entryByAlias(alias) { return (S.draft && S.draft.models || []).find(m => m.alias === alias) || null; }
function entryProfile(entry) {
  if (!entry) return { family: 'Basalt', kv: ['fp16', 'int8', 'nvfp4'], kv_default: 'fp16', ple: false, drafter: false, context_max: 1048576, vision: true };
  const scan = (S.boot.models || []).find(m => normPath(m.path) === normPath(entry.model));
  if (scan && scan.profile) return scan.profile;
  const n = String(entry.model || '').toLowerCase();
  if (n.includes('qwen4') || n.includes('flash-next')) return { family: 'Qwen4', kv: ['nvfp4', 'int8', 'fp16', 'k8v4', 'k8v5'], kv_default: 'nvfp4', ple: true, drafter: true, context_max: 1048576, vision: true };
  if (n.includes('deepseek')) return { family: 'DeepSeek', kv: ['fp8', 'fp16'], kv_default: 'fp8', ple: true, drafter: false, context_max: 1048576, vision: true };
  if (n.includes('gemma')) return { family: 'Gemma', kv: ['fp16', 'fp8'], kv_default: 'fp16', ple: false, drafter: false, context_max: 262144, vision: true };
  if (n.includes('qwen3.8') || n.includes('qwen3.6')) return { family: 'Qwen', kv: ['int8', 'nvfp4', 'fp16', 'k8v5'], kv_default: 'int8', ple: false, drafter: false, context_max: 262144, vision: true };
  return { family: 'Basalt', kv: ['fp16', 'int8', 'nvfp4'], kv_default: 'fp16', ple: false, drafter: false, context_max: 1048576, vision: true };
}
function modelStatus(alias) {
  const st = S.status;
  if (!st) return { text: '待启动', tone: '', raw: 'unloaded' };
  if (st.service.auth_error) return { text: '需要密钥', tone: 'warn', raw: 'auth' };
  if (['stopped', 'error'].includes(st.service.state)) return { text: '待启动', tone: '', raw: 'unloaded' };
  if (['starting', 'loading'].includes(st.service.state)) return { text: '加载中', tone: 'warn', raw: 'loading' };
  let m = serverModels().find(x => x.id === alias);
  if (!m && st.service.state === 'external') {
    // an external server (started by another tool) may expose the model under its own id
    const loaded = serverModels().filter(x => x.status === 'loaded' || x.asleep);
    if (loaded.length === 1 && (S.draft.models || []).length === 1) m = loaded[0];
  }
  if (!m) {
    // 外部服务或别名不一致时：用模型文件名/别名把已加载模型对回草稿条目
    const svcModel = String(st.service.model || '');
    if (svcModel) {
      const hit = entryByServerId(svcModel);
      if (hit && hit.alias === alias) return { text: '已加载', tone: 'ok', raw: 'loaded' };
    }
    return { text: '未加载', tone: '', raw: 'unloaded' };
  }
  if (m.asleep) return { text: '休眠中', tone: 'info', raw: 'asleep' };
  if (m.status === 'loaded') return { text: '已加载', tone: 'ok', raw: 'loaded' };
  if (m.status === 'failed') return { text: '失败', tone: 'danger', raw: 'failed' };
  if (m.status === 'loading') return { text: '加载中', tone: 'warn', raw: 'loading' };
  return { text: '未加载', tone: '', raw: 'unloaded' };
}
function resolveChatModel(alias) {
  const list = serverModels();
  if (!alias || list.some(x => x.id === alias)) return alias;
  // external / differently-configured servers may know the loaded model by another id
  const loaded = list.filter(x => x.status === 'loaded' || x.asleep);
  if (loaded.length === 1) return loaded[0].id;
  return alias;
}
function isPreflightStale() {
  const pf = S.preflight;
  if (!pf || !pf.params || !S.draft || !S.draft.models.length) return false;
  const p = pf.params;
  const e = S.draft.models[Math.min(p.model_index || 0, S.draft.models.length - 1)];
  if (!e) return true;
  if (normPath(e.model) !== normPath(p.model)) return true;
  if (String(e.kv) !== String(p.kv)) return true;
  if (Number(e.max_context) !== Number(p.max_context)) return true;
  if (Number(e.max_running) !== Number(p.max_running)) return true;
  if (String(e.kv_pool) !== String(p.kv_pool)) return true;
  if (String(e.ple_io || '') !== String(p.ple_io || '')) return true;
  if (String(e.gpu) !== String(p.gpu)) return true;
  const eng = S.draft.engine || {}, peng = p.engine || {};
  if (Number(eng.ram_reserve_mib != null ? eng.ram_reserve_mib : 2048) !== Number(peng.ram_reserve_mib != null ? peng.ram_reserve_mib : 2048)) return true;
  if (Number(eng.vram_reserve_mib || 1024) !== Number(peng.vram_reserve_mib || 1024)) return true;
  return false;
}

function pushSample(st) {
  const tok = Number((st.live && st.live.tok_s) || 0);
  if (tok <= 0.05) return; // only record while tokens are actually being generated
  const g = (st.hardware && st.hardware.gpus && st.hardware.gpus[0]) || {};
  S.samples.push({ t: Date.now(), tok, used: g.mem_used_mib || 0 });
  if (S.samples.length > 80) S.samples = S.samples.slice(-80);
}

async function loadStatus() {
  if (S.pollBusy) return;
  S.pollBusy = true;
  try {
    const st = await api('/api/status');
    if (S.backendDown) {
      // backend came back (restarted or updated): reload bootstrap data so new presets/models show up
      S.backendDown = false;
      try { await loadBootstrap(); } catch (e) {}
      renderCurrentView();
      toast('已重新连接到 Basalt Deck 后端', 'ok');
    }
    const prev = S.prevState;
    const prevRun = S.status && S.status.service && S.status.service.run_id;
    S.status = st;
    pushSample(st);
    const cur = st.service.state;
    if (prev !== cur) {
      if (cur === 'ready' && ['starting', 'loading', 'stopped', 'error', 'external'].includes(prev)) {
        if (prev && prev !== 'external') toast(`${st.service.model || '模型'} 已加载完成，可以开始对话了`, 'ok', '服务已就绪');
      } else if (cur === 'error' && prev && prev !== 'error') {
        toast(st.service.message || '启动失败，请查看服务日志', 'error', 'Basalt 启动失败');
      }
      S.prevState = cur;
      if (S.view === 'chat') onServiceChangedForChat();
    }
    if (prevRun !== undefined && st.service.run_id !== prevRun && S.view === 'logs') {
      await enterLogs(true);
    }
    renderChrome();
    if (S.view === 'dashboard') renderDashboard();
    else if (S.view === 'models') updateModelsLive();
    else if (S.view === 'preflight' && S.preflightBusy) { /* loading state handled by render */ }
    else if (S.view === 'chat') updateChatAvailability();
    else if (S.view === 'monitor') { renderMonitor(); fetchMonitor(); }
  } catch (e) {
    // backend unreachable: show a quiet banner via topbar
    S.backendDown = true;
    const ts = $('#topService');
    if (ts) { ts.className = 'top-service danger'; ts.innerHTML = `<span class="dot"></span>连接中断`; }
  } finally {
    S.pollBusy = false;
  }
}

async function pollLoop() {
  if (!document.hidden) {
    await loadStatus();
    if (S.view === 'logs' && !document.hidden) await pollLogs();
  }
  S.pollTimer = setTimeout(pollLoop, document.hidden ? 5000 : 1600);
}

/* ============================================================================
   Chrome (sidebar, topbar)
   ============================================================================ */
function renderChrome() {
  const meta = VIEW_META[S.view] || VIEW_META.dashboard;
  const pt = $('#pageTitle'), ps = $('#pageSub');
  if (pt) pt.textContent = meta.title;
  if (ps) ps.textContent = meta.sub;
  $$('.nav-item').forEach(b => b.classList.toggle('active', b.dataset.nav === S.view));

  const st = S.status;
  const state = serviceState();
  const sm = STATE_META[state] || STATE_META.stopped;
  const gpu = primaryGpu();
  const ram = (st && st.hardware && st.hardware.ram) || {};
  const inst = S.boot && S.boot.install;

  // sidebar engine card
  const se = $('#sideEngine');
  if (se) {
    const dotTone = state === 'ready' || state === 'external' ? 'ok' : state === 'error' ? 'danger' : (state === 'starting' || state === 'loading' || state === 'stopping') ? 'warn' : '';
    let label = inst ? `Basalt ${inst.version}` : '未检测到引擎';
    let sub = sm.label;
    if (state === 'loading' && st.service.percent != null) sub = `加载中 ${Math.round(st.service.percent)}%`;
    else if (state === 'ready') sub = `${gpu.mem_used_mib ? fmtGBm(gpu.mem_used_mib) : ''} 显存 · 已就绪`;
    else if (state === 'external') sub = '外部服务 · 监控中';
    else if (state === 'error') sub = '启动失败，查看日志';
    else if (state === 'stopped') sub = '服务未启动';
    se.innerHTML = `<div class="se-top"><span class="se-dot ${dotTone}"></span><span>${esc(label)}</span></div><div class="se-sub">${esc(sub)}</div>`;
  }

  // nav badges
  const pfb = $('#navPreflightBadge');
  if (pfb) {
    if (S.preflight) {
      pfb.className = 'nav-badge show ' + (S.preflight.ok ? '' : 'warn');
      pfb.textContent = S.preflight.ok ? '已检' : '注意';
      pfb.style.display = '';
    } else { pfb.className = 'nav-badge'; pfb.textContent = ''; pfb.style.display = 'none'; }
  }
  const nd = $('#navLogDot');
  if (nd) nd.className = 'nav-dot ' + (state === 'error' ? 'error' : (state === 'ready' || state === 'loading' || state === 'starting') ? 'live' : '');

  // hw pill
  const hp = $('#hwPill');
  if (hp) {
    const ramGB = ram.total_mib ? Math.round(ram.total_mib / 1024) : 0;
    const vramGB = gpu.mem_total_mib ? (gpu.mem_total_mib / 1024).toFixed(0) : 0;
    hp.innerHTML = `${icon('cpu')}<span><b>${esc(shortGpuName(gpu.name))}</b>${vramGB ? ` · ${vramGB} GB` : ''}${ramGB ? ` · ${ramGB} GB 内存` : ''}</span>`;
  }

  // top service chip
  const ts = $('#topService');
  if (ts) {
    const tone = sm.tone === 'ok' ? 'ok' : sm.tone === 'danger' ? 'danger' : sm.tone === 'warn' ? 'warn' : '';
    let label = sm.label;
    if (state === 'loading' && st.service.percent != null) label = `加载中 ${Math.round(st.service.percent)}%`;
    ts.className = 'top-service ' + tone;
    ts.innerHTML = `<span class="dot"></span>${esc(label)}`;
  }

  // top start / stop button
  const btn = $('#topStartBtn');
  if (btn) {
    if (state === 'stopped' || state === 'error') {
      btn.className = 'btn btn-primary';
      btn.disabled = false;
      btn.innerHTML = `${icon('play')}${state === 'error' ? '重新启动' : '启动服务'}`;
    } else if (state === 'starting' || state === 'loading') {
      btn.className = 'btn btn-primary';
      btn.disabled = true;
      const pct = st && st.service.percent != null ? ` ${Math.round(st.service.percent)}%` : '';
      btn.innerHTML = `<span class="spin"></span>${state === 'loading' ? '加载中' : '启动中'}${pct}`;
    } else if (state === 'stopping') {
      btn.className = 'btn btn-danger'; btn.disabled = true; btn.innerHTML = `<span class="spin"></span>停止中`;
    } else {
      btn.className = 'btn btn-danger'; btn.disabled = false; btn.innerHTML = `${icon('stop')}停止服务`;
    }
  }
  const rb = $('#topRestartBtn');
  if (rb) { rb.disabled = !(state === 'ready' || state === 'external'); rb.title = (state === 'ready' || state === 'external') ? '重启服务' : '服务就绪后可重启'; }
}

/* ============================================================================
   Shared memory / chart helpers
   ============================================================================ */
function memAnatomyHTML(mem) {
  if (!mem) return '';
  const card = (mem.cards && mem.cards[0]) || {};
  const total = Number(card.total || 0);
  const segs = [
    { label: '模型权重', val: Number(card.weights || 0), color: 'var(--seg-weights)' },
    { label: 'KV 缓存', val: Number((card.kv && card.kv.bytes) || 0), color: 'var(--seg-kv)' },
    { label: '运行缓冲', val: Number(card.workspace || 0) + Number(card.runtime || 0), color: 'var(--seg-runtime)' },
    { label: '显存专家', val: Number((card.experts && card.experts.bytes) || 0), color: 'var(--seg-experts)' },
  ];
  const used = segs.reduce((a, b) => a + b.val, 0);
  const free = Math.max(0, total - used);
  const allV = [...segs, { label: '空闲显存', val: free, color: 'var(--seg-free)' }];
  const denomV = Math.max(1, total, used + free);
  const barV = allV.map(s => `<i style="width:${(s.val / denomV * 100).toFixed(2)}%;background:${s.color}" title="${esc(s.label)} ${fmtGB(s.val, 2)}"></i>`).join('');
  const legV = allV.map(s => `<div class="ml"><span class="sw" style="background:${s.color}"></span><span>${esc(s.label)}</span><b>${fmtGB(s.val)}</b></div>`).join('');

  const host = mem.host || {};
  const hsegs = [
    { label: '内存专家', val: Number(host.expert_bytes || 0), color: 'var(--seg-ram-experts)' },
    { label: 'n-gram 表', val: Number(host.ple || 0), color: 'var(--seg-ram-ple)' },
    { label: '固定缓冲', val: Number(host.pinned || 0), color: 'var(--seg-ram-pinned)' },
  ];
  const hUsed = hsegs.reduce((a, b) => a + b.val, 0);
  const ramReclaim = Number(mem.reclaimed_ram || 0);
  const availRaw = Number(host.available || 0);
  const avail = availRaw + ramReclaim;
  const hFree = Math.max(0, avail - hUsed);
  const hAll = [...hsegs, { label: '剩余可用', val: hFree, color: 'var(--seg-free)' }];
  const denomH = Math.max(1, avail, hUsed + hFree);
  const barH = hAll.map(s => `<i style="width:${(s.val / denomH * 100).toFixed(2)}%;background:${s.color}" title="${esc(s.label)} ${fmtGB(s.val, 2)}"></i>`).join('');
  const legH = hAll.map(s => `<div class="ml"><span class="sw" style="background:${s.color}"></span><span>${esc(s.label)}</span><b>${fmtGB(s.val)}</b></div>`).join('');

  const over = hUsed > avail && avail > 0;
  return `<div class="verdict-body" style="margin-top:0;padding-top:0;border-top:0">
    <div class="vb-block">
      <div class="vb-title">显卡显存 <span>占用 ${fmtGB(used)} / 共 ${fmtGB(total)}</span></div>
      <div class="mem-bar">${barV}</div>
      <div class="mem-legend">${legV}</div>
    </div>
    <div class="vb-block">
      <div class="vb-title">系统内存 <span>需要 ${fmtGB(host.total)} / ${ramReclaim ? `替换后可用 ${fmtGB(avail)}（含释放 ${fmtGB(ramReclaim)}）` : `启动前可用 ${fmtGB(availRaw)}`}</span></div>
      <div class="mem-bar">${barH}</div>
      <div class="mem-legend">${legH}</div>
      ${over ? `<div class="mem-note danger">${icon('alert-triangle')}<span>内存不够：还差约 ${fmtGB(hUsed - avail)}，可降低其他程序占用，或改用更小上下文 / 更省内存的量化包。</span></div>` : ''}
    </div>
  </div>`;
}

function sparkSVG(vals, opts = {}) {
  const w = opts.w || 120, h = opts.h || 26, color = opts.color || 'var(--accent)';
  const arr = (vals || []).map(Number);
  if (!arr.length) arr.push(0);
  const max = Math.max(1, ...arr);
  const step = arr.length > 1 ? w / (arr.length - 1) : w;
  const pts = arr.map((v, i) => [i * step, h - 2 - (v / max) * (h - 5)]);
  const line = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ');
  const area = `${line} L${w} ${h} L0 ${h} Z`;
  return `<svg viewBox="0 0 ${w} ${h}" preserveAspectRatio="none"><path d="${area}" fill="${color}" opacity=".1"/><path d="${line}" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>`;
}

// Chart series: live samples while/after generating this session, else the recent request speeds from the server.
function chartSeries() {
  const live = liveMetrics();
  const vals = S.samples.map(s => s.tok);
  if (vals.some(v => v > 0.05)) return { vals, mode: 'live' };
  const reqs = (Array.isArray(live.requests) ? live.requests : []).filter(r => r && Number(r.decode_tok_s) > 0.01).slice(0, 40).reverse();
  if (isOperational() && reqs.length) return { vals: reqs.map(r => Number(r.decode_tok_s)), mode: 'history' };
  return { vals, mode: 'empty' };
}

function throughputChartHTML() {
  const series = chartSeries();
  const vals = series.vals;
  const has = series.mode !== 'empty' && vals.some(v => v > 0.01);
  const W = 560, H = 160, top = 14, bottom = 24, left = 6, right = 6;
  const max = Math.max(20, ...vals) * 1.18;
  const innerH = H - top - bottom, innerW = W - left - right;
  const n = vals.length;
  const x = i => left + (n <= 1 ? innerW : (i / (n - 1)) * innerW);
  const y = v => top + innerH - (clamp(v, 0, max) / max) * innerH;
  const pts = vals.map((v, i) => [x(i), y(v)]);
  let line = '', area = '';
  if (pts.length) {
    line = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ');
    area = `${line} L${pts[pts.length - 1][0].toFixed(1)} ${top + innerH} L${pts[0][0].toFixed(1)} ${top + innerH} Z`;
  }
  const last = pts.length ? pts[pts.length - 1] : null;
  const grid = [0, 0.25, 0.5, 0.75, 1].map(f => {
    const yy = top + innerH - f * innerH;
    return `<line x1="${left}" y1="${yy}" x2="${W - right}" y2="${yy}" stroke="currentColor" stroke-opacity="${f === 0 ? .18 : .07}" stroke-dasharray="${f === 0 ? '' : '3 5'}" stroke-width="1"/>`;
  }).join('');
  const svg = `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet" style="color:var(--text-3)">
    <defs><linearGradient id="tgrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff8a3d" stop-opacity="${series.mode === 'history' ? '.14' : '.38'}"/><stop offset="1" stop-color="#ff8a3d" stop-opacity="0"/></linearGradient></defs>
    ${grid}
    ${pts.length > 1 ? `<path d="${area}" fill="url(#tgrad)"/><path d="${line}" fill="none" stroke="#ff8a3d" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>` : ''}
    ${has && last ? `<circle cx="${last[0].toFixed(1)}" cy="${last[1].toFixed(1)}" r="4" fill="#ff8a3d" stroke="var(--panel)" stroke-width="2"/><circle cx="${last[0].toFixed(1)}" cy="${last[1].toFixed(1)}" r="8" fill="#ff8a3d" opacity=".18"/>` : ''}
    ${has ? `<text x="${left + 2}" y="${top - 2}" font-size="9.5" fill="currentColor" opacity=".7">${Math.round(max)} tok/s</text>
    <text x="${W - right - 2}" y="${H - 6}" font-size="9.5" fill="currentColor" opacity=".55" text-anchor="end">现在</text>
    <text x="${left + 2}" y="${H - 6}" font-size="9.5" fill="currentColor" opacity=".55">${series.mode === 'history' ? `最近 ${vals.length} 次请求` : '最近 80 次采样'}</text>` : ''}
  </svg>`;
  return `<div class="chart-wrap">${svg}${has ? '' : `<div class="chart-empty"><div>${icon('activity')}<div style="margin-top:4px">开始对话后，这里会画出实时生成速度</div></div></div>`}</div>`;
}

/* ============================================================================
   Dashboard
   ============================================================================ */
function renderChecklist() {
  if (S.dismissedChecklist) return '';
  const hasEngine = !!(S.boot && S.boot.install);
  const hasModel = !!(S.draft && S.draft.models && S.draft.models.length);
  const pf = S.preflight;
  const op = isOperational();
  const step = (done, n, text, extra = '') => `<span class="cl-step ${done ? 'done' : ''}"><span class="num">${done ? icon('check', 'ic-sm') : n}</span>${esc(text)}${extra}</span>`;
  const allDone = hasEngine && hasModel && pf && pf.ok && op;
  if (allDone && S.dismissedChecklist) return '';
  return `<div class="checklist">
    <div class="checklist-title">${icon('rocket')}三步开跑</div>
    <div class="checklist-steps">
      ${step(hasEngine, 1, hasEngine ? `引擎 ${S.boot.install.version} 已就绪` : '检测引擎')}
      <span class="cl-arrow">${icon('chevron-right', 'ic-sm')}</span>
      ${step(hasModel, 2, hasModel ? `模型 ${startModelAlias()} 已选好` : '选择模型')}
      <span class="cl-arrow">${icon('chevron-right', 'ic-sm')}</span>
      ${step(pf && pf.ok, 3, pf ? (pf.ok ? '内存预检通过' : '预检需要调整') : '跑一次内存预检')}
      <span class="cl-arrow">${icon('chevron-right', 'ic-sm')}</span>
      ${step(op, 4, op ? '服务已启动' : '启动服务')}
    </div>
    <button class="icon-btn" data-action="dismiss-checklist" title="收起引导">${icon('x', 'ic-sm')}</button>
  </div>`;
}

function renderKpis() {
  const gpu = primaryGpu();
  const ram = (S.status && S.status.hardware && S.status.hardware.ram) || {};
  const live = liveMetrics();
  const svc = (S.status && S.status.service) || {};
  const entry = activeEntry();
  const alias = svc.model || (entry && entry.alias) || '—';
  const ctx = entry ? entry.max_context : 0;
  const kv = entry ? entry.kv : '';
  const vramPct = gpu.mem_total_mib ? clamp(gpu.mem_used_mib / gpu.mem_total_mib * 100, 0, 100) : 0;
  const ramPct = ram.total_mib ? clamp((ram.used_mib || 0) / ram.total_mib * 100, 0, 100) : 0;
  const tok = Number(live.tok_s || 0);
  const liveState = live.state || 'offline';
  const stateText = !isOperational() && !isBusyState() ? '服务离线' : liveState === 'generating' ? '正在生成' : liveState === 'loading' ? '加载中' : '空闲待命';
  const slots = live.slots || {};
  const sp = speedInfo();
  const speedVal = sp.generating ? Math.round(sp.liveTok) : (sp.last ? Math.round(sp.last.tok_s) : (sp.avg ? Math.round(sp.avg) : null));
  const speedTag = sp.generating ? '实时' : (sp.last ? (sp.fromMemory ? '历史' : '上次') : (sp.avg ? '平均' : ''));
  const sparkVals = chartSeries().vals.slice(-40);
  const speedSubL = sp.generating ? (sp.last ? `上次 ${Math.round(sp.last.tok_s)}` : '本次生成中') : (sp.last ? (sp.last.tokens ? `${fmtNum(sp.last.tokens)} tokens` : '已完成') : '去对话一次');
  const speedSubR = sp.avg ? `平均 ${Math.round(sp.avg)}` : (sp.generating ? '' : '暂无统计');
  const speedSubTitle = [sp.avg ? `平均 ${Math.round(sp.avg)} tok/s` : '', sp.best ? `最佳 ${Math.round(sp.best)} tok/s` : '', sp.count ? `共 ${fmtNum(sp.count)} 次` : ''].filter(Boolean).join(' · ');
  return `<div class="kpi-grid">
    <div class="card kpi kpi-speed ${sp.generating ? 'is-live' : ''}">
      <div class="kpi-top"><span>解码速度${speedTag ? `<em class="kpi-tag">${speedTag}</em>` : ''}</span><span class="kpi-ic ok">${icon('zap')}</span></div>
      <div class="kpi-val">${speedVal != null ? speedVal : '—'}<small>${speedVal != null ? 'tok/s' : '暂无记录'}</small></div>
      ${sparkVals.length >= 2 ? `<div class="kpi-spark">${sparkSVG(sparkVals, { color: '#38d39f' })}</div>` : `<div class="kpi-spark kpi-spark-empty"></div>`}
      <div class="kpi-sub" title="${esc(speedSubTitle || '解码速度统计')}"><span class="ellipsis">${esc(speedSubL)}</span><span>${esc(speedSubR)}</span></div>
    </div>
    <div class="card kpi">
      <div class="kpi-top"><span>显存占用</span><span class="kpi-ic accent">${icon('memory')}</span></div>
      <div class="kpi-val">${fmtGBm(gpu.mem_used_mib)}<small>/ ${fmtGBm(gpu.mem_total_mib)}</small></div>
      <div class="kpi-bar ${vramPct > 92 ? '' : 'ok'}"><i style="width:${vramPct}%"></i></div>
      <div class="kpi-sub"><span>${esc(shortGpuName(gpu.name))}</span><span>${Math.round(vramPct)}%</span></div>
    </div>
    <div class="card kpi">
      <div class="kpi-top"><span>系统内存</span><span class="kpi-ic info">${icon('cpu')}</span></div>
      <div class="kpi-val">${ram.used_mib ? (ram.used_mib / 1024).toFixed(1) : '—'}<small>/ ${ram.total_mib ? (ram.total_mib / 1024).toFixed(1) : '—'} GB</small></div>
      <div class="kpi-bar info"><i style="width:${ramPct}%"></i></div>
      <div class="kpi-sub"><span>可用 ${ram.available_mib ? (ram.available_mib / 1024).toFixed(1) : '—'} GB</span><span>${Math.round(ramPct)}%</span></div>
    </div>
    <div class="card kpi">
      <div class="kpi-top"><span>上下文窗口</span><span class="kpi-ic violet">${icon('layers')}</span></div>
      <div class="kpi-val">${entry ? fmtCtx(ctx) : '—'}<small>${kv ? kv.toUpperCase() : ''}</small></div>
      <div class="kpi-sub" style="margin-top:6px"><span class="ellipsis">${esc(alias)}</span><span>${slots.total ? `并发 ${slots.total}` : '单会话'}</span></div>
      <div class="kpi-sub"><span>KV 已用 ${fmtCtx((live.kv && live.kv.used_tokens) || 0)}</span><span>${entry ? (entry.kv_pool === 'full' ? '整段预占' : '弹性增长') : ''}</span></div>
    </div>
  </div>`;
}

function heroSpeedHTML() {
  const sp = speedInfo();
  const live = liveMetrics();
  let mode = 'none', label = '解码速度', val = '—', meta = '', sub = '';
  if (sp.generating) {
    mode = 'live';
    label = '实时解码速度';
    val = String(Math.round(sp.liveTok));
    const gen = Number(live.generated || 0);
    meta = `<span class="hs-pulse"></span>正在生成${gen ? ` · 本次已出 ${fmtNum(gen)} tokens` : ''}`;
    const bits = [];
    if (sp.last) bits.push(`上次 ${Math.round(sp.last.tok_s)}`);
    if (sp.avg) bits.push(`平均 ${Math.round(sp.avg)}`);
    if (sp.best) bits.push(`最佳 ${Math.round(sp.best)}`);
    sub = bits.join(' · ') || '生成结束后会保留上次与平均速度';
  } else if (sp.last) {
    mode = 'last';
    label = sp.fromMemory ? '上次解码速度 · 历史记录' : '上次解码速度';
    val = String(Math.round(sp.last.tok_s));
    const bits = [];
    if (sp.last.tokens) bits.push(`${fmtNum(sp.last.tokens)} tokens`);
    if (sp.last.ttft_s != null) bits.push(`首字 ${Number(sp.last.ttft_s).toFixed(2)} s`);
    if (!sp.fromMemory && sp.last.ago != null) bits.push(fmtAgo(sp.last.ago));
    meta = bits.join(' · ') || '已完成一次生成';
    const sbits = [];
    if (sp.avg) sbits.push(`平均 ${Math.round(sp.avg)} tok/s`);
    if (sp.best) sbits.push(`最佳 ${Math.round(sp.best)}`);
    if (sp.count) sbits.push(`共 ${fmtNum(sp.count)} 次`);
    sub = sbits.join(' · ');
  } else {
    label = '解码速度';
    meta = sp.online ? '还没有生成记录，去对话试试' : '服务启动并对话后会显示';
    sub = '生成时实时 · 结束后保留';
  }
  return `<div class="hero-speed mode-${mode}" title="解码速度：生成中实时刷新，停下来后保留上一次和平均速度">
    <div class="hs-label"><span class="hs-ic">${icon('zap', 'ic-sm')}</span>${esc(label)}</div>
    <div class="hs-val"><b>${esc(val)}</b>${mode === 'none' ? '' : '<small>tok/s</small>'}</div>
    <div class="hs-meta">${meta}</div>
    <div class="hs-sub">${esc(sub)}</div>
  </div>`;
}

function renderHero() {
  const st = S.status || { service: {}, hardware: {} };
  const svc = st.service || {};
  const state = svc.state || 'stopped';
  const sm = STATE_META[state] || STATE_META.stopped;
  const entry = activeEntry();
  const entries = (S.draft && S.draft.models) || [];
  const startAlias = startModelAlias();
  const loadedAlias = loadedModelAlias();
  const many = entries.length > 1;
  const alias = svc.model || (entry && entry.alias) || '—';
  const pct = svc.percent != null ? clamp(Number(svc.percent), 0, 100) : null;
  const gpu = primaryGpu();
  let desc = sm.sub;
  if (state === 'ready' || state === 'external') desc = `${alias} 已加载，随时可以对话或接入客户端。`;
  if (state === 'loading') desc = pct != null ? `正在把权重搬进显存和内存，已完成 ${Math.round(pct)}%。` : '正在加载模型权重，请稍候…';
  if ((state === 'stopped' || state === 'error') && many && startAlias) desc = `已选择 ${startAlias}，点「启动此模型」会直接部署它，不会再先加载别的模型。`;
  const iconName = sm.icon;
  const tone = sm.tone;
  const isExternal = state === 'external';
  let actions = '';
  if (state === 'stopped' || state === 'error') {
    const pickBtn = many ? `<button class="btn btn-outline btn-lg" data-action="pick-start-model" title="选择要部署的模型">${icon('cube')}${esc(startAlias)} · 更换</button>` : '';
    actions = `${pickBtn}<button class="btn btn-primary btn-lg" data-action="start-service">${icon('play')}${state === 'error' ? '重新启动' : (many ? '启动此模型' : '启动服务')}</button>
      <button class="btn btn-outline btn-lg" data-action="goto-preflight">${icon('gauge')}先跑内存预检</button>`;
  } else if (state === 'starting' || state === 'loading' || state === 'stopping') {
    actions = `<button class="btn btn-primary btn-lg" disabled><span class="spin"></span>${state === 'stopping' ? '正在停止' : state === 'loading' ? '模型加载中' : '正在启动'}</button>
      <button class="btn btn-outline btn-lg" data-action="open-logs">${icon('terminal')}查看加载日志</button>`;
  } else {
    const pickBtn = many ? `<button class="btn btn-outline btn-lg" data-action="pick-start-model" title="切换模型">${icon('cube')}切换模型 · ${esc(loadedAlias)}</button>` : '';
    actions = `${pickBtn}<button class="btn btn-danger btn-lg" data-action="stop-service">${icon('stop')}停止服务</button>
      <button class="btn btn-outline btn-lg" data-action="restart-service">${icon('refresh')}重启</button>
      <button class="btn btn-outline btn-lg" data-action="open-console">${icon('external')}官方看板</button>
      <button class="btn btn-ghost btn-lg" data-action="goto-chat">${icon('chat')}去对话</button>`;
  }
  const errBox = state === 'error' && svc.message ? `<div class="hero-error"><b>${esc(svc.message)}</b>${svc.detail ? esc(svc.detail) : '展开「服务日志」可以看到完整输出。'}</div>` : '';
  const progress = state === 'loading' ? `<div class="load-progress"><div class="lp-bar"><div class="lp-fill" style="width:${pct != null ? pct : 12}%"></div></div><div class="lp-meta"><span>${pct != null ? `加载进度 ${Math.round(pct)}%` : '准备加载…'}</span><span>显存 ${fmtGBm(gpu.mem_used_mib)} · 内存 ${((st.hardware && st.hardware.ram && st.hardware.ram.used_mib) ? (st.hardware.ram.used_mib / 1024).toFixed(1) : '—')} GB</span></div></div>` : '';
  const inst = S.boot && S.boot.install;
  return `<div class="card hero tone-${tone}">
    <div class="hero-glow"></div>
    <div class="hero-main">
      <div class="orb-wrap"><div class="orb-ring"></div><div class="orb">${icon(iconName)}</div></div>
      <div class="hero-text">
        <div class="eyebrow">BASALT ${inst ? 'v' + inst.version : ''} · ${state === 'ready' || state === 'external' ? esc(alias) : 'LOCAL INFERENCE'}</div>
        <h2>${state === 'loading' && pct != null ? `${sm.label} ${Math.round(pct)}%` : sm.label}</h2>
        <p class="hero-desc">${esc(desc)}</p>
        ${progress}
        ${errBox}
        <div class="hero-actions">${actions}</div>
      </div>
      ${heroSpeedHTML()}
    </div>
    <div class="hero-foot">
      <div class="hero-fact"><span>API 地址</span><code>${esc((svc.base_url || 'http://127.0.0.1:8080') + '/v1')}</code><button class="mini-copy" data-action="copy-api" title="复制 API 地址">${icon('copy')}</button></div>
      <div class="hero-fact"><span>运行时长</span><b>${isOperational() ? fmtDuration(svc.uptime_s) : '—'}</b></div>
      <div class="hero-fact"><span>配置</span><b>${isExternal ? '外部服务' : 'Deck 托管'}</b></div>
      ${svc.pid ? `<div class="hero-fact"><span>进程 PID</span><b>${svc.pid}</b></div>` : ''}
    </div>
  </div>`;
}

function liveMemoryHTML() {
  const gpu = primaryGpu();
  const total = Number(gpu.mem_total_mib || 0);
  const used = Number(gpu.mem_used_mib || 0);
  const free = Math.max(0, total - used);
  const pct = total ? clamp(used / total * 100, 0, 100) : 0;
  const pf = S.preflight;
  const mem = pf && pf.plan && pf.plan.memory;
  let breakdown = '';
  if (mem && mem.cards && mem.cards[0]) {
    const c = mem.cards[0];
    const known = Number(c.weights || 0) + Number((c.kv && c.kv.bytes) || 0) + Number(c.workspace || 0) + Number(c.runtime || 0) + Number((c.experts && c.experts.bytes) || 0);
    breakdown = `<div class="mem-note">${icon('info')}<span>按预检方案：权重 ${fmtGB(c.weights)} · KV ${fmtGB(c.kv && c.kv.bytes)} · 运行缓冲 ${fmtGB((c.workspace || 0) + (c.runtime || 0))} · 显存专家 ${fmtGB(c.experts && c.experts.bytes)}（合计 ${fmtGB(known)}）</span></div>`;
  }
  return `<div class="mem-block">
    <div class="mem-head"><span class="mh-label">实时显存 · ${esc(shortGpuName(gpu.name))}</span><span class="mh-val">已用 ${fmtGBm(used)} / ${fmtGBm(total)}</span></div>
    <div class="mem-bar"><i style="width:${pct.toFixed(2)}%;background:linear-gradient(90deg,#ff9a4d,#ff5a1f)" title="已用显存"></i><i style="width:${(100 - pct).toFixed(2)}%;background:var(--seg-free)" title="空闲显存"></i></div>
    <div class="mem-legend">
      <div class="ml"><span class="sw" style="background:#ff7a2f"></span><span>已用显存</span><b>${fmtGBm(used)}</b></div>
      <div class="ml"><span class="sw" style="background:var(--seg-free)"></span><span>空闲显存</span><b>${fmtGBm(free)}</b></div>
      <div class="ml"><span class="sw" style="background:var(--seg-weights)"></span><span>GPU 利用率</span><b>${Math.round(gpu.util_pct || 0)}%</b></div>
      <div class="ml"><span class="sw" style="background:var(--seg-kv)"></span><span>温度 / 功耗</span><b>${gpu.temp_c || 0}°C · ${gpu.power_w || 0}W</b></div>
    </div>
    ${breakdown}
  </div>`;
}

function planMemoryHTML() {
  const pf = S.preflight;
  const mem = pf && pf.plan && pf.plan.memory;
  if (!mem) {
    return `<div class="queue-empty" style="margin-top:4px">${icon('gauge')}<br>还没有内存预检结果。<br>跑一次预检，就能看清权重、KV、专家和内存分别占多少。<div><button class="btn btn-soft btn-sm" data-action="goto-preflight">${icon('gauge')}去跑内存预检</button></div></div>`;
  }
  const stale = isPreflightStale();
  return `${stale ? `<div class="banner warn" style="margin-bottom:12px">${icon('alert-triangle')}<span>模型或参数改过了，这份预检结果可能已经过期，建议重新预检。</span><button class="btn btn-xs" data-action="goto-preflight">重新预检</button></div>` : ''}
    ${memAnatomyHTML(mem)}
    <div class="mem-note ${pf.level === 'fits' ? 'ok' : pf.level === 'ram' ? 'warn' : 'danger'}">
      ${icon(pf.level === 'fits' ? 'check-circle' : pf.level === 'ram' ? 'layers' : 'alert-triangle')}
      <span>${pf.level === 'fits' ? '全部路由专家都能驻留显存，上下文用满也不掉内存。' : pf.level === 'ram' ? `有 ${fmtNum((mem.host && mem.host.experts) || 0)} 个专家会借用内存（约 ${fmtGB(mem.host && mem.host.expert_bytes)}），启动没问题。` : esc((pf.issues && pf.issues[0] && pf.issues[0].message) || '当前配置放不下，请降低上下文或换用更省显存的 KV。')}</span>
    </div>`;
}

function queueHTML() {
  const entries = (S.draft && S.draft.models) || [];
  if (!entries.length) return `<div class="queue-empty">${icon('cube')}<br>还没有配置模型，去模型库挑一个吧。<div><button class="btn btn-soft btn-sm" data-action="goto-models">${icon('plus')}添加模型</button></div></div>`;
  const op = isOperational();
  const startAlias = startModelAlias();
  const rows = entries.map((m, idx) => {
    const ms = modelStatus(m.alias);
    const scan = (S.boot.models || []).find(x => normPath(x.path) === normPath(m.model));
    const name = prettyModelName(scan ? scan.name : baseName(m.model).replace(/\.basalt$/i, ''));
    const isStart = m.alias === startAlias;
    let actions = '';
    if (op) {
      if (ms.raw === 'asleep') actions += `<button class="btn btn-xs btn-soft" data-action="control-wake" data-model="${esc(m.alias)}">${icon('sun')}唤醒</button>`;
      else if (ms.raw === 'loaded') actions += `<button class="btn btn-xs" data-action="control-unload" data-model="${esc(m.alias)}">${icon('square')}卸载</button>`;
      else actions += `<button class="btn btn-xs btn-soft" data-action="control-load" data-model="${esc(m.alias)}">${icon('play')}切换至此</button>`;
      if (ms.raw === 'loaded') actions += `<button class="btn btn-xs btn-ghost" data-action="goto-chat" data-model="${esc(m.alias)}">${icon('chat')}对话</button>`;
    } else if (!isBusyState()) {
      actions += `<button class="btn btn-xs ${isStart ? 'btn-primary' : 'btn-soft'}" data-action="start-service" data-model="${esc(m.alias)}">${icon('play')}${entries.length > 1 ? '启动此模型' : '启动'}</button>`;
    }
    return `<div class="queue-row">
      <div class="q-ic">${icon('cube')}</div>
      <div class="q-main">
        <div class="q-name"><span class="ellipsis">${esc(name)}</span>${entries.length > 1 ? `<span class="chip" style="height:20px;font-size:10.5px">${esc(m.alias)}</span>` : ''}${!op && isStart && entries.length > 1 ? `<span class="chip accent" style="height:20px;font-size:10.5px">${icon('check', 'ic-sm')}将部署</span>` : ''}</div>
        <div class="q-meta"><span class="chip"><b>${esc(String(m.kv).toUpperCase())}</b> KV</span><span class="chip">${fmtCtx(m.max_context)} 上下文</span><span class="chip">${m.vision === 'off' ? '纯文本' : m.vision === 'dynamic' ? '动态视觉' : '视觉 ' + m.vision}</span><span class="chip">并发 ${m.max_running}</span></div>
      </div>
      <div class="q-actions"><span class="pill ${ms.tone}"><span class="dot"></span>${ms.text}</span>${actions}</div>
    </div>`;
  }).join('');
  return `<div class="queue-list">${rows}</div>
    ${entries.length > 1 ? `<div class="mem-note">${icon('layers')}<span>启动前点某个模型上的「启动此模型」，就会直接部署它；服务运行中也可以点「切换至此」换模型（请求会自动排队等待）。</span></div>` : ''}`;
}

function quickActionsHTML() {
  const op = isOperational();
  const tiles = [
    { ic: 'gauge', t: '内存预检', s: '算清显存与内存', action: 'goto-preflight' },
    { ic: 'chat', t: '对话测试', s: '和本地模型聊聊', action: 'goto-chat' },
    { ic: 'monitor', t: '实时监控', s: '预填充 · 排队 · 请求详情', action: 'goto-monitor' },
    { ic: 'external', t: '打开官方看板', s: op ? '跳转 Basalt 自带 stats 页面' : '启动后可用', action: 'open-console' },
    { ic: 'trash', t: '清理会话缓存', s: '释放 KV 缓存占用', action: 'cache-clear' },
    { ic: 'copy', t: '复制 API 地址', s: 'OpenAI 兼容端点', action: 'copy-api' },
    { ic: 'terminal', t: '查看全部日志', s: '实时输出与排错', action: 'goto-logs' },
  ];
  return `<div class="quick-grid">${tiles.map(t => `<button class="quick-tile" data-action="${t.action}"><span class="qt-ic">${icon(t.ic)}</span><span class="grow"><span class="qt-t" style="display:block">${t.t}</span><span class="qt-s" style="display:block">${t.s}</span></span></button>`).join('')}</div>`;
}

function dashboardLogsHTML() {
  const st = S.status;
  const logs = (st && st.service && st.service.recent_logs) || [];
  if (!logs.length) return `<div class="log-empty">还没有日志。启动服务后，这里会滚动显示最新动态。</div>`;
  return `<div class="mini-logs">${logs.slice(-6).map(l => `<div class="mini-log ${l.level}"><span class="ml-t">${fmtTime(l.t)}</span><span class="ml-x">${esc(l.text)}</span></div>`).join('')}</div>`;
}

function fmtTokS(v) {
  const n = Number(v || 0);
  if (!isFinite(n) || n <= 0.01) return '—';
  return n >= 1000 ? Math.round(n).toLocaleString() : n.toFixed(0);
}
function prefillCardHTML() {
  const live = liveMetrics();
  const op = isOperational();
  const pfLive = Number(live.prefill_tok_s || 0);
  const pfLast = Number(live.prefill_tok_s_last || 0);
  const bp = (live.best && live.best.prefill) || {};
  const generating = op && live.state === 'generating';
  let val = '—', tag = '', tagCls = '';
  if (op && pfLive > 0) { val = fmtTokS(pfLive); tag = generating ? '平均' : '最近'; tagCls = 'accent'; }
  else if (op && pfLast > 0) { val = fmtTokS(pfLast); tag = '上次'; tagCls = 'accent'; }
  const hist = ((live.history && live.history.prefill_tok_s_mean) || []).slice(-40);
  const bits = [];
  if (pfLast > 0) bits.push(`上次 ${fmtTokS(pfLast)} tok/s`);
  if (bp.tok_s) bits.push(`最佳 ${fmtTokS(bp.tok_s)} tok/s`);
  if (bp.read_tokens) bits.push(`读入 ${fmtNum(bp.read_tokens)} tokens`);
  return `<div class="card mon-mini">
    <div class="card-head">
      <div><div class="card-title">${icon('gauge')}预填充速度 <em class="kpi-tag">${tag}</em></div><div class="card-sub">prompt 处理速度（prefill），来自官方 /metrics</div></div>
      <span class="pill ${tagCls}"><span class="dot"></span>${tag || (op ? '待请求' : 'OFFLINE')}</span>
    </div>
    <div class="mon-mini-row">
      <div class="mon-big">${val}<small>${val !== '—' ? 'tok/s' : ''}</small></div>
      <div class="mon-spark">${hist.length >= 2 ? sparkSVG(hist, { color: '#ff8a3d', w: 160, h: 34 }) : ''}</div>
    </div>
    <div class="mon-sub"><span class="ellipsis">${esc(bits.join(' · ') || (op ? '请求进来时实时显示 prompt 处理速度' : '服务就绪后显示'))}</span></div>
  </div>`;
}
function liveQueueCardHTML() {
  const live = liveMetrics();
  const op = isOperational();
  const queued = Number(live.queued || 0);
  const slots = live.slots || {};
  const active = Number(slots.active || 0), total = Number(slots.total || 0);
  const qdepth = Number(slots.queue_depth != null ? slots.queue_depth : queued);
  const queue = Array.isArray(live.queue) ? live.queue : [];
  const pre = Number(live.preempted || 0);
  const tone = queued > 0 ? 'warn' : (op && live.state === 'generating' ? 'ok' : '');
  const label = queued > 0 ? '排队中' : (op && live.state === 'generating' ? '运行中' : (op ? '空闲' : '离线'));
  const items = queue.slice(0, 3).map((q, i) => `<div class="mon-qrow"><span class="mq-i">#${i + 1}</span><span class="ellipsis">${esc(q.api || q.path || '请求')} · ${esc(q.model || '—')}</span><span class="dim">${fmtNum(q.prompt_tokens || 0)} tokens</span>${q.waited_s != null ? `<span class="chip">已等 ${Number(q.waited_s).toFixed(1)}s</span>` : ''}</div>`).join('');
  return `<div class="card mon-mini">
    <div class="card-head">
      <div><div class="card-title">${icon('layers')}实时排队 <em class="kpi-tag">${queued}</em></div><div class="card-sub">等待请求、并发槽位与队列深度，来自官方 live 状态</div></div>
      <span class="pill ${tone}"><span class="dot"></span>${label}</span>
    </div>
    <div class="mon-mini-row">
      <div class="mon-big">${queued}<small>个等待</small></div>
      <div class="mon-qmeta"><span>运行中 <b>${active}</b> / ${total || '—'} 槽位</span><span>队列深度 <b>${qdepth}</b>${pre ? ` · 抢占 ${pre}` : ''}</span></div>
    </div>
    <div class="mon-qlist">${items || `<div class="mon-sub"><span>${op ? '当前没有等待中的请求' : '启动服务后实时显示排队情况'}</span></div>`}${queue.length > 3 ? `<div class="mon-sub"><span>另有 ${queue.length - 3} 个请求在排队…</span></div>` : ''}</div>
  </div>`;
}

function renderDashboard() {
  const el = $('#view-dashboard');
  if (!el) return;
  const pf = S.preflight;
  const mem = pf && pf.plan && pf.plan.memory;
  const op = isOperational();
  const mode = S.memMode === 'auto' ? (mem ? 'plan' : 'live') : S.memMode;
  const liveState = liveMetrics().state || 'offline';
  const totalTok = Number((liveMetrics().totals && liveMetrics().totals.requests) || 0);
  const tokLine = liveMetrics().tok_s ? `正在生成 ${Math.round(liveMetrics().tok_s)} tok/s` : (op ? (liveState === 'idle' ? '空闲待命' : liveState) : '离线');
  const series = chartSeries();
  const chartLegend = series.mode === 'history'
    ? `<span class="lg"><i></i>每次请求的解码速度 tok/s</span><span>来自最近 ${series.vals.length} 次请求 · 对话时切换为实时采样</span>`
    : `<span class="lg"><i></i>生成速度 tok/s</span><span>每 1.6 秒采样一次</span>`;
  el.innerHTML = `${renderChecklist()}
    <div class="dash-grid">
      <div class="span-8">${renderHero()}</div>
      <div class="span-4">${renderKpis()}</div>
      <div class="span-6">${prefillCardHTML()}</div>
      <div class="span-6">${liveQueueCardHTML()}</div>
      <div class="span-7 card">
        <div class="card-head">
          <div><div class="card-title">${icon('layers')}内存解剖</div><div class="card-sub">${mode === 'plan' ? '预检方案 · 每一 GB 显存和内存的去向一目了然' : '实时显存 · 来自 Basalt 服务与显卡驱动'}</div></div>
          <div class="seg-tabs">
            <button class="${mode === 'plan' ? 'active' : ''}" data-action="mem-mode" data-mode="plan">预检方案</button>
            <button class="${mode === 'live' ? 'active' : ''}" data-action="mem-mode" data-mode="live">实时显存</button>
          </div>
        </div>
        ${mode === 'plan' ? planMemoryHTML() : liveMemoryHTML()}
        <div class="card-foot">
          <span>${pf ? `预检于 ${pf.time_text || ''}${(pf.reclaim_mib || pf.ram_reclaim_mib) ? ' · 已按替换当前服务计算' : ''}` : '尚未预检'}</span>
          <button class="btn btn-ghost btn-xs" data-action="goto-preflight">查看完整报告 ${icon('arrow-up-right')}</button>
        </div>
      </div>
      <div class="span-5 card">
        <div class="card-head">
          <div><div class="card-title">${icon('activity')}吞吐曲线</div><div class="card-sub">${esc(tokLine)} · 累计 ${fmtNum(totalTok)} 次请求</div></div>
          <span class="pill ${op ? 'ok' : ''}"><span class="dot"></span>${op ? 'LIVE' : 'OFFLINE'}</span>
        </div>
        ${throughputChartHTML()}
        <div class="chart-legend">${chartLegend}</div>
      </div>
      <div class="span-7 card">
        <div class="card-head">
          <div><div class="card-title">${icon('cube')}模型队列</div><div class="card-sub">${(S.draft.models || []).length} 个模型已配置 · ${op ? '可直接加载 / 卸载' : '启动后可切换'}</div></div>
          <button class="btn btn-ghost btn-sm" data-action="goto-models">管理模型 ${icon('chevron-right')}</button>
        </div>
        ${queueHTML()}
      </div>
      <div class="span-5 card">
        <div class="card-head"><div><div class="card-title">${icon('sparkles')}快捷操作</div><div class="card-sub">常用动作一步直达</div></div></div>
        ${quickActionsHTML()}
        <div class="card-foot"><span>${S.boot && S.boot.install ? `Basalt ${S.boot.install.version} · ${esc(S.boot.install.dir)}` : '未检测到引擎'}</span></div>
      </div>
      <div class="span-12 card">
        <div class="card-head">
          <div><div class="card-title">${icon('terminal')}最近动态</div><div class="card-sub">来自 Basalt 的最新输出</div></div>
          <button class="btn btn-ghost btn-sm" data-action="goto-logs">全部日志 ${icon('chevron-right')}</button>
        </div>
        ${dashboardLogsHTML()}
      </div>
    </div>`;
}

/* ============================================================================
   Models & presets page
   ============================================================================ */
function scanForEntry(entry) {
  return (S.boot.models || []).find(m => normPath(m.path) === normPath(entry.model)) || null;
}
function renderModelCard(m, idx, expanded) {
  const prof = entryProfile(m);
  const scan = scanForEntry(m);
  const name = prettyModelName(scan ? scan.name : baseName(m.model).replace(/\.basalt$/i, ''));
  const ms = modelStatus(m.alias);
  const isStart = (S.draft && S.draft.start_model) === m.alias;
  const kvOpts = Array.from(new Set([...(prof.kv || ['fp16', 'int8', 'nvfp4']), m.kv].filter(Boolean)));
  const maxCtx = Math.max(Number(prof.context_max || 1048576), Number(m.max_context || 0));
  const sliderMax = Math.min(maxCtx, 1048576);
  const sliderVal = clamp(Number(m.max_context || 32768), 8192, sliderMax);
  const fill = ((sliderVal - 8192) / Math.max(1, sliderMax - 8192) * 100).toFixed(1);
  const presets = S.boot.presets || [];
  const quickCtx = [32768, 131072, 262144, 1048576].filter(v => v <= maxCtx);
  const activePreset = presets.find(p => Number(p.context) === Number(m.max_context));
  const pf = S.preflight;
  const pfMatch = pf && pf.params && normPath(pf.params.model) === normPath(m.model) && Number(pf.params.max_context) === Number(m.max_context) && String(pf.params.kv) === String(m.kv);
  const staleMini = pfMatch && pf.ok && pf.params && (Number(pf.params.max_running) !== Number(m.max_running) || String(pf.params.kv_pool) !== String(m.kv_pool) || String(pf.params.ple_io || '') !== String(m.ple_io || ''));
  const side = pfMatch ? `<div class="pf-mini">
      <div class="pm-title"><span>预检结论</span><span class="pill ${pf.level === 'fits' ? 'ok' : pf.level === 'ram' ? 'warn' : 'danger'}"><span class="dot"></span>${pf.level === 'fits' ? '全量显存' : pf.level === 'ram' ? '借内存' : '放不下'}</span></div>
      <div class="pm-verdict ${pf.ok ? (pf.level === 'ram' ? 'warn' : 'ok') : 'danger'}">${pf.ok ? (pf.level === 'fits' ? '可以启动 · 全量进显存' : '可以启动 · 专家借内存') : '当前配置无法启动'}</div>
      <div class="pm-lines">${pf.plan && pf.plan.memory ? `<span>显存 <b>${fmtGB((pf.plan.memory.cards[0] || {}).used)}</b> / ${fmtGB((pf.plan.memory.cards[0] || {}).total)}</span><span>内存 <b>${fmtGB((pf.plan.memory.host || {}).total)}</b> · 专家 <b>${fmtNum((pf.plan.memory.host || {}).experts)}</b> 个在内存</span>` : `<span>${esc((pf.issues && pf.issues[0] && pf.issues[0].message) || '')}</span>`}${staleMini ? '<span style="color:var(--warn)">参数有改动，建议重跑预检</span>' : ''}</div>
      <button class="btn btn-soft btn-sm btn-block" data-action="preflight-model" data-idx="${idx}">${icon('gauge')}重新预检</button>
    </div>` : `<div class="pf-mini pf-empty">${icon('gauge')}<p>启动前先算一笔账：显存够不够、内存借多少、能开多大上下文。</p><button class="btn btn-soft btn-sm btn-block" data-action="preflight-model" data-idx="${idx}">${icon('gauge')}预检此模型</button></div>`;

  return `<div class="model-config card ${expanded ? 'expanded' : ''}" data-idx="${idx}">
    <div class="mc-head" data-action="toggle-model" data-idx="${idx}">
      <div class="mc-ic">${icon('cube')}</div>
      <div class="mc-title">
        <div class="mc-name">${esc(name)}</div>
        <div class="mc-sub"><code>${esc(m.alias)}</code><span class="ellipsis">· ${esc(m.model)}</span></div>
      </div>
      <div class="mc-chips">${isStart ? `<span class="chip ok" title="点「启动服务」时会直接部署这个模型">${icon('play', 'ic-sm')}默认部署</span>` : ''}<span class="chip accent">${esc(String(m.kv).toUpperCase())}</span><span class="chip">${fmtCtx(m.max_context)}</span><span class="chip">${m.vision === 'off' ? '纯文本' : '视觉'}</span></div>
      <span class="pill ${ms.tone}"><span class="dot"></span>${ms.text}</span>
      <button class="icon-btn danger" data-action="remove-model" data-idx="${idx}" title="从配置移除" style="width:32px;height:32px;border:0;background:transparent">${icon('trash', 'ic-sm')}</button>
      <span class="chev">${icon('chevron-down')}</span>
    </div>
    ${expanded ? `<div class="mc-body">
      <div class="mc-form">
        <div class="field">
          <label>场景预设 <span class="dim" style="font-weight:400">一键套用上下文与 KV</span></label>
          <div class="preset-row">${presets.map(p => `<button class="preset-chip ${activePreset && activePreset.id === p.id ? 'active' : ''}" data-action="apply-preset" data-idx="${idx}" data-preset="${p.id}"><span class="pc-top"><span>${esc(p.name)}</span><b>${esc(p.badge)}</b></span><span class="pc-desc">${esc(p.desc)}</span></button>`).join('')}</div>
        </div>
        <div class="mc-grid">
          <div class="field"><label>API 模型别名 <span class="dim" style="font-weight:400">请求里的 model</span></label><input class="input" data-mfield="alias" data-idx="${idx}" value="${esc(m.alias)}" placeholder="qwen4" spellcheck="false"></div>
          <div class="field"><label>KV 缓存精度 <span class="dim" style="font-weight:400">${m.kv === 'nvfp4' ? '最省显存' : m.kv === 'int8' ? '省一半显存' : '默认'}</span></label><select class="input" data-mfield="kv" data-idx="${idx}">${kvOpts.map(k => `<option value="${esc(k)}" ${k === m.kv ? 'selected' : ''}>${esc(k)}${k === 'nvfp4' ? ' · 4-bit 最省' : k === 'int8' ? ' · 8-bit 均衡' : k === 'fp16' ? ' · 16-bit 默认' : ''}</option>`).join('')}</select></div>
          <div class="field full">
            <label>最大上下文 <span class="dim" style="font-weight:400">${fmtCtx(m.max_context)} tokens · 模型上限 ${fmtCtx(maxCtx)}</span></label>
            <div class="ctx-row"><input type="range" min="8192" max="${sliderMax}" step="1024" value="${sliderVal}" data-mfield="max_context" data-idx="${idx}" data-range="1" style="--fill:${fill}%"><input class="input" type="number" min="1024" max="${maxCtx}" step="1024" value="${m.max_context}" data-mfield="max_context" data-idx="${idx}" data-type="int" id="ctxnum-${idx}"></div>
            <div class="ctx-quick">${quickCtx.map(v => `<button class="${Number(m.max_context) === v ? 'active' : ''}" data-action="set-ctx" data-idx="${idx}" data-ctx="${v}">${fmtCtx(v)}</button>`).join('')}</div>
          </div>
          <div class="field"><label>并发请求数 <span class="dim" style="font-weight:400">max-running</span></label><select class="input" data-mfield="max_running" data-idx="${idx}" data-type="int">${[1, 2, 3, 4, 6, 8].map(n => `<option value="${n}" ${Number(m.max_running) === n ? 'selected' : ''}>${n} 路${n === 1 ? ' · 最省内存' : n === 2 ? ' · 推荐双开' : ''}</option>`).join('')}</select></div>
          <div class="field"><label>视觉输入 <span class="dim" style="font-weight:400">${prof.vision ? '图片 / 视频' : '该模型不支持'}</span></label><select class="input" data-mfield="vision" data-idx="${idx}" ${prof.vision ? '' : 'disabled'}><option value="off" ${m.vision === 'off' ? 'selected' : ''}>关闭 · 最省资源</option><option value="dynamic" ${m.vision === 'dynamic' ? 'selected' : ''}>动态 · 用时才借显存（推荐）</option><option value="cpu" ${m.vision === 'cpu' ? 'selected' : ''}>CPU · 慢但不占显存</option></select></div>
          <div class="field"><label>KV 池策略 <span class="dim" style="font-weight:400">kv-pool</span></label><select class="input" data-mfield="kv_pool" data-idx="${idx}"><option value="on" ${m.kv_pool === 'on' ? 'selected' : ''}>弹性增长 · 推荐</option><option value="full" ${m.kv_pool === 'full' ? 'selected' : ''}>整段预占 · 最稳但吃显存</option></select></div>
          ${prof.ple ? `<div class="field"><label>n-gram 表读取 <span class="dim" style="font-weight:400">ple-io</span></label><select class="input" data-mfield="ple_io" data-idx="${idx}"><option value="direct" ${m.ple_io !== 'ram' ? 'selected' : ''}>direct · SSD 按需读（省 10GB 内存）</option><option value="ram" ${m.ple_io === 'ram' ? 'selected' : ''}>ram · 锁进内存，更快</option></select></div>` : ''}
        </div>
        <details class="mc-advanced">
          <summary>高级参数 · GPU、草稿加速、自动卸载</summary>
          <div class="mc-grid">
            <div class="field"><label>使用显卡</label><input class="input" data-mfield="gpu" data-idx="${idx}" value="${esc(m.gpu || '0')}" placeholder="0 或 0,1" spellcheck="false"></div>
            <div class="field"><label>多卡模式</label><select class="input" data-mfield="gpu_mode" data-idx="${idx}"><option value="" ${!m.gpu_mode ? 'selected' : ''}>自动 / 单卡</option><option value="peer" ${m.gpu_mode === 'peer' ? 'selected' : ''}>peer · 副卡帮忙算专家</option><option value="split" ${m.gpu_mode === 'split' ? 'selected' : ''}>split · 按层切分</option><option value="pool" ${m.gpu_mode === 'pool' ? 'selected' : ''}>pool · 请求池（仅服务端）</option></select></div>
            ${prof.drafter ? `<div class="field"><label>草稿加速器</label><select class="input" data-mfield="drafter" data-idx="${idx}"><option value="" ${!m.drafter ? 'selected' : ''}>自动 · 模型决定</option><option value="dmtp" ${m.drafter === 'dmtp' ? 'selected' : ''}>dmtp · MTP + DFlash 2</option><option value="dflash2" ${m.drafter === 'dflash2' ? 'selected' : ''}>dflash2 · 块草稿</option><option value="mtp" ${m.drafter === 'mtp' ? 'selected' : ''}>mtp · 多 token 预测</option></select></div>` : ''}
            <div class="field"><label>空闲自动卸载 <span class="dim">秒，0=关闭</span></label><input class="input" type="number" min="0" step="30" value="${m.idle_unload || 0}" data-mfield="idle_unload" data-idx="${idx}" data-type="int"></div>
            <div class="field"><label>最小空闲显存 <span class="dim">MiB，0=关闭</span></label><input class="input" type="number" min="0" step="128" value="${m.min_free_vram_mib || 0}" data-mfield="min_free_vram_mib" data-idx="${idx}" data-type="int"></div>
            <div class="field"><label>草稿窗口 <span class="dim">spec，留空=自动</span></label><input class="input" type="number" min="0" max="32" value="${esc(m.spec || '')}" data-mfield="spec" data-idx="${idx}" placeholder="自动"></div>
            <div class="field" style="justify-content:flex-end"><label class="check" style="height:38px"><input type="checkbox" data-mfield="fit_max_tokens" data-idx="${idx}" ${m.fit_max_tokens ? 'checked' : ''}> 输出长度超出时自动截断而非报错</label></div>
          </div>
        </details>
      </div>
      <div class="mc-side">${side}</div>
    </div>` : ''}
  </div>`;
}

function renderServiceSettings() {
  const s = S.draft.server || {};
  const eng = S.draft.engine || {};
  const gpuCount = Math.max(1, gpuList().length);
  const maxLoadedOpts = [];
  for (let i = 1; i <= Math.max(1, Math.min(gpuCount, 8)); i++) maxLoadedOpts.push(i);
  const host = s.host || '127.0.0.1';
  const noKey = !(S.boot.settings && S.boot.settings.has_key);
  return `<div class="card service-settings">
    <div class="card-head">
      <div><div class="card-title">${icon('server')}服务与内存策略</div><div class="card-sub">监听地址、端口、多模型路由与引擎级缓存；改完自动保存</div></div>
      <span class="pill ${gpuCount > 1 ? 'info' : ''}">${gpuCount > 1 ? `${gpuCount} 张显卡` : '单卡模式'}</span>
    </div>
    <div class="set-grid">
      <div class="field"><label>监听范围</label><select class="input" data-sfield="host"><option value="127.0.0.1" ${host === '127.0.0.1' ? 'selected' : ''}>仅本机 · 127.0.0.1（推荐）</option><option value="0.0.0.0" ${host === '0.0.0.0' ? 'selected' : ''}>局域网 · 0.0.0.0（需要密钥）</option></select></div>
      <div class="field"><label>API 端口</label><input class="input" type="number" min="1" max="65535" value="${s.port || 8080}" data-sfield="port" data-type="int"></div>
      <div class="field"><label>同时驻留模型 <span class="dim">max-loaded-models</span></label><select class="input" data-sfield="max_loaded_models" data-type="int" ${gpuCount < 2 ? 'disabled' : ''}>${maxLoadedOpts.map(n => `<option value="${n}" ${Number(s.max_loaded_models || 1) === n ? 'selected' : ''}>${n} 个${n === 1 ? ' · 单卡默认' : ' · 需分卡驻留'}</option>`).join('')}</select></div>
      <div class="field"><label>独立控制台端口 <span class="dim">web-port，0=共用</span></label><input class="input" type="number" min="0" max="65535" value="${s.web_port || 0}" data-sfield="web_port" data-type="int"></div>
    </div>
    ${host === '0.0.0.0' && noKey ? `<div class="inline-warn">${icon('alert-triangle')}已选择局域网监听，但没有设置 API Key。请先到「设置 → 访问密钥」生成密钥，否则服务会拒绝启动。</div>` : ''}
    ${gpuCount < 2 ? `<div class="mem-note" style="margin-top:12px">${icon('info')}<span>单卡一次只能驻留 1 个模型；配置多个模型后，Basalt 0.8 会按请求里的别名自动换入，并把排队请求管好。</span></div>` : `<div class="mem-note" style="margin-top:12px">${icon('info')}<span>同时驻留多个模型时，每个模型必须分到不同的显卡（互不共享显卡）；否则启动会被拒绝。</span></div>`}
    <details>
      <summary>高级 · 排队上限与会话缓存</summary>
      <div class="set-grid">
        <div class="field"><label>最大排队请求 <span class="dim">0=不限</span></label><input class="input" type="number" min="0" value="${s.max_queue || 0}" data-sfield="max_queue" data-type="int"></div>
        <div class="field"><label>排队超时 <span class="dim">秒，0=不限</span></label><input class="input" type="number" min="0" value="${s.queue_timeout || 0}" data-sfield="queue_timeout" data-type="int"></div>
        <div class="field"><label>会话缓存（内存） <span class="dim">MiB</span></label><input class="input" type="number" min="0" step="256" value="${eng.conversation_cache_mib || 0}" data-efield="conversation_cache_mib" data-type="int"></div>
        <div class="field"><label>会话缓存（磁盘） <span class="dim">MiB</span></label><input class="input" type="number" min="0" step="1024" value="${eng.conversation_cache_disk_mib || 0}" data-efield="conversation_cache_disk_mib" data-type="int"></div>
        <div class="field"><label>内存保底 <span class="dim">MiB，默认 2048，0=关闭</span></label><input class="input" type="number" min="0" step="256" value="${eng.ram_reserve_mib != null ? eng.ram_reserve_mib : 2048}" data-efield="ram_reserve_mib" data-type="int"></div>
        <div class="field"><label>预留显存 <span class="dim">MiB，最少 1024（防掉速）</span></label><input class="input" type="number" min="1024" step="256" value="${Math.max(1024, Number(eng.vram_reserve_mib || 1024))}" data-efield="vram_reserve_mib" data-type="int"></div>
      </div>
      <div class="mem-note" style="margin-top:10px">${icon('info')}<span><b>防掉速提示：</b>0.8 版掉速多因显存预留不足——驱动把显存换页到内存，解码速度会断崖式下跌。预留显存至少 <b>1024 MiB</b>（16G 卡建议 1024–2048）；内存保底默认 <b>2048 MiB</b>，避免专家权重借内存时把系统内存挤爆。改完保存并重启服务生效。</span></div>
      <div class="hint" style="margin-top:8px;font-size:11.5px;color:var(--text-3)">会话缓存用于在多轮对话间保留 KV，开启后会占用内存；不确定时保持 0 即可。</div>
    </details>
  </div>`;
}

function renderLibrary() {
  const q = (S.librarySearch || '').trim().toLowerCase();
  const configured = new Set(((S.draft && S.draft.models) || []).map(m => normPath(m.model)));
  const external = S.boot.config && S.boot.config.mode === 'external';
  const all = S.boot.models || [];
  const list = all.filter(m => !q || m.name.toLowerCase().includes(q) || (m.label || '').toLowerCase().includes(q) || m.path.toLowerCase().includes(q));
  if (!list.length) {
    return `<div class="empty-card">${icon('folder')}<b>${all.length ? '没有匹配的模型文件' : '模型目录里还没有 .basalt 文件'}</b>${all.length ? '换个关键词试试' : '把模型包放进模型目录，或在设置里添加新的模型目录后刷新。'}</div>`;
  }
  return `<div class="library-grid">${list.map(m => {
    const isConf = configured.has(normPath(m.path));
    const canAdd = m.selectable && !isConf && !external;
    const badge = m.version ? `<span class="chip ${m.parts > 1 ? 'violet' : ''}">格式 v${m.version}${m.parts > 1 ? ` · ${m.parts} 卷` : ''}</span>` : '';
    return `<div class="lib-card ${isConf ? 'configured' : ''}">
      <div class="lib-top"><div class="lib-name">${esc(prettyModelName(m.name))}</div><span class="chip">${esc(m.label || m.family)}</span></div>
      <div class="lib-meta"><span class="chip"><b>${esc(m.size_text)}</b></span>${badge}<span class="chip">${esc(m.modified)}</span></div>
      <div class="lib-path" title="${esc(m.path)}">${esc(m.path)}</div>
      ${m.selectable ? '' : `<div class="lib-note warn">${esc(m.note)}</div>`}
      <div class="lib-foot">
        <span class="lib-note">${isConf ? '已在运行配置中' : m.selectable ? '可加入运行配置' : '不可直接选择'}</span>
        <button class="btn btn-sm ${canAdd ? 'btn-soft' : ''}" data-action="add-model" data-path="${esc(m.path)}" ${canAdd ? '' : 'disabled'}>${isConf ? icon('check') + '已添加' : m.selectable ? icon('plus') + '加入配置' : '不可用'}</button>
      </div>
    </div>`;
  }).join('')}</div>`;
}

const REC_LEVEL = {
  fits: { cls: 'ok', text: '16G 可跑' },
  tight: { cls: 'warn', text: '16G 可试（偏紧）' },
  no: { cls: 'danger', text: '16G 放不下' },
};
function renderRecommend() {
  const dir = (S.boot.model_dirs && S.boot.model_dirs[0]) || 'D://Basalt//models';
  const list = S.boot.recommended || [];
  const have = (S.boot.models || []).map(m => baseName(m.path));
  return `<div class="rec-note-bar">${icon('info')}<span>下载体积为 Hugging Face 仓库里的真实文件大小（2026-12-16 核对）；「16G 可跑」依据 Basalt 0.8 官方模型文档，最终能不能跑以本机「内存预检」为准。</span></div>
  <div class="recommend-grid">${list.map(r => {
    const lv = REC_LEVEL[r.level] || REC_LEVEL.no;
    const cmd = `uv tool run --from huggingface-hub hf download ${r.repo} ${r.file} --local-dir "${dir}"`;
    const onDisk = have.includes(r.file);
    return `<div class="rec-card lv-${esc(r.level || 'no')}">
      <div class="rec-head"><span class="rec-name">${esc(r.name)}</span><span class="pill ${lv.cls}">${onDisk ? '已在本机 · ' : ''}${lv.text}</span></div>
      <div class="rec-meta"><span class="rec-size">${icon('download', 'ic-sm')}${esc(r.size)}</span>${r.tag ? `<span class="chip">${esc(r.tag)}</span>` : ''}</div>
      ${r.spec ? `<div class="rec-spec">${esc(r.spec)}</div>` : ''}
      <div class="rec-fit">${esc(r.fit)}</div>
      <div class="rec-note">${esc(r.note)}</div>
      <div class="rec-foot"><button class="btn btn-xs" data-action="copy-text" data-copy="${esc(cmd)}" data-msg="下载命令已复制">${icon('copy')}复制下载命令</button><a class="btn btn-xs btn-ghost" href="https://huggingface.co/${esc(r.repo)}" target="_blank" rel="noopener">Hugging Face ${icon('arrow-up-right')}</a></div>
    </div>`;
  }).join('')}</div>`;
}

function renderModels() {
  const el = $('#view-models');
  if (!el) return;
  const external = S.boot.config && S.boot.config.mode === 'external';
  const entries = (S.draft && S.draft.models) || [];
  const allCount = (S.boot.models || []).length;
  const saveLabel = S.saveState === 'dirty' ? '正在保存…' : S.saveState === 'error' ? '保存失败' : S.saveState === 'saved' ? '已自动保存' : '改动会自动保存';
  el.innerHTML = `
    <div class="page-head">
      <div><h2>运行配置</h2><p>选好模型、套一个场景预设，Deck 会生成合法的 Basalt 0.8 配置并自动保存。</p></div>
      <div class="page-head-actions">
        <span class="save-state ${S.saveState}" id="saveState">${icon(S.saveState === 'saved' ? 'check' : S.saveState === 'error' ? 'alert-triangle' : 'save', 'ic-sm')}${saveLabel}</span>
        <button class="btn btn-sm" data-action="refresh-catalog">${icon('refresh')}刷新模型库</button>
        <button class="btn btn-sm btn-primary" data-action="scroll-library">${icon('plus')}添加模型</button>
      </div>
    </div>
    ${external ? `<div class="banner warn">${icon('alert-triangle')}<div class="grow"><b>当前使用外部配置文件</b> · <code>${esc(S.boot.config.path)}</code><br>为防止误改你的原配置，下面的编辑已锁定。可以把它导入成 Deck 托管配置，或切回托管模式。</div><div class="row"><button class="btn btn-sm" data-action="import-config" data-path="${esc(S.boot.config.path)}">导入到 Deck 配置</button><button class="btn btn-sm btn-ghost" data-action="clear-external">切回托管配置</button></div></div>` : ''}
    <fieldset class="plain-fieldset" ${external ? 'disabled' : ''} style="border:0;padding:0;margin:0;min-width:0">
      ${entries.length ? entries.map((m, i) => renderModelCard(m, i, !!S.modelsExpanded[i])).join('') : `<div class="empty-card">${icon('cube')}<b>还没有配置任何模型</b>从下面的模型库里挑一个 .basalt 文件加入即可。</div>`}
      ${renderServiceSettings()}
    </fieldset>

    <div class="section-head" id="libraryAnchor">
      <h3>${icon('folder')}模型库 <span class="sh-sub">${allCount} 个 .basalt 文件 · ${(S.boot.model_dirs || []).length} 个目录</span></h3>
      <div class="section-head-actions">
        <div class="search-box">${icon('search')}<input class="input" id="libSearch" placeholder="搜索模型名称或路径…" value="${esc(S.librarySearch)}"></div>
      </div>
    </div>
    <div id="libraryBox">${renderLibrary()}</div>

    <div class="section-head"><h3>${icon('download')}推荐模型 <span class="sh-sub">体积已核实 · 标明 16G 显存能不能跑</span></h3></div>
    ${renderRecommend()}
    <div class="card-foot" style="border:0;margin-top:18px;padding:0"><span>模型文件位于：${(S.boot.model_dirs || []).map(d => `<code>${esc(d)}</code>`).join(' ')}</span><button class="btn btn-ghost btn-xs" data-action="open-dir" data-target="models">${icon('folder')}打开模型目录</button></div>`;
}

function updateModelsLive() {
  if (S.view !== 'models') return;
  // Update status pills without re-rendering inputs (so typing is never interrupted).
  $$('#view-models .model-config').forEach(card => {
    const idx = Number(card.dataset.idx);
    const m = S.draft.models[idx];
    if (!m) return;
    const ms = modelStatus(m.alias);
    const pill = card.querySelector('.mc-head .pill');
    if (pill) { pill.className = 'pill ' + ms.tone; pill.innerHTML = `<span class="dot"></span>${ms.text}`; }
  });
}

async function saveDraft(force = false) {
  if (S.saveState === 'dirty' || force) S.saveState = 'dirty';
  const el = $('#saveState');
  if (el) { el.className = 'save-state dirty'; el.innerHTML = `${icon('save', 'ic-sm')}正在保存…`; }
  const v = S.draftVersion;
  try {
    const res = await api('/api/draft', { method: 'PUT', body: { draft: S.draft } });
    if (v === S.draftVersion) {
      S.draft = res.draft;
      S.draftDirty = false;
      S.saveState = 'saved';
      const el2 = $('#saveState');
      if (el2) { el2.className = 'save-state saved'; el2.innerHTML = `${icon('check', 'ic-sm')}已自动保存`; }
    } else {
      clearTimeout(S.draftTimer);
      S.draftTimer = setTimeout(() => saveDraft(), 500);
    }
  } catch (e) {
    S.saveState = 'error';
    const el2 = $('#saveState');
    if (el2) { el2.className = 'save-state dirty'; el2.innerHTML = `${icon('alert-triangle', 'ic-sm')}保存失败：${esc(e.message)}`; }
  }
}
function markDraftDirty() {
  S.draftDirty = true;
  S.draftVersion++;
  S.saveState = 'dirty';
  const el = $('#saveState');
  if (el) { el.className = 'save-state dirty'; el.innerHTML = `${icon('save', 'ic-sm')}正在保存…`; }
  clearTimeout(S.draftTimer);
  S.draftTimer = setTimeout(() => saveDraft(), 650);
}
function updateModelCardSummary(idx) {
  const m = S.draft.models[idx];
  const card = $(`#view-models .model-config[data-idx="${idx}"]`);
  if (!m || !card) return;
  const aliasEl = card.querySelector('.mc-sub code');
  if (aliasEl) aliasEl.textContent = m.alias || 'model';
  const chips = card.querySelectorAll('.mc-chips .chip');
  if (chips[0]) chips[0].textContent = String(m.kv || '').toUpperCase();
  if (chips[1]) chips[1].textContent = fmtCtx(m.max_context);
  if (chips[2]) chips[2].textContent = m.vision === 'off' ? '纯文本' : '视觉';
  const label = card.querySelector('.field .ctx-row')?.closest('.field')?.querySelector('label .dim');
  if (label) label.textContent = `${fmtCtx(m.max_context)} tokens · 模型上限 ${fmtCtx(Math.max(entryProfile(m).context_max || 1048576, m.max_context || 0))}`;
  card.querySelectorAll('.ctx-quick button').forEach(b => b.classList.toggle('active', Number(b.dataset.ctx) === Number(m.max_context)));
}

/* ============================================================================
   Preflight page
   ============================================================================ */
function initPfForm(force = false) {
  const models = (S.draft && S.draft.models) || [];
  if (!models.length) { S.pfForm = null; return; }
  const idx = clamp(Number(S.preflightModelIdx) || 0, 0, models.length - 1);
  const e = models[idx];
  if (force || !S.pfForm || S.pfForm.model_index !== idx || normPath(S.pfForm._model) !== normPath(e.model)) {
    S.pfForm = { model_index: idx, _model: e.model, kv: e.kv, max_context: e.max_context, max_running: e.max_running, kv_pool: e.kv_pool, ple_io: e.ple_io || (entryProfile(e).ple ? 'direct' : ''), gpu: e.gpu || '0', gpu_mode: e.gpu_mode || '' };
  }
}
function pfEntry() {
  const models = (S.draft && S.draft.models) || [];
  if (!models.length || !S.pfForm) return null;
  return models[clamp(S.pfForm.model_index, 0, models.length - 1)];
}
async function loadDoctor() {
  if (S.doctorBusy) return;
  S.doctorBusy = true;
  try {
    const res = await api('/api/doctor');
    S.doctor = res;
  } catch (e) { S.doctor = { ok: false, error: e.message, checks: [] }; }
  S.doctorBusy = false;
  if (S.view === 'preflight') { renderPreflight(); }
}
const CHECK_LABELS = { driver: '显卡驱动', gpu: 'Blackwell 显卡', cublas: 'cuBLAS 库', ram: '系统内存', python: 'Python 环境', model: '模型文件', port: 'API 端口', web_port: '网页端口', disk: '磁盘空间', config: '配置文件', arguments: '启动参数', doctor: '环境体检' };
function renderDoctorList(doc) {
  if (!doc) return `<div class="doc-item"><span class="ic">${icon('refresh', 'ic-sm')}</span><span>正在体检运行环境…</span></div>`;
  const checks = doc.checks || [];
  if (!checks.length) return `<div class="doc-item fail">${icon('alert-triangle', 'ic-sm')}<span>${esc(doc.error || '体检没有返回结果')}</span></div>`;
  return `<div class="doc-list">${checks.map(c => {
    const ic = c.status === 'ok' ? 'check-circle' : c.status === 'warn' ? 'alert-triangle' : 'x';
    return `<div class="doc-item ${c.status === 'ok' ? 'ok' : c.status === 'warn' ? 'warn' : 'fail'}">${icon(ic, 'ic-sm')}<span><b>${esc(CHECK_LABELS[c.id] || c.id)}</b>${esc(c.message || '')}</span></div>`;
  }).join('')}</div>`;
}

function renderPfResult(pf) {
  const mem = pf.plan && pf.plan.memory;
  const card = (mem && mem.cards && mem.cards[0]) || {};
  const host = (mem && mem.host) || {};
  let tone = 'danger', ic = 'alert-triangle', title = '当前配置无法启动', desc = '';
  if (pf.ok && pf.level === 'fits') { tone = 'ok'; ic = 'check-circle'; title = '全量装进显存 · 可以启动'; desc = '所有路由专家都能常驻显卡，上下文用满时也不会有专家掉到内存。'; }
  else if (pf.ok && pf.level === 'ram') { tone = 'warn'; ic = 'layers'; title = '可以启动 · 专家借用内存'; desc = `显卡放不下的 ${fmtNum(host.experts || 0)} 个专家会驻留在内存（约 ${fmtGB(host.expert_bytes || 0)}），Basalt 按需调度；启动与对话都没问题。`; }
  else { desc = (pf.issues && pf.issues[0] && pf.issues[0].message) || (mem && mem.why) || pf.plan_error || '请检查模型路径和参数。'; }

  const stats = mem ? `
    <div class="pf-detail-grid">
      <div class="pf-stat"><div class="ps-k">显卡显存占用</div><div class="ps-v">${fmtGB(card.used)}</div><div class="ps-s">共 ${fmtGB(card.total)} · 空闲 ${fmtGB(Math.max(0, (card.total || 0) - (card.used || 0)))}</div></div>
      <div class="pf-stat hot"><div class="ps-k">借用系统内存</div><div class="ps-v">${fmtGB(host.total)}</div><div class="ps-s">${mem.reclaimed_ram ? `替换后可用 ${fmtGB((host.available || 0) + mem.reclaimed_ram)}` : `启动前可用 ${fmtGB(host.available)}`}</div></div>
      <div class="pf-stat"><div class="ps-k">模型权重（显存）</div><div class="ps-v">${fmtGB(card.weights)}</div><div class="ps-s">稠密层 + 输出头 + 草稿器</div></div>
      <div class="pf-stat"><div class="ps-k">KV 缓存（当前）</div><div class="ps-v">${fmtGB(card.kv && card.kv.bytes)}</div><div class="ps-s">每 token ${card.kv ? (card.kv.per_token / 1024).toFixed(1) : '—'} KB · 用满 ${fmtGB(card.kv && card.kv.full)}</div></div>
      <div class="pf-stat"><div class="ps-k">显存里的专家</div><div class="ps-v">${fmtNum((card.experts && card.experts.count) || 0)} 个</div><div class="ps-s">用满上下文仍留 ${fmtNum((card.experts && card.experts.full) || 0)} 个 · 占 ${Math.round(((card.experts && card.experts.share) || 0) * 100)}%</div></div>
      <div class="pf-stat"><div class="ps-k">内存里的专家</div><div class="ps-v">${fmtNum(host.experts || 0)} 个</div><div class="ps-s">${esc(String(host.ple_mode || 'direct'))} 读取 n-gram 表</div></div>
      <div class="pf-stat"><div class="ps-k">运行缓冲 + 预留</div><div class="ps-v">${fmtGB((card.workspace || 0) + (card.runtime || 0) + (card.reserve || 0))}</div><div class="ps-s">工作区 ${fmtGB(card.workspace)} · 运行时 ${fmtGB(card.runtime)}</div></div>
      <div class="pf-stat"><div class="ps-k">n-gram 表 / 固定缓冲</div><div class="ps-v">${fmtGB(host.ple)} / ${fmtGB(host.pinned)}</div><div class="ps-s">${host.ple > 0 ? 'n-gram 表已锁进内存' : 'n-gram 表不占内存（按需读）'}</div></div>
    </div>` : '';

  const lc = (mem && mem.largest_context) || {};
  const lcRows = Object.keys(lc).map(k => {
    const r = lc[k] || {};
    const cur = mem && mem.kv === k;
    const fmt = n => n ? `${fmtNum(n)} <span class="dim">(${fmtCtx(n)})</span>` : '<span class="dim">放不下</span>';
    return `<tr class="${cur ? 'current' : ''}"><td><b>${esc(k)}</b>${cur ? ' <span class="pill accent" style="height:18px;font-size:10px;padding:0 6px">当前</span>' : ''}</td><td>${fmt(r.starts)}</td><td>${fmt(r.fits)}</td></tr>`;
  }).join('');
  const lcAllZero = Object.keys(lc).length > 0 && Object.values(lc).every(r => !(r && (r.starts || r.fits)));
  const lcHTML = (lcRows && !(pf.adjusted && lcAllZero)) ? `<div class="card tight"><div class="card-head" style="margin-bottom:8px"><div><div class="card-title" style="font-size:13.5px">${icon('layers')}各 KV 精度的最大上下文</div><div class="card-sub">同样 16G 显存，换一种 KV 能开多大</div></div></div><table class="pf-table"><thead><tr><th>KV 格式</th><th>能启动的最大上下文</th><th>全量专家驻留显存的上限</th></tr></thead><tbody>${lcRows}</tbody></table><div class="hint" style="margin-top:8px;font-size:11px;color:var(--text-3)">「能启动」= 放得下权重、KV、缓冲和至少可用专家缓存；「全量驻留」= 所有专家都留在显存，上下文用满也不掉内存。0 表示该精度下放不下。</div></div>` : '';

  const adviceList = (pf.advice && pf.advice.length) ? `<div class="advice-box"><div class="advice-title">${icon('lightbulb')}怎么调就能跑起来</div><ul>${pf.advice.map(a => `<li>${esc(a)}</li>`).join('')}</ul></div>` : '';
  const issuesHTML = (pf.issues && pf.issues.length) ? `<div class="banner danger" style="margin-bottom:0">${icon('alert-triangle')}<div><b>需要先解决 ${pf.issues.length} 个问题</b><ul style="margin:5px 0 0;padding-left:18px">${pf.issues.map(i => `<li>${esc((CHECK_LABELS[i.id] || i.id) + '：' + i.message)}</li>`).join('')}</ul></div></div>` : '';
  const adviceHTML = (pf.advice && pf.advice.length) ? `<div class="advice-box"><div class="advice-title">${icon('lightbulb')}${pf.ok ? '小提示' : '怎么调就能跑起来'}</div><ul>${pf.advice.map(a => `<li>${esc(a)}</li>`).join('')}</ul></div>` : '';
  const doctor = pf.doctor || S.doctor;
  const checks = (doctor && doctor.checks) || [];
  const cc = pf.config_check;
  const checksHTML = `<div class="card tight"><div class="card-head" style="margin-bottom:10px"><div><div class="card-title" style="font-size:13.5px">${icon('shield')}环境体检与配置检查</div><div class="card-sub">doctor 与 config check 都会在启动前自动再跑一遍</div></div><span class="pill ${pf.ok ? 'ok' : 'danger'}"><span class="dot"></span>${pf.ok ? '全部通过' : '存在问题'}</span></div>
    <div class="checks-grid">${checks.map(c => `<div class="check-pill ${c.status === 'ok' ? 'ok' : c.status === 'warn' ? 'warn' : 'fail'}">${icon(c.status === 'ok' ? 'check-circle' : c.status === 'warn' ? 'alert-triangle' : 'x')}<div><b>${esc(CHECK_LABELS[c.id] || c.id)}</b><span>${esc(c.message || '')}</span></div></div>`).join('')}
    <div class="check-pill ${cc && cc.ok === false ? 'fail' : 'ok'}">${icon(cc && cc.ok === false ? 'x' : 'check-circle')}<div><b>配置文件检查</b><span>${cc ? (cc.ok === false ? (cc.errors || []).map(e => `${e.path} ${e.message}`).join('；') : '配置合法，启动时不会因字段错误被拒绝') : '未运行'}</span></div></div></div></div>`;

  const rawText = JSON.stringify({ params: pf.params, doctor: pf.doctor, config_check: pf.config_check, plan: pf.plan }, null, 2);
  const badges = `<div class="verdict-badges">
    <span class="chip accent">${esc(String(pf.params.kv).toUpperCase())} KV</span>
    <span class="chip">${fmtCtx(pf.params.max_context)} 上下文</span>
    <span class="chip">并发 ${pf.params.max_running}</span>
    <span class="chip">${esc(pf.params.kv_pool === 'full' ? 'KV 整段预占' : 'KV 弹性增长')}</span>
    ${(pf.reclaim_mib || pf.ram_reclaim_mib) ? `<span class="chip ok">${icon('refresh', 'ic-sm')}已按替换当前服务计算${pf.reclaim_mib ? ` · 显存 ${fmtGBm(pf.reclaim_mib)}` : ''}${pf.ram_reclaim_mib ? ` · 内存 ${(pf.ram_reclaim_mib / 1024).toFixed(0)} GB` : ''}</span>` : ''}
    ${isPreflightStale() ? `<span class="chip warn">${icon('alert-triangle', 'ic-sm')}配置已改动，结果可能过期</span>` : ''}
  </div>`;

  return `<div class="card verdict-card ${tone}">
      <div class="verdict-head">
        <div class="verdict-ic">${icon(ic)}</div>
        <div class="grow"><div class="verdict-title">${title}</div><div class="verdict-desc">${esc(desc)}</div>${badges}</div>
      </div>
      ${mem ? `<div class="verdict-body">${memAnatomyHTML(mem).replace('<div class="verdict-body" style="margin-top:0;padding-top:0;border-top:0">', '').replace(/<\/div>$/, '')}</div>` : ''}
    </div>
    ${issuesHTML}
    ${adviceHTML}
    ${mem ? `<div class="card">${stats}</div>` : ''}
    ${lcHTML}
    ${checksHTML}
    <div class="card tight">
      <div class="row between wrap" style="margin-bottom:4px"><div class="card-title" style="font-size:13.5px">${icon('terminal')}预检命令</div><button class="btn btn-xs" data-action="copy-text" data-copy="${esc(pf.command || '')}" data-msg="预检命令已复制">${icon('copy')}复制命令</button></div>
      <div class="cmd-preview" style="margin-top:8px"><code>${esc(pf.command || '（未执行 gpu-plan）')}</code></div>
      <details class="raw-box" style="margin-top:12px"><summary>${icon('code', 'ic-sm')}查看原始 JSON（gpu-plan / doctor / config check）</summary><pre>${esc(rawText)}</pre></details>
    </div>`;
}

function renderPreflight() {
  const el = $('#view-preflight');
  if (!el) return;
  const models = (S.draft && S.draft.models) || [];
  if (!models.length) {
    el.innerHTML = `<div class="empty-card" style="padding:60px 20px">${icon('gauge')}<b>先添加一个模型，再做内存预检</b><div style="margin-top:12px"><button class="btn btn-primary" data-action="goto-models">${icon('plus')}去添加模型</button></div></div>`;
    return;
  }
  initPfForm(false);
  const f = S.pfForm;
  const e = pfEntry();
  const prof = entryProfile(e);
  const kvOpts = Array.from(new Set([...(prof.kv || ['fp16', 'int8', 'nvfp4']), f.kv].filter(Boolean)));
  const pf = S.preflight;
  const busy = S.preflightBusy;
  const doc = pf && pf.doctor ? pf.doctor : S.doctor;
  const ctxQuick = [8192, 32768, 131072, 262144, 1048576].filter(v => v <= Math.max(prof.context_max || 1048576, 1048576));
  el.innerHTML = `
    <div class="page-head">
      <div><h2>启动前，先算清这笔账</h2><p>Basalt 0.8 的 <code>--gpu-plan</code> 会按真实启动的算法试算显存与内存：不加载权重、不读大文件，通常 2–5 秒出结果。</p></div>
      <div class="page-head-actions">
        <button class="btn btn-sm" data-action="retry-doctor">${icon('refresh')}重新体检</button>
        <button class="btn btn-primary" data-action="run-preflight" ${busy ? 'disabled' : ''}>${busy ? '<span class="spin"></span>正在预检…' : icon('play') + '开始内存预检'}</button>
      </div>
    </div>
    <div class="pf-layout">
      <div class="pf-form">
        <div class="card">
          <div class="card-head"><div><div class="card-title">${icon('sliders')}预检参数</div><div class="card-sub">改这里只影响预检，不会动你的运行配置</div></div></div>
          <div class="field" style="margin-bottom:12px"><label>选择模型</label><select class="input" data-pffield="model_index" data-type="int">${models.map((m, i) => `<option value="${i}" ${i === f.model_index ? 'selected' : ''}>${esc(m.alias)} · ${esc(prettyModelName(baseName(m.model).replace(/\.basalt$/i, '')))}</option>`).join('')}</select></div>
          <div class="field" style="margin-bottom:12px"><label>KV 缓存精度</label><select class="input" data-pffield="kv">${kvOpts.map(k => `<option value="${esc(k)}" ${k === f.kv ? 'selected' : ''}>${esc(k)}${k === 'nvfp4' ? ' · 最省显存' : k === 'int8' ? ' · 省一半' : k === 'fp16' ? ' · 默认' : ''}</option>`).join('')}</select></div>
          <div class="field" style="margin-bottom:12px">
            <label>上下文长度 <span class="dim" style="font-weight:400">${fmtCtx(f.max_context)} tokens</span></label>
            <input class="input" type="number" min="1024" max="${prof.context_max || 1048576}" step="1024" value="${f.max_context}" data-pffield="max_context" data-type="int">
            <div class="ctx-quick">${ctxQuick.map(v => `<button class="${Number(f.max_context) === v ? 'active' : ''}" data-action="pf-preset" data-ctx="${v}">${fmtCtx(v)}</button>`).join('')}</div>
          </div>
          <div class="field" style="margin-bottom:12px"><label>并发请求数 <span class="dim" style="font-weight:400">max-running</span></label><select class="input" data-pffield="max_running" data-type="int">${[1, 2, 3, 4, 6, 8].map(n => `<option value="${n}" ${Number(f.max_running) === n ? 'selected' : ''}>${n} 路</option>`).join('')}</select></div>
          <div class="field" style="margin-bottom:12px"><label>KV 池策略 <span class="dim" style="font-weight:400">kv-pool</span></label><select class="input" data-pffield="kv_pool"><option value="on" ${f.kv_pool === 'on' ? 'selected' : ''}>弹性增长 · 推荐</option><option value="full" ${f.kv_pool === 'full' ? 'selected' : ''}>整段预占 · 最吃显存</option></select></div>
          ${prof.ple ? `<div class="field" style="margin-bottom:12px"><label>n-gram 表读取 <span class="dim" style="font-weight:400">ple-io</span></label><select class="input" data-pffield="ple_io"><option value="direct" ${f.ple_io !== 'ram' ? 'selected' : ''}>direct · 按需从 SSD 读（省内存）</option><option value="ram" ${f.ple_io === 'ram' ? 'selected' : ''}>ram · 锁进内存（更快）</option></select></div>` : ''}
          <div class="field"><label>显卡编号 <span class="dim" style="font-weight:400">gpu</span></label><input class="input" data-pffield="gpu" value="${esc(f.gpu || '0')}" placeholder="0" spellcheck="false"></div>
          <button class="btn btn-primary btn-lg btn-block mt-16" data-action="run-preflight" ${busy ? 'disabled' : ''}>${busy ? '<span class="spin"></span>正在预检，请稍候…' : icon('gauge') + '运行预检（约 3 秒）'}</button>
        </div>
        <div class="card tight pf-doctor" style="margin-top:0">
          <div class="doc-title"><span>${icon('shield', 'ic-sm')} 环境体检 <span class="dim" style="font-weight:400">basalt doctor</span></span><button class="btn btn-ghost btn-xs" data-action="retry-doctor">${icon('refresh')}刷新</button></div>
          ${renderDoctorList(doc)}
        </div>
      </div>
      <div class="pf-result" id="pfResult">
        ${busy ? `<div class="card pf-empty-hero"><div class="pf-empty-art"><span class="spin" style="width:38px;height:38px;border-width:3px;border-color:var(--accent);border-right-color:transparent;border-radius:50%;display:inline-block"></span></div><h3>正在按真实启动的算法试算…</h3><p>正在读取模型头信息、检查驱动与端口，并用 <code>--gpu-plan</code> 计算显存与内存布局。不会加载权重，稍等几秒。</p></div>` : pf ? renderPfResult(pf) : `<div class="card pf-empty-hero">
            <div class="pf-empty-art">${icon('gauge')}</div>
            <h3>还没预检过</h3>
            <p>点左侧「运行预检」。Deck 会同时调用 <code>basalt doctor</code>、<code>basalt config check</code> 和 <code>--gpu-plan</code>，一次告诉你：显存够不够、内存借多少、每种 KV 最大能开多大上下文。</p>
            <div class="pf-feature-row">
              <div class="pf-feature"><b>${icon('memory')}显存解剖</b><span>权重、KV、专家、运行缓冲各占多少，一眼看清。</span></div>
              <div class="pf-feature"><b>${icon('layers')}专家去向</b><span>多少专家留在显卡、多少借内存，启动会不会被拒。</span></div>
              <div class="pf-feature"><b>${icon('gauge')}上下文上限</b><span>fp16 / int8 / nvfp4 各自最大能开多少 token。</span></div>
            </div>
          </div>`}
      </div>
    </div>`;
}

async function runPreflight() {
  if (S.preflightBusy) return;
  initPfForm(false);
  if (!S.pfForm) { toast('还没有配置模型', 'warn'); return; }
  S.preflightBusy = true;
  renderPreflight();
  try {
    const draft = clone(S.draft);
    const idx = clamp(S.pfForm.model_index, 0, draft.models.length - 1);
    const m = draft.models[idx];
    m.kv = S.pfForm.kv; m.max_context = clamp(Number(S.pfForm.max_context) || 32768, 1024, 4194304); m.max_running = Number(S.pfForm.max_running) || 1; m.kv_pool = S.pfForm.kv_pool; m.gpu = S.pfForm.gpu || '0';
    if (entryProfile(m).ple) m.ple_io = S.pfForm.ple_io || 'direct';
    const res = await api('/api/preflight', { method: 'POST', body: { draft, model_index: idx } });
    S.preflight = res.preflight;
    S.doctor = res.preflight.doctor || S.doctor;
    const pf = res.preflight;
    if (pf.ok) toast(pf.level === 'fits' ? '预检通过：全部专家都能装进显存' : `预检通过：${fmtNum((pf.plan.memory.host || {}).experts)} 个专家会借用内存，可以启动`, 'ok', '内存预检完成');
    else toast((pf.issues && pf.issues[0] && pf.issues[0].message) || '当前配置无法启动', 'error', '预检未通过');
  } catch (e) {
    toast(e.message || '预检失败', 'error');
  } finally {
    S.preflightBusy = false;
    if (S.view === 'preflight') renderPreflight();
    renderChrome();
  }
}

/* ============================================================================
   Logs page
   ============================================================================ */
function logLevelLabel(lv) { return { error: 'ERR', warn: 'WARN', ok: 'OK', info: 'INFO', deck: 'DECK' }[lv] || 'INFO'; }
function filteredLogs() {
  const q = (S.logsSearch || '').trim().toLowerCase();
  return S.logs.filter(l => (S.logsFilter === 'all' || l.level === S.logsFilter) && (!q || String(l.text).toLowerCase().includes(q)));
}
function logLineHTML(l) {
  return `<div class="log-line ${l.level} ${l.source === 'deck' ? 'deck' : ''}"><span class="l-seq">${l.seq}</span><span class="l-time">${fmtTime(l.t)}</span><span class="l-lv">${logLevelLabel(l.level)}</span><span class="l-text">${esc(l.text)}</span></div>`;
}
function renderLogLines() {
  const term = $('#logTerminal');
  if (!term) return;
  const list = filteredLogs();
  const wasBottom = term.scrollHeight - term.scrollTop - term.clientHeight < 80;
  term.innerHTML = list.length ? list.map(logLineHTML).join('') : `<div class="log-empty-terminal">${S.logs.length ? '没有符合筛选条件的日志' : '还没有日志。启动服务后，Basalt 的输出会实时出现在这里。'}</div>`;
  if (S.logsFollow || wasBottom) term.scrollTop = term.scrollHeight;
  const cnt = $('#logCount');
  if (cnt) cnt.textContent = `${list.length} / ${S.logs.length} 行`;
  $$('.filter-chip[data-filter]').forEach(b => { const c = b.querySelector('.cnt'); if (c) c.textContent = b.dataset.filter === 'all' ? S.logs.length : S.logs.filter(l => l.level === b.dataset.filter).length; });
}
function renderLogs() {
  const el = $('#view-logs');
  if (!el) return;
  const st = S.status || { service: {} };
  const svc = st.service || {};
  const counts = { all: S.logs.length, info: 0, ok: 0, warn: 0, error: 0 };
  S.logs.forEach(l => { if (counts[l.level] != null) counts[l.level]++; });
  const filterBtn = (f, label) => `<button class="filter-chip ${f === 'error' ? 'error' : ''} ${S.logsFilter === f ? 'active' : ''}" data-action="log-filter" data-filter="${f}">${label}<span class="cnt">${counts[f] || 0}</span></button>`;
  el.innerHTML = `
    <div class="page-head">
      <div><h2>服务日志</h2><p>Basalt 0.8 的实时输出、加载进度和错误原因都在这里；Deck 自己的启动与操作记录以 <code>DECK</code> 标记。</p></div>
      <div class="page-head-actions">
        <span class="pill ${svc.state === 'ready' || svc.state === 'external' ? 'ok' : svc.state === 'error' ? 'danger' : svc.state === 'loading' || svc.state === 'starting' ? 'warn' : ''}"><span class="dot"></span>${(STATE_META[svc.state] || STATE_META.stopped).label}</span>
        <button class="btn btn-sm" data-action="open-dir" data-target="logs">${icon('folder')}打开日志目录</button>
      </div>
    </div>
    <div class="logs-toolbar">
      <div class="logs-toolbar-left">${filterBtn('all', '全部')}${filterBtn('info', '信息')}${filterBtn('ok', '就绪')}${filterBtn('warn', '警告')}${filterBtn('error', '错误')}</div>
      <div class="logs-toolbar-right">
        <div class="search-box">${icon('search')}<input class="input" id="logSearch" placeholder="搜索日志内容…" value="${esc(S.logsSearch)}"></div>
        <button class="btn btn-sm ${S.logsFollow ? 'btn-soft' : ''}" data-action="log-follow-toggle">${icon('activity')}${S.logsFollow ? '跟随中' : '已暂停跟随'}</button>
        <button class="btn btn-sm" data-action="log-copy">${icon('copy')}复制</button>
        <button class="btn btn-sm btn-ghost" data-action="log-clear">${icon('trash')}清空视图</button>
      </div>
    </div>
    <div class="card terminal-card">
      <div class="terminal-head">
        <div class="row" style="gap:8px;min-width:0"><span class="dots"><i></i><i></i><i></i></span><span class="th-path">${esc(svc.log_file || '尚未启动 · 等待第一行日志')}</span></div>
        <span id="logCount" class="nowrap">${filteredLogs().length} / ${S.logs.length} 行</span>
      </div>
      <div class="log-terminal" id="logTerminal"></div>
    </div>`;
  renderLogLines();
}
async function enterLogs(force = false) {
  try {
    const r = await api('/api/logs');
    if (force || S.logsRunId !== r.run_id || !S.logs.length) {
      S.logs = r.lines || []; S.logsRunId = r.run_id; S.logsSeq = r.last_seq || 0;
    } else if ((r.last_seq || 0) > S.logsSeq) {
      S.logs = S.logs.concat(r.lines || []).slice(-6000); S.logsSeq = r.last_seq || 0;
    }
  } catch (e) { /* ignore */ }
}
async function pollLogs() {
  if (S.view !== 'logs') return;
  try {
    const r = await api('/api/logs?after=' + encodeURIComponent(S.logsSeq || 0));
    if (S.logsRunId !== r.run_id) { await enterLogs(true); if (S.view === 'logs') renderLogs(); return; }
    if (r.lines && r.lines.length) {
      S.logs = S.logs.concat(r.lines).slice(-6000);
      S.logsSeq = r.last_seq || S.logsSeq;
      if (S.view === 'logs') renderLogLines();
    } else if ((r.last_seq || 0) !== S.logsSeq) { S.logsSeq = r.last_seq || S.logsSeq; }
  } catch (e) { /* ignore */ }
}

/* ============================================================================
   Connect page
   ============================================================================ */
function connectBase() { return ((S.status && S.status.service && S.status.service.base_url) || `http://127.0.0.1:${(S.draft.server && S.draft.server.port) || 8080}`); }
function firstAlias() { return (S.draft.models && S.draft.models[0] && S.draft.models[0].alias) || (serverModels()[0] && serverModels()[0].id) || 'qwen4'; }
function connectSnippets() {
  const base = connectBase(), alias = firstAlias();
  const hasKey = !!(S.boot.settings && S.boot.settings.has_key);
  const key = hasKey ? '<你的 API Key>' : 'basalt';
  return {
    openai: { title: 'OpenAI Python SDK', code: `from openai import OpenAI\n\nclient = OpenAI(\n    base_url="${base}/v1",\n    api_key="${key}",  # 未启用密钥时任意非空字符串即可\n)\n\nresp = client.chat.completions.create(\n    model="${alias}",\n    messages=[{"role": "user", "content": "你好，用三句话介绍你自己"}],\n)\nprint(resp.choices[0].message.content)` },
    claude: { title: 'Claude Code / Anthropic SDK', code: `# Claude Code（PowerShell）\n$env:ANTHROPIC_BASE_URL="${base}"\n$env:ANTHROPIC_AUTH_TOKEN="${hasKey ? '<你的 API Key>' : 'basalt'}"\n$env:ANTHROPIC_MODEL="${alias}"\nclaude\n\n# 注意：Anthropic SDK 会自己补 /v1，Base URL 不要带 /v1\n# Python: Anthropic(base_url="${base}", api_key="${hasKey ? '<你的 API Key>' : 'basalt'}")` },
    generic: { title: '通用 OpenAI 兼容客户端', code: `Base URL : ${base}/v1\nAPI Key  : ${hasKey ? '<你的 API Key>' : '任意非空字符串（未启用密钥）'}\nModel    : ${alias}\n\n可用模型别名：\n${(S.draft.models || []).map(m => `  - ${m.alias}  (${fmtCtx(m.max_context)} 上下文, ${String(m.kv).toUpperCase()} KV)`).join('\n') || '  - ' + alias}\n\n说明：\n• 同时兼容 OpenAI /v1/chat/completions、/v1/responses 与 Anthropic /v1/messages\n• 思考模型的思考过程在 reasoning_content（OpenAI）或 thinking 块（Anthropic）里\n• 一个服务配置多个模型时，请求哪个别名，Basalt 0.8 会自动换入对应模型` },
    curl: { title: 'curl 快速验证', code: `curl -N ${base}/v1/chat/completions \\\n  -H "Content-Type: application/json" \\\n  -H "Authorization: Bearer ${key}" \\\n  -d '{"model":"${alias}","messages":[{"role":"user","content":"用三句话说明你能做什么"}],"stream":true,"reasoning_effort":"none"}'` },
  };
}
function renderConnect() {
  const el = $('#view-connect');
  if (!el) return;
  const base = connectBase();
  const alias = firstAlias();
  const hasKey = !!(S.boot.settings && S.boot.settings.has_key);
  const op = isOperational();
  const snippets = connectSnippets();
  const tab = snippets[S.connectTab] || snippets.openai;
  const modelList = (S.draft.models || []).map(m => `<div class="queue-row" style="padding:9px 11px"><div class="q-ic" style="width:32px;height:32px;border-radius:9px">${icon('cube', 'ic-sm')}</div><div class="q-main"><div class="q-name" style="font-size:12.5px"><code>${esc(m.alias)}</code></div><div class="q-meta" style="margin-top:3px"><span class="chip" style="height:21px;font-size:10.5px">${esc(String(m.kv).toUpperCase())}</span><span class="chip" style="height:21px;font-size:10.5px">${fmtCtx(m.max_context)}</span></div></div><span class="pill ${modelStatus(m.alias).tone}"><span class="dot"></span>${modelStatus(m.alias).text}</span></div>`).join('') || `<div class="queue-empty">还没有配置模型</div>`;
  el.innerHTML = `
    <div class="page-head">
      <div><h2>把 Basalt 接到任何客户端</h2><p>同一套服务同时说 OpenAI 和 Anthropic 两套 API。复制地址和模型别名，现有客户端改两行配置就能用。</p></div>
      <div class="page-head-actions">
        <span class="pill ${op ? 'ok' : 'warn'}"><span class="dot"></span>${op ? '服务在线' : '服务未启动'}</span>
        <button class="btn btn-sm btn-primary" data-action="open-console">${icon('external')}打开官方控制台</button>
      </div>
    </div>
    <div class="endpoint-grid">
      <div class="endpoint-card"><div class="ec-top"><div class="ec-name">${icon('link')}OpenAI 兼容 Base URL</div><span class="pill ${op ? 'ok' : ''}"><span class="dot"></span>${op ? '可用' : '待启动'}</span></div><div class="ec-url"><code>${esc(base)}/v1</code><button class="mini-copy" data-action="copy-text" data-copy="${esc(base)}/v1" data-msg="OpenAI Base URL 已复制">${icon('copy')}</button></div><div class="ec-note">支持 /v1/chat/completions、/v1/responses、/v1/models，兼容绝大多数本地模型客户端。</div></div>
      <div class="endpoint-card"><div class="ec-top"><div class="ec-name">${icon('plug')}Anthropic 兼容 Base URL</div><span class="pill ${op ? 'ok' : ''}"><span class="dot"></span>${op ? '可用' : '待启动'}</span></div><div class="ec-url"><code>${esc(base)}</code><button class="mini-copy" data-action="copy-text" data-copy="${esc(base)}" data-msg="Anthropic Base URL 已复制">${icon('copy')}</button></div><div class="ec-note">用于 Claude Code 和 Anthropic SDK。SDK 会自己追加 /v1/messages，所以这里不要带 /v1。</div></div>
      <div class="endpoint-card"><div class="ec-top"><div class="ec-name">${icon('cube')}模型别名</div><button class="btn btn-xs btn-ghost" data-action="goto-models">管理模型</button></div><div class="ec-url"><code>${esc(alias)}</code><button class="mini-copy" data-action="copy-text" data-copy="${esc(alias)}" data-msg="模型别名已复制">${icon('copy')}</button></div><div class="ec-note">请求体里的 model 字段填别名；当前共 ${(S.draft.models || []).length} 个可用别名。</div></div>
      <div class="endpoint-card"><div class="ec-top"><div class="ec-name">${icon('key')}访问密钥</div><button class="btn btn-xs btn-ghost" data-action="goto-settings">管理密钥</button></div><div class="ec-url"><code>${hasKey ? esc(S.boot.settings.api_key_masked || '已设置') : '未启用（仅本机访问）'}</code><button class="mini-copy" data-action="copy-api-key" title="复制密钥">${icon('copy')}</button></div><div class="ec-note">${hasKey ? '客户端用 Authorization: Bearer <密钥> 或 x-api-key 访问。' : '仅监听本机时可以不设密钥；要开放局域网，请先到设置里生成密钥。'}</div></div>
    </div>
    <div class="connect-layout">
      <div class="card">
        <div class="card-head"><div><div class="card-title">${icon('code')}接入代码</div><div class="card-sub">选一个客户端，复制即用</div></div></div>
        <div class="code-tabs">${Object.keys(snippets).map(k => `<button class="code-tab ${k === S.connectTab ? 'active' : ''}" data-action="connect-tab" data-tab="${k}">${esc(snippets[k].title)}</button>`).join('')}</div>
        <div class="code-panel"><div class="cp-head"><span>${esc(tab.title)}</span><button class="cb-copy" data-action="copy-text" data-copy="${esc(tab.code)}" data-msg="代码已复制">${icon('copy')}复制</button></div><pre><code>${esc(tab.code)}</code></pre></div>
        <div class="mem-note" style="margin-top:12px">${icon('lightbulb')}<span>小提示：如果客户端里模型回复为空但很快返回，通常是模型把内容都写进了思考过程。试试在请求里加 <code>"reasoning_effort": "none"</code>，或在 Deck 的「对话测试」里把思考设为「关闭」。</span></div>
      </div>
      <div style="display:flex;flex-direction:column;gap:16px">
        <div class="card">
          <div class="card-head"><div><div class="card-title">${icon('cube')}模型列表</div><div class="card-sub">按别名调用，多模型自动路由</div></div></div>
          <div class="queue-list">${modelList}</div>
        </div>
        <div class="card">
          <div class="card-head"><div><div class="card-title">${icon('sparkles')}0.8 接入要点</div></div></div>
          <div class="fact-list">
            <div class="fact-item"><span class="fi-ic">${icon('layers')}</span><div><b>多模型自动换入</b>请求哪个 alias，路由器自动加载；单卡一次驻留一个，排队与超时由 max-queue / queue-timeout 控制。</div></div>
            <div class="fact-item"><span class="fi-ic">${icon('monitor')}</span><div><b>官方控制台可独立端口</b>在「模型与预设 → 服务设置」里填 web-port，可把控制台和 API 分到两个端口，隧道只暴露 API。</div></div>
            <div class="fact-item"><span class="fi-ic">${icon('terminal')}</span><div><b>自描述 API</b>服务启动后访问 <code>${esc(base)}/docs</code> 可看 Swagger 文档，<code>/openapi.json</code> 是 OpenAPI 3.1 描述。</div></div>
            <div class="fact-item"><span class="fi-ic">${icon('activity')}</span><div><b>监控指标</b><code>${esc(base)}/metrics</code> 提供 JSON 与 Prometheus 两种格式，可直接接 Grafana。</div></div>
          </div>
        </div>
      </div>
    </div>`;
}

/* ============================================================================
   Settings page
   ============================================================================ */
function ensureSettingsForm(force = false) {
  if (!S.boot) return;
  if (force || !S.settingsForm || !S.settingsDirty) {
    S.settingsForm = clone(S.boot.settings);
    if (!Array.isArray(S.settingsForm.model_dirs)) S.settingsForm.model_dirs = [];
  }
}
function renderSettings() {
  const el = $('#view-settings');
  if (!el) return;
  ensureSettingsForm(false);
  const f = S.settingsForm;
  const boot = S.boot;
  const inst = boot.install;
  const hasKey = !!(boot.settings && boot.settings.has_key);
  const cfgMode = boot.config && boot.config.mode;
  const extPath = cfgMode === 'external' ? boot.config.path : (f.external_config || '');
  const upd = S.updates;
  const appU = upd && upd.app ? upd.app : null;
  const engU = upd && upd.engine ? upd.engine : null;
  const appVer = (boot.app && boot.app.version) || '';
  const engVer = inst ? inst.version : '';
  const mirrorVal = f.update_mirror || 'auto';
  const mirrors = Array.isArray(boot.mirrors) ? boot.mirrors : [];
  const mirrorOpts = [{ id: 'auto', name: '自动（直连优先，失败按顺序回退镜像）' }].concat(mirrors).map(m => `<option value="${esc(m.id)}" ${mirrorVal === m.id ? 'selected' : ''}>${esc(m.name)}</option>`).join('');
  const updRow = (kind, label, u, cur) => {
    let status;
    if (S.updatesBusy) status = `<span class="dim">查询中…</span>`;
    else if (!u) status = `<span class="dim">尚未检查</span>`;
    else if (!u.latest) status = `<span class="dim">${esc(u.error || '还没有发布 Release')}</span>`;
    else if (u.has_update) status = `<span class="pill warn"><span class="dot"></span>可更新 v${esc(u.latest)}</span>`;
    else status = `<span class="pill ok"><span class="dot"></span>已是最新 v${esc(u.latest)}</span>`;
    const can = !!(u && u.has_update && !S.updateBusy && !S.updatesBusy);
    const busy = S.updateBusy === kind;
    return `<div class="upd-row">
      <div class="upd-info"><div class="upd-name">${esc(label)} <span class="dim">当前 v${esc(cur || '?')}</span></div><div class="upd-status">${busy ? `<span class="dim">${icon('refresh', 'ic-sm')} 正在下载更新…</span>` : status}</div></div>
      <button class="btn btn-sm ${can ? 'btn-soft' : ''}" data-action="apply-update" data-kind="${kind}" ${can ? '' : 'disabled'}>${icon('download', 'ic-sm')}${kind === 'app' ? '更新启动器' : '更新 Basalt'}</button>
    </div>`;
  };
  const updHTML = `
    ${updRow('app', 'Basalt Deck 启动器', appU, appVer)}
    ${updRow('basalt', 'Basalt 推理引擎', engU, engVer)}
    <div class="upd-mirror"><label>下载镜像</label><select class="input" data-mirror-select>${mirrorOpts}</select></div>
    ${S.updateMsg ? `<div class="updates-box ${S.updateBusy ? '' : 'ok'}">${esc(S.updateMsg)}</div>` : ''}
    ${(upd && !upd.ok) ? `<div class="updates-box">检查更新失败：${esc(upd.error || '网络不可用')}</div>` : ''}
    ${(upd && upd.ok) ? `<div class="upd-meta dim">本次检查来源：${esc(upd.mirror_used || 'GitHub 直连')}${appU && appU.asset_name ? ` · 启动器资产 ${esc(appU.asset_name)}` : ''}${appU && appU.frozen === false ? ' · 当前为源码运行模式' : ''}</div>` : ''}
  `;
  const saves = S.settingsDirty ? '有未保存的修改' : '所有修改已保存';
  el.innerHTML = `
    <div class="page-head">
      <div><h2>设置</h2><p>路径类修改需要点右上角「保存设置」；外观和密钥即时生效。</p></div>
      <div class="page-head-actions"><span class="save-state ${S.settingsDirty ? 'dirty' : 'saved'}">${icon(S.settingsDirty ? 'save' : 'check', 'ic-sm')}${saves}</span><button class="btn btn-primary" data-action="save-settings">${icon('save')}保存设置</button></div>
    </div>
    <div class="settings-grid">
      <div class="card set-card">
        <div class="card-head"><div><div class="card-title">${icon('server')}引擎与版本</div><div class="card-sub">Basalt 0.8 安装位置与更新</div></div><span class="pill ${inst ? 'ok' : 'danger'}"><span class="dot"></span>${inst ? 'v' + inst.version : '未找到'}</span></div>
        <div class="set-row"><div class="sr-label">已检测到的安装</div><select class="input" data-action="install-select" data-setfield="install_dir">${(boot.installs || []).map(i => `<option value="${esc(i.dir)}" ${normPath(i.dir) === normPath(f.install_dir) ? 'selected' : ''}>${esc(i.dir)} · v${esc(i.version)}</option>`).join('')}${(boot.installs || []).some(i => normPath(i.dir) === normPath(f.install_dir)) ? '' : `<option value="${esc(f.install_dir)}" selected>${esc(f.install_dir || '未选择')}</option>`}</select></div>
        <div class="set-row"><div class="sr-label">手动路径 <span class="dim" style="font-weight:400">包含 bin\\basalt.exe 的目录</span></div><input class="input" data-setfield="install_dir" value="${esc(f.install_dir || '')}" placeholder="D:\\Basalt" spellcheck="false"></div>
        <div class="row wrap">
          <button class="btn btn-sm" data-action="refresh-catalog">${icon('refresh')}重新检测</button>
          <button class="btn btn-sm btn-soft" data-action="check-updates" ${S.updatesBusy || S.updateBusy ? 'disabled' : ''}>${icon('download')}检查更新</button>
          <button class="btn btn-sm btn-ghost" data-action="open-dir" data-target="install">${icon('folder')}打开安装目录</button>
          <button class="btn btn-sm btn-ghost" data-action="open-releases">${icon('external')}Releases 发布页</button>
        </div>
        <div class="upd-panel">${updHTML}</div>
        <div class="mem-note">${icon('info')}<span>Deck 会自动把引擎目录、<code>.venv</code> 和 CUDA 13 的 bin 目录加入子进程 PATH，无需手动配置环境变量。GitHub 无法访问时可在「下载镜像」里切换备用镜像（gh-proxy / ghfast / moeyy / gitmirror）。</span></div>
      </div>

      <div class="card set-card">
        <div class="card-head"><div><div class="card-title">${icon('folder')}模型目录</div><div class="card-sub">Deck 会在这些目录里查找 .basalt 模型包</div></div><span class="pill">${(f.model_dirs || []).length} 个目录</span></div>
        <div class="dir-list">${(f.model_dirs || []).length ? f.model_dirs.map((d, i) => `<div class="dir-item"><span class="ic" style="color:var(--accent);display:inline-flex">${icon('folder', 'ic-sm')}</span><code title="${esc(d)}">${esc(d)}</code><button class="icon-btn" data-action="remove-model-dir" data-idx="${i}" title="移除目录">${icon('x', 'ic-sm')}</button></div>`).join('') : `<div class="empty-card" style="padding:16px">${icon('folder')}<b>还没有模型目录</b>在下面添加一个目录，例如 D:\\Basalt\\models</div>`}</div>
        <div class="input-group"><input class="input" id="newModelDir" placeholder="例如 D:\\Basalt\\models" spellcheck="false"><button class="btn btn-soft" data-action="add-model-dir">${icon('plus')}添加</button></div>
        <div class="row wrap"><button class="btn btn-sm btn-ghost" data-action="open-dir" data-target="models">${icon('folder')}打开模型目录</button><span class="dim" style="font-size:11.5px">新增或删除目录后记得点「保存设置」。</span></div>
      </div>

      <div class="card set-card">
        <div class="card-head"><div><div class="card-title">${icon('key')}访问密钥</div><div class="card-sub">保护 API，开放局域网监听时必填</div></div><span class="pill ${hasKey ? 'ok' : ''}"><span class="dot"></span>${hasKey ? '已启用' : '未启用'}</span></div>
        <div class="key-box"><code>${hasKey ? (S.keyRevealed && S.keyValue ? esc(S.keyValue) : esc(boot.settings.api_key_masked || '••••••••')) : '未设置 API Key，仅本机可访问'}</code>${hasKey ? `<button class="icon-btn" data-action="reveal-key" title="${S.keyRevealed ? '隐藏' : '显示'}">${icon(S.keyRevealed ? 'eye-off' : 'eye', 'ic-sm')}</button><button class="icon-btn" data-action="copy-api-key" title="复制密钥">${icon('copy', 'ic-sm')}</button>` : ''}</div>
        <div class="row wrap"><button class="btn btn-sm btn-soft" data-action="generate-key">${icon('shield')}${hasKey ? '重新生成密钥' : '生成密钥'}</button>${hasKey ? `<button class="btn btn-sm btn-danger" data-action="clear-key">${icon('trash')}清除密钥</button>` : ''}</div>
        <div class="mem-note">${icon('info')}<span>密钥会保存在本机 <code>data/settings.json</code>，启动时通过 <code>--api-key-file</code> 传给 Basalt，不会出现在配置文件和进程命令行里。</span></div>
      </div>

      <div class="card set-card">
        <div class="card-head"><div><div class="card-title">${icon('file-text')}配置文件</div><div class="card-sub">Deck 托管配置，或使用你已有的 Basalt 配置</div></div><span class="pill ${cfgMode === 'external' ? 'warn' : 'accent'}">${cfgMode === 'external' ? '外部配置' : 'Deck 托管'}</span></div>
        <div class="set-row"><div class="sr-label">当前生效配置</div><div class="key-box"><code>${esc((boot.config && boot.config.path) || '')}</code><button class="icon-btn" data-action="preview-config" title="预览 JSON">${icon('code', 'ic-sm')}</button></div></div>
        <div class="set-row"><div class="sr-label">外部配置路径 <span class="dim" style="font-weight:400">basalt_config.json</span></div><div class="input-group"><input class="input" data-setfield="external_config" value="${esc(extPath)}" placeholder="选择或粘贴已有配置路径…" spellcheck="false"><button class="btn btn-sm" data-action="use-external">使用此配置</button></div></div>
        <div class="row wrap"><button class="btn btn-sm btn-soft" data-action="import-config" data-path="${esc(extPath)}">${icon('download')}导入到 Deck 配置</button>${cfgMode === 'external' ? `<button class="btn btn-sm btn-ghost" data-action="clear-external">${icon('rotate-ccw')}切回 Deck 托管配置</button>` : ''}<button class="btn btn-sm btn-ghost" data-action="preview-config">${icon('code')}预览配置 JSON</button></div>
        <div class="mem-note">${icon('info')}<span>Deck 托管配置保存在 <code>data/deck_config.json</code>，不会改动你原来的 <code>basalt_config.json</code>。外部配置只读展示，可一键导入。</span></div>
      </div>

      <div class="card set-card">
        <div class="card-head"><div><div class="card-title">${icon('sun')}外观</div><div class="card-sub">深色沉稳，浅色清爽，随你心情</div></div></div>
        <div class="theme-picker">
          <button class="theme-opt ${S.theme === 'dark' ? 'active' : ''}" data-action="theme-set" data-theme-value="dark">${icon('moon')}深色</button>
          <button class="theme-opt ${S.theme === 'light' ? 'active' : ''}" data-action="theme-set" data-theme-value="light">${icon('sun')}浅色</button>
          <button class="theme-opt ${S.theme === 'system' ? 'active' : ''}" data-action="theme-set" data-theme-value="system">${icon('monitor')}跟随系统</button>
        </div>
        <details class="raw-box" style="margin-top:4px" ${f.python_exe || f.cuda_bin ? 'open' : ''}>
          <summary>${icon('settings', 'ic-sm')}高级 · Python 与 CUDA 路径（一般不用改）</summary>
          <div class="set-row" style="margin-top:10px"><div class="sr-label">Python 解释器 <span class="dim" style="font-weight:400">留空自动使用引擎 .venv</span></div><input class="input" data-setfield="python_exe" value="${esc(f.python_exe || '')}" placeholder="自动" spellcheck="false"></div>
          <div class="set-row" style="margin-top:10px"><div class="sr-label">CUDA bin 目录 <span class="dim" style="font-weight:400">留空自动检测 CUDA 13</span></div><input class="input" data-setfield="cuda_bin" value="${esc(f.cuda_bin || '')}" placeholder="自动" spellcheck="false"></div>
        </details>
      </div>

      <div class="card set-card">
        <div class="card-head"><div><div class="card-title">${icon('sparkles')}关于 Basalt Deck</div><div class="card-sub">为 RTX 5070 Ti 16G + 48G 内存定制的 0.8 控制台</div></div></div>
        <div class="about-ver">
          <div class="about-logo"><svg viewBox="0 0 40 40" fill="none"><rect width="40" height="40" rx="12" fill="url(#abg)"/><path d="M20 7.5 30.5 13.6v12.8L20 32.5 9.5 26.4V13.6L20 7.5Z" fill="#15171c" fill-opacity=".92"/><path d="M20 7.5 30.5 13.6 20 19.7 9.5 13.6 20 7.5Z" fill="#ffd08a"/><path d="M20 19.7 30.5 13.6v12.8L20 32.5V19.7Z" fill="#ff8a3d"/><path d="M20 19.7 9.5 13.6v12.8L20 32.5V19.7Z" fill="#ff5a1f"/><defs><linearGradient id="abg" x1="4" y1="4" x2="36" y2="36" gradientUnits="userSpaceOnUse"><stop stop-color="#ff9a4d"/><stop offset="1" stop-color="#ff5a1f"/></linearGradient></defs></svg></div>
          <div><div style="font-weight:700;font-size:14px">Basalt Deck <span class="dim" style="font-weight:500">v${esc(boot.app.version)}</span></div><div class="dim" style="font-size:12px">本地推理控制台 · 零依赖 · 数据只在本机</div></div>
        </div>
        <div class="about-links">
          <a class="btn btn-sm" href="https://github.com/wxz52155/Basalt-Deck" target="_blank" rel="noopener">Basalt Deck 仓库 ${icon('arrow-up-right')}</a>
          <a class="btn btn-sm" href="https://github.com/wxz52155/Basalt-Deck/releases" target="_blank" rel="noopener">Releases 下载 ${icon('arrow-up-right')}</a>
          <a class="btn btn-sm" href="https://github.com/jesdga95/basalt" target="_blank" rel="noopener">Basalt 引擎 ${icon('arrow-up-right')}</a>
          <a class="btn btn-sm" href="https://basaltllm.com" target="_blank" rel="noopener">官方网站 ${icon('arrow-up-right')}</a>
          <button class="btn btn-sm btn-ghost" data-action="open-dir" data-target="data">${icon('folder')}打开数据目录</button>
        </div>
        <div class="mem-note">${icon('shield')}<span>Deck 只监听 <code>127.0.0.1:${esc(boot.app.web_port || 8765)}</code>，所有设置与日志都保存在本机 <code>data/</code> 目录；不会上传任何模型或对话数据。</span></div>
        <div class="card-foot" style="margin-top:0"><span>需要退出后台服务？</span><button class="btn btn-sm btn-danger" data-action="quit-app">${icon('power')}退出 Basalt Deck</button></div>
      </div>
    </div>`;
}

async function saveSettings() {
  if (!S.settingsForm) return;
  try {
    const payload = { ...S.settingsForm, theme: S.theme };
    delete payload.has_key; delete payload.api_key_masked;
    const res = await api('/api/settings', { method: 'PUT', body: payload });
    S.boot = res;
    S.settingsDirty = false;
    S.settingsForm = clone(res.settings);
    if (res.draft) S.draft = clone(res.draft);
    toast('设置已保存，引擎与模型目录已重新检测', 'ok');
    S.keyRevealed = false; S.keyValue = '';
    renderSettings(); renderChrome();
  } catch (e) {
    toast(e.message || '保存设置失败', 'error');
  }
}

/* ============================================================================
   Chat page
   ============================================================================ */
function loadChatStore() {
  try {
    const raw = JSON.parse(localStorage.getItem(LOCAL_CHAT_KEY) || 'null');
    if (raw && Array.isArray(raw.chats)) return raw;
  } catch (e) {}
  return { chats: [], activeId: null };
}
function saveChatStore() { try { localStorage.setItem(LOCAL_CHAT_KEY, JSON.stringify(S.chatStore)); } catch (e) {} }
function loadChatOpts() {
  try { const o = JSON.parse(localStorage.getItem(LOCAL_OPTS_KEY) || 'null'); if (o && typeof o === 'object') S.chatOpts = { ...S.chatOpts, ...o }; } catch (e) {}
}
function saveChatOpts() { try { localStorage.setItem(LOCAL_OPTS_KEY, JSON.stringify(S.chatOpts)); } catch (e) {} }
function activeChat() {
  if (!S.chatStore) S.chatStore = loadChatStore();
  let c = S.chatStore.chats.find(x => x.id === S.chatStore.activeId);
  if (!c) { c = S.chatStore.chats[0] || newChat(); S.chatStore.activeId = c.id; }
  return c;
}
function newChat() {
  const c = { id: 'c' + Date.now().toString(36) + Math.random().toString(36).slice(2, 5), title: '新对话', createdAt: Date.now(), updatedAt: Date.now(), messages: [], model: null, effort: 'default' };
  S.chatStore.chats.unshift(c);
  S.chatStore.activeId = c.id;
  saveChatStore();
  return c;
}
function chatModelOptions(chat) {
  const opts = [];
  const seen = new Set();
  (S.draft.models || []).forEach(m => { seen.add(m.alias); opts.push({ id: m.alias, label: `${m.alias} · ${fmtCtx(m.max_context)}`, st: modelStatus(m.alias).text }); });
  serverModels().forEach(m => { if (!seen.has(m.id)) { seen.add(m.id); opts.push({ id: m.id, label: `${m.id} · 已连接`, st: m.status === 'loaded' ? '已加载' : '外部' }); } });
  if (!opts.length) opts.push({ id: 'qwen4', label: 'qwen4', st: '' });
  return opts;
}
function chatSelectedModel(chat) {
  const opts = chatModelOptions(chat);
  if (chat.model && opts.some(o => o.id === chat.model)) return chat.model;
  const svc = S.status && S.status.service;
  if (svc && svc.model && opts.some(o => o.id === svc.model)) return svc.model;
  return opts[0].id;
}
function renderMarkdown(src) {
  if (!src) return '';
  const blocks = [];
  let text = String(src).replace(/\r\n/g, '\n');
  text = text.replace(/```([\w+-]*)\n?([\s\S]*?)```/g, (m, lang, code) => { blocks.push({ lang: lang || 'text', code: code.replace(/\n$/, '') }); return `\n\u0000CB${blocks.length - 1}\u0000\n`; });
  const inline = s => {
    let x = esc(s);
    x = x.replace(/`([^`\n]+)`/g, '<code>$1</code>');
    x = x.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    x = x.replace(/(^|[^*])\*([^*\n]+)\*/g, '$1<em>$2</em>');
    x = x.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
    return x;
  };
  const lines = text.split('\n');
  let html = '', listType = null, para = [];
  const flushPara = () => { if (para.length) { html += `<p>${para.map(inline).join('<br>')}</p>`; para = []; } };
  const closeList = () => { if (listType) { html += `</${listType}>`; listType = null; } };
  for (const line of lines) {
    const cb = line.trim().match(/^\u0000CB(\d+)\u0000$/);
    if (cb) {
      flushPara(); closeList();
      const b = blocks[Number(cb[1])];
      html += `<div class="code-block"><div class="cb-head"><span>${esc(b.lang)}</span><button class="cb-copy" data-action="copy-code">${icon('copy')}复制</button></div><pre><code>${esc(b.code)}</code></pre></div>`;
      continue;
    }
    if (!line.trim()) { flushPara(); closeList(); continue; }
    let m = line.match(/^(#{1,4})\s+(.+)$/);
    if (m) { flushPara(); closeList(); const lv = Math.min(4, m[1].length + 1); html += `<h${lv}>${inline(m[2])}</h${lv}>`; continue; }
    m = line.match(/^\s*[-*+]\s+(.+)$/);
    if (m) { flushPara(); if (listType !== 'ul') { closeList(); html += '<ul>'; listType = 'ul'; } html += `<li>${inline(m[1])}</li>`; continue; }
    m = line.match(/^\s*\d+[.)]\s+(.+)$/);
    if (m) { flushPara(); if (listType !== 'ol') { closeList(); html += '<ol>'; listType = 'ol'; } html += `<li>${inline(m[1])}</li>`; continue; }
    m = line.match(/^>\s?(.*)$/);
    if (m) { flushPara(); closeList(); html += `<blockquote>${inline(m[1])}</blockquote>`; continue; }
    closeList(); para.push(line);
  }
  flushPara(); closeList();
  return html;
}
function renderMsgStats(st) {
  if (!st) return '';
  const parts = [];
  if (st.tokens != null) parts.push(`<span>${icon('zap')}${fmtNum(st.tokens)} tokens</span>`);
  else if (st.chars) parts.push(`<span>${icon('file-text')}${st.chars} 字</span>`);
  if (st.tok_s != null && st.tok_s > 0) parts.push(`<span>${icon('activity')}${Number(st.tok_s).toFixed(1)} tok/s</span>`);
  if (st.ttft != null) parts.push(`<span>${icon('clock')}首字 ${Number(st.ttft).toFixed(2)} s</span>`);
  if (st.elapsed != null) parts.push(`<span>${icon('clock')}耗时 ${Number(st.elapsed).toFixed(2)} s</span>`);
  return parts.length ? `<div class="msg-stats">${parts.join('')}</div>` : '';
}
function renderChatMessage(m, i, modelName) {
  if (m.role === 'user') {
    return `<div class="msg user" data-msg="${i}"><div class="msg-avatar">${icon('user')}</div><div class="msg-body"><div class="msg-name">你</div><div class="msg-bubble">${renderMarkdown(m.content)}</div></div></div>`;
  }
  let inner = '';
  if (m.reasoning) inner += `<details class="reasoning" data-reason="${i}"><summary>${icon('sparkles')}思考过程 · ${m.reasoning.length} 字${m.pending ? '（进行中）' : ''}</summary><div class="reason-body">${esc(m.reasoning)}</div></details>`;
  if (m.content) inner += `<div class="msg-bubble">${renderMarkdown(m.content)}</div>`;
  if (m.error) inner += `<div class="msg-error">${icon('alert-triangle')}<span>${esc(m.error)}</span></div>`;
  if (m.pending && !m.content && !m.reasoning) inner += `<div class="msg-bubble"><span class="typing"><i></i><i></i><i></i></span></div>`;
  if (m.pending && (m.content || m.reasoning)) inner += `<div class="msg-stats"><span class="typing"><i></i><i></i><i></i></span><span>正在生成…</span></div>`;
  if (!m.pending && m.stats) inner += renderMsgStats(m.stats);
  if (m.stopped) inner += `<div class="msg-stats"><span>已手动停止生成</span></div>`;
  return `<div class="msg assistant" data-msg="${i}"><div class="msg-avatar">${icon('bot')}</div><div class="msg-body"><div class="msg-name">${esc(modelName || 'Basalt')}</div>${inner}</div></div>`;
}
function renderChatSidebar() {
  const box = $('#chatList');
  if (!box) return;
  const chats = S.chatStore.chats;
  box.innerHTML = chats.map(c => `<div class="chat-item ${c.id === S.chatStore.activeId ? 'active' : ''}" data-action="chat-select" data-id="${esc(c.id)}"><div class="ci-main"><div class="ci-title">${esc(c.title || '新对话')}</div><div class="ci-time">${fmtDateTime(c.updatedAt / 1000)} · ${c.messages.length ? Math.ceil(c.messages.length / 2) + ' 轮' : '空'}</div></div><button class="ci-del" data-action="chat-delete" data-id="${esc(c.id)}" title="删除对话">${icon('trash')}</button></div>`).join('');
}
function scrollChatBottom(force = false) {
  const box = $('#chatMessages');
  if (!box) return;
  if (force) box.scrollTop = box.scrollHeight;
}
function renderChatMessages(forceBottom = false) {
  const box = $('#chatMessages');
  if (!box) return;
  const chat = activeChat();
  const stick = box.scrollHeight - box.scrollTop - box.clientHeight < 110;
  const modelName = chatSelectedModel(chat);
  if (!chat.messages.length) {
    const op = isOperational();
    box.innerHTML = `<div class="chat-welcome">
      <div class="cw-mark">${icon('sparkles')}</div>
      <h3>和本地模型聊聊</h3>
      <p>${op ? `当前模型 <b>${esc(modelName)}</b> 已就绪，所有对话都在本机完成。` : '服务还没启动。先到总览页点击「启动服务」，等模型就绪后就可以在这里测试。'}</p>
      ${op ? '' : `<button class="btn btn-primary" data-action="start-service">${icon('play')}启动服务</button>`}
      <div class="chat-prompts">
        <button class="chat-prompt" data-action="chat-prompt" data-prompt="用三句话解释 MoE 混合专家模型，并说明为什么 16G 显卡也能跑 35B 模型。"><b>通俗解释</b>MoE 与 16G 跑 35B 的原理</button>
        <button class="chat-prompt" data-action="chat-prompt" data-prompt="帮我写一个 Python 脚本：扫描指定文件夹，按修改时间列出最近 20 个文件，并格式化输出大小。"><b>写代码</b>最近文件扫描脚本</button>
        <button class="chat-prompt" data-action="chat-prompt" data-prompt="把下面这段话润色得更简洁、专业，保持原意：我们这个项目主要是想让大家用本地大模型的时候不用折腾环境，点一下就能跑起来。"><b>润色文字</b>把一段话改得更简洁专业</button>
        <button class="chat-prompt" data-action="chat-prompt" data-prompt="给我一个周一到周五的 30 分钟居家徒手训练计划，每天不重复，说明动作和组数。"><b>日常生活</b>五天居家训练计划</button>
      </div>
    </div>`;
    return;
  }
  box.innerHTML = chat.messages.map((m, i) => renderChatMessage(m, i, m.role === 'assistant' ? (m.model || modelName) : '')).join('');
  if (forceBottom || stick) box.scrollTop = box.scrollHeight;
}
function renderChat() {
  const el = $('#view-chat');
  if (!el) return;
  if (!S.chatStore) S.chatStore = loadChatStore();
  loadChatOpts();
  const chat = activeChat();
  const opts = chatModelOptions(chat);
  const selModel = chatSelectedModel(chat);
  const selEffort = chat.effort || 'default';
  const efforts = [['default', '默认（跟随模型）'], ['none', '关闭思考'], ['low', '低'], ['medium', '中'], ['high', '高'], ['max', '最高']];
  const op = isOperational();
  el.innerHTML = `<div class="chat-shell card">
    <aside class="chat-side">
      <button class="btn btn-primary btn-block" data-action="chat-new">${icon('plus')}新对话</button>
      <div class="chat-list" id="chatList"></div>
      <div class="chat-side-foot">对话仅保存在此浏览器</div>
    </aside>
    <div class="chat-main">
      <div class="chat-head">
        <div><div class="ch-title">对话测试</div><div class="ch-sub">${op ? `服务在线 · ${esc((S.status.service && S.status.service.model) || selModel)}${esc(chatSpeedText())}` : '服务未就绪 · 启动后即可开聊'}</div></div>
        <div class="chat-controls">
          <label>模型 <select class="input" id="chatModel">${opts.map(o => `<option value="${esc(o.id)}" ${o.id === selModel ? 'selected' : ''}>${esc(o.label)}</option>`).join('')}</select></label>
          <label>思考 <select class="input" id="chatEffort">${efforts.map(([v, l]) => `<option value="${v}" ${v === selEffort ? 'selected' : ''}>${l}</option>`).join('')}</select></label>
        </div>
      </div>
      <div class="chat-messages" id="chatMessages"></div>
      <div class="chat-composer">
        <div class="composer-box">
          <textarea id="chatInput" placeholder="给模型发消息…  Enter 发送，Shift+Enter 换行" rows="1"></textarea>
          <div class="composer-row">
            <div class="composer-opts">
              <label>温度 <input type="number" id="chatTemp" min="0" max="2" step="0.1" value="${S.chatOpts.temperature}"></label>
              <label>最大输出 <input type="number" id="chatMax" min="16" max="32768" step="16" value="${S.chatOpts.maxTokens}"></label>
              <label class="check"><input type="checkbox" id="chatStream" ${S.chatOpts.stream ? 'checked' : ''}> 流式输出</label>
            </div>
            <button class="btn btn-primary" id="chatSendBtn" data-action="chat-send">${icon('send')}发送</button>
          </div>
        </div>
        <div class="chat-hint" id="chatHint"></div>
      </div>
    </div>
  </div>`;
  renderChatSidebar();
  renderChatMessages(true);
  updateComposerButton();
  updateChatHint();
}
function updateComposerButton() {
  const btn = $('#chatSendBtn');
  if (!btn) return;
  if (S.chatStreaming) {
    btn.className = 'btn btn-danger';
    btn.dataset.action = 'chat-stop';
    btn.innerHTML = `${icon('stop')}停止生成`;
  } else {
    btn.className = 'btn btn-primary';
    btn.dataset.action = 'chat-send';
    btn.innerHTML = `${icon('send')}发送`;
  }
}
function updateChatHint() {
  const hint = $('#chatHint');
  if (!hint) return;
  const state = serviceState();
  const chat = activeChat();
  const model = chatSelectedModel(chat);
  if (!isOperational()) {
    const label = state === 'loading' || state === 'starting' ? '模型正在加载，稍等一下' : state === 'error' ? '上次启动失败，请查看服务日志' : '服务未启动';
    hint.innerHTML = `<span class="offline">${icon('alert-triangle')}${label}${state === 'stopped' || state === 'error' ? ' · <a href="javascript:void(0)" data-action="start-service" style="color:var(--accent)">立即启动</a>' : ''}</span><span>Enter 发送 · Shift+Enter 换行</span>`;
  } else {
    hint.innerHTML = `<span>当前请求模型：<code>${esc(model)}</code>${chat.effort === 'default' ? ' · 思考强度跟随模型默认' : chat.effort === 'none' ? ' · 已关闭思考（回复更快）' : ' · 思考强度 ' + chat.effort}</span><span>Enter 发送 · Shift+Enter 换行</span>`;
  }
}
function updateChatAvailability() {
  if (S.view !== 'chat') return;
  const chat = activeChat();
  const op = isOperational();
  const sp = speedInfo();
  const speedKey = sp.generating ? `g${Math.round(sp.liveTok)}` : sp.last ? `l${Math.round(sp.last.tok_s)}` : 'n';
  const sig = `${op}|${serviceState()}|${(S.status && S.status.service && S.status.service.model) || ''}|${(S.draft.models || []).map(m => m.alias + ':' + modelStatus(m.alias).raw).join(',')}|${S.chatStore.activeId}|${chat.messages.length}|${speedKey}`;
  if (sig === S.lastChatAvailability) return;
  S.lastChatAvailability = sig;
  const box = $('#chatMessages');
  if (box && !chat.messages.length) {
    // Re-render welcome only when there are no messages, preserving composer text.
    const input = $('#chatInput');
    const draftText = input ? input.value : '';
    renderChatMessages(false);
    const inp2 = $('#chatInput'); if (inp2) { inp2.value = draftText; autoGrow(inp2); }
  }
  updateChatHint();
  const sub = $('#view-chat .ch-sub');
  if (sub) sub.textContent = op ? `服务在线 · ${(S.status.service && S.status.service.model) || chatSelectedModel(chat)}${chatSpeedText()}` : '服务未就绪 · 启动后即可开聊';
  updateChatModelOptions();
}
function updateChatModelOptions() {
  const sel = $('#chatModel');
  if (!sel) return;
  const chat = activeChat();
  const opts = chatModelOptions(chat);
  const cur = sel.value;
  const wanted = opts.some(o => o.id === cur) ? cur : chatSelectedModel(chat);
  sel.innerHTML = opts.map(o => `<option value="${esc(o.id)}" ${o.id === wanted ? 'selected' : ''}>${esc(o.label)}</option>`).join('');
}
function onServiceChangedForChat() { S.lastChatAvailability = null; updateChatAvailability(); }
function autoGrow(ta) {
  if (!ta) return;
  ta.style.height = 'auto';
  ta.style.height = Math.min(180, Math.max(44, ta.scrollHeight)) + 'px';
}
function scheduleStreamRender() {
  if (S.chatStreamTimer) return;
  S.chatStreamTimer = setTimeout(() => {
    S.chatStreamTimer = null;
    if (S.view === 'chat') renderChatMessages(false);
  }, 70);
}
async function sendChat(textArg) {
  if (S.chatStreaming) return;
  const input = $('#chatInput');
  const text = String(textArg != null ? textArg : (input ? input.value : '')).trim();
  if (!text) return;
  const state = serviceState();
  if (!isOperational()) {
    if (state === 'starting' || state === 'loading') toast('模型还在加载，等进度到 100% 再发消息', 'warn');
    else toast('Basalt 服务还没启动，请先点击「启动服务」', 'warn');
    return;
  }
  const chat = activeChat();
  const pickedModel = ($('#chatModel') && $('#chatModel').value) || chatSelectedModel(chat);
  const model = resolveChatModel(pickedModel);
  const effort = ($('#chatEffort') && $('#chatEffort').value) || chat.effort || 'default';
  const temp = $('#chatTemp') ? Number($('#chatTemp').value) : S.chatOpts.temperature;
  const maxTokens = $('#chatMax') ? Number($('#chatMax').value) : S.chatOpts.maxTokens;
  const stream = $('#chatStream') ? $('#chatStream').checked : S.chatOpts.stream;
  S.chatOpts = { temperature: isNaN(temp) ? 0.7 : clamp(temp, 0, 2), maxTokens: isNaN(maxTokens) ? 1024 : clamp(Math.round(maxTokens), 16, 32768), stream };
  saveChatOpts();
  chat.model = pickedModel; chat.effort = effort;
  if (!chat.messages.length) chat.title = text.slice(0, 26) + (text.length > 26 ? '…' : '');
  const history = chat.messages.filter(m => m.role === 'user' || (m.role === 'assistant' && m.content && !m.error)).map(m => ({ role: m.role, content: m.content }));
  // drop leading assistant / duplicate safety: history ends with the new user message we push below
  const messages = [...history, { role: 'user', content: text }];
  chat.messages.push({ role: 'user', content: text, ts: Date.now() });
  const assistant = { role: 'assistant', content: '', reasoning: '', pending: true, error: null, stats: null, ts: Date.now(), model: pickedModel };
  chat.messages.push(assistant);
  const msgIndex = chat.messages.length - 1;
  chat.updatedAt = Date.now();
  saveChatStore();
  if (input) { input.value = ''; autoGrow(input); }
  S.chatStreaming = true;
  const controller = new AbortController();
  S.chatAbort = controller;
  renderChatSidebar(); renderChatMessages(true); updateComposerButton(); updateChatHint();
  const t0 = performance.now();
  let firstAt = null, usage = null, timings = null;
  const body = { model, messages, stream, max_tokens: S.chatOpts.maxTokens, temperature: S.chatOpts.temperature, reasoning_effort: effort };
  try {
    const res = await fetch('/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body), signal: controller.signal });
    if (!res.ok) {
      let msg = `请求失败 (${res.status})`;
      try { const j = await res.json(); msg = (j && j.error && j.error.message) || j.message || msg; } catch (e) {}
      throw new Error(msg);
    }
    if (stream && res.body) {
      const reader = res.body.getReader();
      const dec = new TextDecoder();
      let buf = '';
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buf += dec.decode(value, { stream: true });
        let idx;
        while ((idx = buf.indexOf('\n')) >= 0) {
          const line = buf.slice(0, idx).trim();
          buf = buf.slice(idx + 1);
          if (!line.startsWith('data:')) continue;
          const ds = line.slice(5).trim();
          if (!ds || ds === '[DONE]') continue;
          let j; try { j = JSON.parse(ds); } catch (e) { continue; }
          const ch = j.choices && j.choices[0];
          const d = (ch && ch.delta) || {};
          if (d.reasoning_content) { if (firstAt == null) firstAt = performance.now(); assistant.reasoning += d.reasoning_content; }
          if (d.content) { if (firstAt == null) firstAt = performance.now(); assistant.content += d.content; }
          if (j.usage) usage = j.usage;
          if (j.timings) timings = j.timings;
          if (ch && ch.finish_reason) assistant.finish_reason = ch.finish_reason;
          scheduleStreamRender();
        }
      }
    } else {
      const j = await res.json();
      if (j && j.error) throw new Error(j.error.message || '模型返回了错误');
      const msg = (j.choices && j.choices[0] && j.choices[0].message) || {};
      assistant.content = msg.content || '';
      assistant.reasoning = msg.reasoning_content || '';
      usage = j.usage || null; timings = j.timings || null;
      if (firstAt == null) firstAt = performance.now();
    }
    assistant.pending = false;
    const elapsed = (performance.now() - t0) / 1000;
    assistant.stats = {
      tokens: usage && usage.completion_tokens != null ? usage.completion_tokens : null,
      tok_s: timings && timings.predicted_per_second != null ? timings.predicted_per_second : null,
      ttft: firstAt != null ? Math.max(0, (firstAt - t0) / 1000) : null,
      elapsed,
      chars: assistant.content.length,
    };
    if (!assistant.content && !assistant.reasoning) assistant.content = '（模型没有返回内容）';
  } catch (err) {
    assistant.pending = false;
    if (err && err.name === 'AbortError') {
      assistant.stopped = true;
      if (!assistant.content && !assistant.reasoning) assistant.content = '（已停止生成）';
    } else {
      assistant.error = (err && err.message) || '请求失败，请检查服务日志';
    }
  } finally {
    S.chatStreaming = false; S.chatAbort = null; assistant.pending = false;
    chat.updatedAt = Date.now(); saveChatStore();
    if (S.chatStreamTimer) { clearTimeout(S.chatStreamTimer); S.chatStreamTimer = null; }
    renderChatSidebar();
    if (S.view === 'chat') { renderChatMessages(true); updateComposerButton(); updateChatHint(); S.lastChatAvailability = null; }
  }
}

/* ============================================================================
   Monitor page (official dashboard integration)
   ============================================================================ */
const FINISH_LABEL = {
  completed: ['完成', 'ok'], stop: ['完成', 'ok'], length: ['截断', 'warn'],
  cancel: ['取消', ''], cancelled: ['取消', ''], error: ['错误', 'danger'],
  tool_calls: ['工具', 'info'], tool_call: ['工具', 'info'],
};
async function fetchMonitor(force = false) {
  if (S.monitorBusy) return;
  if (!force && Date.now() - S.monitorAt < 3500) return;
  S.monitorBusy = true;
  try {
    const res = await api('/api/monitor');
    if (res && res.ok) S.monitor = res;
  } catch (e) { /* keep previous */ }
  S.monitorBusy = false;
  S.monitorAt = Date.now();
  if (S.view === 'monitor') renderMonitor();
}
function monitorReqs() {
  const live = liveMetrics();
  const mreqs = (S.monitor && Array.isArray(S.monitor.requests)) ? S.monitor.requests : [];
  const lreqs = Array.isArray(live.requests) ? live.requests : [];
  const out = [];
  const fmtS = v => { const n = Number(v || 0); return n > 0.01 ? (n >= 1000 ? Math.round(n).toLocaleString() : n.toFixed(1)) : '—'; };
  if (mreqs.length) {
    mreqs.slice(0, 60).forEach(r => {
      const usage = r.usage || {}, tim = r.timings || {};
      const pt = Number(usage.prompt_tokens || 0);
      const ct = Number(usage.completion_tokens || 0);
      const cached = Number((usage.prompt_tokens_details && usage.prompt_tokens_details.cached_tokens) || 0);
      const stAt = Number(r.started_at || 0);
      let match = lreqs.find(lr => lr && Math.abs(Number(lr.time || 0) - stAt) < 3);
      if (!match && lreqs.length) {
        const best = lreqs.filter(lr => lr && lr.time).sort((a, b) => Math.abs(a.time - stAt) - Math.abs(b.time - stAt))[0];
        if (best && Math.abs(Number(best.time || 0) - stAt) <= 15) match = best;
      }
      const pm = Number(tim.prompt_ms || (match && match.prompt_ms) || 0);
      let pfS = Number(tim.prompt_per_second || 0);
      if (!(pfS > 0) && pm > 0 && pt > 0) {
        const fresh = cached > 0 ? Math.max(0, pt - cached) : pt;
        if (fresh > 0) pfS = fresh / (pm / 1000);
      }
      const dec = tim.predicted_per_second != null ? tim.predicted_per_second : (match && match.decode_tok_s);
      out.push({
        id: r.id || (match && match.id) || '', path: r.path || (match && match.path) || '', model: r.model || '',
        slot: match ? match.slot : null, time: stAt || Number((match && match.time) || 0),
        duration_s: r.wallclock_s != null ? r.wallclock_s : (match && match.duration_s),
        finish: r.state || (match && match.finish) || '',
        prompt_tokens: pt || Number((match && match.prompt_tokens) || 0),
        reused: cached || Number((match && match.reused) || 0),
        output_tokens: ct || Number((match && match.output_tokens) || 0),
        prompt_ms: pm, prefill_tok_s: pfS,
        ttft_s: r.first_token_s != null ? r.first_token_s : (match && match.ttft_s),
        decode_tok_s: dec,
        drafts_offered: Number(tim.draft_n || (match && match.drafts_offered) || 0),
        drafts_accepted: Number(tim.draft_n_accepted || (match && match.drafts_accepted) || 0),
        pcie_share: match ? match.pcie_share : null, ssd_share: match ? match.ssd_share : null,
        http_status: r.http_status, error: r.error, raw: r, metric: match || null, _fmtS: fmtS,
      });
    });
  } else {
    lreqs.slice(0, 60).forEach(r => {
      if (!r) return;
      const pt = Number(r.prompt_tokens || 0), reused = Number(r.reused || 0), pm = Number(r.prompt_ms || 0);
      out.push({
        id: r.id || '', path: r.path || '', model: '', slot: r.slot, time: Number(r.time || 0),
        duration_s: r.duration_s, finish: r.finish || '',
        prompt_tokens: pt, reused, output_tokens: Number(r.output_tokens || 0), prompt_ms: pm,
        prefill_tok_s: pt > 0 && pm > 0 && (reused > 0 ? Math.max(0, pt - reused) : pt) > 0 ? (reused > 0 ? Math.max(0, pt - reused) : pt) / (pm / 1000) : 0,
        ttft_s: r.ttft_s, decode_tok_s: r.decode_tok_s,
        drafts_offered: Number(r.drafts_offered || 0), drafts_accepted: Number(r.drafts_accepted || 0),
        pcie_share: r.pcie_share, ssd_share: r.ssd_share, http_status: null, error: null,
        raw: null, metric: r, _fmtS: fmtS,
      });
    });
  }
  out.sort((a, b) => (b.time || 0) - (a.time || 0));
  return out;
}
function renderMonitor() {
  const el = $('#view-monitor');
  if (!el) return;
  const live = liveMetrics();
  const op = isOperational();
  const reqs = monitorReqs();
  const best = live.best || {};
  const bp = best.prefill || {}, bd = best.decode || {};
  const pfLive = Number(live.prefill_tok_s || 0), pfLast = Number(live.prefill_tok_s_last || 0);
  const generating = op && live.state === 'generating';
  const tok = Number(live.tok_s || 0);
  const lastDec = (reqs.find(r => Number(r.decode_tok_s) > 0.01) || {}).decode_tok_s;
  const totals = live.totals || {};
  const avgDec = Number(totals.written || 0) > 0 && Number(totals.decode_ms || 0) > 0 ? Number(totals.written) / (Number(totals.decode_ms) / 1000) : 0;
  const histPf = ((live.history && live.history.prefill_tok_s_mean) || []).slice(-40);
  const slots = live.slots || {};
  const queued = Number(live.queued || 0);
  const queue = Array.isArray(live.queue) ? live.queue : [];
  const slotTable = Array.isArray(live.slot_table) ? live.slot_table : [];
  const eng = live.engine || {};
  const em = live.experts_map || {};
  const totalEx = Number(eng.expert_total || em.total || 0);
  const inVram = Number(eng.expert_slots || 0);
  const exPct = totalEx ? clamp(inVram / totalEx * 100, 0, 100) : 0;
  const tier = Array.isArray(em.tier) ? em.tier : [];
  const routed = Array.isArray(em.routed) ? em.routed : [];
  const recent = Array.isArray(em.recent) ? em.recent : [];
  const nBins = Math.max(tier.length, 576);
  const maxRv = Math.max(1e-9, ...recent.map(x => Number(x || 0)));
  let heat = '';
  for (let i = 0; i < nBins; i++) {
    const v = Number(tier[i] || 0), rv = Number(recent[i] || 0);
    let bg = 'var(--panel-3, rgba(127,127,127,.16))';
    if (v >= 2) bg = 'var(--accent, #ff8a3d)';
    else if (v === 1) bg = 'color-mix(in srgb, var(--accent, #ff8a3d) 48%, transparent)';
    if (rv > 0) {
      const a = Math.min(1, 0.22 + 0.78 * rv / maxRv);
      bg = `rgba(56, 211, 159, ${a.toFixed(2)})`;
    }
    heat += `<i style="background:${bg}" title="组 ${i + 1} · tier ${v}${rv ? ` · 最近路由 ${rv.toFixed(2)}` : ''}"></i>`;
  }
  const activeBins = tier.filter(x => x).length;
  const routedN = routed.reduce((a, b) => a + Number(b || 0), 0);
  const pct = (v, d = 1) => { const n = Number(v || 0); return n > 0.01 ? (n >= 1000 ? Math.round(n).toLocaleString() : n.toFixed(d)) : '—'; };
  const sec = (v, d = 2) => { const n = Number(v || 0); return n > 0.001 ? n.toFixed(d) + 's' : '—'; };

  const qRows = queue.length ? queue.slice(0, 8).map((q, i) => `<div class="mon-row">
      <span class="chip accent">#${i + 1}</span>
      <div class="grow"><div class="mr-title">${esc(q.api || q.path || '请求')} · ${esc(q.model || '—')}</div>
      <div class="mr-sub">${fmtNum(q.prompt_tokens || 0)} tokens${q.waited_s != null ? ` · 已等待 ${Number(q.waited_s).toFixed(1)} 秒` : ''}</div></div>
      <span class="pill warn"><span class="dot"></span>排队中</span></div>`).join('')
    : `<div class="queue-empty" style="padding:14px">${icon('clock')}<br>${op ? '当前没有等待中的请求' : '服务未启动'}</div>`;
  const slotRows = slotTable.length ? slotTable.slice(0, 8).map(s => {
    const busy = !!s.is_processing;
    const bits = [];
    if (s.model) bits.push(s.model);
    if (s.n_ctx) bits.push(`上下文 ${fmtCtx(s.n_ctx)}`);
    if (s.ctx_used) bits.push(`已用 ${fmtNum(s.ctx_used)}`);
    if (s.prompt_tokens) bits.push(`输入 ${fmtNum(s.prompt_tokens)}`);
    if (s.generated) bits.push(`输出 ${fmtNum(s.generated)}`);
    return `<div class="mon-row">
      <span class="chip ${busy ? 'accent' : ''}">槽位 ${esc(String(s.id != null ? s.id : '?'))}</span>
      <div class="grow"><div class="mr-title">${esc(s.api || s.model || '模型')}</div><div class="mr-sub">${esc(bits.join(' · ') || s.state || '空闲')}</div></div>
      ${s.tok_s ? `<b class="mr-num">${pct(s.tok_s)} <small>tok/s</small></b>` : ''}
      ${s.ttft_s ? `<span class="dim">首字 ${Number(s.ttft_s).toFixed(2)}s</span>` : ''}
      <span class="pill ${busy ? 'ok' : ''}"><span class="dot"></span>${esc(s.state || (busy ? '生成中' : '空闲'))}</span>
    </div>`;
  }).join('') : `<div class="queue-empty" style="padding:14px">${icon('layers')}<br>${op ? '当前没有活动会话，槽位全部空闲' : '服务未启动'}</div>`;

  const reqRows = reqs.length ? reqs.slice(0, 25).map((r, i) => {
    const fin = String(r.finish || '').toLowerCase();
    const fl = r.error ? ['错误', 'danger'] : (FINISH_LABEL[fin] || [fin || '—', '']);
    const hit = r.prompt_tokens > 0 ? Math.round(r.reused / r.prompt_tokens * 100) : null;
    return `<tr>
      <td class="mono">${fmtTime(r.time)}</td>
      <td><span class="ellipsis" style="max-width:180px;display:inline-block;vertical-align:bottom" title="${esc(r.path)}">${esc(r.path || '—')}</span></td>
      <td><span class="pill ${fl[1]}"><span class="dot"></span>${esc(fl[0])}</span></td>
      <td>${r.prompt_tokens ? fmtNum(r.prompt_tokens) : '—'}</td>
      <td>${hit != null ? hit + '%' : '—'}</td>
      <td>${pct(r.prefill_tok_s)}</td>
      <td>${sec(r.ttft_s)}</td>
      <td>${r.output_tokens ? fmtNum(r.output_tokens) : '—'}</td>
      <td><b>${pct(r.decode_tok_s)}</b></td>
      <td>${r.drafts_offered ? `${r.drafts_accepted}/${r.drafts_offered}` : '—'}</td>
      <td>${sec(r.duration_s, 1)}</td>
      <td><button class="btn btn-xs btn-ghost" data-action="req-detail" data-id="${esc(r.id)}" data-idx="${i}">${icon('eye')}详情</button></td>
    </tr>`;
  }).join('') : `<tr><td colspan="12"><div class="queue-empty" style="padding:18px">${icon('clock')}<br>${op ? '还没有请求记录。去「对话测试」聊一句，或接入客户端发一个请求，这里就会实时出现。' : '服务未启动'}</div></td></tr>`;

  el.innerHTML = `
    <div class="page-head">
      <div><h2>实时监控 <span class="sh-sub">官方看板核心数据</span></h2><p>预填充速度、请求详情记录、实时排队、会话槽位与专家分布，全部来自 Basalt 官方 /metrics、/api/monitor 与 /v1/status。</p></div>
      <div class="page-head-actions">
        <button class="btn btn-sm" data-action="refresh-monitor">${icon('refresh')}刷新请求记录</button>
        <button class="btn btn-sm btn-primary" data-action="open-console" ${op ? '' : 'disabled'}>${icon('external')}打开官方看板</button>
      </div>
    </div>
    <div class="mon-kpis">
      <div class="card kpi ${generating && pfLive > 0 ? 'is-live' : ''}">
        <div class="kpi-top"><span>预填充速度${(op && pfLive > 0) ? `<em class="kpi-tag">${generating ? '平均' : '最近'}</em>` : (op && pfLast > 0 ? '<em class="kpi-tag">上次</em>' : '')}</span><span class="kpi-ic accent">${icon('gauge')}</span></div>
        <div class="kpi-val">${op && pfLive > 0 ? pct(pfLive) : (op && pfLast > 0 ? pct(pfLast) : '—')}<small>${(op && (pfLive > 0 || pfLast > 0)) ? 'tok/s' : '暂无'}</small></div>
        ${histPf.length >= 2 ? `<div class="kpi-spark">${sparkSVG(histPf, { color: '#ff8a3d' })}</div>` : `<div class="kpi-spark kpi-spark-empty"></div>`}
        <div class="kpi-sub"><span class="ellipsis">${pfLast > 0 ? `上次 ${pct(pfLast)} tok/s` : '等待请求'}</span><span>${bp.tok_s ? `最佳 ${pct(bp.tok_s)}` : ''}</span></div>
      </div>
      <div class="card kpi ${generating ? 'is-live' : ''}">
        <div class="kpi-top"><span>解码速度${generating ? '<em class="kpi-tag">实时</em>' : (lastDec > 0 ? '<em class="kpi-tag">上次</em>' : '')}</span><span class="kpi-ic ok">${icon('zap')}</span></div>
        <div class="kpi-val">${generating && tok > 0.05 ? pct(tok) : (lastDec > 0 ? pct(lastDec) : '—')}<small>tok/s</small></div>
        <div class="kpi-sub"><span>平均 ${avgDec ? pct(avgDec) : '—'}</span><span>${bd.tok_s ? `最佳 ${pct(bd.tok_s)}` : ''}</span></div>
      </div>
      <div class="card kpi">
        <div class="kpi-top"><span>实时排队${queued > 0 ? '<em class="kpi-tag">排队中</em>' : ''}</span><span class="kpi-ic info">${icon('layers')}</span></div>
        <div class="kpi-val">${queued}<small>个等待</small></div>
        <div class="kpi-sub"><span>运行中 ${slots.active || 0} / ${slots.total || '—'} 槽位</span><span>队列深度 ${slots.queue_depth != null ? slots.queue_depth : queued}</span></div>
        <div class="kpi-sub"><span>抢占 ${live.preempted || 0} 次</span><span>${live.phase ? '阶段 ' + esc(live.phase) : ''}</span></div>
      </div>
      <div class="card kpi">
        <div class="kpi-top"><span>显存专家${totalEx ? `<em class="kpi-tag">${Math.round(exPct)}%</em>` : ''}</span><span class="kpi-ic violet">${icon('memory')}</span></div>
        <div class="kpi-val">${totalEx ? fmtNum(inVram) : '—'}<small>${totalEx ? `/ ${fmtNum(totalEx)}` : '服务就绪后显示'}</small></div>
        <div class="kpi-bar ${exPct < 92 ? 'ok' : ''}"><i style="width:${exPct.toFixed(1)}%"></i></div>
        <div class="kpi-sub"><span>专家缓存 ${fmtGBm((eng.expert_cache_mib || 0))}</span><span>${totalEx ? `${fmtNum(Math.max(0, totalEx - inVram))} 个在内存` : ''}</span></div>
      </div>
    </div>
    <div class="mon-grid">
      <div class="card">
        <div class="card-head">
          <div><div class="card-title">${icon('layers')}实时排队与会话槽位</div><div class="card-sub">等待队列 ${queued} 个 · 并发槽位 ${slots.active || 0} / ${slots.total || 0} · 队列深度 ${slots.queue_depth != null ? slots.queue_depth : queued}${live.preempted ? ` · 抢占 ${live.preempted} 次` : ''}</div></div>
          <span class="pill ${queued > 0 ? 'warn' : (op ? 'ok' : '')}"><span class="dot"></span>${queued > 0 ? '排队中' : (op ? '空闲' : '离线')}</span>
        </div>
        <div class="mon-section-label">等待中的请求</div>
        <div class="mon-list">${qRows}</div>
        <div class="mon-section-label">会话槽位</div>
        <div class="mon-list">${slotRows}</div>
      </div>
      <div class="card">
        <div class="card-head">
          <div><div class="card-title">${icon('cpu')}专家分布</div><div class="card-sub">${totalEx ? `模型共 ${fmtNum(totalEx)} 个专家：${fmtNum(inVram)} 个常驻显存（${Math.round(exPct)}%），${fmtNum(Math.max(0, totalEx - inVram))} 个放内存按需调度。` : '服务就绪后显示显存/内存专家分布与最近路由热力图。'}</div></div>
          <span class="pill">${em.window_s ? `${em.kind || 'experts'} · ${em.window_s}s 窗口` : 'experts_map'}</span>
        </div>
        ${totalEx ? `<div class="mem-bar" style="margin-top:4px"><i style="width:${exPct.toFixed(1)}%;background:linear-gradient(90deg,#a78bfa,#8b5cf6)" title="显存专家"></i><i style="width:${(100 - exPct).toFixed(1)}%;background:var(--seg-ram-experts,#38bdf8)" title="内存专家"></i></div>` : `<div class="mem-bar" style="margin-top:4px"><i style="width:100%;background:var(--panel-3)"></i></div>`}
        <div class="mem-legend" style="margin-top:10px">
          <div class="ml"><span class="sw" style="background:#a78bfa"></span><span>显存专家</span><b>${totalEx ? fmtNum(inVram) + ' 个' : '—'}</b></div>
          <div class="ml"><span class="sw" style="background:#38bdf8"></span><span>内存专家</span><b>${totalEx ? fmtNum(Math.max(0, totalEx - inVram)) + ' 个' : '—'}</b></div>
          <div class="ml"><span class="sw" style="background:#ff8a3d"></span><span>专家缓存</span><b>${fmtGBm(eng.expert_cache_mib || 0)}</b></div>
          <div class="ml"><span class="sw" style="background:var(--seg-free)"></span><span>总专家数</span><b>${totalEx ? fmtNum(totalEx) + ' 个' : '—'}</b></div>
        </div>
        <div class="mon-heat">${heat}</div>
        <div class="hint" style="font-size:11.5px;color:var(--text-3);margin-top:8px">热力图每格 = 一个专家组（共 ${tier.length || 576} 组）：橙色越深说明该组驻留显存，绿色表示最近被路由。当前窗口内活跃 ${activeBins} 组 · 路由 ${routedN} 次。</div>
      </div>
    </div>
    <div class="card mon-req">
      <div class="card-head">
        <div><div class="card-title">${icon('clock')}请求详情记录</div><div class="card-sub">共 ${reqs.length} 条 · 进行中 ${(S.monitor && S.monitor.in_flight) || 0} · 容量 ${(S.monitor && S.monitor.capacity) || '—'}${S.monitorAt ? ` · 更新于 ${fmtTime(S.monitorAt / 1000)}` : ''}</div></div>
        <button class="btn btn-sm btn-ghost" data-action="refresh-monitor">${icon('refresh')}刷新</button>
      </div>
      <div class="mon-table-wrap">
        <table class="mon-table">
          <thead><tr><th>时间</th><th>接口</th><th>状态</th><th>输入</th><th>缓存命中</th><th>预填充 tok/s</th><th>首字</th><th>输出</th><th>解码 tok/s</th><th>草稿 接受/给出</th><th>耗时</th><th></th></tr></thead>
          <tbody>${reqRows}</tbody>
        </table>
      </div>
    </div>`;
}
function showReqDetail(idx) {
  const reqs = monitorReqs();
  const r = reqs[Number(idx)];
  if (!r) { toast('找不到这条请求记录', 'warn'); return; }
  const kv = [
    ['请求 ID', r.id], ['接口路径', r.path], ['模型', r.model || (r.metric && r.metric.model)],
    ['槽位', r.slot], ['状态', r.finish], ['HTTP 状态', r.http_status],
    ['开始时间', r.time ? fmtDateTime(r.time) : ''],
    ['总耗时', r.duration_s != null ? Number(r.duration_s).toFixed(3) + ' s' : ''],
    ['首字延迟 TTFT', r.ttft_s != null ? Number(r.ttft_s).toFixed(3) + ' s' : ''],
    ['输入 tokens', r.prompt_tokens], ['缓存命中 tokens', `${r.reused}（${r.prompt_tokens ? Math.round(r.reused / r.prompt_tokens * 100) : 0}%）`],
    ['输出 tokens', r.output_tokens], ['预填充耗时', r.prompt_ms ? Number(r.prompt_ms).toFixed(1) + ' ms' : ''],
    ['预填充速度', r.prefill_tok_s > 0 ? fmtTokS(r.prefill_tok_s) + ' tok/s' : ''],
    ['解码速度', r.decode_tok_s > 0 ? Number(r.decode_tok_s).toFixed(1) + ' tok/s' : ''],
    ['草稿接受', r.drafts_offered ? `${r.drafts_accepted} / ${r.drafts_offered}` : ''],
    ['专家来源（PCIe 占比）', r.pcie_share], ['专家来源（SSD 占比）', r.ssd_share],
    ['错误', r.error],
  ].filter(([, v]) => v !== null && v !== undefined && v !== '');
  const body = `<div class="req-detail-grid">${kv.map(([k, v]) => `<div class="rd-k">${esc(k)}</div><div class="rd-v">${esc(String(v))}</div>`).join('')}</div>
    ${r.raw ? `<details class="raw-box" style="margin-top:12px"><summary>${icon('code', 'ic-sm')}官方 /api/monitor 原始记录</summary><pre class="code-view" style="margin-top:8px">${esc(JSON.stringify(r.raw, null, 2))}</pre></details>` : ''}
    ${r.metric ? `<details class="raw-box" style="margin-top:8px"><summary>${icon('code', 'ic-sm')}官方 /metrics requests 原始记录</summary><pre class="code-view" style="margin-top:8px">${esc(JSON.stringify(r.metric, null, 2))}</pre></details>` : ''}`;
  openModal({ title: '请求详情', subtitle: `${r.path || ''} · ${r.id || ''}`, wide: true, body, footer: `<button class="btn btn-ghost" data-action="close-modal">关闭</button>` });
}

/* ============================================================================
   Navigation & rendering
   ============================================================================ */
function setView(view) {
  if (!VIEW_META[view]) view = 'dashboard';
  S.view = view;
  if (location.hash.replace('#', '') !== view) history.replaceState(null, '', '#' + view);
  $$('.view').forEach(v => v.classList.toggle('active', v.id === 'view-' + view));
  $('#sidebar')?.classList.remove('open'); $('#sidebarMask')?.classList.remove('open');
  renderChrome();
  renderCurrentView();
  $('#content')?.scrollTo({ top: 0 });
  if (view === 'logs') { enterLogs(false).then(() => { if (S.view === 'logs') renderLogs(); }); }
  if (view === 'preflight') { initPfForm(false); renderPreflight(); loadDoctor(); }
  if (view === 'chat') { S.lastChatAvailability = null; renderChat(); }
  if (view === 'monitor') { S.monitorAt = 0; fetchMonitor(true); }
  if (view === 'settings') { S.updatesBusy = false; renderSettings(); }
  if (view === 'models') { /* renderCurrentView already rendered */ }
}
function renderCurrentView() {
  switch (S.view) {
    case 'dashboard': renderDashboard(); break;
    case 'models': renderModels(); break;
    case 'preflight': renderPreflight(); break;
    case 'chat': renderChat(); break;
    case 'monitor': renderMonitor(); break;
    case 'logs': renderLogs(); break;
    case 'connect': renderConnect(); break;
    case 'settings': renderSettings(); break;
  }
}
function navigate(view) {
  if (view === S.view) { renderCurrentView(); return; }
  setView(view);
}

/* ============================================================================
   Service actions
   ============================================================================ */
async function startService(model) {
  if (isBusyState()) return;
  const state = serviceState();
  if (state === 'ready' || state === 'external') return;
  const alias = model || startModelAlias();
  if (alias && S.draft) S.draft.start_model = alias;
  const body = {};
  if (S.draft) body.draft = S.draft;
  if (alias) body.model = alias;
  try {
    const res = await api('/api/service/start', { method: 'POST', body });
    S.logs = []; S.logsRunId = null; S.logsSeq = 0;
    toast(res.message || `启动指令已发出，正在加载 ${alias || '模型'}…`, 'ok', '正在启动 Basalt');
    await loadStatus();
  } catch (e) {
    const d = e.data || {};
    if (d.external) { toast(d.message || '已有 Basalt 服务在运行，已切换为外部监控', 'warn'); await loadStatus(); }
    else { toast(e.message || '启动失败', 'error'); if (S.view === 'logs') { enterLogs(true).then(() => renderLogs()); } }
  }
}
function openModelPicker() {
  const entries = (S.draft && S.draft.models) || [];
  const op = isOperational();
  const cur = op ? loadedModelAlias() : startModelAlias();
  const body = entries.length ? `<div class="mp-list">${entries.map((m) => {
    const scan = (S.boot.models || []).find(x => normPath(x.path) === normPath(m.model));
    const name = prettyModelName(scan ? scan.name : baseName(m.model).replace(/\.basalt$/i, ''));
    const isCur = m.alias === cur;
    const ms = modelStatus(m.alias);
    const pill = op
      ? `<span class="pill ${ms.tone}"><span class="dot"></span>${ms.text}</span>`
      : `<span class="pill ${isCur ? 'accent' : ''}"><span class="dot"></span>${isCur ? '将部署' : '待部署'}</span>`;
    return `<button class="mp-item ${isCur ? 'active' : ''}" data-action="pick-model" data-alias="${esc(m.alias)}">
      <span class="mp-ic">${icon('cube')}</span>
      <span class="mp-main"><span class="mp-name">${esc(m.alias)} <em class="dim">${esc(name)}</em></span>
      <span class="mp-meta"><span class="chip">${esc(String(m.kv).toUpperCase())} KV</span><span class="chip">${fmtCtx(m.max_context)} 上下文</span><span class="chip">${m.vision === 'off' ? '纯文本' : m.vision === 'dynamic' ? '动态视觉' : '视觉'}</span></span></span>
      ${pill}
      <span class="btn btn-xs ${isCur ? 'btn-ghost' : 'btn-soft'}">${isCur ? (op ? '当前' : '已选') : (op ? '切换至此' : '选它')}</span>
    </button>`;
  }).join('')}</div>` : `<div class="empty-card">${icon('cube')}<b>还没有配置模型</b>先到「模型与预设」添加一个模型</div>`;
  openModal({
    title: op ? '切换模型' : '选择要部署的模型',
    subtitle: op ? '切换会卸载当前模型并加载所选模型，期间请求会自动排队等待。' : '选好后点「启动此模型」，Deck 会直接加载它，不会先加载别的模型再切换。',
    wide: true, body,
    footer: `<button class="btn btn-ghost" data-action="close-modal">关闭</button>`,
  });
}
async function pickModel(alias) {
  if (!alias) return;
  closeModal();
  if (isOperational()) {
    if (alias === loadedModelAlias()) { toast(`当前已经是 ${alias}`, 'info'); return; }
    toast(`正在切换到 ${alias}，模型加载期间请求会排队等待…`, 'info', '切换模型');
    await controlAction('load', alias);
  } else {
    if (S.draft) {
      S.draft.start_model = alias;
      const idx = (S.draft.models || []).findIndex(m => m.alias === alias);
      if (idx >= 0) { S.activeModelIdx = idx; S.modelsExpanded = { [idx]: true }; }
      markDraftDirty();
    }
    renderCurrentView();
    toast(`已选择 ${alias}，点「启动此模型」即可直接部署`, 'ok');
  }
}
async function stopService(forceExternal = false) {
  try {
    const res = await api('/api/service/stop', { method: 'POST', body: { force_external: !!forceExternal } });
    toast(res.message || '服务已停止', 'ok');
    await loadStatus();
  } catch (e) {
    const d = e.data || {};
    if (d.needs_confirm) {
      openModal({
        title: '停止外部 Basalt 服务？',
        subtitle: '这个服务不是由 Basalt Deck 启动的。',
        body: `<div class="confirm-text">${esc(d.message || '')}<br><br>继续会结束占用该端口的 Basalt 进程树，<b>正在进行的请求会被中断，显存与内存会被释放</b>。如果这是你自己在用的服务，请确认后再继续。</div>`,
        footer: `<button class="btn btn-ghost" data-action="close-modal">取消</button><button class="btn btn-danger" data-action="confirm-stop-external">${icon('stop')}停止外部服务</button>`,
      });
    } else toast(e.message || '停止失败', 'error');
  }
}
async function restartService() {
  try {
    const res = await api('/api/service/restart', { method: 'POST', body: {} });
    S.logs = []; S.logsRunId = null; S.logsSeq = 0;
    toast(res.message || '正在重启服务…', 'ok', '重启 Basalt');
    await loadStatus();
  } catch (e) {
    const d = e.data || {};
    if (d.needs_confirm) {
      openModal({
        title: '重启外部 Basalt 服务？',
        subtitle: '需要先停止当前外部进程，再启动一个新服务。',
        body: `<div class="confirm-text">${esc(d.message || '')}<br><br>继续会先结束外部 Basalt 进程树，再按 Deck 当前配置重新启动。</div>`,
        footer: `<button class="btn btn-ghost" data-action="close-modal">取消</button><button class="btn btn-danger" data-action="confirm-restart-external">${icon('refresh')}停止并重启</button>`,
      });
    } else toast(e.message || '重启失败', 'error');
  }
}
async function controlAction(action, model) {
  const labels = { load: '加载模型', unload: '卸载模型', wake: '唤醒模型', sleep: '休眠模型', cache_clear: '清理会话缓存' };
  try {
    const res = await api('/api/control', { method: 'POST', body: { action, model } });
    toast(res.message || `${labels[action] || '操作'}完成`, 'ok');
    await loadStatus();
  } catch (e) { toast(e.message || `${labels[action] || '操作'}失败`, 'error'); }
}
async function openConsole() {
  try { const res = await api('/api/open', { method: 'POST', body: { target: 'console' } }); if (!res.ok) toast(res.message || '服务未启动', 'warn'); }
  catch (e) { toast(e.message || '打开失败', 'error'); }
}
async function openDir(target) {
  try { const res = await api('/api/open', { method: 'POST', body: { target } }); if (!res.ok) toast(res.message || '无法打开目录', 'warn'); }
  catch (e) { toast(e.message || '打开失败', 'error'); }
}
async function refreshCatalog(silent = false) {
  try {
    const res = await api('/api/refresh', { method: 'POST', body: {} });
    applyBootstrap(res, { keepDraft: false });
    S.settingsForm = clone(res.settings); S.settingsDirty = false;
    hydrateIcons();
    if (!silent) toast(`已刷新：发现 ${res.models.length} 个模型文件，引擎 ${res.install ? 'v' + res.install.version : '未找到'}`, 'ok');
    renderCurrentView(); renderChrome();
  } catch (e) { toast(e.message || '刷新失败', 'error'); }
}
async function checkUpdates() {
  S.updatesBusy = true;
  if (S.view === 'settings') renderSettings();
  try {
    const res = await api('/api/updates?force=1');
    S.updates = res;
    if (res.ok) {
      const parts = [];
      if (res.app) parts.push(res.app.has_update ? `启动器可更新到 v${res.app.latest}` : (res.app.latest ? `启动器已是最新 v${res.app.latest}` : `启动器：${res.app.error || '暂无 Release'}`));
      if (res.engine) parts.push(res.engine.has_update ? `Basalt 引擎可更新到 v${res.engine.latest}` : (res.engine.latest ? `Basalt 引擎已是最新 v${res.engine.latest}` : `Basalt 引擎：${res.engine.error || '暂无 Release'}`));
      const anyUpd = !!((res.app && res.app.has_update) || (res.engine && res.engine.has_update));
      toast(parts.join('；') || '检查完成', anyUpd ? 'warn' : 'ok');
    } else toast('检查更新失败：' + (res.error || '网络不可用'), 'warn');
  } catch (e) { S.updates = { ok: false, error: e.message }; toast('检查更新失败', 'warn'); }
  S.updatesBusy = false;
  if (S.view === 'settings') renderSettings();
}
async function applyUpdate(kind) {
  if (S.updateBusy) return;
  const isApp = kind !== 'basalt' && kind !== 'engine';
  const k = isApp ? 'app' : 'basalt';
  const label = isApp ? '启动器' : 'Basalt 引擎';
  if (isApp && !confirm('将下载新版 Basalt Deck 启动器并替换当前程序，完成后重新打开即生效。继续？')) return;
  if (!isApp && !confirm('将下载新版 Basalt 引擎到数据目录的 updates 文件夹，不会自动覆盖你现有的安装。继续？')) return;
  S.updateBusy = k;
  S.updateMsg = `正在下载并安装${label}更新，请勿关闭窗口…`;
  if (S.view === 'settings') renderSettings();
  try {
    const res = await api('/api/update/apply', { method: 'POST', body: { kind: k }, timeout: 600000 });
    S.updateMsg = res.message || (res.ok ? `${label}更新完成` : `${label}更新失败`);
    toast(S.updateMsg, res.ok ? 'ok' : 'error');
  } catch (e) {
    S.updateMsg = `${label}更新失败：${e.message || '网络不可用'}`;
    toast(S.updateMsg, 'error');
  }
  S.updateBusy = '';
  S.updates = null;
  if (S.view === 'settings') { renderSettings(); }
  if (S.updateMsg && !/失败/.test(S.updateMsg)) setTimeout(() => { if (!S.updateBusy) checkUpdates(); }, 800);
}
async function importExternal(path) {
  try {
    const res = await api('/api/config/import', { method: 'POST', body: { path: path || '' } });
    applyBootstrap(res);
    S.settingsDirty = false; S.settingsForm = clone(res.settings);
    toast(`已导入外部配置：${res.draft.models.length} 个模型已转为 Deck 托管配置`, 'ok');
    S.activeModelIdx = 0; S.modelsExpanded = { 0: true };
    renderCurrentView(); renderChrome();
  } catch (e) { toast(e.message || '导入失败', 'error'); }
}
async function clearExternal() {
  try {
    const res = await api('/api/settings', { method: 'PUT', body: { external_config: '' } });
    applyBootstrap(res);
    S.settingsDirty = false; S.settingsForm = clone(res.settings);
    toast('已切回 Deck 托管配置', 'ok');
    renderCurrentView(); renderChrome();
  } catch (e) { toast(e.message || '切换失败', 'error'); }
}
async function useExternal() {
  const p = S.settingsForm && S.settingsForm.external_config;
  if (!p) { toast('请先填写外部配置文件的路径', 'warn'); return; }
  try {
    const res = await api('/api/settings', { method: 'PUT', body: { external_config: p } });
    applyBootstrap(res);
    S.settingsDirty = false; S.settingsForm = clone(res.settings);
    toast('已切换为外部配置（只读）。需要编辑可点「导入到 Deck 配置」', 'ok');
    renderCurrentView(); renderChrome();
  } catch (e) { toast(e.message || '切换失败', 'error'); }
}
async function previewConfig() {
  try {
    const res = await api('/api/config/preview');
    S.previewText = res.text || '';
    openModal({
      title: res.mode === 'external' ? '外部配置预览' : 'Deck 托管配置预览',
      subtitle: `${res.mode === 'external' ? '外部配置文件（只读）' : '将用于启动 Basalt 的配置'} · ${res.path}`,
      wide: true,
      body: res.error ? `<div class="banner danger">${icon('alert-triangle')}<span>${esc(res.error)}</span></div>` : `<pre class="code-view">${esc(res.text || '{}')}</pre>`,
      footer: `<button class="btn btn-ghost" data-action="close-modal">关闭</button><button class="btn btn-primary" data-action="copy-config-preview">${icon('copy')}复制 JSON</button>`,
    });
  } catch (e) { toast(e.message || '读取配置失败', 'error'); }
}
async function generateKey() {
  try {
    await api('/api/apikey', { method: 'POST', body: { action: 'generate' } });
    S.boot.settings.has_key = true;
    const k = await api('/api/key');
    S.boot.settings.api_key_masked = (k.key || '').slice(0, 6) + '…' + (k.key || '').slice(-4);
    S.keyRevealed = true; S.keyValue = k.key || '';
    toast('新的 API Key 已生成。重启 Basalt 后生效', 'ok');
    renderSettings();
  } catch (e) { toast(e.message || '生成密钥失败', 'error'); }
}
async function clearKey() {
  try {
    await api('/api/apikey', { method: 'POST', body: { action: 'clear' } });
    S.boot.settings.has_key = false; S.boot.settings.api_key_masked = ''; S.keyRevealed = false; S.keyValue = '';
    toast('API Key 已清除。重启 Basalt 后生效', 'ok');
    renderSettings();
  } catch (e) { toast(e.message || '清除密钥失败', 'error'); }
}
async function revealKey() {
  if (S.keyRevealed) { S.keyRevealed = false; S.keyValue = ''; renderSettings(); return; }
  try { const k = await api('/api/key'); S.keyValue = k.key || ''; S.keyRevealed = true; renderSettings(); }
  catch (e) { toast('读取密钥失败', 'error'); }
}
async function copyApiKey() {
  try { const k = await api('/api/key'); if (!k.key) { toast('还没有设置 API Key，可在「设置 → 访问密钥」生成', 'warn'); return; } await copyText(k.key, 'API Key 已复制'); }
  catch (e) { toast('读取密钥失败', 'error'); }
}

/* ============================================================================
   Global event handling
   ============================================================================ */
function markSettingsDirty() {
  S.settingsDirty = true;
  const el = $('.page-head .save-state');
  if (el) { el.className = 'save-state dirty'; el.innerHTML = `${icon('save', 'ic-sm')}有未保存的修改`; }
}

document.addEventListener('click', async (e) => {
  const navEl = e.target.closest('[data-nav]');
  if (navEl) { navigate(navEl.dataset.nav); return; }
  const el = e.target.closest('[data-action]');
  if (!el) return;
  const action = el.dataset.action;
  try {
    switch (action) {
      case 'open-sidebar': $('#sidebar').classList.add('open'); $('#sidebarMask').classList.add('open'); break;
      case 'close-sidebar': $('#sidebar').classList.remove('open'); $('#sidebarMask').classList.remove('open'); break;
      case 'toggle-theme': { const actual = document.documentElement.dataset.theme; setTheme(actual === 'dark' ? 'light' : 'dark'); break; }
      case 'theme-set': { setTheme(el.dataset.themeValue || 'dark'); S.settingsForm && (S.settingsForm.theme = S.theme); renderSettings(); break; }
      case 'toggle-service': {
        const st = serviceState();
        if (st === 'ready' || st === 'external') stopService(false);
        else if (st === 'stopped' || st === 'error') startService();
        break;
      }
      case 'start-service': startService(el.dataset.model || undefined); break;
      case 'pick-start-model': openModelPicker(); break;
      case 'pick-model': pickModel(el.dataset.alias); break;
      case 'stop-service': stopService(false); break;
      case 'restart-service': restartService(); break;
      case 'confirm-stop-external': closeModal(); stopService(true); break;
      case 'confirm-restart-external': closeModal(); { try { await api('/api/service/stop', { method: 'POST', body: { force_external: true } }); await sleep(400); await startService(); } catch (err) { toast(err.message || '重启失败', 'error'); } } break;
      case 'dismiss-checklist': S.dismissedChecklist = true; localStorage.setItem('bd-checklist-dismissed', '1'); renderDashboard(); break;
      case 'mem-mode': S.memMode = el.dataset.mode || 'auto'; renderDashboard(); break;
      case 'goto-preflight': S.preflightModelIdx = S.activeModelIdx || 0; S.pfForm = null; navigate('preflight'); break;
      case 'goto-models': navigate('models'); break;
      case 'goto-chat': if (el.dataset.model) { const c = activeChat(); c.model = el.dataset.model; saveChatStore(); } navigate('chat'); break;
      case 'goto-logs': navigate('logs'); break;
      case 'goto-monitor': navigate('monitor'); break;
      case 'goto-settings': navigate('settings'); break;
      case 'open-logs': navigate('logs'); break;
      case 'refresh-monitor': S.monitorAt = 0; fetchMonitor(true); toast('正在刷新请求记录…', 'info'); break;
      case 'req-detail': showReqDetail(el.dataset.idx); break;
      case 'apply-update': applyUpdate(el.dataset.kind || 'app'); break;
      case 'open-releases': openDir('releases'); break;
      case 'copy-api': copyText(connectBase() + '/v1', 'API 地址已复制：' + connectBase() + '/v1'); break;
      case 'copy-api-key': copyApiKey(); break;
      case 'open-console': openConsole(); break;
      case 'cache-clear': controlAction('cache_clear', null); break;
      case 'control-load': controlAction('load', el.dataset.model); break;
      case 'control-unload': controlAction('unload', el.dataset.model); break;
      case 'control-wake': controlAction('wake', el.dataset.model); break;
      case 'open-dir': openDir(el.dataset.target); break;
      case 'copy-text': copyText(el.dataset.copy || '', el.dataset.msg || '已复制'); break;
      case 'copy-code': { const blk = el.closest('.code-block'); const code = blk && blk.querySelector('code'); if (code) copyText(code.innerText || code.textContent || '', '代码已复制'); break; }
      case 'copy-config-preview': copyText(S.previewText || '', '配置 JSON 已复制'); break;
      case 'preview-config': previewConfig(); break;
      case 'refresh-catalog': refreshCatalog(); break;
      case 'check-updates': checkUpdates(); break;
      case 'scroll-library': $('#libraryAnchor')?.scrollIntoView({ behavior: 'smooth', block: 'start' }); break;
      case 'toggle-model': {
        const idx = Number(el.dataset.idx);
        if (e.target.closest('[data-action="remove-model"]')) break;
        S.modelsExpanded[idx] = !S.modelsExpanded[idx];
        S.activeModelIdx = idx;
        const picked = S.draft.models[idx];
        if (picked && S.draft.start_model !== picked.alias) {
          S.draft.start_model = picked.alias;
          markDraftDirty();
        }
        renderModels();
        break;
      }
      case 'remove-model': {
        const idx = Number(el.dataset.idx);
        const removed = S.draft.models.splice(idx, 1)[0];
        S.modelsExpanded = { 0: true };
        S.activeModelIdx = 0;
        if (removed && S.draft.start_model === removed.alias) {
          S.draft.start_model = S.draft.models[0] ? S.draft.models[0].alias : '';
        }
        markDraftDirty();
        renderModels();
        if (removed) toast(`已从运行配置移除 ${removed.alias}（模型文件仍在磁盘上）`, 'info');
        break;
      }
      case 'add-model': {
        if (S.boot.config && S.boot.config.mode === 'external') { toast('当前是外部配置，先导入或切回托管配置才能添加模型', 'warn'); break; }
        const path = el.dataset.path;
        if (!path) break;
        if ((S.draft.models || []).some(m => normPath(m.model) === normPath(path))) { toast('这个模型已经在配置里了', 'info'); break; }
        const scan = (S.boot.models || []).find(m => normPath(m.path) === normPath(path));
        const prof = (scan && scan.profile) || { alias_hint: 'model', kv_default: 'fp16', ple: false, vision: true };
        const entry = { model: path, alias: uniqueAlias(prof.alias_hint || 'model', S.draft.models), kv: prof.kv_default || 'fp16', max_context: 32768, max_running: 1, kv_pool: 'on', vision: prof.vision ? 'dynamic' : 'off', ple_io: prof.ple ? 'direct' : '', idle_unload: 0, gpu: '0', gpu_mode: '', spec: '', drafter: '', min_free_vram_mib: 0, fit_max_tokens: false };
        S.draft.models.push(entry);
        const newIdx = S.draft.models.length - 1;
        S.modelsExpanded = { [newIdx]: true };
        S.activeModelIdx = newIdx;
        S.draft.start_model = entry.alias;
        markDraftDirty();
        renderModels();
        toast(`已加入 ${entry.alias}，默认 32K 上下文；可在卡片里换预设或先做内存预检`, 'ok');
        break;
      }
      case 'apply-preset': {
        const idx = Number(el.dataset.idx), pid = el.dataset.preset;
        const p = (S.boot.presets || []).find(x => x.id === pid);
        const m = S.draft.models[idx];
        if (!p || !m) break;
        const prof = entryProfile(m);
        m.max_context = p.context;
        if ((prof.kv || []).includes(prof.kv_default || 'nvfp4')) m.kv = prof.kv_default;
        else if ((prof.kv || []).includes('nvfp4') && p.id !== 'daily') m.kv = 'nvfp4';
        markDraftDirty();
        renderModels();
        toast(`已套用「${p.name}」：${fmtCtx(p.context)} 上下文 · ${String(m.kv).toUpperCase()} KV`, 'ok');
        break;
      }
      case 'set-ctx': {
        const idx = Number(el.dataset.idx), ctx = Number(el.dataset.ctx);
        const m = S.draft.models[idx]; if (!m) break;
        m.max_context = ctx;
        markDraftDirty(); renderModels();
        break;
      }
      case 'preflight-model': {
        const idx = Number(el.dataset.idx);
        S.preflightModelIdx = idx; S.pfForm = null; S.autoRunPreflight = true;
        navigate('preflight');
        setTimeout(() => { if (S.autoRunPreflight && S.view === 'preflight') { S.autoRunPreflight = false; runPreflight(); } }, 120);
        break;
      }
      case 'run-preflight': runPreflight(); break;
      case 'pf-preset': {
        if (!S.pfForm) break;
        S.pfForm.max_context = Number(el.dataset.ctx) || 32768;
        renderPreflight();
        break;
      }
      case 'retry-doctor': S.doctor = null; loadDoctor(); if (S.view === 'preflight') renderPreflight(); break;
      case 'add-model-dir': {
        const inp = $('#newModelDir'); const val = (inp && inp.value || '').trim().replace(/^"|"$/g, '');
        if (!val) { toast('请输入模型目录路径', 'warn'); break; }
        if (!S.settingsForm.model_dirs) S.settingsForm.model_dirs = [];
        if (S.settingsForm.model_dirs.some(d => normPath(d) === normPath(val))) { toast('这个目录已经在列表里了', 'info'); break; }
        S.settingsForm.model_dirs.push(val);
        markSettingsDirty(); renderSettings();
        break;
      }
      case 'remove-model-dir': {
        const idx = Number(el.dataset.idx);
        if (S.settingsForm && Array.isArray(S.settingsForm.model_dirs)) {
          S.settingsForm.model_dirs.splice(idx, 1);
          markSettingsDirty(); renderSettings();
        }
        break;
      }
      case 'save-settings': saveSettings(); break;
      case 'generate-key': generateKey(); break;
      case 'clear-key': clearKey(); break;
      case 'reveal-key': revealKey(); break;
      case 'import-config': importExternal(el.dataset.path || (S.settingsForm && S.settingsForm.external_config) || ''); break;
      case 'use-external': useExternal(); break;
      case 'clear-external': clearExternal(); break;
      case 'quit-app': {
        openModal({
          title: '退出 Basalt Deck',
          subtitle: '退出后本地控制台会关闭。',
          body: `<div class="confirm-text">你可以选择是否同时停止正在运行的 Basalt 服务。<br><br>只退出 Deck 的话，已经启动的模型服务会继续运行，下次打开 Deck 会自动重新连接；同时停止则会释放显存和内存。</div><label class="check" style="margin-top:14px"><input type="checkbox" id="quitStopSvc" checked> 同时停止 Basalt 服务并释放显存</label>`,
          footer: `<button class="btn btn-ghost" data-action="close-modal">取消</button><button class="btn btn-danger" data-action="confirm-quit">${icon('power')}退出</button>`,
        });
        break;
      }
      case 'confirm-quit': {
        const stop = $('#quitStopSvc') ? $('#quitStopSvc').checked : true;
        closeModal();
        try { await api('/api/shutdown', { method: 'POST', body: { stop_service: stop } }); } catch (err) {}
        showExitOverlay(stop);
        break;
      }
      case 'close-modal': closeModal(); break;
      case 'chat-new': {
        if (S.chatStreaming) { toast('正在生成中，先停止当前回复再新建对话', 'warn'); break; }
        newChat(); renderChat(); break;
      }
      case 'chat-select': {
        if (S.chatStreaming) { toast('正在生成中，先停止当前回复再切换对话', 'warn'); break; }
        S.chatStore.activeId = el.dataset.id; saveChatStore(); S.lastChatAvailability = null; renderChat(); break;
      }
      case 'chat-delete': {
        e.stopPropagation();
        const id = el.dataset.id;
        if (S.chatStreaming) { toast('正在生成中，先停止当前回复再删除对话', 'warn'); break; }
        S.chatStore.chats = S.chatStore.chats.filter(c => c.id !== id);
        if (S.chatStore.activeId === id) { S.chatStore.activeId = S.chatStore.chats[0] ? S.chatStore.chats[0].id : null; if (!S.chatStore.chats.length) newChat(); }
        saveChatStore(); S.lastChatAvailability = null; renderChat(); break;
      }
      case 'chat-prompt': sendChat(el.dataset.prompt || ''); break;
      case 'chat-send': { const inp = $('#chatInput'); sendChat(inp ? inp.value : ''); break; }
      case 'chat-stop': if (S.chatAbort) { try { S.chatAbort.abort(); } catch (err) {} } break;
      case 'connect-tab': S.connectTab = el.dataset.tab || 'openai'; renderConnect(); break;
      case 'log-filter': S.logsFilter = el.dataset.filter || 'all'; renderLogs(); break;
      case 'log-follow-toggle': S.logsFollow = !S.logsFollow; renderLogs(); break;
      case 'log-copy': { const txt = filteredLogs().map(l => `[${fmtTime(l.t)}] ${logLevelLabel(l.level)} ${l.text}`).join('\n'); copyText(txt || '（没有日志）', '日志已复制'); break; }
      case 'log-clear': S.logs = []; S.logsSeq = (S.status && S.status.service && S.status.service.log_last_seq) || S.logsSeq; renderLogs(); break;
      default: break;
    }
  } catch (err) {
    console.error(err);
    toast((err && err.message) || '操作失败', 'error');
  }
});

document.addEventListener('input', (e) => {
  const t = e.target;
  if (!t || !t.dataset) return;
  if (t.id === 'libSearch') { S.librarySearch = t.value; const box = $('#libraryBox'); if (box) box.innerHTML = renderLibrary(); return; }
  if (t.id === 'logSearch') { S.logsSearch = t.value; renderLogLines(); return; }
  if (t.id === 'chatInput') { autoGrow(t); return; }
  if (t.id === 'chatTemp' || t.id === 'chatMax' || t.id === 'chatStream') {
    S.chatOpts.temperature = clamp(Number($('#chatTemp')?.value ?? 0.7) || 0, 0, 2);
    S.chatOpts.maxTokens = clamp(Math.round(Number($('#chatMax')?.value ?? 1024) || 1024), 16, 32768);
    S.chatOpts.stream = !!$('#chatStream')?.checked;
    saveChatOpts(); return;
  }
  // model draft fields
  if (t.dataset.mfield) {
    const idx = Number(t.dataset.idx), field = t.dataset.mfield;
    const m = S.draft.models[idx]; if (!m) return;
    if (t.type === 'checkbox') m[field] = !!t.checked;
    else if (t.dataset.type === 'int' || t.type === 'number' || t.type === 'range') {
      if (t.value === '' && field === 'spec') m[field] = '';
      else { const n = Number(t.value); if (!isNaN(n)) m[field] = Math.round(n); }
    } else m[field] = t.value;
    if (field === 'max_context') {
      const maxCtx = Math.max(Number(entryProfile(m).context_max || 1048576), 8192);
      if (t.dataset.range) {
        const num = $(`#ctxnum-${idx}`);
        if (num) num.value = m[field];
        const pct = ((Number(m[field]) - 8192) / Math.max(1, Math.min(maxCtx, 1048576) - 8192) * 100).toFixed(1);
        t.style.setProperty('--fill', pct + '%');
      } else {
        const range = $(`#view-models .model-config[data-idx="${idx}"] input[type="range"][data-mfield="max_context"]`);
        if (range) {
          const v = clamp(Number(m[field]), 8192, Number(range.max));
          range.value = v;
          range.style.setProperty('--fill', ((v - 8192) / Math.max(1, Number(range.max) - 8192) * 100).toFixed(1) + '%');
        }
      }
    }
    markDraftDirty();
    updateModelCardSummary(idx);
    return;
  }
  // server draft fields
  if (t.dataset.sfield) {
    const f = t.dataset.sfield;
    if (t.dataset.type === 'int') { const n = Number(t.value); S.draft.server[f] = isNaN(n) ? 0 : Math.round(n); }
    else S.draft.server[f] = t.value;
    markDraftDirty();
    return;
  }
  if (t.dataset.efield) {
    const f = t.dataset.efield; let n = Number(t.value);
    if (isNaN(n)) n = 0;
    n = Math.round(n);
    if (f === 'vram_reserve_mib' && n < 1024) n = 1024;
    if (f === 'ram_reserve_mib' && n < 0) n = 0;
    S.draft.engine[f] = n;
    if (f === 'vram_reserve_mib' && t.value !== '' && Number(t.value) < 1024) t.value = 1024;
    markDraftDirty();
    return;
  }
  // preflight form
  if (t.dataset.pffield) {
    if (!S.pfForm) return;
    const f = t.dataset.pffield;
    if (t.dataset.type === 'int') { const n = Number(t.value); if (!isNaN(n)) S.pfForm[f] = Math.round(n); }
    else S.pfForm[f] = t.value;
    if (f === 'max_context') {
      const lbl = t.closest('.field')?.querySelector('label .dim');
      if (lbl) lbl.textContent = `${fmtCtx(S.pfForm[f])} tokens`;
      $$('#view-preflight .ctx-quick button').forEach(b => b.classList.toggle('active', Number(b.dataset.ctx) === Number(S.pfForm[f])));
    }
    return;
  }
  // settings form
  if (t.dataset.setfield) {
    if (!S.settingsForm) ensureSettingsForm();
    S.settingsForm[t.dataset.setfield] = t.value;
    markSettingsDirty();
    return;
  }
});

document.addEventListener('change', (e) => {
  const t = e.target;
  if (!t || !t.dataset) return;
  // selects in models
  if (t.dataset.mfield) {
    const idx = Number(t.dataset.idx), field = t.dataset.mfield;
    const m = S.draft.models[idx]; if (!m) return;
    if (t.dataset.type === 'int') m[field] = Number(t.value);
    else m[field] = t.value;
    if (field === 'alias') { m.alias = cleanAliasClient(t.value) || m.alias; }
    markDraftDirty();
    updateModelCardSummary(idx);
    if (['vision', 'kv', 'kv_pool', 'ple_io'].includes(field)) { /* keep DOM; summary updated */ }
    return;
  }
  if (t.dataset.sfield) {
    const f = t.dataset.sfield;
    if (t.dataset.type === 'int') S.draft.server[f] = Number(t.value);
    else S.draft.server[f] = t.value;
    markDraftDirty();
    if (f === 'host' || f === 'max_loaded_models') { renderModels(); }
    return;
  }
  if (t.dataset.pffield) {
    if (!S.pfForm) return;
    const f = t.dataset.pffield;
    if (f === 'model_index') {
      S.preflightModelIdx = Number(t.value);
      initPfForm(true);
      renderPreflight();
    } else if (t.dataset.type === 'int') S.pfForm[f] = Number(t.value);
    else S.pfForm[f] = t.value;
    return;
  }
  if (t.id === 'chatModel') { const c = activeChat(); c.model = t.value; saveChatStore(); updateChatHint(); return; }
  if (t.id === 'chatEffort') { const c = activeChat(); c.effort = t.value; saveChatStore(); updateChatHint(); return; }
  if (t.dataset.action === 'install-select') {
    if (S.settingsForm) { S.settingsForm.install_dir = t.value; markSettingsDirty(); renderSettings(); }
    return;
  }
  if ('mirrorSelect' in t.dataset) {
    const val = t.value;
    if (S.settingsForm) S.settingsForm.update_mirror = val;
    api('/api/settings', { method: 'PUT', body: { settings: { update_mirror: val } } }).then(res => {
      if (res && res.app) S.boot = res;
      S.updates = null; S.updateMsg = '';
      toast('下载镜像已切换', 'ok');
      if (S.view === 'settings') renderSettings();
    }).catch(e => toast('切换镜像失败：' + (e.message || ''), 'error'));
    return;
  }
  if (t.dataset.setfield) {
    if (!S.settingsForm) ensureSettingsForm();
    S.settingsForm[t.dataset.setfield] = t.value;
    markSettingsDirty();
    return;
  }
});

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') { if (S.modal) closeModal(); else { $('#sidebar')?.classList.remove('open'); $('#sidebarMask')?.classList.remove('open'); } return; }
  if (e.key === 'Enter' && !e.shiftKey && !e.isComposing && e.target && e.target.id === 'chatInput') {
    e.preventDefault();
    if (!S.chatStreaming) sendChat(e.target.value);
  }
});
document.addEventListener('toggle', (e) => {
  // remember open state of reasoning blocks across streaming re-renders
  const d = e.target;
  if (d && d.matches && d.matches('details.reasoning')) {
    const i = d.dataset.reason;
    if (!S.openReasoning) S.openReasoning = {};
    if (i != null) S.openReasoning[i] = d.open;
  }
}, true);

function cleanAliasClient(s) {
  return String(s || '').trim().replace(/[^0-9A-Za-z\u4e00-\u9fff._-]+/g, '-').replace(/^[-._]+|[-._]+$/g, '').slice(0, 64);
}

function showExitOverlay(stoppedService) {
  const ov = document.createElement('div');
  ov.className = 'exit-overlay';
  ov.innerHTML = `<div class="eo-inner"><div class="brand-mark" style="width:56px;height:56px;border-radius:16px"><svg viewBox="0 0 40 40" fill="none"><rect width="40" height="40" rx="12" fill="url(#ebg)"/><path d="M20 7.5 30.5 13.6v12.8L20 32.5 9.5 26.4V13.6L20 7.5Z" fill="#15171c" fill-opacity=".92"/><path d="M20 7.5 30.5 13.6 20 19.7 9.5 13.6 20 7.5Z" fill="#ffd08a"/><path d="M20 19.7 30.5 13.6v12.8L20 32.5V19.7Z" fill="#ff8a3d"/><path d="M20 19.7 9.5 13.6v12.8L20 32.5V19.7Z" fill="#ff5a1f"/><defs><linearGradient id="ebg" x1="4" y1="4" x2="36" y2="36" gradientUnits="userSpaceOnUse"><stop stop-color="#ff9a4d"/><stop offset="1" stop-color="#ff5a1f"/></linearGradient></defs></svg></div><h2>Basalt Deck 已退出</h2><p>${stoppedService ? 'Basalt 服务已一并停止，显存与内存已释放。' : 'Basalt 服务仍在后台运行，下次打开 Deck 会自动重新连接。'}<br>现在可以关闭这个窗口了。</p><button class="btn btn-primary" onclick="window.close()">关闭窗口</button></div>`;
  document.body.appendChild(ov);
}

/* ============================================================================
   Init
   ============================================================================ */
async function init() {
  applyTheme();
  hydrateIcons();
  loadChatOpts();
  loadSpeedMem();
  S.chatStore = loadChatStore();
  try {
    await loadBootstrap();
    await loadStatus();
  } catch (e) {
    document.body.innerHTML = `<div class="exit-overlay"><div class="eo-inner"><h2>无法连接 Basalt Deck 后端</h2><p>${esc(e.message || '')}<br>请确认是通过 Start-BasaltDeck.cmd 启动的，然后刷新页面。</p><button class="btn btn-primary" onclick="location.reload()">重试</button></div></div>`;
    return;
  }
  S.initialized = true;
  const initial = (location.hash || '').replace('#', '') || 'dashboard';
  S.view = VIEW_META[initial] ? initial : 'dashboard';
  $$('.view').forEach(v => v.classList.toggle('active', v.id === 'view-' + S.view));
  renderChrome();
  if (S.view === 'logs') { await enterLogs(true); renderLogs(); }
  else if (S.view === 'preflight') { initPfForm(true); renderPreflight(); loadDoctor(); }
  else if (S.view === 'chat') { renderChat(); }
  else { renderCurrentView(); }
  if (S.view === 'preflight' && S.autoRunPreflight) { S.autoRunPreflight = false; runPreflight(); }
  S.prevState = serviceState();
  pollLoop();
  window.addEventListener('hashchange', () => {
    const v = (location.hash || '').replace('#', '');
    if (VIEW_META[v] && v !== S.view) setView(v);
  });
  window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => { if (S.theme === 'system') applyTheme(); });
}

if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
else init();

})();
