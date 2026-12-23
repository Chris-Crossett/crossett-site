// National Sales Tax: the debt path at 10%, 11%, 12%, 15% and 20%.
(function () {
  const P = window.PlanData;
  const ys = P.years(2026, 2072);
  const keyYears = [2026, 2030, 2036, 2046, 2048, 2055, 2064, 2068, 2072];
  const lines = [[10, 1], [11, 3], [12, 4], [15, 5], [20, 2]].map(([rate, slot]) => {
    const debts = P.atTaxRate(rate, 2072);
    return { rate, slot, payoff: 2026 + debts.indexOf(0), data: ys.map((_, i) => (debts[i] === undefined ? null : +debts[i].toFixed(1))) };
  });
  SiteChart.render(document.getElementById('nstRateChart'), {
    type: 'line', format: 't1', categories: ys.map(String), yName: 'National debt ($ trillions)', axisFormat: (v) => '$' + v + 'T', yMin: 0,
    aria: 'Line chart of national debt at five sales tax rates. ' + lines.map((l) => 'At ' + l.rate + '% it reaches zero in ' + l.payoff + '.').join(' '),
    series: lines.map((l) => ({ name: l.rate + '%' + (l.rate === 10 ? ' (plan)' : '') + ': ' + l.payoff, data: l.data, slot: l.slot, dashed: l.rate !== 10 })),
    table: { firstHeader: 'Year', rows: (c) => keyYears.includes(Number(c)) },
  });
})();
