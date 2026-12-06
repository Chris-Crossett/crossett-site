// 10-Year Plan: Phase 1 cash flow, Phase 2 paydown, ending debt Years 1–10.
(function () {
  const { phase1, phase2 } = window.PlanData;
  SiteChart.render(document.getElementById('phase1Chart'), {
    type: 'bar', format: 't2', categories: phase1.years, yName: 'Cash flow ($ trillions)', axisFormat: (v) => '$' + v + 'T',
    aria: 'Stacked bar chart of Phase 1 cash flow. Each year, sales-tax revenue and asset sales come in, while government operations, interest and $6.75 trillion buyout payments in Years 1 to 4 go out.',
    series: [
      { name: 'NST revenue', data: phase1.revenue, slot: 1, stack: 'cash' },
      { name: 'Asset liquidations', data: phase1.assets, slot: 2, stack: 'cash' },
      { name: 'Government operations', data: phase1.operations, slot: 3, stack: 'cash' },
      { name: 'Interest expense', data: phase1.interest, slot: 4, stack: 'cash' },
      { name: 'Buyout payments', data: phase1.buyout, slot: 5, stack: 'cash' },
    ],
    table: { firstHeader: '' },
  });
  SiteChart.render(document.getElementById('phase2Chart'), {
    type: 'bar', format: 't2', categories: phase2.years, yName: 'Net debt paydown ($ trillions)', axisFormat: (v) => '$' + v.toFixed(1) + 'T',
    aria: 'Bar chart of net debt paydown in Years 6 to 10, rising from $0.31 trillion to $0.49 trillion.',
    series: [{ name: 'Net debt paydown', data: phase2.paydown, slot: 1, labels: true }],
    table: { firstHeader: '' },
  });
  SiteChart.render(document.getElementById('debt10Chart'), {
    type: 'bar', format: 't1', categories: phase1.years.concat(phase2.years), yName: 'Ending debt ($ trillions)', axisFormat: (v) => '$' + v + 'T',
    aria: 'Bar chart of ending debt in Years 1 to 10: $45.8 trillion in Year 1, peaking at $62.6 trillion in Year 4, falling to $60.5 trillion in Year 10.',
    series: [{ name: 'Ending debt', data: phase1.debt.concat(phase2.debt), slot: 1, labels: true }],
    table: { firstHeader: '' },
  });
})();
