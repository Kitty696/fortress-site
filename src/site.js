/* Fortress Finances — site script. No dependencies. */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const PHONE = '0497 899 685';
  const EMAIL = 'enquiries@fortressfinances.com';
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const store = {
    get(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { sessionStorage.setItem(k, v); } catch (e) { /* storage unavailable */ } },
    del(k) { try { sessionStorage.removeItem(k); } catch (e) { /* storage unavailable */ } }
  };

  /* Condensed bar: appears once the masthead has scrolled out of view */
  const dock = $('.dock'), masthead = $('.masthead');
  if (dock && masthead && 'IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => {
      const on = !entry.isIntersecting;
      dock.classList.toggle('is-on', on);
      dock.inert = !on;
    }).observe(masthead);
  }

  /* Floating booking bar: shown after the opener, hidden over the closing call to action, enquiry form and footer */
  const bar = $('.floatbar');
  if (bar && 'IntersectionObserver' in window) {
    const blockers = new Set();
    let pastTop = false;
    const sync = () => {
      const on = pastTop && blockers.size === 0;
      bar.classList.toggle('is-on', on);
      bar.inert = !on;
    };
    const top = $('.top');
    if (top) new IntersectionObserver(([e]) => { pastTop = !e.isIntersecting; sync(); }).observe(top);
    const hide = new IntersectionObserver(entries => {
      entries.forEach(e => { if (e.isIntersecting) blockers.add(e.target); else blockers.delete(e.target); });
      sync();
    }, { rootMargin: '0px 0px -80px 0px' });
    $$('.closing, .footer, #enquiry, #calendar').forEach(el => hide.observe(el));
  }

  /* Lending menu */
  $$('.drop').forEach(drop => {
    const btn = $('button', drop);
    const set = open => { drop.classList.toggle('is-open', open); btn.setAttribute('aria-expanded', open); };
    btn.addEventListener('click', () => set(!drop.classList.contains('is-open')));
    drop.addEventListener('keydown', e => { if (e.key === 'Escape') { set(false); btn.focus(); btn.blur(); } });
    document.addEventListener('click', e => { if (!drop.contains(e.target)) set(false); });
  });

  /* Menu dialog (small screens) */
  const openDialog = id => {
    const d = document.getElementById(id);
    if (d && typeof d.showModal === 'function' && !d.open) d.showModal();
  };
  document.addEventListener('click', e => {
    const opener = e.target.closest('[data-dialog]');
    if (opener) { e.preventDefault(); openDialog(opener.dataset.dialog); return; }
    const closer = e.target.closest('[data-close]');
    if (closer) { closer.closest('dialog').close(); return; }
    if (e.target instanceof HTMLDialogElement) e.target.close();
  });

  /* Booking: "Book a consultation" opens the calendar on the page */
  const booker = $('#book');
  $$('.booker__frame').forEach(wrap => {
    const frame = $('iframe', wrap), wait = $('.booker__wait', wrap);
    frame.addEventListener('load', () => { if (frame.getAttribute('src')) wrap.classList.add('is-loaded'); });
    wrap.fail = () => { wrap.classList.add('is-blocked'); wait.textContent = 'The calendar cannot be shown on this page. Use the link below.'; };
  });
  document.addEventListener('securitypolicyviolation', e => {
    if (String(e.blockedURI).includes('calendly')) $$('.booker__frame').forEach(w => w.fail());
  });
  const startCalendar = wrap => {
    const frame = $('iframe', wrap);
    if (frame.getAttribute('src') || !frame.dataset.src) return;
    const url = new URL(frame.dataset.src);
    if (location.hostname) url.searchParams.set('embed_domain', location.hostname);
    frame.src = url.href;
  };
  document.addEventListener('click', e => {
    const link = e.target.closest('[data-book]');
    if (!link) return;
    const onPage = $('#calendar');
    if (!onPage && !(booker && typeof booker.showModal === 'function')) return;
    e.preventDefault();
    $$('dialog[open]').forEach(d => d.close());
    if (onPage) { onPage.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'start' }); return; }
    startCalendar($('.booker__frame', booker));
    booker.showModal();
  });
  window.addEventListener('message', e => {
    if (e.origin !== 'https://calendly.com' || !e.data || typeof e.data.event !== 'string') return;
    if (e.data.event === 'calendly.page_height') {
      const h = parseInt(e.data.payload && e.data.payload.height, 10), frame = $('iframe[data-autosize]');
      if (frame && h > 400) frame.style.height = h + 'px';
    }
    if (e.data.event === 'calendly.event_scheduled') {
      if (Array.isArray(window.dataLayer)) window.dataLayer.push({ event: 'consultation_booked' });
      document.dispatchEvent(new CustomEvent('ff:booked'));
    }
  });

  /* Hero: the phrases run through once, then rest on the first. They wait while the tab is hidden. */
  const rot = $('.rot');
  if (rot && !reduced) {
    const items = $$('.rot__item', rot);
    let i = 0;
    const timer = setInterval(() => {
      if (document.hidden) return;
      const prev = items[i];
      i = (i + 1) % items.length;
      prev.classList.remove('is-on'); prev.classList.add('is-off');
      items[i].classList.remove('is-off'); items[i].classList.add('is-on');
      setTimeout(() => prev.classList.remove('is-off'), 600);
      if (i === 0) clearInterval(timer);
    }, 2200);
  }

  /* Sections below the first screen rise into place once, as they are reached */
  if (!reduced && 'IntersectionObserver' in window) {
    const blocks = '.head, .card, .block, .steps li, .note, .usp > div, .values > div, .principal, .pick, .faq__list';
    let waiting = [];
    const show = el => {
      el.classList.add('is-in');
      setTimeout(() => { el.classList.remove('rv', 'is-in'); el.style.removeProperty('--rv'); }, 1500);
    };
    // Anything above the block just reached is shown too, so a fast scroll or a jump never leaves a gap
    const seen = new IntersectionObserver(entries => {
      const last = Math.max(...entries.filter(e => e.isIntersecting).map(e => waiting.indexOf(e.target)));
      if (last < 0) return;
      waiting.splice(0, last + 1).forEach(el => { seen.unobserve(el); show(el); });
    }, { rootMargin: '0px 0px -6% 0px' });
    const fold = window.innerHeight;
    $$(blocks, $('#main') || document)
      .filter(el => el.getBoundingClientRect().top > fold && !el.parentElement.closest(blocks))
      .forEach(el => {
        const row = [...el.parentElement.children].indexOf(el) % 4;
        if (el.matches('.card, .steps li, .usp > div, .values > div')) el.style.setProperty('--rv', row * 0.06 + 's');
        el.classList.add('rv');
        waiting.push(el);
        seen.observe(el);
      });
  }

  /* Calculators: a short fade on the main figure when it changes */
  $$('.result__figure').forEach(fig => {
    if (reduced || !fig.animate) return;
    new MutationObserver(() => fig.animate([{ opacity: .5 }, { opacity: 1 }], { duration: 240, easing: 'ease-out' }))
      .observe(fig, { childList: true, characterData: true, subtree: true });
  });

  /* On this page: mark the section being read */
  const toc = $$('.toc a[href^="#"]').map(a => [a, document.getElementById(a.hash.slice(1))]).filter(x => x[1]);
  if (toc.length && 'IntersectionObserver' in window) {
    const mark = new IntersectionObserver(entries => entries.forEach(e => {
      if (!e.isIntersecting) return;
      toc.forEach(([a, el]) => { if (el === e.target) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    }), { rootMargin: '-20% 0px -70% 0px' });
    toc.forEach(([, el]) => mark.observe(el));
  }

  /* Statement: words light up as the passage is scrolled through */
  const quote = $('[data-read]');
  if (quote && !reduced) {
    const words = quote.textContent.trim().split(/\s+/);
    quote.setAttribute('aria-label', words.join(' '));
    quote.innerHTML = words.map(w => `<span class="w" aria-hidden="true">${w}</span>`).join(' ');
    const spans = $$('.w', quote);
    document.documentElement.classList.add('js-read');
    let queued = false;
    const paint = () => {
      queued = false;
      const r = quote.getBoundingClientRect(), vh = window.innerHeight;
      const start = vh * 0.86, end = vh * 0.42;
      const p = Math.min(1, Math.max(0, (start - r.top) / (start - end + r.height * 0.6)));
      const lit = Math.round(p * spans.length);
      spans.forEach((s, n) => s.classList.toggle('is-lit', n < lit));
    };
    const onScroll = () => { if (!queued) { queued = true; requestAnimationFrame(paint); } };
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    paint();
  }

  /* Tabs (lending selector, calculators) */
  $$('[role="tablist"]').forEach(list => {
    const tabs = $$('[role="tab"]', list);
    const select = tab => {
      tabs.forEach(t => {
        const on = t === tab;
        t.setAttribute('aria-selected', on);
        t.tabIndex = on ? 0 : -1;
        const panel = document.getElementById(t.getAttribute('aria-controls'));
        if (panel) panel.hidden = !on;
      });
    };
    tabs.forEach((t, i) => {
      t.addEventListener('click', () => select(t));
      t.addEventListener('keydown', e => {
        if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
        const next = tabs[(i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length];
        select(next); next.focus();
      });
    });
    const wanted = location.hash && tabs.find(t => '#' + t.getAttribute('aria-controls') === location.hash);
    if (wanted) select(wanted);
  });

  /* Number helpers */
  const aud = new Intl.NumberFormat('en-AU', { style: 'currency', currency: 'AUD', maximumFractionDigits: 0 });
  const num = el => { const v = parseFloat(String(el.value).replace(/[^0-9.]/g, '')); return Number.isFinite(v) ? v : 0; };
  const grouped = el => el.addEventListener('blur', () => { const v = num(el); el.value = v ? Math.round(v).toLocaleString('en-AU') : ''; });
  const notes = {};

  /* Equity position: value x ratio - balance */
  if ($('#eq-value')) {
    const eq = { value: $('#eq-value'), balance: $('#eq-balance'), lvr: $('#eq-lvr'), usable: $('#eq-usable'), unit: $('#eq-unit'), msg: $('#eq-msg'), current: $('#eq-current'), total: $('#eq-total'), barLoan: $('#eq-bar-loan'), barUsable: $('#eq-bar-usable') };
    const calcEquity = () => {
      const value = num(eq.value), balance = num(eq.balance), ratio = Number(eq.lvr.value) / 100;
      const usable = Math.max(0, value * ratio - balance);
      const current = value ? balance / value : 0;
      eq.usable.textContent = aud.format(usable);
      eq.unit.textContent = `at ${eq.lvr.value}% of the property value`;
      eq.current.textContent = value ? (current * 100).toFixed(1) + '%' : '0%';
      eq.total.textContent = aud.format(Math.max(0, value - balance));
      const loanW = Math.min(100, current * 100);
      eq.barLoan.style.width = loanW + '%';
      eq.barUsable.style.width = (value ? Math.min(100 - loanW, usable / value * 100) : 0) + '%';
      let msg = '';
      if (!value) msg = 'Enter a property value to see a result.';
      else if (balance > value) msg = 'The loan balance is higher than the property value, so there is no equity to borrow against.';
      else if (!usable) msg = `The loan balance is at or above ${eq.lvr.value}% of the value, so no equity is available at this ratio.`;
      eq.msg.textContent = msg; eq.msg.hidden = !msg;
      notes.equity = `Equity position: property value ${aud.format(value)}, loan balance ${aud.format(balance)}, indicative usable equity ${aud.format(usable)} at ${eq.lvr.value}% of value.`;
    };
    [eq.value, eq.balance].forEach(el => { el.addEventListener('input', calcEquity); grouped(el); });
    eq.lvr.addEventListener('change', calcEquity);
    calcEquity();
  }

  /* Repayments: standard amortisation, or interest only */
  if ($('#rp-amount')) {
    const rp = { amount: $('#rp-amount'), rate: $('#rp-rate'), term: $('#rp-term'), termLabel: $('#rp-term-label'), type: $('#rp-type'), freq: $('#rp-freq'), pay: $('#rp-pay'), unit: $('#rp-unit'), msg: $('#rp-msg'), a: $('#rp-a'), aLabel: $('#rp-a-label'), b: $('#rp-b'), bLabel: $('#rp-b-label') };
    const PERIOD = { 12: 'month', 26: 'fortnight', 52: 'week' };
    const calcRepay = () => {
      const P = num(rp.amount), annual = num(rp.rate) / 100, years = num(rp.term), f = Number(rp.freq.value), io = rp.type.value === 'io';
      const n = Math.round(years * f), i = annual / f;
      let pay = 0;
      if (P && n) pay = io ? P * i : (i ? P * i / (1 - Math.pow(1 + i, -n)) : P / n);
      rp.pay.textContent = aud.format(pay);
      rp.unit.textContent = `per ${PERIOD[f]}, ${io ? 'interest only' : 'principal and interest'}`;
      rp.termLabel.textContent = io ? 'Interest-only period' : 'Loan term';
      if (io) {
        rp.aLabel.textContent = 'Interest paid over the period'; rp.a.textContent = aud.format(pay * n);
        rp.bLabel.textContent = 'Balance owing at the end'; rp.b.textContent = aud.format(P);
      } else {
        rp.aLabel.textContent = 'Total interest over the term'; rp.a.textContent = aud.format(Math.max(0, pay * n - P));
        rp.bLabel.textContent = 'Total repaid'; rp.b.textContent = aud.format(pay * n);
      }
      let msg = '';
      if (!P) msg = 'Enter a loan amount to see a result.';
      else if (!n) msg = 'Enter a term in years to see a result.';
      else if (years > 40) msg = 'Most lenders offer terms of up to 30 years.';
      rp.msg.textContent = msg; rp.msg.hidden = !msg;
      notes.repay = `Repayments: loan amount ${aud.format(P)}, assumed rate ${num(rp.rate).toFixed(2)}% p.a., ${years} years, ${io ? 'interest only' : 'principal and interest'}, indicative repayment ${aud.format(pay)} per ${PERIOD[f]}.`;
    };
    [rp.amount, rp.rate, rp.term].forEach(el => el.addEventListener('input', calcRepay));
    grouped(rp.amount);
    rp.freq.addEventListener('change', calcRepay);
    rp.type.addEventListener('change', () => {
      const years = num(rp.term);
      if (rp.type.value === 'io' && years > 10) rp.term.value = '5';
      if (rp.type.value === 'pi' && years <= 10) rp.term.value = '30';
      calcRepay();
    });
    calcRepay();
  }

  /* Carry a lending type or calculator figures to the enquiry form on the contact page */
  $$('[data-enquiry]').forEach(a => a.addEventListener('click', () => store.set('ff-type', a.dataset.enquiry)));
  $$('[data-figures]').forEach(a => a.addEventListener('click', () => { const n = notes[a.dataset.figures]; if (n) store.set('ff-note', n); }));

  /* Enquiry form */
  const form = $('#enquiry');
  if (form) {
    const status = $('#f-status'), submit = $('#f-submit');
    const type = store.get('ff-type'), note = store.get('ff-note');
    if (type) { const sel = $('#f-type'); if ([...sel.options].some(o => o.value === type || o.text === type)) sel.value = type; store.del('ff-type'); }
    if (note) { $('#f-message').value = note; store.del('ff-note'); }
    const setStatus = (state, text) => { status.dataset.state = state; status.textContent = text; };
    form.addEventListener('submit', async e => {
      e.preventDefault();
      let firstBad = null;
      $$('[required]', form).forEach(el => {
        const bad = el.type === 'checkbox' ? !el.checked : !el.value.trim() || (el.type === 'email' && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(el.value.trim()));
        el.setAttribute('aria-invalid', bad);
        if (bad && !firstBad) firstBad = el;
      });
      if (firstBad) {
        setStatus('error', firstBad.type === 'checkbox' ? 'Tick the box to agree to be contacted.' : firstBad.type === 'email' ? 'Enter a valid email address.' : 'Complete your name, phone and email.');
        firstBad.focus();
        return;
      }
      const data = Object.fromEntries(new FormData(form).entries());
      if (data.botcheck) return;
      if (data.lending_type) data.subject = 'Website enquiry: ' + data.lending_type;
      submit.disabled = true; submit.firstChild.textContent = 'Sending';
      setStatus('', '');
      try {
        const res = await fetch(form.action, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(data) });
        const out = await res.json();
        if (!res.ok || !out.success) throw new Error('not accepted');
        form.reset();
        setStatus('ok', 'Enquiry sent. We reply within one business day.');
      } catch (err) {
        setStatus('error', `The enquiry could not be sent from this page. Email ${EMAIL} or call ${PHONE}.`);
      } finally {
        submit.disabled = false; submit.firstChild.textContent = 'Send enquiry';
      }
    });
    form.addEventListener('input', e => { if (e.target.getAttribute('aria-invalid') === 'true') e.target.setAttribute('aria-invalid', 'false'); });
  }
})();
