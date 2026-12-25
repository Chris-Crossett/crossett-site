// National Sales Tax household estimate. The rate comes from the form's data-tax.
// Rules come from the plan as published on this site:
//  * the plan's rate on consumer purchases; groceries (food & beverages for home) exempt
//    (national-sales-tax.html, federal-taxes.html);
//  * the plan's revenue estimate taxes all consumer spending except groceries,
//    so this applies the rate to everything in the budget except groceries;
//  * federal income tax and payroll (Social Security & Medicare) taxes are
//    eliminated (federal-taxes.html).
// Nothing is pre-filled: with no input the result area stays empty.
(function () {
  const money = (v) => '$' + Math.round(v).toLocaleString('en-US');

  function parse(input) {
    const raw = (input.value || '').replace(/[$,\s]/g, '');
    if (raw === '') return { empty: true, value: 0 };
    const n = Number(raw);
    if (!Number.isFinite(n) || n < 0) return { error: 'Enter a dollar amount of 0 or more.' };
    return { value: n };
  }

  function setError(input, msg) {
    const id = input.id + '-err';
    let el = document.getElementById(id);
    if (!msg) { if (el) el.remove(); input.removeAttribute('aria-invalid'); return; }
    if (!el) { el = document.createElement('div'); el.id = id; el.className = 'calc-error'; el.setAttribute('role', 'alert'); input.closest('.field').appendChild(el); }
    el.textContent = msg;
    input.setAttribute('aria-invalid', 'true');
    input.setAttribute('aria-describedby', id);
  }

  function bind(form) {
    const RATE = Number(form.dataset.tax) / 100;
    const PCT = form.dataset.tax + '%';
    const q = (n) => form.querySelector('[name="' + n + '"]');
    const fields = { spend: q('spend'), groceries: q('groceries'), income: q('income'), payroll: q('payroll') };
    const out = document.getElementById(form.dataset.output);
    const mini = form.dataset.mode === 'mini';

    function update() {
      const v = {};
      let bad = false;
      for (const [k, el] of Object.entries(fields)) {
        if (!el) { v[k] = { empty: true, value: 0 }; continue; }
        v[k] = parse(el); setError(el, v[k].error); if (v[k].error) bad = true;
      }
      if (!bad && fields.groceries && !v.groceries.empty && !v.spend.empty && v.groceries.value > v.spend.value) {
        setError(fields.groceries, 'Groceries are part of your monthly spending, so they cannot be more than it.'); bad = true;
      }
      if (bad || v.spend.empty) { render(null); return; }
      const taxable = Math.max(0, v.spend.value - v.groceries.value);
      const nst = taxable * RATE;
      const now = v.income.value + v.payroll.value;
      render({ taxable, nst, now, incomeGiven: !v.income.empty, payrollGiven: !v.payroll.empty,
               income: v.income.value, payroll: v.payroll.value, groceries: v.groceries.value });
    }

    function render(r) {
      out.replaceChildren();
      if (!r) {
        const p = document.createElement('p'); p.className = 'calc-empty';
        p.textContent = mini ? 'Enter your numbers to see an estimate.' : 'Enter your monthly spending to see your estimate. Nothing is filled in for you, so the result is only ever your own numbers.';
        out.appendChild(p); return;
      }
      if (mini) {
        const d = document.createElement('div'); d.className = 'mini-result';
        const s = document.createElement('strong'); s.textContent = money(r.nst) + ' / month';
        d.appendChild(s);
        d.appendChild(document.createTextNode('estimated ' + PCT + ' National Sales Tax'));
        if (r.incomeGiven) {
          const diff = r.now - r.nst;
          const line = document.createElement('div'); line.style.marginTop = '.4rem';
          line.textContent = diff >= 0 ? 'That is ' + money(diff) + ' a month less than the federal income tax you entered.'
                                       : 'That is ' + money(-diff) + ' a month more than the federal income tax you entered.';
          d.appendChild(line);
        }
        const a = document.createElement('a'); a.href = 'try.html#household'; a.textContent = 'Full calculator, with groceries and payroll taxes →';
        a.style.display = 'inline-block'; a.style.marginTop = '.6rem';
        d.appendChild(a);
        out.appendChild(d); return;
      }
      const head = document.createElement('div');
      const cap = document.createElement('p'); cap.className = 'result-caption';
      const hero = document.createElement('div'); hero.className = 'result-hero';
      if (r.incomeGiven || r.payrollGiven) {
        const diff = r.now - r.nst;
        hero.classList.add(diff >= 0 ? 'good' : 'bad');
        hero.textContent = (diff >= 0 ? '' : '−') + money(Math.abs(diff)) + ' / month';
        cap.textContent = diff >= 0 ? 'less in federal tax under the ' + PCT + ' National Sales Tax (' + money(diff * 12) + ' a year)'
                                    : 'more in federal tax under the ' + PCT + ' National Sales Tax (' + money(-diff * 12) + ' a year)';
      } else {
        hero.textContent = money(r.nst) + ' / month';
        cap.textContent = 'estimated ' + PCT + ' National Sales Tax. Add the federal income tax you pay now to compare.';
      }
      head.append(hero, cap);
      out.appendChild(head);

      const lines = [
        ['Spending that would be taxed', money(r.taxable)],
        ['Groceries (exempt)', money(r.groceries)],
        ['Estimated National Sales Tax (' + PCT + ')', money(r.nst)],
      ];
      if (r.incomeGiven) lines.push(['Federal income tax you pay now', money(r.income)]);
      if (r.payrollGiven) lines.push(['Social Security & Medicare tax you pay now', money(r.payroll)]);
      if (r.incomeGiven || r.payrollGiven) lines.push(['Federal taxes you pay now, total', money(r.now)]);
      lines.forEach(([k, val]) => {
        const row = document.createElement('div'); row.className = 'result-line';
        const a = document.createElement('span'); a.textContent = k;
        const b = document.createElement('strong'); b.textContent = val;
        row.append(a, b); out.appendChild(row);
      });

      if (r.incomeGiven || r.payrollGiven) {
        const max = Math.max(r.now, r.nst, 1);
        const bars = document.createElement('div'); bars.className = 'compare-bars';
        bars.setAttribute('role', 'img');
        bars.setAttribute('aria-label', 'Federal taxes now ' + money(r.now) + ' a month; estimated National Sales Tax ' + money(r.nst) + ' a month.');
        [['Federal taxes now', r.now, 'now'], [PCT + ' sales tax', r.nst, 'nst']].forEach(([name, val, cls]) => {
          const row = document.createElement('div'); row.className = 'compare-bar';
          const l = document.createElement('span'); l.textContent = name;
          const track = document.createElement('div'); track.className = 'compare-track';
          const fill = document.createElement('div'); fill.className = 'compare-fill ' + cls; fill.style.width = (val / max * 100).toFixed(1) + '%';
          track.appendChild(fill);
          const b = document.createElement('b'); b.textContent = money(val);
          row.append(l, track, b); bars.appendChild(row);
        });
        out.appendChild(bars);
      }
    }

    form.addEventListener('input', update);
    form.addEventListener('submit', (e) => { e.preventDefault(); update(); });
    update();
  }

  document.querySelectorAll('form[data-calc]').forEach(bind);
})();
