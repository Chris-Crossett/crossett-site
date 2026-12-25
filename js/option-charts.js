// Another Option: the debt path at 2% interest, with and without the trigger.
(function () {
  const P = window.PlanData;
  const ys = P.years(2026, 2081);
  const keyYears = [2026, 2030, 2036, 2046, 2056, 2066, 2072, 2081];
  const series = [
    { name: 'Plan (1% interest)', debts: P.capped(0.01, false, 2081), slot: 1 },
    { name: '2%, no trigger', debts: P.capped(0.02, false, 2081), slot: 2, dashed: true },
    { name: '2%, with trigger', debts: P.capped(0.02, true, 2081), slot: 3, dashed: true },
  ];
  SiteChart.render(document.getElementById('triggerChart'), {
    type: 'line', format: 't1', categories: ys.map(String), yName: 'National debt ($ trillions)', axisFormat: (v) => '$' + v + 'T', yMin: 0,
    aria: 'Line chart of national debt. ' + series.map((s) => s.name + ' reaches zero in ' + (2026 + s.debts.indexOf(0)) + '.').join(' '),
    series: series.map((s) => ({ name: s.name, slot: s.slot, dashed: s.dashed,
      data: ys.map((_, i) => (s.debts[i] === undefined ? null : +s.debts[i].toFixed(1))) })),
    table: { firstHeader: 'Year', rows: (c) => keyYears.includes(Number(c)) },
  });
})();
