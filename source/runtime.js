/* Minimal runtime for the CarbonCal Reduction prototype.
   Renders the <template id="dc-template"> markup with {{ value }} bindings,
   <template data-k="if"> and <template data-k="for"> blocks, and on* event handlers. */
(function () {
  var pending = false, comp = null, lastScreen = null;
  function DCLogic(props) { this.props = props || {}; }
  DCLogic.prototype.setState = function (patch) {
    if (this._ps === undefined) this._ps = this.state;
    this.state = Object.assign({}, this.state, typeof patch === 'function' ? patch(this.state) : patch);
    if (!pending) { pending = true; Promise.resolve().then(function () { pending = false; render(); }); }
  };
  window.DCLogic = DCLogic;

  var RE_ONE = /^\{\{\s*([\w.]+)\s*\}\}$/, RE_ALL = /\{\{\s*([\w.]+)\s*\}\}/g;
  function lookup(path, ctx) {
    var ps = path.split('.');
    if (ps[0] === 'true') return true;
    if (ps[0] === 'false') return false;
    var cur;
    for (var i = ctx.length - 1; i >= 0; i--) { if (ctx[i] && ps[0] in ctx[i]) { cur = ctx[i][ps[0]]; break; } }
    for (var j = 1; j < ps.length; j++) cur = cur == null ? undefined : cur[ps[j]];
    return cur;
  }
  function val(raw, ctx) { var m = String(raw).trim().match(RE_ONE); return m ? lookup(m[1], ctx) : raw; }
  function interp(s, ctx) { return s.replace(RE_ALL, function (_, p) { var v = lookup(p, ctx); return v == null ? '' : String(v); }); }
  var BOOL = { checked: 1, disabled: 1, selected: 1, readonly: 1, required: 1, open: 1, hidden: 1 };

  function rend(n, ctx, out) {
    if (n.nodeType === 3) { out.appendChild(document.createTextNode(interp(n.textContent, ctx))); return; }
    if (n.nodeType !== 1) return;
    var t = n.tagName.toLowerCase();
    var k = t === 'template' ? n.getAttribute('data-k') : null;
    if (k === 'if') { if (val(n.getAttribute('value'), ctx)) each(n.content.childNodes, function (c) { rend(c, ctx, out); }); return; }
    if (k === 'for') {
      var list = val(n.getAttribute('list'), ctx) || [], as = n.getAttribute('as');
      list.forEach(function (it, idx) { var o = {}; o[as] = it; o[as + 'Index'] = idx; each(n.content.childNodes, function (c) { rend(c, ctx.concat([o]), out); }); });
      return;
    }
    var e = n.namespaceURI === 'http://www.w3.org/1999/xhtml' ? document.createElement(t) : document.createElementNS(n.namespaceURI, n.localName);
    var valueAttr = null;
    each(n.attributes, function (a) {
      var name = a.name, raw = a.value;
      if (/^hint-/.test(name)) return;
      if (/^on/i.test(name)) { var fn = val(raw, ctx); if (typeof fn === 'function') e.addEventListener(name.slice(2).toLowerCase(), fn); return; }
      if (BOOL[name] && RE_ONE.test(raw.trim())) { if (val(raw, ctx)) e.setAttribute(name, ''); return; }
      var v = interp(raw, ctx);
      if (name === 'value') valueAttr = v;
      e.setAttribute(name, v);
    });
    each((t === 'template' ? n.content : n).childNodes, function (c) { rend(c, ctx, e); });
    if (valueAttr !== null && (t === 'select' || t === 'input' || t === 'textarea')) e.value = valueAttr;
    out.appendChild(e);
  }
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }

  function render() {
    var app = document.getElementById('app');
    var all = app.querySelectorAll('*'), act = document.activeElement, focusIdx = -1, selS = null, selE = null, openSum = [];
    var sig = function (el) { return el.tagName + '|' + (el.getAttribute('type') || '') + '|' + (el.getAttribute('placeholder') || '') + '|' + (el.getAttribute('aria-label') || '') + '|' + (el.tagName === 'BUTTON' || el.tagName === 'SUMMARY' ? el.textContent.trim().slice(0, 60) : ''); };
    var focusSig = null, focusNth = 0;
    for (var i = 0; i < all.length; i++) { if (all[i] === act) focusIdx = i; if (all[i].tagName === 'DETAILS' && all[i].open) { var sm = all[i].querySelector('summary'); openSum.push(sm ? sm.textContent.trim() : ''); } }
    if (focusIdx >= 0) { focusSig = sig(act); for (var q = 0; q < focusIdx; q++) if (sig(all[q]) === focusSig) focusNth++; try { selS = act.selectionStart; selE = act.selectionEnd; } catch (x) {} }
    var vals = comp.renderVals();
    var frag = document.createDocumentFragment();
    each(document.getElementById('dc-template').content.childNodes, function (c) { rend(c, [vals], frag); });
    app.replaceChildren(frag);
    var now = app.querySelectorAll('*');
    if (openSum.length) each(app.querySelectorAll('details'), function (d) { var sm = d.querySelector('summary'); if (sm && openSum.indexOf(sm.textContent.trim()) >= 0) d.open = true; });
    if (focusSig !== null) {
      var target = null, seen = 0;
      for (var r = 0; r < now.length; r++) { if (sig(now[r]) === focusSig) { if (seen === focusNth) { target = now[r]; break; } seen++; } }
      if (!target && now[focusIdx] && now[focusIdx].tagName === act.tagName) target = now[focusIdx];
      if (target) { target.focus({ preventScroll: true }); if (selS !== null) { try { target.setSelectionRange(selS, selE); } catch (x) {} } }
    }
    var scr = comp.state && comp.state.screen;
    if (lastScreen !== null && scr !== lastScreen) window.scrollTo(0, 0);
    lastScreen = scr;
    /* React-style lifecycle: componentDidMount once, then componentDidUpdate(prevProps, prevState) */
    var ps = comp._ps; comp._ps = undefined;
    try {
      if (!comp._mounted) { comp._mounted = true; if (comp.componentDidMount) comp.componentDidMount(); }
      else if (comp.componentDidUpdate) comp.componentDidUpdate(comp.props, ps || comp.state);
    } catch (err) { console.error(err); }
  }

  window.DCBoot = function (C) { comp = new C({}); window.__dc = comp; render(); };
})();
