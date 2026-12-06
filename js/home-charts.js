// Home: the two paths for the national debt, 2026–2072.
(function () {
  const P = window.PlanData;
  const ys = P.years(2026, 2072);
  const plan = ys.map((y) => +P.planAt(y).toFixed(1));
  const sq = P.statusQuoSeries(2026, 2072).map((v) => +v.toFixed(1));
  const keyYears = [2026, 2030, 2036, 2046, 2056, 2066, 2072];
  SiteChart.render(document.getElementById('debtChoiceChart'), {
    type: 'line', format: 't1', categories: ys.map(String), yName: 'National debt ($ trillions)',
    axisFormat: (v) => '$' + v + 'T', rightPad: 70,
    aria: 'Line chart of national debt from 2026 to 2072. Under the CBO status quo it rises to $' + sq[sq.length - 1] + ' trillion by 2072. Under the plan it peaks at $69.2 trillion in 2030 and reaches zero in 2072.',
    series: [
      { name: 'The 10% NST plan', data: plan, slot: 1, area: true,
        marks: [{ x: '2030', y: 69.2, label: 'Peak $69.2T (2030)' }, { x: '2072', y: 0, label: 'Debt-free 2072' }] },
      { name: 'Status quo (CBO baseline)', data: sq, slot: 2, dashed: true, endLabel: (p) => '$' + Math.round(p.value) + 'T' },
    ],
    table: { firstHeader: 'Year', rows: (c) => keyYears.includes(Number(c)) },
  });
})();
