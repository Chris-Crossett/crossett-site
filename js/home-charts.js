// Home: today's course against the plan's headline case.
(function () {
  const M = window.PlanModel, el = document.getElementById('choiceChart'), rows = M.run({ tax: +el.dataset.tax, rate: +el.dataset.rate }), end = M.payoff(rows) || 2072, plan = M.debts(rows);
  const years = []; for (let y = 2026; y <= end; y++) years.push(y);
  const round = (v) => +v.toFixed(1);
  SiteChart.render(el, {
    type: 'line', format: 't1', categories: years.map(String), yName: '$ trillions', axisFormat: (v) => '$' + v + 'T', rightPad: 70,
    aria: 'Line chart of national debt. On the current course it keeps rising; under the plan it reaches zero in ' + end + '.',
    series: [
      { name: 'The plan', data: years.map((y) => round(plan[y] || 0)), slot: 1, area: true, marks: [{ x: String(end), y: 0, label: 'Debt-free ' + end }] },
      { name: 'Today’s course (CBO)', data: years.map((y) => round(M.statusQuo(y))), slot: 2, dashed: true, endLabel: (p) => '$' + Math.round(p.value) + 'T' },
    ],
    table: { firstHeader: 'Year', rows: (c) => [2026, 2030, 2036, 2046, 2056, 2066, end].includes(Number(c)) },
  });
})();
