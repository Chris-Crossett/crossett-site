// Why 1%: the same plan at 1% vs CBO's 4.4% ten-year rate.
(function () {
  const P = window.PlanData;
  const ys = P.years(2026, 2069);
  const plan = ys.map((y) => +P.planAt(y).toFixed(1));
  const high = P.at44(2026, 2069).map((v) => +v.toFixed(1));
  const keyYears = [2026, 2030, 2036, 2046, 2056, 2066, 2069];
  SiteChart.render(document.getElementById('rateChart'), {
    type: 'line', format: 't1', categories: ys.map(String), yName: 'National debt ($ trillions)', axisFormat: (v) => '$' + v + 'T', rightPad: 70,
    aria: 'Line chart comparing national debt under the plan at a 1% interest rate, which reaches zero in 2069, and at CBO\'s 4.4% rate, which reaches $' + high[high.length - 1] + ' trillion in 2069.',
    series: [
      { name: 'Plan target @ 1%', data: plan, slot: 1, area: true, marks: [{ x: '2069', y: 0, label: 'Debt-free 2069' }] },
      { name: 'CBO baseline @ 4.4%', data: high, slot: 2, dashed: true, endLabel: (p) => '$' + Math.round(p.value) + 'T' },
    ],
    table: { firstHeader: 'Year', rows: (c) => keyYears.includes(Number(c)) },
  });
})();
