// Federal Spending: FY2026 outlays, proposed allocation, debt payoff slider.
(function () {
  SiteChart.render(document.getElementById('spendingDonut'), {
    type: 'hbar', format: 'b', rightPad: 64,
    categories: ['Social Security', 'Net Interest', 'Medicare', 'National Defense', 'All Other (incl. Medicaid, income security, veterans)'],
    axisFormat: (v) => '$' + v.toLocaleString('en-US') + 'B',
    aria: 'Bar chart of FY2026 federal outlays, totalling $7,396 billion: Social Security $1,654 billion, net interest $1,143 billion, Medicare $1,069 billion, national defense $917 billion, all other $2,613 billion.',
    series: [{ name: 'FY2026 outlays', data: [1654, 1143, 1069, 917, 2613], slot: 1, labels: true }],
    table: { firstHeader: 'Category' },
  });
  SiteChart.render(document.getElementById('allocationDonut'), {
    type: 'bar', format: 't2', categories: ['Year 1', 'Year 5', 'Year 10'],
    yName: '$ trillions', axisFormat: (v) => (v < 0 ? '−' : '') + '$' + Math.abs(v) + 'T',
    aria: 'Bar chart from the 10-Year Plan schedule. Year 1: defense $0.70 trillion, all other government $0.70 trillion, Medicaid $0.60 trillion, operating surplus minus $0.16 trillion. Year 5: defense $1.03 trillion, all other $0.20 trillion, surplus $0.87 trillion. Year 10: defense $1.23 trillion, all other $0.20 trillion, surplus $1.08 trillion.',
    series: [
      { name: 'Defense', data: [0.70, 1.03, 1.23], slot: 1 },
      { name: 'All other government', data: [0.70, 0.20, 0.20], slot: 2 },
      { name: 'Medicaid', data: [0.60, null, null], slot: 4 },
      { name: 'Operating surplus', data: [-0.16, 0.87, 1.08], slot: 3 },
    ],
    table: { firstHeader: '' },
  });

  // Debt payoff timeline: constant annual repayment against $40.17T at 1%.
  function calculateDebt(annualPayment) {
    const interestRate = 0.01;
    const years = [], debts = [];
    let debt = 40170, year = 2026; // $40.17T in billions (September 30, 2026)
    while (debt > 0 && year <= 2100) {
      years.push(year); debts.push(Math.max(0, debt / 1000));
      debt = debt + debt * interestRate - annualPayment; year++;
    }
    if (debt <= 0) { years.push(year); debts.push(0); }
    return { years, debts, payoffYear: debt <= 0 ? year : null };
  }
  const el = document.getElementById('debtTimeline');
  const slider = document.getElementById('repaymentSlider');
  function spec(r, pay) {
    return { type: 'line', format: 't1', categories: r.years.map(String), yName: 'Debt ($ trillions)', axisFormat: (v) => '$' + v + 'T', yMin: 0,
      aria: r.payoffYear ? 'Debt falls from $40.2 trillion to zero by ' + r.payoffYear + ' at $' + pay + ' billion a year.' : 'At $' + pay + ' billion a year the debt keeps growing through 2100.',
      series: [{ name: 'National debt', data: r.debts.map((v) => +v.toFixed(1)), slot: 1, area: true }],
      table: { firstHeader: 'Year', rows: (c, i) => i % 5 === 0 || i === r.years.length - 1 } };
  }
  function update(pay) {
    const r = calculateDebt(pay);
    document.getElementById('repaymentLabel').textContent = '$' + pay + 'B';
    if (r.payoffYear) {
      document.getElementById('payoffResult').textContent = '~' + (r.payoffYear - 2026) + ' years to pay off';
      document.getElementById('payoffYear').textContent = 'Debt-free by approximately ' + r.payoffYear;
    } else {
      document.getElementById('payoffResult').textContent = 'Debt continues to grow';
      document.getElementById('payoffYear').textContent = 'Annual payment does not exceed interest — increase repayment';
    }
    SiteChart.update(el, spec(r, pay));
  }
  slider.addEventListener('input', (e) => update(parseInt(e.target.value, 10)));
  update(parseInt(slider.value, 10));
})();
