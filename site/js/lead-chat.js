// A guided chat: common questions as buttons, a few questions about what the visitor needs, then their contact details.
// Every answer is fixed wording from the site's own setup file. There is no AI, so it can't make anything up.
// Usage: LeadChat({...}) with the words, colours and how to send an enquiry. See the setup file next to this one.
// Contact details are never kept on the device. The chat itself is kept for this visit only.
(function () {
  'use strict';
  var d = document;

  window.LeadChat = function (C) {
    if (window.top !== window || !d.body.attachShadow || !window.Promise) return null;
    var KEY = 'leadChat', steps = C.steps || [], small = window.matchMedia('(max-width: 40rem)');
    var state = fresh(false);
    try { var kept = JSON.parse(sessionStorage.getItem(KEY)); if (kept && kept.v === 1 && Array.isArray(kept.log)) state = kept; } catch (e) {}
    function fresh(open) { return { v: 1, log: [], picks: {}, trail: [], at: 'menu', open: open, asked: [], note: '' }; }
    function save() { try { sessionStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} }

    function el(tag, cls, text) { var n = d.createElement(tag); if (cls) n.className = cls; if (text) n.textContent = text; return n; }
    function button(cls, text, go) { var b = el('button', cls, text); b.type = 'button'; if (go) b.addEventListener('click', go); return b; }
    function link(l) {
      var a = el('a', '', l.t); a.href = l.href;
      if (/^https?:/.test(l.href) && a.host !== location.host) { a.target = '_blank'; a.rel = 'noopener'; a.appendChild(el('span', 'sr', ' (opens in a new tab)')); }
      else if (!/^(tel|mailto):/.test(l.href)) a.addEventListener('click', function () { if (small.matches) toggle(false); });
      return a;
    }

    // ---------- the frame ----------
    var host = el('div', 'lead-chat ph-no-capture'), root = host.attachShadow({ mode: 'open' });
    var css = el('style'); css.textContent = CSS; root.appendChild(css);
    var box = el('div', 'box ph-no-capture'); root.appendChild(box);
    Object.keys(C.colours || {}).forEach(function (k) { box.style.setProperty('--' + k, C.colours[k]); });
    var open = button('open', C.button || 'Chat with us', function () { toggle(true, true); });
    open.setAttribute('aria-expanded', 'false'); open.setAttribute('aria-controls', 'panel');
    var panel = el('div', 'panel'); panel.id = 'panel'; panel.hidden = true;
    panel.setAttribute('role', 'dialog'); panel.setAttribute('aria-label', 'Chat with ' + C.name);
    var top = el('div', 'top'), title = el('p', '', C.name), shut = button('x', '\u00d7', function () { toggle(false, true); });
    title.appendChild(el('small', '', 'Automated assistant, not a person')); shut.setAttribute('aria-label', 'Close chat');
    top.appendChild(title); top.appendChild(shut);
    var scroll = el('div', 'scroll'), log = el('div', 'log'), now = el('div', 'now');
    log.setAttribute('role', 'log'); log.setAttribute('aria-live', 'polite'); now.setAttribute('role', 'group'); now.tabIndex = -1;
    scroll.appendChild(log); scroll.appendChild(now);
    var say = el('form', 'say'), input = el('input'), go = el('button', 'go', 'Send');
    input.maxLength = 300; input.autocomplete = 'off'; input.enterKeyHint = 'send'; input.setAttribute('aria-label', 'Type a question'); input.placeholder = 'Or type a question'; go.type = 'submit';
    say.appendChild(input); say.appendChild(go);
    var foot = el('div', 'foot'); (C.foot || []).forEach(function (l) { foot.appendChild(link(l)); });
    foot.appendChild(button('plain', 'Start again', function () { state = fresh(true); save(); log.textContent = ''; begin(); now.focus(); }));
    [top, scroll, say, foot].forEach(function (n) { panel.appendChild(n); });
    box.appendChild(panel); box.appendChild(open); d.body.appendChild(host);

    // ---------- the conversation ----------
    function draw(m) { var p = el('div', 'm ' + m.w); m.t.split('\n').forEach(function (x) { p.appendChild(el('p', '', x)); }); if (m.l) { var ul = el('div', 'links'); m.l.forEach(function (l) { ul.appendChild(link(l)); }); p.appendChild(ul); } log.appendChild(p); return p; }
    function add(w, t, l) { var m = { w: w, t: t }; if (l && l.length) m.l = l; state.log.push(m); save(); return draw(m); }
    function show(node) { scroll.scrollTop = node ? Math.max(0, node.offsetTop - 12) : scroll.scrollHeight; }
    function stepFor(key) { return steps.filter(function (s) { return s.key === key; })[0]; }
    function next(after) {
      var from = after ? steps.indexOf(stepFor(after)) + 1 : 0;
      for (var i = from; i < steps.length; i++) if (!state.picks[steps[i].key] && (!steps[i].when || steps[i].when(state.picks))) return steps[i].key;
      return 'details';
    }
    // Shows what the visitor can do next. `lead` is the bubble to scroll to, so a long answer starts at its first line.
    function set(at, lead, still) {
      if (['menu', 'details', 'done'].indexOf(at) < 0 && !stepFor(at)) at = 'menu';
      state.at = at; save(); now.textContent = ''; now.setAttribute('aria-label', 'Your options');
      if (at === 'menu') menu(); else if (at === 'details') details(); else if (at === 'done') done(); else question(stepFor(at));
      show(lead); if (!still) now.focus({ preventScroll: true });
    }
    function pills(list, cls) { var w = el('div', 'pills ' + (cls || '')); list.forEach(function (b) { w.appendChild(b); }); now.appendChild(w); return w; }
    function topicButton(t) { return button('', t.q, function () { answer(t); }); }
    function menu() {
      var left = (C.topics || []).filter(function (t) { return state.asked.indexOf(t.q) < 0; });
      if (steps.length) pills([button('main', state.trail.length ? 'Carry on with my enquiry' : C.start, function () { begun(); })]);
      if (left.length) { now.appendChild(el('p', 'hint', C.hint || (state.asked.length ? 'Other common questions' : 'Common questions'))); pills(left.map(topicButton)); }
    }
    function begun(picks) {
      if (!state.trail.length) add('u', C.start);
      Object.keys(picks || {}).forEach(function (k) { if (!state.picks[k]) { state.picks[k] = picks[k]; } });
      ask(next());
    }
    function ask(key) {
      if (key === 'details') return set(key, add('a', C.detailsAsk));
      var s = stepFor(key); set(key, add('a', typeof s.ask === 'function' ? s.ask(state.picks) : s.ask));
    }
    function answer(t, quiet) {
      if (!quiet) add('u', t.q);
      if (state.asked.indexOf(t.q) < 0) state.asked.push(t.q);
      var p = add('a', t.a, t.links);
      // Mid-enquiry, the answer comes first and then the same question again.
      if (state.at !== 'menu' && state.at !== 'done') return set(state.at, p);
      if (t.picks) Object.keys(t.picks).forEach(function (k) { state.picks[k] = t.picks[k]; });
      set('menu', p);
    }
    function question(s) {
      var opts = typeof s.options === 'function' ? s.options(state.picks) : s.options || [];
      function choose(text, o) {
        state.trail.push(s.key); state.picks[s.key] = text; add('u', text);
        if (o && o.tip) add('a', o.tip, o.links);
        if (o && o.stop) { state.trail.pop(); delete state.picks[s.key]; return set('menu'); }
        ask(next(s.key));
      }
      if (opts.length) pills(opts.map(function (o) { var x = typeof o === 'string' ? { t: o } : o; return button('', x.t, function () { choose(x.t, x); }); }));
      if (s.type) {
        var f = el('form', 'one'), i = el('input'), b = el('button', 'go', 'Next'); b.type = 'submit'; i.maxLength = s.max || 120; i.placeholder = s.type; i.setAttribute('aria-label', s.type);
        f.appendChild(i); f.appendChild(b); now.appendChild(f);
        f.addEventListener('submit', function (e) { e.preventDefault(); var v = i.value.replace(/\s+/g, ' ').trim(); if (v) choose(v); else i.focus(); });
      }
      now.appendChild(tools(s.skip && function () { state.trail.push(s.key); state.picks[s.key] = '-'; add('u', s.skip); ask(next(s.key)); }, s.skip));
    }
    function tools(skip, words) {
      var t = el('div', 'tools');
      if (state.trail.length) t.appendChild(button('plain', 'Back', function () { var k = state.trail.pop(); delete state.picks[k]; add('u', 'Go back'); ask(k); }));
      if (skip) t.appendChild(button('plain', words, skip));
      t.appendChild(button('plain', 'Ask a question first', function () { set('menu'); }));
      return t;
    }
    function told() { return steps.filter(function (s) { return state.picks[s.key] && state.picks[s.key] !== '-'; }).map(function (s) { return { key: s.key, label: s.label, value: state.picks[s.key] }; }); }

    var typed = {}; // Name, phone and email stay in memory only.
    function details() {
      var f = el('form', 'form'), F = {}; f.noValidate = true;
      var got = told();
      if (got.length) { var dl = el('dl'); got.forEach(function (g) { dl.appendChild(el('dt', '', g.label)); dl.appendChild(el('dd', '', g.value)); }); f.appendChild(dl); }
      [['name', 'Your name', 'text', 'name', 120], ['phone', 'Phone', 'tel', 'tel', 40], ['email', C.needEmail ? 'Email' : 'Email (optional if you gave a phone number)', 'email', 'email', 200], ['note', C.noteLabel || 'Anything else? (optional)', 'area', 'off', 1500]].forEach(function (x) {
        var l = el('label', '', x[1]), i = el(x[2] === 'area' ? 'textarea' : 'input'); if (x[2] !== 'area') i.type = x[2];
        i.name = x[0]; i.autocomplete = x[3]; i.maxLength = x[4]; i.value = typed[x[0]] || (x[0] === 'note' ? state.note : '') || '';
        i.addEventListener('input', function () { typed[x[0]] = i.value; i.removeAttribute('aria-invalid'); });
        l.appendChild(i); f.appendChild(l); F[x[0]] = i;
      });
      // A box people never see. Only robots fill it in.
      var trap = el('label', 'hp', 'Leave this empty'), hp = el('input'); hp.name = 'leave_empty'; hp.tabIndex = -1; hp.autocomplete = 'off'; trap.setAttribute('aria-hidden', 'true'); trap.appendChild(hp); f.appendChild(trap);
      var ok = null;
      if (C.consent) { var c = el('label', 'tick'); ok = el('input'); ok.type = 'checkbox'; c.appendChild(ok); c.appendChild(el('span', '', C.consent)); f.appendChild(c); }
      var err = el('p', 'err'); err.id = 'err'; err.setAttribute('role', 'alert'); err.hidden = true;
      var send = el('button', 'go', C.sendLabel || 'Send my enquiry'); send.type = 'submit';
      var fine = el('p', 'fine', C.notice + ' '); fine.appendChild(link({ t: 'Privacy policy', href: C.privacy }));
      [err, send, fine].forEach(function (n) { f.appendChild(n); });
      f.addEventListener('submit', function (e) {
        e.preventDefault();
        function stop(text, i, l) { err.textContent = text; (l || []).forEach(function (x) { err.appendChild(d.createTextNode(' ')); err.appendChild(link(x)); }); err.hidden = false; if (i) { i.setAttribute('aria-invalid', 'true'); i.setAttribute('aria-describedby', 'err'); i.focus(); } else err.scrollIntoView({ block: 'nearest' }); }
        var v = {}; Object.keys(F).forEach(function (k) { v[k] = F[k].value.trim(); });
        var digits = v.phone.replace(/\D/g, '');
        if (!v.name) return stop('Please add your name.', F.name);
        if (v.phone && digits.length < 8) return stop('That phone number looks too short.', F.phone);
        if (C.needEmail && !v.phone) return stop('Please add your phone number.', F.phone);
        if (v.email && !/^[^\s@,;<>]+@[^\s@,;<>]+\.[^\s@,;<>]+$/.test(v.email)) return stop('That email does not look right.', F.email);
        if (C.needEmail && !v.email) return stop('Please add your email.', F.email);
        if (!v.phone && !v.email) return stop('Please add a phone number or an email.', F.phone);
        if (ok && !ok.checked) return stop('Please tick the box so we can contact you.', ok);
        err.hidden = true; send.disabled = true; send.textContent = 'Sending';
        var lines = told().map(function (g) { return g.label + ': ' + g.value; }); if (v.note) lines.push('In their words: ' + v.note);
        var out = { name: v.name, phone: v.phone, email: v.email, note: v.note, picks: Object.assign({}, state.picks), summary: lines.join('\n'), page: location.origin + location.pathname };
        var late = new Promise(function (_, no) { setTimeout(function () { no(new Error('timeout')); }, 20000); });
        (hp.value ? Promise.resolve() : Promise.race([Promise.resolve().then(function () { return C.deliver(out); }), late])).then(function () {
          typed = {}; state.picks = {}; state.trail = []; state.note = '';
          set('done', add('a', C.thanks, C.thanksLinks));
        }).catch(function () {
          send.disabled = false; send.textContent = C.sendLabel || 'Send my enquiry';
          stop('That did not go through. Your answers are still here, so you can try again or contact us directly:', null, [{ t: 'Call ' + C.phone, href: 'tel:' + C.phone.replace(/\s/g, '') },
            { t: 'Send it by email', href: 'mailto:' + C.email + '?subject=' + encodeURIComponent('Website enquiry') + '&body=' + encodeURIComponent('Name: ' + v.name + '\nPhone: ' + v.phone + '\n' + out.summary) }]);
        });
      });
      now.appendChild(f); now.appendChild(tools());
    }
    function done() { var left = (C.topics || []).filter(function (t) { return state.asked.indexOf(t.q) < 0; }); if (left.length) { now.appendChild(el('p', 'hint', 'Anything else you would like to know?')); pills(left.map(topicButton)); } }

    // ---------- typed questions: matched to the set answers by their key words ----------
    say.addEventListener('submit', function (e) {
      e.preventDefault(); var q = input.value.replace(/\s+/g, ' ').trim(); if (q.length < 2) return input.focus(); input.value = '';
      var hits = (C.topics || []).concat(C.hidden || []).map(function (t) { var n = (q.toLowerCase().match(new RegExp(t.k, 'g')) || []).length; return { t: t, n: t.first && n ? 99 : n }; }).filter(function (h) { return h.n; }).sort(function (a, b) { return b.n - a.n; });
      add('u', q);
      if (hits.length && (hits.length === 1 || hits[0].n > hits[1].n)) return answer(hits[0].t, true);
      function unsure() { if (steps.length) state.note = (state.note ? state.note + '\n' : '') + q; add('a', C.unsure); set(state.at === 'done' ? 'menu' : state.at); }
      if (!hits.length) return unsure();
      var p = add('a', 'I have set answers that may cover that. Which is closest?'); now.textContent = '';
      pills(hits.slice(0, 3).map(function (h) { return topicButton(h.t); }).concat(button('', 'None of these', function () { add('u', 'None of these'); unsure(); }))); show(p); now.focus({ preventScroll: true });
    });

    // ---------- opening, closing and staying clear of other bars ----------
    var view = window.visualViewport;
    function fit() { if (view) { box.style.setProperty('--vh', view.height + 'px'); panel.style.bottom = small.matches ? Math.max(0, window.innerHeight - view.height - view.offsetTop) + 'px' : ''; } }
    function clear() {
      var up = 0, w = window.innerWidth;
      (C.avoid || []).forEach(function (s) { var n = d.querySelector(s); if (!n || getComputedStyle(n).visibility === 'hidden') return; var r = n.getBoundingClientRect(); if (r.height && r.bottom > window.innerHeight - 90 && r.right > w - open.offsetWidth - 32) up = Math.max(up, window.innerHeight - r.top); });
      box.style.setProperty('--up', Math.max(0, up) + 'px');
    }
    var wait; function soon() { clearTimeout(wait); wait = setTimeout(clear, 120); }
    function toggle(on, focus) {
      state.open = on; save(); panel.hidden = !on; open.hidden = on; box.classList.toggle('on', on); open.setAttribute('aria-expanded', String(on));
      d.documentElement.style.overflow = on && small.matches ? 'hidden' : '';
      if (on) { fit(); show(state.log.length > 1 ? log.lastChild : log.firstChild); } else soon();
      if (focus) (on ? shut : open).focus();
    }
    panel.addEventListener('keydown', function (e) { if (e.key === 'Escape') { e.stopPropagation(); toggle(false, true); } });
    function begin() { state.log.forEach(draw); if (!state.log.length) add('a', C.hello); set(state.at, log.firstChild, true); }
    begin();
    var on = [[window, 'scroll'], [window, 'resize'], [d, 'click'], [d, 'transitionend']];
    on.forEach(function (x) { x[0].addEventListener(x[1], soon, { passive: true }); });
    if (view) { view.addEventListener('resize', fit); view.addEventListener('scroll', fit); }
    clear(); setTimeout(clear, 1500);
    if (/[?&]chat=1\b/.test(location.search) || (state.open && !small.matches)) toggle(true);
    return { remove: function () { d.documentElement.style.overflow = ''; host.remove(); on.forEach(function (x) { x[0].removeEventListener(x[1], soon); }); if (view) { view.removeEventListener('resize', fit); view.removeEventListener('scroll', fit); } }, box: box };
  };

  var CSS = [
    ':host{all:initial}*{box-sizing:border-box}[hidden]{display:none!important}',
    '.box{--ink:#111;--paper:#fff;--tint:#f2f2f2;--main:#111;--on:#fff;--focus:#2255dd;--r:12px;--font:system-ui,sans-serif;--up:0px;--line:color-mix(in srgb,var(--ink) 48%,transparent);--soft:color-mix(in srgb,var(--ink) 14%,transparent);--mute:color-mix(in srgb,var(--ink) 76%,var(--paper));position:fixed;right:max(1rem,env(safe-area-inset-right));bottom:calc(1rem + env(safe-area-inset-bottom,0px) + var(--up));z-index:54;font:400 1rem/1.5 var(--font);color:var(--ink);transition:bottom .2s}',
    '.box.on{z-index:9998}button,input,textarea{font:inherit;color:inherit;margin:0}button{cursor:pointer}a{color:inherit;text-underline-offset:.2em}p{margin:0}',
    ':focus-visible{outline:3px solid var(--focus);outline-offset:2px}.now:focus-visible{outline:0}',
    '.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}',
    '.open{min-height:3rem;padding:.7rem 1.15rem;border:1px solid color-mix(in srgb,var(--on) 45%,transparent);border-radius:var(--r);background:var(--main);color:var(--on);font-weight:600;box-shadow:0 6px 24px rgba(0,0,0,.25)}',
    '.panel{display:flex;flex-direction:column;width:min(25rem,calc(100vw - 2rem));height:min(39rem,calc(100vh - 2rem));background:var(--paper);border:1px solid var(--line);border-radius:var(--r);overflow:hidden;box-shadow:0 16px 48px rgba(0,0,0,.28)}',
    '.box.on{bottom:calc(1rem + env(safe-area-inset-bottom,0px))}',
    '.top{display:flex;align-items:center;gap:.75rem;padding:.75rem .6rem .75rem 1rem;background:var(--main);color:var(--on)}.top p{margin-right:auto;font-weight:600;line-height:1.3}.top small{display:block;font-size:.875rem;font-weight:400}',
    '.x{width:3rem;height:3rem;border:0;background:none;border-radius:8px;font-size:1.6rem;line-height:1}.top :focus-visible{outline-color:var(--on)}',
    '.scroll{position:relative;flex:1;min-height:0;overflow-y:auto;overscroll-behavior:contain;padding:1rem}.log{display:flex;flex-direction:column;gap:.6rem}',
    '.m{max-width:90%;border:1px solid var(--edge,transparent);padding:.65rem .85rem;border-radius:var(--r);overflow-wrap:anywhere}.m p+p{margin-top:.5rem}.a{align-self:flex-start;background:var(--tint)}.u{align-self:flex-end;background:var(--main);color:var(--on)}',
    '.links{display:flex;flex-wrap:wrap;gap:.1rem 1rem;margin-top:.35rem}.links a{display:inline-flex;align-items:center;min-height:2.5rem;font-weight:600}',
    '.now{margin-top:.9rem}.hint{margin:.9rem 0 .5rem;font-size:.9375rem;color:var(--mute)}.pills{display:flex;flex-direction:column;align-items:flex-start;gap:.5rem}',
    '.pills button{min-height:3rem;padding:.55rem .95rem;border:1.5px solid var(--line);border-radius:var(--r);background:var(--paper);text-align:left}.pills button:hover{border-color:var(--ink);background:var(--tint)}',
    '.pills .main,.pills .main:hover{background:var(--main);border-color:var(--main);color:var(--on);font-weight:600}',
    '.tools{display:flex;flex-wrap:wrap;gap:0 1.1rem;margin-top:.5rem}.plain{min-height:2.75rem;padding:0;border:0;background:none;text-decoration:underline;text-underline-offset:.2em}',
    'input:not([type=checkbox]),textarea{width:100%;min-width:0;min-height:3rem;padding:.6rem .75rem;border:1.5px solid var(--line);border-radius:8px;background:var(--paper);color:var(--ink);font-size:max(1rem,16px)}textarea{min-height:4.6rem;resize:vertical;display:block}::placeholder{color:var(--mute);opacity:1}[aria-invalid]{border-color:#b00020!important}',
    '.one,.say{display:flex;gap:.5rem}.one{margin-top:.6rem}.say{padding:.7rem .8rem .3rem;border-top:1px solid var(--soft)}',
    '.go{min-height:3rem;padding:.55rem 1.1rem;border:0;border-radius:8px;background:var(--main);color:var(--on);font-weight:600}.go:disabled{opacity:.6}',
    '.form{display:grid;gap:.75rem}.form label:not(.tick){display:grid;gap:.25rem;font-weight:500}.form .hp{position:absolute;left:-999em}',
    'dl{display:grid;grid-template-columns:auto 1fr;gap:.2rem .9rem;margin:0;padding:.7rem .85rem;border:1px solid var(--soft);border-radius:8px;font-size:.9375rem}dt{color:var(--mute)}dd{margin:0;overflow-wrap:anywhere}',
    '.tick{display:grid;grid-template-columns:1.5rem 1fr;gap:.6rem;align-items:start}.tick input{width:1.4rem;height:1.4rem;margin:.05rem 0 0;accent-color:var(--main)}',
    '.err{color:#b00020;font-weight:500}.err a{display:inline-block;padding:.35rem .5rem .35rem 0}.fine{font-size:.875rem;color:var(--mute)}',
    '.foot{display:flex;flex-wrap:wrap;align-items:center;gap:0 1.1rem;padding:0 1rem .4rem;font-size:.9375rem}.foot a{display:inline-flex;align-items:center;min-height:2.75rem}.foot .plain{margin-left:auto}',
    '@media (max-width:40rem){.box.on{inset:0}.box.on .panel{position:absolute;inset:auto 0 0 0;width:100%;height:var(--vh,100%);max-height:100%;border:0;border-radius:0}}',
    '@media (prefers-reduced-motion:reduce){.box{transition:none}}@media print{.box{display:none}}'
  ].join('\n');
})();
