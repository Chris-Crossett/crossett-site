// The rebuilt plan model in the browser. Mirrors tools/rebuilt_model.py
// (tools/check_model.py compares the two); change them together.
(function () {
  const START = 40.17, BUYOUT = 33.53, BOND_RATE = 0.025, COMPLIANCE = 0.85;
  const BASE = 15568, OLD_BASE = 18000, GOV_HEALTH = 2200;
  const OPERATING = [-0.16, 0.80, 1.12, 1.49, 0.87, 0.91, 0.95, 0.99, 1.03, 1.08];
  const REVENUE = [1.84, 1.90, 1.97, 2.04, 2.11, 2.18, 2.26, 2.34, 2.42, 2.50];
  const COHORTS = { 1950: .889, 1955: 3.862, 1960: 5.691, 1965: 5.419, 1970: 4.603, 1975: 3.812,
    1980: 3.245, 1985: 2.538, 1990: 1.845, 1995: 1.085, 2000: .420, 2005: .064 };
  const SCHEDULE = {};
  for (const [first, amount] of Object.entries(COHORTS)) {
    for (let born = +first; born < +first + 5; born++) {
      const due = born + 67;
      const years = due <= 2027 ? Array.from({ length: 10 }, (_, k) => 2027 + k) : [due];
      years.forEach((y) => { SCHEDULE[y] = (SCHEDULE[y] || 0) + amount / 5 / years.length; });
    }
  }

  function run(o = {}) {
    const { tax = 20, rate = 0.034, level = 0.625, bonds = true, compliance = COMPLIANCE, govHealth = true,
      assets = 2.1, overrun = 0, extraGrowth = 0, ceiling = null, reference = null, growth = 0.0393 } = o;
    const share = (BASE - (govHealth ? 0 : GOV_HEALTH)) / OLD_BASE * compliance;
    let market = START, bond = bonds ? BUYOUT : 0, surplus = OPERATING[9], year = 2026, points = 0, behind = 0;
    const bondRate = Math.min(rate, BOND_RATE), rows = [];
    while (market + bond > 1e-9 && year < 2300) {
      year += 1;
      const i = year - 2027;
      let scheduled, revenue;
      if (i < 10) { scheduled = OPERATING[i]; revenue = REVENUE[i]; }
      else { surplus *= 1 + growth; scheduled = surplus; revenue = REVENUE[9] * Math.pow(1.035, year - 2036); }
      const t = tax + points, collected = t / 10 * share * revenue;
      let add = Math.max(0, level - [0.70, 0.50, 0.35, 0.20][Math.min(i, 3)]) * Math.pow(1 + extraGrowth, Math.max(0, year - 2036));
      if (i >= 10) add += overrun;
      const operating = scheduled + collected - revenue - add, sales = i < 4 ? assets / 4 : 0;
      const interest = rate * market + bondRate * bond;
      let redeemed = 0;
      if (bond > 0) {
        let left = 0;
        for (const [y, v] of Object.entries(SCHEDULE)) if (+y >= year) left += v;
        redeemed = bond * (1 + bondRate) * (left ? (SCHEDULE[year] || 0) / left : 1);
      }
      const cashBuyout = (!bonds && i < 4) ? BUYOUT / 4 : 0, before = market + bond;
      market += rate * market - operating - sales + redeemed + cashBuyout;
      bond += bondRate * bond - redeemed;
      if (bond < 1e-6) bond = 0;
      const total = Math.max(0, market + bond);
      rows.push({ year, tax: t, revenue: collected, spending: revenue - scheduled + add, interest, redeemed,
        assets: sales, buyout: cashBuyout, debt: total, deficit: total - before });
      if (total <= 0) break;
      if (ceiling !== null) {
        const gap = total - ((reference || {})[year] || 0);
        if (gap > Math.max(behind, 0) + 1e-6) points = Math.min(ceiling - tax, points + 1);
        else if (gap < -1) points = Math.max(0, points - 1);
        behind = gap;
      }
    }
    return rows;
  }
  const debts = (rows) => rows.reduce((m, r) => { m[r.year] = r.debt; return m; }, { 2026: START });
  const payoff = (rows) => (rows[rows.length - 1].debt <= 0 ? rows[rows.length - 1].year : null);
  const gdp = (y) => 32.1 * Math.pow(1.037, y - 2026);
  function rateNeeded(target, o) {
    for (let t = 80; t <= 800; t++) {
      const y = payoff(run({ ...o, tax: t / 10, ceiling: null }));
      if (y && y <= target) return t / 10;
    }
    return null;
  }

  // Status quo: CBO long-term projections (Feb 2026), debt held by the public as %
  // of GDP, translated to gross debt; extrapolated after 2056 at the 2046-56 trend.
  const lerp = (a, b, t) => a + (b - a) * t;
  function sqRaw(y) {
    const p = y <= 2030 ? lerp(1.01, 1.08, (y - 2026) / 4) : y <= 2036 ? lerp(1.08, 1.20, (y - 2030) / 6)
      : y <= 2046 ? lerp(1.20, 1.44, (y - 2036) / 10) : lerp(1.44, 1.75, (y - 2046) / 10);
    return p * gdp(y) + (y >= 2034 ? 0 : y <= 2026 ? 7.75 : 7.75 * (2034 - y) / 8);
  }
  const statusQuo = (y) => (y <= 2056 ? sqRaw(y) : sqRaw(2056) * Math.pow(sqRaw(2056) / sqRaw(2046), (y - 2056) / 10));

  const api = { run, debts, payoff, gdp, rateNeeded, statusQuo };
  if (typeof module !== 'undefined') module.exports = api; else window.PlanModel = api;
})();
