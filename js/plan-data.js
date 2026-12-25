// The plan's model, in one place. Used by the home page (two-paths chart),
// the 10-Year Plan page and Why 1% Interest. Every figure here is copied from
// the 10-Year Plan schedules (plan.html) and the trajectory assumptions on the
// home page; change them there and here together.
(function () {
  const lerp = (a, b, t) => a + (b - a) * t;

  // Gross federal debt under the plan, $T, at fiscal year-end (10-Year Plan tables
  // + milestones). 2026 is the actual September 30, 2026 balance, $40.17T; every
  // later year is recomputed from it by tools/debt_model.py.
  const planAnchors = {
    2026: 40.2, 2027: 48.6, 2028: 56.1, 2029: 63.4, 2030: 70.4,
    2031: 70.3, 2032: 70.1, 2033: 69.8, 2034: 69.5, 2035: 69.2, 2036: 68.8,
    2046: 62.0, 2056: 47.9, 2066: 22.6, 2069: 12.0, 2070: 8.2, 2071: 4.1, 2072: 0.0,
  };
  const planYears = Object.keys(planAnchors).map(Number).sort((a, b) => a - b);
  function planAt(y) {
    if (planAnchors[y] !== undefined) return planAnchors[y];
    for (let i = 0; i < planYears.length - 1; i++) {
      const lo = planYears[i], hi = planYears[i + 1];
      if (lo <= y && y <= hi) return lerp(planAnchors[lo], planAnchors[hi], (y - lo) / (hi - lo));
    }
    return 0;
  }

  // Status quo: CBO long-term projections (Feb 2026), debt held by the public
  // as % of GDP, translated to gross debt (see home page assumptions).
  function cboPct(y) {
    if (y <= 2030) return lerp(1.01, 1.08, (y - 2026) / 4);
    if (y <= 2036) return lerp(1.08, 1.20, (y - 2030) / 6);
    if (y <= 2046) return lerp(1.20, 1.44, (y - 2036) / 10);
    return lerp(1.44, 1.75, (y - 2046) / 10);
  }
  // Intragovernmental holdings: $7.75T at September 30, 2026, linear to $0 by FY2034.
  function intragov(y) {
    if (y <= 2026) return 7.75;
    if (y >= 2034) return 0;
    return 7.75 * (2034 - y) / 8;
  }
  function statusQuoAt(y) {
    const gdp = 32.1 * Math.pow(1.037, y - 2026);
    return cboPct(y) * gdp + intragov(y);
  }
  // 2057–2072 extrapolated at the 2046–2056 trend.
  function statusQuoSeries(from, to) {
    const trend = Math.pow(statusQuoAt(2056) / statusQuoAt(2046), 1 / 10);
    const out = [];
    for (let y = from; y <= to; y++) out.push(y <= 2056 ? statusQuoAt(y) : statusQuoAt(2056) * Math.pow(trend, y - 2056));
    return out;
  }

  // Same revenue/spending schedule and long-run surplus growth as the plan, at a 4.4% rate
  // (Why 1%). Matches plan(rate=0.044) in tools/debt_model.py.
  function at44(from, to) {
    const phase1Net = [-8.0175, -7.0575, -6.7375, -6.3675, +0.87]; // operating surplus + asset sales - buyout ($33.53T / 4)
    const phase2Surplus = [0.91, 0.95, 0.99, 1.03, 1.08];
    const r = 0.044;
    const debts = [40.17];
    let d = 40.17;
    for (let i = 0; i < 5; i++) { d = d - (phase1Net[i] - r * d); debts.push(d); }
    for (let i = 0; i < 5; i++) { d = d - (phase2Surplus[i] - r * d); debts.push(d); }
    let surplus = phase2Surplus[4];
    for (let i = 0; i < 36; i++) { surplus *= 1.0393; d = d - (surplus - r * d); if (d < 0) d = 0; debts.push(d); }
    return debts.slice(from - 2026, to - 2026 + 1);
  }

  const years = (from, to) => Array.from({ length: to - from + 1 }, (_, i) => from + i);

  // 10-Year Plan schedules (plan.html tables).
  const phase1 = {
    years: ['Year 1', 'Year 2', 'Year 3', 'Year 4', 'Year 5'],
    revenue: [1.84, 1.90, 1.97, 2.04, 2.11],
    assets: [0.525, 0.525, 0.525, 0.525, 0], // $2.1T over 4 years (Privatization page)
    operations: [-2.00, -1.10, -0.85, -0.55, -1.23], // defense + all other + Medicaid
    interest: [-0.40, -0.49, -0.56, -0.63, -0.70],
    buyout: [-8.38, -8.38, -8.38, -8.38, 0], // $33.53T ledger estimate (data/ledger), over 4 years
    debt: [48.6, 56.1, 63.4, 70.4, 70.3],
  };
  const phase2 = {
    years: ['Year 6', 'Year 7', 'Year 8', 'Year 9', 'Year 10'],
    surplus: [0.91, 0.95, 0.99, 1.03, 1.08],
    interest: [-0.70, -0.70, -0.70, -0.70, -0.69],
    paydown: [0.21, 0.25, 0.29, 0.33, 0.39],
    debt: [70.1, 69.8, 69.5, 69.2, 68.8],
  };

  // The plan at another sales tax rate, spending unchanged (National Sales Tax page).
  // Matches plan(tax=...) in tools/debt_model.py. Year-end debt from 2026, ending
  // at the payoff year's 0.
  function atTaxRate(rate, to) {
    const revenue = [1.84, 1.90, 1.97, 2.04, 2.11, 2.18, 2.26, 2.34, 2.42, 2.50];
    const operating = [-0.16, 0.80, 1.12, 1.49, 0.87, 0.91, 0.95, 0.99, 1.03, 1.08];
    const extra = rate / 10 - 1;
    const debts = [40.17];
    for (let n = 0; n < to - 2026 && debts[n] > 0; n++) {
      const flow = n < 10
        ? operating[n] + revenue[n] * extra + (n < 4 ? 0.525 - 33.53 / 4 : 0)
        : 1.08 * Math.pow(1.0393, n - 9) + 2.50 * extra * Math.pow(1.035, n - 9);
      debts.push(Math.max(0, debts[n] * 1.01 - flow));
    }
    return debts;
  }

  // The plan with the automatic trigger (Another Option page). Matches
  // capped() in tools/debt_model.py. trigger=false leaves the tax at 10%.
  function capped(interest, trigger, to) {
    const revenue = [1.84, 1.90, 1.97, 2.04, 2.11, 2.18, 2.26, 2.34, 2.42, 2.50];
    const schedule = atTaxRate(10, 2072);
    const debts = [40.17];
    let points = 0, behind = 0;
    for (let n = 0; n < to - 2026 && debts[n] > 0; n++) {
      // At 10% and 1% interest, atTaxRate gives the plan; its flows are reused here.
      const flow = n < 10
        ? [-0.16, 0.80, 1.12, 1.49, 0.87, 0.91, 0.95, 0.99, 1.03, 1.08][n] + (n < 4 ? 0.525 - 33.53 / 4 : 0)
        : 1.08 * Math.pow(1.0393, n - 9);
      const rev = n < 10 ? revenue[n] : 2.50 * Math.pow(1.035, n - 9);
      const d = Math.max(0, debts[n] * (1 + interest) - flow - (points / 10) * rev);
      debts.push(d);
      const gap = d - (schedule[n + 1] || 0);
      if (trigger && gap > Math.max(behind, 0) + 1e-6) points = Math.min(3, points + 1);
      else if (gap < -1) points = Math.max(0, points - 1);
      behind = gap;
    }
    return debts;
  }

  window.PlanData = { planAt, statusQuoSeries, at44, atTaxRate, capped, years, phase1, phase2 };
})();
