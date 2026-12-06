// Federal Tax Reform: FY2025 revenue by source, and current vs proposed.
(function () {
  const cats = ['Individual Income Tax', 'Social Insurance / Payroll', 'Corporate Income Tax', 'Customs Duties', 'Excise Taxes', 'Estate, Gift & Other'];
  const vals = [2656, 1748, 452, 195, 106, 78];
  SiteChart.render(document.getElementById('revenueDonut'), {
    type: 'hbar', format: 'b', categories: cats, axisFormat: (v) => '$' + v.toLocaleString('en-US') + 'B', rightPad: 64,
    aria: 'Bar chart of FY2025 federal revenue by source, totalling $5,235 billion. Individual income tax $2,656 billion is the largest, followed by payroll taxes $1,748 billion.',
    series: [{ name: 'FY2025 revenue', data: vals, slot: 1, labels: true }],
    table: { firstHeader: 'Source' },
  });
  SiteChart.render(document.getElementById('comparisonBar'), {
    type: 'hbar', format: 'b', categories: ['Individual Income', 'Payroll / Social Ins.', 'Corporate Income', 'Excise', 'Customs & Other', '10% National Sales Tax'],
    axisFormat: (v) => '$' + v.toLocaleString('en-US') + 'B', rightPad: 64,
    aria: 'Bar chart comparing the current system, five taxes totalling $5,235 billion, with the proposed system, one 10% National Sales Tax raising about $1,800 billion.',
    series: [
      { name: 'Current System ($B)', data: [2656, 1748, 452, 106, 273, null], slot: 2, stack: 'cmp', labels: true },
      { name: 'Proposed System ($B)', data: [null, null, null, null, null, 1800], slot: 1, stack: 'cmp', labels: true },
    ],
    table: { firstHeader: 'Tax' },
  });
})();
