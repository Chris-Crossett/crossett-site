// Home: the two paths for the national debt, 2026–2070.
(function () {
  const P = window.PlanData;
  const ys = P.years(2026, 2070);
  const plan = ys.map((y) => +P.planAt(y).toFixed(1));
  const sq = P.statusQuoSeries(2026, 2070).map((v) => +v.toFixed(1));
  const keyYears = [2026, 2030, 2036, 2046, 2056, 2066, 2070];
  SiteChart.render(document.getElementById('debtChoiceChart'), {
    type: 'line', format: 't1', categories: ys.map(String), yName: 'National debt ($ trillions)',
    axisFormat: (v) => '$' + v + 'T', rightPad: 70,
    aria: 'Line chart of national debt from 2026 to 2070. Under the CBO status quo it rises to $' + sq[sq.length - 1] + ' trillion by 2070. Under the plan it peaks at $62.6 trillion in 2030 and reaches zero in 2070.',
    series: [
      { name: 'The 10% NST plan', data: plan, slot: 1, area: true,
        marks: [{ x: '2030', y: 62.6, label: 'Peak $62.6T (2030)' }, { x: '2070', y: 0, label: 'Debt-free 2070' }] },
      { name: 'Status quo (CBO baseline)', data: sq, slot: 2, dashed: true, endLabel: (p) => '$' + Math.round(p.value) + 'T' },
    ],
    table: { firstHeader: 'Year', rows: (c) => keyYears.includes(Number(c)) },
  });
})();
