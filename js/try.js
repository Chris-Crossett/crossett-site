// Try it: one set of levers over the plan model.
(function () {
  const M = window.PlanModel, form = document.getElementById('levers'), $ = (id) => document.getElementById(id);
  const PLAN = { tax: +form.dataset.tax, rate: +form.dataset.rate };
  const fields = ['tax', 'rate', 'level', 'compliance', 'assets', 'overrun', 'bonds', 'health', 'trigger'];
  const initial = {}; fields.forEach((f) => { const e = $(f); initial[f] = e.type === 'checkbox' ? e.checked : e.value; });
  const show = { tax: (v) => v + '%', rate: (v) => (+v).toFixed(1) + '%', compliance: (v) => v + '%',
    assets: (v) => '$' + (+v).toFixed(1) + 'T', overrun: (v) => '$' + v + 'B' };

  function draw() {
    for (const [k, f] of Object.entries(show)) $(k + '-v').textContent = f($(k).value);
    const o = { tax: +$('tax').value, rate: $('rate').value / 100, level: +$('level').value, compliance: $('compliance').value / 100,
      assets: +$('assets').value, overrun: $('overrun').value / 1000, bonds: $('bonds').checked, govHealth: $('health').checked };
    let rows = M.run(o);
    if ($('trigger').checked) rows = M.run({ ...o, ceiling: o.tax + 3, reference: M.debts(M.run({ tax: o.tax, rate: PLAN.rate / 100 })) });
    const end = M.payoff(rows), peak = rows.reduce((a, r) => (r.debt > a.debt ? r : a)), y10 = rows[Math.min(9, rows.length - 1)];
    const hero = $('r-year');
    hero.textContent = end || 'Never';
    hero.className = 'result-hero ' + (end && end <= 2072 ? 'good' : 'bad');
    const need = M.rateNeeded(2072, o);
    const trillions = (v) => (v >= 1000 ? 'over $1,000T' : '$' + v.toFixed(1) + 'T');
    const lines = [
      ['Tax needed to be debt-free by 2072', need ? need + '%' : 'over 80%'],
      ['Peak debt', trillions(peak.debt) + (peak.debt < 1000 ? ' in ' + peak.year : '')],
      ['Deficit in Year 10, share of the economy (goal: under 3%)', (y10.deficit <= 0 ? 'surplus' : (y10.deficit / M.gdp(y10.year) * 100).toFixed(1) + '%')],
      ['Tax revenue, Year 1', '$' + rows[0].revenue.toFixed(2) + 'T'],
    ];
    if ($('trigger').checked) lines.push(['Highest rate the trigger reached', Math.max(...rows.map((r) => r.tax)) + '%']);
    $('r-lines').replaceChildren(...lines.map(([k, v]) => {
      const d = document.createElement('div'); d.className = 'result-line';
      const a = document.createElement('span'); a.textContent = k;
      const b = document.createElement('strong'); b.textContent = v;
      d.append(a, b); return d;
    }));
    const last = Math.min(end || 2126, 2126), years = [], debts = M.debts(rows);
    for (let y = 2026; y <= last; y++) years.push(y);
    SiteChart.update($('tryChart'), { type: 'line', format: 't1', categories: years.map(String), yName: '$ trillions',
      axisFormat: (v) => '$' + v + 'T', aria: 'National debt by year under the chosen settings.',
      series: [{ name: 'Debt', data: years.map((y) => +(debts[y] || 0).toFixed(1)), slot: 1, area: true }],
      table: { firstHeader: 'Year', rows: (c) => (Number(c) - 2026) % 10 === 0 || Number(c) === last } });
  }
  form.addEventListener('input', draw);
  $('reset').addEventListener('click', () => { fields.forEach((f) => { const e = $(f); if (e.type === 'checkbox') e.checked = initial[f]; else e.value = initial[f]; }); draw(); });
  draw();
})();
