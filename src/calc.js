/* Fortress Finances calculators.
   What each calculator asks and shows is set in calcs.py; this file does the arithmetic.
   The figures in the first section change over time. Review them each July. */
(() => {
  'use strict';

  /* ---- Figures to review ------------------------------------------------------------- */

  // Resident income tax 2026-27: [income over, tax on that amount, rate on the excess]
  // Source: ato.gov.au/tax-rates-and-codes/tax-rates-australian-residents
  const TAX = [[190000, 51370, 0.45], [135000, 31020, 0.37], [45000, 4020, 0.30], [18200, 0, 0.15]];
  const MEDICARE = 0.02;
  // Percentage points added to the rate when testing repayments. APRA confirmed 3 in November 2026.
  const BUFFER = 3;
  const RENT_COUNTED = 0.8;   // share of rental income counted
  const CARD_RATE = 0.038;    // monthly commitment for each dollar of credit card limit
  const HIGH_DTI = 6;         // loan as a multiple of income at which APRA limits bank lending

  // Transfer duty on a residential purchase, checked December 2026.
  // Rows: [value over, duty on that amount, rate for each $100 (or part) of the excess]
  const DUTY = {
    // revenue.nsw.gov.au, agreements from 1 July 2026 to 30 June 2027; first row is premium property duty
    NSW: { name: 'New South Wales', min: 20, rows: [[3870000, 194137, 7], [1290000, 52237, 5.5], [387000, 11602, 4.5], [103000, 1662, 3.5], [38000, 525, 1.75], [18000, 225, 1.5], [0, 0, 1.25]] },
    // qro.qld.gov.au: general rates, and the home concession rates
    QLD: { name: 'Queensland', rows: [[1000000, 38025, 5.75], [540000, 17325, 4.5], [75000, 1050, 3.5], [5000, 0, 1.5], [0, 0, 0]],
           home: [[1000000, 30850, 5.75], [540000, 10150, 4.5], [350000, 3500, 3.5], [0, 0, 1]] },
    // wa.gov.au, general rate
    WA: { name: 'Western Australia', rows: [[725000, 28453, 5.15], [360000, 11115, 4.75], [150000, 3135, 3.8], [120000, 2280, 2.85], [0, 0, 1.9]] },
    // revenuesa.sa.gov.au
    SA: { name: 'South Australia', rows: [[500000, 21330, 5.5], [300000, 11330, 5], [250000, 8955, 4.75], [200000, 6830, 4.25], [100000, 2830, 4], [50000, 1080, 3.5], [30000, 480, 3], [12000, 120, 2], [0, 0, 1]] },
    // sro.tas.gov.au, rates from 21 October 2013
    TAS: { name: 'Tasmania', min: 50, rows: [[725000, 27810, 4.5], [375000, 12935, 4.25], [200000, 5935, 4], [75000, 1560, 3.5], [25000, 435, 2.25], [3000, 50, 1.75], [0, 50, 0]] },
    VIC: { name: 'Victoria' }, NT: { name: 'Northern Territory' }, ACT: { name: 'Australian Capital Territory' }
  };
  // sro.vic.gov.au: percentages of the value, with a lower rate for a home up to $550,000
  const dutyVIC = (v, home) => {
    if (home && v <= 550000 && v > 130000) return v > 440000 ? 18370 + 0.06 * (v - 440000) : 2870 + 0.05 * (v - 130000);
    if (v > 2000000) return 110000 + 0.065 * (v - 2000000);
    if (v > 960000) return 0.055 * v;
    if (v > 130000) return 2870 + 0.06 * (v - 130000);
    if (v > 25000) return 350 + 0.024 * (v - 25000);
    return 0.014 * v;
  };
  // treasury.nt.gov.au: a formula up to $525,000, then a flat percentage of the whole value
  const dutyNT = v => {
    const V = v / 1000;
    if (v <= 525000) return 0.06571441 * V * V + 15 * V;
    return v * (v <= 3000000 ? 0.0495 : v <= 5000000 ? 0.0575 : 0.0595);
  };
  // Typical progress payments on a building contract, as shares of the contract price
  const STAGES = [0.05, 0.15, 0.20, 0.25, 0.20, 0.15];

  /* ---- Arithmetic ---------------------------------------------------------------------- */

  const duty = (state, value, home) => {
    if (!(value > 0) || state === 'ACT') return null;
    if (state === 'VIC') return Math.round(dutyVIC(value, home));
    if (state === 'NT') return Math.round(dutyNT(value));
    const s = DUTY[state], rows = (home && s.home) || s.rows;
    const [over, base, rate] = rows.find(r => value > r[0]);
    return Math.round(Math.max(s.min || 0, base + Math.ceil((value - over) / 100) * rate));
  };
  const tax = g => { const row = TAX.find(r => g > r[0]); return row ? row[1] + (g - row[0]) * row[2] + g * MEDICARE : 0; };
  // Repayment each period on a loan of P over n periods; fv is an amount still owing at the end
  const pmt = (P, annual, n, fv = 0, f = 12) => {
    const i = annual / f;
    if (!(P > 0) || !(n > 0)) return 0;
    return i ? (P - fv * Math.pow(1 + i, -n)) * i / (1 - Math.pow(1 + i, -n)) : (P - fv) / n;
  };
  // Loan that a monthly repayment supports over n months
  const pv = (pay, annual, n) => { const i = annual / 12; return i ? pay * (1 - Math.pow(1 + i, -n)) / i : pay * n; };
  // Run a loan month by month; returns the months taken and the interest paid
  const runLoan = (bal, annual, pay, offset = 0) => {
    const i = annual / 12; let months = 0, interest = 0;
    while (bal > 0.005 && months < 1200) {
      const charge = Math.max(0, bal - offset) * i;
      if (pay <= charge) return { months: Infinity, interest: Infinity };
      interest += charge; bal = bal + charge - pay; months++;
    }
    return { months, interest };
  };

  /* ---- Formatting ---------------------------------------------------------------------- */

  const audFmt = new Intl.NumberFormat('en-AU', { style: 'currency', currency: 'AUD', maximumFractionDigits: 0 });
  const aud = n => (n < 0 ? '−' : '') + audFmt.format(Math.abs(Math.round(n)));
  const pct = (x, d = 1) => (x * 100).toFixed(d) + '%';
  const rate = x => x.toFixed(2) + '% p.a.';
  const times = x => (Number.isFinite(x) ? x.toFixed(2) : '0.00') + ' times';
  const span = m => {
    if (!Number.isFinite(m)) return 'not repaid';
    const y = Math.floor(m / 12), r = m % 12;
    return [y ? `${y} year${y > 1 ? 's' : ''}` : '', r ? `${r} month${r > 1 ? 's' : ''}` : ''].filter(Boolean).join(' ') || '0 months';
  };

  /* ---- The calculators: each takes the inputs and returns what to show ------------------ */

  const CALCS = {
    borrow(v) {
      const g1 = v.inc1 + RENT_COUNTED * v.rent, g2 = v.inc2;
      const net = (g1 - tax(g1) + g2 - tax(g2)) / 12;
      const commit = v.exp + v.debts + CARD_RATE * v.cards;
      const n = Math.round(v.term * 12), assess = v.rate + BUFFER;
      const cap = net > commit && n ? Math.floor(pv(net - commit, assess / 100, n) / 1000) * 1000 : 0;
      const gross = v.inc1 + v.inc2 + v.rent, dti = gross ? cap / gross : 0;
      let msg = '';
      if (!gross) msg = 'Enter an income to see a result.';
      else if (!n) msg = 'Enter a loan term in years to see a result.';
      else if (!cap) msg = 'On these figures, commitments take up all of the income a lender would count, so nothing is left for repayments.';
      else if (dti >= HIGH_DTI) msg = `This is ${HIGH_DTI} or more times income. APRA limits how much lending banks can write at that level, so fewer lenders may be available.`;
      else if (v.term > 30) msg = 'Most lenders offer terms of up to 30 years.';
      return {
        out: { fig: aud(cap), unit: `tested at ${rate(assess)}, your rate plus ${BUFFER} points`, pay: aud(pmt(cap, v.rate / 100, n)) + ' a month', net: aud(net), commit: aud(commit), dti: dti.toFixed(1) + ' times' },
        msg, note: `Borrowing power: income ${aud(v.inc1)}${v.inc2 ? ' and ' + aud(v.inc2) : ''} a year${v.rent ? ', rent ' + aud(v.rent) + ' a year' : ''}, living expenses ${aud(v.exp)} a month, other repayments ${aud(v.debts)} a month, card limits ${aud(v.cards)}, assumed rate ${rate(v.rate)} over ${v.term} years. Indicative capacity ${aud(cap)}.`
      };
    },

    duty(v) {
      const home = v.use === 'home', d = duty(v.state, v.price, home), s = DUTY[v.state];
      const deposit = v.price * Math.min(100, v.dep) / 100, loan = Math.max(0, v.price - deposit), lvr = v.price ? loan / v.price : 0;
      const basis = v.state === 'VIC' && home && v.price <= 550000 && v.price > 130000 ? 'principal place of residence rate' : v.state === 'QLD' && home ? 'home concession rate' : v.state === 'NSW' && v.price > 3870000 ? 'including premium property duty' : 'general rate';
      let msg = '';
      if (!v.price) msg = 'Enter a purchase price to see a result.';
      else if (d === null) msg = 'The ACT sets separate rates for owner-occupiers and investors and revises them each July. Use the ACT Revenue Office calculator for the duty; the other figures here leave it out.';
      else if (lvr > 0.8) msg = 'Above 80% of the price, lenders mortgage insurance usually applies. It is not included here.';
      return {
        out: { fig: v.state === 'ACT' && v.price ? 'Not calculated' : aud(d || 0), unit: v.price ? `${s.name}${d === null ? '' : ', ' + basis}` : '', deposit: aud(deposit), funds: aud(deposit + (d || 0) + v.other), loan: aud(loan), lvr: pct(lvr) },
        msg, note: `Stamp duty and upfront costs: ${aud(v.price)} purchase in ${s.name}, as ${home ? 'a home to live in' : 'an investment'}, ${v.dep}% deposit. Transfer duty ${d === null ? 'not calculated' : aud(d)}, funds to complete ${aud(deposit + (d || 0) + v.other)}, loan required ${aud(loan)}.`
      };
    },

    extra(v) {
      const n = Math.round(v.term * 12), r = v.rate / 100, pay = pmt(v.bal, r, n);
      const base = runLoan(v.bal, r, pay), start = Math.max(0, v.bal - v.lump);
      const now = start ? runLoan(start, r, pay + v.extra, v.offset) : { months: 0, interest: 0 };
      const saved = Math.max(0, base.interest - now.interest), sooner = Math.max(0, base.months - now.months);
      let msg = '';
      if (!v.bal) msg = 'Enter a loan balance to see a result.';
      else if (!n) msg = 'Enter the remaining term in years to see a result.';
      else if (!v.extra && !v.lump && !v.offset) msg = 'Enter an extra repayment, a lump sum or an offset balance to see a saving.';
      return {
        out: { fig: aud(saved), unit: sooner ? `and the loan repaid ${span(sooner)} sooner` : 'over the life of the loan', pay: aud(pay), time: span(now.months), before: aud(base.interest), after: aud(now.interest) },
        msg, note: `Extra repayments and offset: balance ${aud(v.bal)}, assumed rate ${rate(v.rate)}, ${v.term} years remaining, extra ${aud(v.extra)} a month, lump sum ${aud(v.lump)}, offset ${aud(v.offset)}. Indicative interest saved ${aud(saved)}, repaid ${span(sooner)} sooner.`
      };
    },

    refi(v) {
      const n = Math.round(v.term * 12), a = pmt(v.bal, v.cur / 100, n), b = pmt(v.bal, v.new / 100, n);
      const saving = a - b, even = saving > 0 ? Math.ceil(v.cost / saving) : Infinity, total = saving * n - v.cost;
      let msg = '';
      if (!v.bal) msg = 'Enter a loan balance to see a result.';
      else if (!n) msg = 'Enter the remaining term in years to see a result.';
      else if (saving <= 0) msg = 'The new rate is not lower than the current rate, so there is no repayment saving.';
      else if (even > n) msg = 'The switching costs are not recovered within the remaining term.';
      return {
        out: { fig: aud(Math.max(0, saving)), unit: 'a month at the new rate', curpay: aud(a), newpay: aud(b), even: saving > 0 ? (v.cost ? span(even) : 'no costs entered') : 'not recovered', total: aud(total) },
        msg, note: `Refinance comparison: balance ${aud(v.bal)}, ${v.term} years remaining, current rate ${rate(v.cur)}, new rate ${rate(v.new)}, switching costs ${aud(v.cost)}. Indicative saving ${aud(Math.max(0, saving))} a month.`
      };
    },

    invest(v) {
      const weeks = Math.max(0, 52 - v.vac), income = v.rent * weeks, r = v.rate / 100;
      const repay = v.type === 'io' ? v.loan * r : pmt(v.loan, r, 360) * 12;
      const flow = income - v.costs - repay;
      let msg = '';
      if (!v.price) msg = 'Enter a purchase price to see a result.';
      else if (flow < 0) msg = 'Before tax, the property costs more to hold than it earns. Your accountant can tell you the position after tax.';
      return {
        out: { fig: aud(flow / 52), unit: 'a week, after loan repayments and running costs', gross: pct(v.price ? v.rent * 52 / v.price : 0, 2), netyield: pct(v.price ? (income - v.costs) / v.price : 0, 2), income: aud(income), repay: aud(repay) },
        msg, note: `Investment property: price ${aud(v.price)}, rent ${aud(v.rent)} a week, loan ${aud(v.loan)} at an assumed ${rate(v.rate)} (${v.type === 'io' ? 'interest only' : 'principal and interest'}), running costs ${aud(v.costs)} a year. Indicative cash flow before tax ${aud(flow / 52)} a week.`
      };
    },

    build(v, root) {
      const m = Math.max(0, Math.min(60, Math.round(v.months))), i = v.rate / 100 / 12, monthly = [];
      for (let k = 1; k <= m; k++) {
        // Drawn by the start of month k: the land, plus every stage due on or before that point
        const drawn = STAGES.reduce((sum, share, s) => sum + (s * m / (STAGES.length - 1) <= k - 1 ? share : 0), 0);
        monthly.push((v.land + v.contract * drawn) * i);
      }
      const total = monthly.reduce((a, b) => a + b, 0), full = v.land + v.contract;
      const box = root && root.querySelector('[data-months]');
      if (box) {
        const top = Math.max(...monthly, 1);
        box.replaceChildren(...monthly.map(x => { const bar = document.createElement('i'); bar.style.height = Math.max(4, x / top * 100) + '%'; return bar; }));
      }
      let msg = '';
      if (!full) msg = 'Enter a land loan or a building contract to see a result.';
      else if (!m) msg = 'Enter the build time in months to see a result.';
      return {
        out: { fig: aud(total), unit: m ? `over ${m} month${m > 1 ? 's' : ''}, on the funds drawn at each stage` : '', first: aud(monthly[0] || 0), last: aud(monthly[m - 1] || 0), total: aud(full), after: aud(full * i) },
        msg, note: `Construction interest: land loan ${aud(v.land)}, building contract ${aud(v.contract)}, ${m} month build, assumed rate ${rate(v.rate)}. Indicative interest during the build ${aud(total)}.`
      };
    },

    asset(v) {
      const fin = Math.max(0, v.price - v.dep), n = Number(v.term) * 12, bal = fin * Number(v.balloon) / 100;
      const pay = pmt(fin, v.rate / 100, n, bal), paid = pay * n + bal;
      let msg = '';
      if (!v.price) msg = 'Enter the price of the asset to see a result.';
      else if (!fin) msg = 'The deposit covers the price, so there is nothing to finance.';
      return {
        out: { fig: aud(pay), unit: `a month for ${v.term} year${v.term === '1' ? '' : 's'}${bal ? ', then the balloon' : ''}`, fin: aud(fin), bal: aud(bal), int: aud(Math.max(0, paid - fin)), paid: aud(paid) },
        msg, note: `Asset finance: price ${aud(v.price)}, deposit or trade-in ${aud(v.dep)}, assumed rate ${rate(v.rate)}, ${v.term} years, balloon ${aud(bal)}. Indicative repayment ${aud(pay)} a month.`
      };
    },

    cover(v) {
      const r = v.rate / 100, n = Math.round(v.term * 12), target = Number(v.target), io = v.type === 'io';
      const interest = v.loan * r, pi = pmt(v.loan, r, n) * 12, service = io ? interest : pi;
      const icr = interest + v.existing ? v.income / (interest + v.existing) : 0;
      const dscr = pi + v.existing ? v.income / (pi + v.existing) : 0;
      const room = Math.max(0, v.income / target - v.existing);
      const max = Math.floor((io ? (r ? room / r : 0) : pv(room / 12, r, n)) / 1000) * 1000;
      const now = io ? icr : dscr;
      let msg = '';
      if (!v.income) msg = 'Enter the income available for debt to see a result.';
      else if (!v.loan) msg = 'Enter a proposed loan to see a result.';
      else if (!io && !n) msg = 'Enter a term in years to see a result.';
      else if (now < target) msg = `Cover is below the ${target} times selected. A lender may reduce the loan, lengthen the term or ask for more security.`;
      return {
        out: { fig: times(now), unit: io ? 'interest cover, on interest only repayments' : 'debt service cover, on principal and interest', icr: times(icr), dscr: times(dscr), service: aud(service), max: aud(max) },
        msg, note: `Commercial serviceability: income available ${aud(v.income)} a year, existing repayments ${aud(v.existing)} a year, proposed loan ${aud(v.loan)} at an assumed ${rate(v.rate)} over ${v.term} years (${io ? 'interest only' : 'principal and interest'}). Interest cover ${times(icr)}, debt service cover ${times(dscr)}.`
      };
    }
  };

  /* ---- Wiring: read the inputs, run the calculator, fill in the result ------------------- */

  const num = el => { const x = parseFloat(String(el.value).replace(/[^0-9.]/g, '')); return Number.isFinite(x) ? x : 0; };
  document.querySelectorAll('[data-calc]').forEach(root => {
    const fn = CALCS[root.dataset.calc];
    if (!fn) return;
    const inputs = [...root.querySelectorAll('[data-k]')];
    let note = '';
    const run = () => {
      const v = Object.fromEntries(inputs.map(el => [el.dataset.k, el.tagName === 'SELECT' ? el.value : num(el)]));
      const res = fn(v, root);
      Object.entries(res.out).forEach(([k, text]) => { const el = root.querySelector(`[data-o="${k}"]`); if (el) el.textContent = text; });
      const msg = root.querySelector('[data-o="msg"]');
      msg.textContent = res.msg; msg.hidden = !res.msg;
      note = res.note;
    };
    inputs.forEach(el => {
      el.addEventListener(el.tagName === 'SELECT' ? 'change' : 'input', run);
      if (el.hasAttribute('data-money')) el.addEventListener('blur', () => { const x = num(el); el.value = x ? Math.round(x).toLocaleString('en-AU') : '0'; });
    });
    const cta = root.querySelector('[data-note]');
    if (cta) cta.addEventListener('click', () => { try { sessionStorage.setItem('ff-note', note); } catch (e) { /* storage unavailable: the enquiry form simply opens empty */ } });
    run();
  });

  // For checking the arithmetic from the browser console or a test
  window.FFCalc = { duty, tax, pmt, pv, runLoan, CALCS };
})();
