// A probe for one WebKit failure, kept on its own branch and never merged.
// It adds an init script to every browser context that wraps
// window.ResizeObserver. Each callback records its entries, the depth of each
// target, and every observed element of any observer in the document whose
// content box changed between the start and the end of that callback. A change
// to a target no deeper than the shallowest entry of the callback is one the
// ResizeObserver loop cannot deliver in the same frame. A window error whose
// message names ResizeObserver and every Playwright page error are recorded too.
// Lines go to the file named by ATLAS_RO_TRACE as JSON, one per line.
import {appendFileSync} from 'node:fs';
import * as pw from 'playwright';

const out = process.env.ATLAS_RO_TRACE;
const write = row => { if (out) appendFileSync(out, JSON.stringify({run: process.env.ATLAS_PROBE_RUN || '', ...row}) + '\n'); };
const instrument = () => {
  if (window.__roTrace) return;
  window.__roTrace = true;
  const Native = window.ResizeObserver;
  if (!Native) return;
  const observed = new Set(), delivered = new Map(), recent = [];
  let counter = 0;
  const depthOf = el => {let d = 0; for (let n = el; n.parentNode; n = n.parentNode) d++; return d;};
  const label = el => (el.tagName || '?').toLowerCase() + (el.id ? '#' + el.id : '')
    + (el.classList && el.classList.length ? '.' + [...el.classList].slice(0, 3).join('.') : '');
  const content = el => {
    if (!el.isConnected) return ['detached', 'detached'];
    const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    const px = name => parseFloat(s[name]) || 0;
    const w = r.width - px('paddingLeft') - px('paddingRight') - px('borderLeftWidth') - px('borderRightWidth');
    const h = r.height - px('paddingTop') - px('paddingBottom') - px('borderTopWidth') - px('borderBottomWidth');
    return [Math.round(w * 1000) / 1000, Math.round(h * 1000) / 1000];
  };
  const context = () => {
    const html = document.documentElement, panel = document.querySelector('.browse-panel');
    return {client: html.clientWidth, scrollH: html.scrollHeight,
      panel: panel ? [panel.clientWidth, panel.scrollHeight, panel.clientHeight] : null};
  };
  const send = (kind, data) => console.log('RO_TRACE ' + JSON.stringify({kind, page: location.pathname,
    t: Math.round(performance.now()), ...data}));
  window.ResizeObserver = class extends Native {
    constructor(callback) {
      const id = ++counter;
      const site = (new Error().stack || '').split('\n').slice(1, 4).map(s => s.trim().replace(/^at /, '')
        .replace(/https?:\/\/[^/]+\//, '')).join(' < ');
      super((entries, observer) => {
        const targets = [...observed];
        const before = targets.map(content), contextBefore = context();
        const minDepth = Math.min(...entries.map(e => depthOf(e.target)));
        for (const e of entries) delivered.set(e.target, [Math.round(e.contentRect.width * 1000) / 1000, Math.round(e.contentRect.height * 1000) / 1000]);
        recent.push({observer: id, t: Math.round(performance.now()), entries: entries.map(e => [label(e.target), depthOf(e.target), ...delivered.get(e.target)])});
        if (recent.length > 8) recent.shift();
        try {return callback.call(observer, entries, observer);}
        finally {
          const after = targets.map(content);
          const changed = [];
          targets.forEach((el, i) => {
            if (before[i][0] !== after[i][0] || before[i][1] !== after[i][1]) {
              const depth = el.isConnected ? depthOf(el) : 0;
              changed.push({target: label(el), depth, before: before[i], after: after[i], undeliverable: depth <= minDepth});
            }
          });
          send('callback', {observer: id, site, minDepth,
            entries: entries.map(e => [label(e.target), depthOf(e.target),
              Math.round(e.contentRect.width * 1000) / 1000, Math.round(e.contentRect.height * 1000) / 1000]),
            changed, before: contextBefore, after: context()});
        }
      });
      send('construct', {observer: id, site});
    }
    observe(el, options) {observed.add(el); send('observe', {target: label(el), depth: depthOf(el)}); return super.observe(el, options);}
  };
  addEventListener('error', event => {
    if (!/ResizeObserver/.test(event.message)) return;
    // The loop reports this after its last pass, so an observed element whose
    // box no longer equals its last delivered size is the one left undelivered.
    const undelivered = [...observed].map(el => ({target: label(el), connected: el.isConnected,
      depth: el.isConnected ? depthOf(el) : 0, delivered: delivered.get(el) || null, now: content(el)}))
      .filter(row => !row.delivered || row.delivered[0] !== row.now[0] || row.delivered[1] !== row.now[1]);
    send('loop_error', {message: event.message, context: context(), undelivered, recent: [...recent],
      ready: document.body?.dataset.ready ?? null, readyState: document.readyState, url: location.href.slice(0, 200)});
  }, true);
};
for (const type of [pw.chromium, pw.webkit, pw.firefox]) {
  const launch = type.launch.bind(type);
  type.launch = async (...args) => {
    const browser = await launch(...args);
    const newContext = browser.newContext.bind(browser);
    browser.newContext = async (options = {}) => {
      const context = await newContext(options);
      if (options.javaScriptEnabled === false) return context;
      await context.addInitScript(instrument);
      context.on('console', message => {
        const text = message.text();
        if (text.startsWith('RO_TRACE ')) write(JSON.parse(text.slice(9)));
      });
      context.on('page', page => page.on('pageerror', error => write({kind: 'pageerror', url: page.url(), message: error.message})));
      return context;
    };
    return browser;
  };
}
