// The plan's model, in one place. Used by the home page (two-paths chart),
// the 10-Year Plan page and Why 1% Interest. Every figure here is copied from
// the 10-Year Plan schedules (plan.html) and the trajectory assumptions on the
// home page; change them there and here together.
(function () {
  const lerp = (a, b, t) => a + (b - a) * t;

  // Gross federal debt under the plan, $T (10-Year Plan tables + milestones).
  const planAnchors = {
    2026: 39.0, 2027: 45.3, 2028: 50.7, 2029: 55.8, 2030: 60.7,
    2031: 60.4, 2032: 60.1, 2033: 59.7, 2034: 59.3, 2035: 58.9, 2036: 58.4,
    2046: 50.5, 2056: 35.0, 2066: 8.6, 2069: 0.0,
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
  // Intragovernmental holdings: ~$9T in FY2026, linear to $0 by FY2034.
  function intragov(y) {
    if (y <= 2026) return 9;
    if (y >= 2034) return 0;
    return 9 * (2034 - y) / 8;
  }
  function statusQuoAt(y) {
    const gdp = 29.7 * Math.pow(1.037, y - 2026);
    return cboPct(y) * gdp + intragov(y);
  }
  // 2057–2069 extrapolated at the 2046–2056 trend.
  function statusQuoSeries(from, to) {
    const trend = Math.pow(statusQuoAt(2056) / statusQuoAt(2046), 1 / 10);
    const out = [];
    for (let y = from; y <= to; y++) out.push(y <= 2056 ? statusQuoAt(y) : statusQuoAt(2056) * Math.pow(trend, y - 2056));
    return out;
  }

  // Same revenue/spending schedule at a 4.4% rate (Why 1%, footnote 8 model).
  function at44(from, to) {
    const phase1Net = [-5.91, -4.95, -4.63, -4.26, +0.87];
    const phase2Surplus = [0.91, 0.95, 0.99, 1.03, 1.08];
    const r = 0.044;
    const debts = [39.0];
    let d = 39.0;
    for (let i = 0; i < 5; i++) { d = d - (phase1Net[i] - r * d); debts.push(d); }
    for (let i = 0; i < 5; i++) { d = d - (phase2Surplus[i] - r * d); debts.push(d); }
    let surplus = phase2Surplus[4];
    for (let i = 0; i < 33; i++) { surplus *= 1.035; d = d - (surplus - r * d); if (d < 0) d = 0; debts.push(d); }
    return debts.slice(from - 2026, to - 2026 + 1);
  }

  const years = (from, to) => Array.from({ length: to - from + 1 }, (_, i) => from + i);

  // 10-Year Plan schedules (plan.html tables).
  const phase1 = {
    years: ['Year 1', 'Year 2', 'Year 3', 'Year 4', 'Year 5'],
    revenue: [1.84, 1.90, 1.97, 2.04, 2.11],
    assets: [1.00, 1.00, 1.00, 1.00, 0],
    operations: [-2.00, -1.10, -0.85, -0.55, -1.23], // defense + all other + Medicaid
    interest: [-0.39, -0.45, -0.51, -0.56, -0.61],
    buyout: [-6.75, -6.75, -6.75, -6.75, 0],
    debt: [45.3, 50.7, 55.8, 60.7, 60.4],
  };
  const phase2 = {
    years: ['Year 6', 'Year 7', 'Year 8', 'Year 9', 'Year 10'],
    surplus: [0.91, 0.95, 0.99, 1.03, 1.08],
    interest: [-0.60, -0.60, -0.60, -0.59, -0.59],
    paydown: [0.31, 0.35, 0.39, 0.44, 0.49],
    debt: [60.1, 59.7, 59.3, 58.9, 58.4],
  };

  window.PlanData = { planAt, statusQuoSeries, at44, years, phase1, phase2 };
})();
