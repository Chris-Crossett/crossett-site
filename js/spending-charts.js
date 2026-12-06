// Federal Spending: FY2026 outlays, proposed allocation, debt payoff slider.
(function () {
  SiteChart.render(document.getElementById('spendingDonut'), {
    type: 'hbar', format: 'b', rightPad: 64,
    categories: ['Social Security', 'Net Interest', 'Medicare', 'National Defense', 'All Other (incl. Medicaid, income security, veterans)'],
    axisFormat: (v) => '$' + v.toLocaleString('en-US') + 'B',
    aria: 'Bar chart of FY2026 federal outlays, totalling $7,396 billion: Social Security $1,654 billion, net interest $1,143 billion, Medicare $1,069 billion, national defense $939 billion, all other $2,591 billion.',
    series: [{ name: 'FY2026 outlays', data: [1654, 1143, 1069, 939, 2591], slot: 1, labels: true }],
    table: { firstHeader: 'Category' },
  });
  SiteChart.render(document.getElementById('allocationDonut'), {
    type: 'hbar', format: 'b', rightPad: 64,
    categories: ['Defense & Related (4%)', 'Social Program Payback (3%)', 'National Debt Repayment (2%)', 'All Other / Non-Defense (1%)'],
    axisFormat: (v) => '$' + v.toLocaleString('en-US') + 'B',
    aria: 'Bar chart of the proposed allocation of about $1,800 billion: defense $720 billion, social program payback $540 billion, national debt repayment $360 billion, all other $180 billion.',
    series: [{ name: 'Annual allocation', data: [720, 540, 360, 180], slot: 1, labels: true }],
    table: { firstHeader: 'Allocation' },
  });

  // Debt payoff timeline: constant annual repayment against $39T at 1%.
  function calculateDebt(annualPayment) {
    const interestRate = 0.01;
    const years = [], debts = [];
    let debt = 39000, year = 2026; // $39T in billions (March 2026)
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
      aria: r.payoffYear ? 'Debt falls from $39 trillion to zero by ' + r.payoffYear + ' at $' + pay + ' billion a year.' : 'At $' + pay + ' billion a year the debt keeps growing through 2100.',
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
