// Home: the two paths for the national debt, 2026–2069.
(function () {
  const P = window.PlanData;
  const ys = P.years(2026, 2069);
  const plan = ys.map((y) => +P.planAt(y).toFixed(1));
  const sq = P.statusQuoSeries(2026, 2069).map((v) => +v.toFixed(1));
  const keyYears = [2026, 2030, 2036, 2046, 2056, 2066, 2069];
  SiteChart.render(document.getElementById('debtChoiceChart'), {
    type: 'line', format: 't1', categories: ys.map(String), yName: 'National debt ($ trillions)',
    axisFormat: (v) => '$' + v + 'T', rightPad: 70,
    aria: 'Line chart of national debt from 2026 to 2069. Under the CBO status quo it rises to $' + sq[sq.length - 1] + ' trillion by 2069. Under the plan it peaks at $60.7 trillion in 2030 and reaches zero in 2069.',
    series: [
      { name: 'The 10% NST plan', data: plan, slot: 1, area: true,
        marks: [{ x: '2030', y: 60.7, label: 'Peak $61T (2030)' }, { x: '2069', y: 0, label: 'Debt-free 2069' }] },
      { name: 'Status quo (CBO baseline)', data: sq, slot: 2, dashed: true, endLabel: (p) => '$' + Math.round(p.value) + 'T' },
    ],
    table: { firstHeader: 'Year', rows: (c) => keyYears.includes(Number(c)) },
  });
})();
