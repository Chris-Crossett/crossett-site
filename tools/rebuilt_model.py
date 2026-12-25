#!/usr/bin/env python3
"""The rebuilt plan model (2026-12). Every figure on the five main pages comes from here.

It keeps the spending schedule in debt_model.py and changes three things:
  1. the taxable base is built line by line from BEA data, less evasion;
  2. the tax rate is solved for, not assumed;
  3. the Social Security and Medicare buyout is credited to each person as a bond
     and paid out at retirement, not borrowed and paid in four years.
js/model.js is the same model in the browser; tools/check_model.py compares them.
Run: python3 tools/rebuilt_model.py
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import debt_model as old

# Calendar 2025, $ billions: BEA NIPA Table 2.4.5 (line numbers in the comments), via FRED.
BASE_LINES = [
    ('All personal consumption (line 1)', 20870),
    ('Rent homeowners notionally pay themselves (line 52)', -2522),
    ('Rental value of farm dwellings (line 53)', -29),
    ('Banking services with no fee charged (line 88)', -576),
    ('Nonprofits’ own consumption, not sold (line 111)', -611),
    ('Groceries, exempt under the plan (line 26)', -1524),
    ('Spending abroad by residents, less visitors’ spending here (lines 109, 110)', -40),
]
BASE = sum(v for _, v in BASE_LINES)          # 15,568
OLD_BASE = 18000                              # what the first version of the plan assumed
COMPLIANCE = 0.85                             # IRS voluntary compliance rate, tax year 2022
GOV_HEALTH = 2200                             # Medicare + Medicaid, 2025 (CMS), inside health care in the base

START = old.START                             # $40.17T gross debt, Sep 30, 2026
BUYOUT = 33.53
# Everything beyond defense, $T: $0.20T of core government plus about $0.425T of veterans'
# compensation and federal and military retirement already earned.
PLAN_LEVEL = 0.625
BOND_RATE = 0.025                             # bonds grow with inflation, never above the market rate
# Buyout balance by five-year birth group, $T (data/ledger/model.py output).
COHORTS = {1950: .889, 1955: 3.862, 1960: 5.691, 1965: 5.419, 1970: 4.603, 1975: 3.812,
           1980: 3.245, 1985: 2.538, 1990: 1.845, 1995: 1.085, 2000: .420, 2005: .064}

# The headline. To lead with another case, change HEADLINE and run tools/make_pages.py.
CASES = {
    'today': dict(tax=20, rate=0.034),
    'low':   dict(tax=15, rate=0.01),
    'ten':   dict(tax=10, rate=0.01),
}
HEADLINE = 'today'


def redemption_schedule():
    """Share of each year in the bonds' face: at 67; those already 67 are paid over 10 years."""
    out = {}
    for first, amount in COHORTS.items():
        for born in range(first, first + 5):
            due = born + 67
            years = range(2027, 2037) if due <= 2027 else [due]
            for y in years:
                out[y] = out.get(y, 0) + amount / 5 / len(years)
    return out


SCHEDULE = redemption_schedule()


def run(tax=20, rate=0.034, level=PLAN_LEVEL, bonds=True, compliance=COMPLIANCE, gov_health=True,
        assets=2.1, overrun=0.0, extra_growth=0.0, ceiling=None, reference=None,
        growth=old.LONG_RUN_GROWTH):
    """Debt by fiscal year until it is zero (or 2300).

    tax: sales tax %; rate: average interest on the debt; level: everything else in
    government, $T ($0.625T in the plan, $0.20T without earned benefits); assets: asset
    sales, $T over Years 1-4; overrun: extra spending a year from Year 11; ceiling:
    if set, the tax rises a point when debt is behind `reference` and falling further
    behind, up to this rate, and falls a point when $1T ahead.
    """
    share = (BASE - (0 if gov_health else GOV_HEALTH)) / OLD_BASE * compliance
    market, bond = START, BUYOUT if bonds else 0.0
    bond_rate = min(rate, BOND_RATE)
    surplus, year, points, behind = old.OPERATING[-1], 2026, 0, 0.0
    rows = []
    while market + bond > 1e-9 and year < 2300:
        year += 1
        i = year - 2027
        if i < 10:
            scheduled, revenue = old.OPERATING[i], old.REVENUE[i]
        else:
            surplus *= 1 + growth
            scheduled, revenue = surplus, old.REVENUE[-1] * (1 + old.REVENUE_GROWTH) ** (year - 2036)
        t = tax + points
        collected = t / 10 * share * revenue
        add = max(0.0, level - [0.70, 0.50, 0.35, 0.20][min(i, 3)]) * (1 + extra_growth) ** max(0, year - 2036)
        add += overrun if i >= 10 else 0.0
        operating = scheduled + collected - revenue - add
        sales = assets / 4 if i < 4 else 0.0
        interest = rate * market + bond_rate * bond
        redeemed = 0.0
        if bond > 0:
            left = sum(v for y, v in SCHEDULE.items() if y >= year)
            redeemed = bond * (1 + bond_rate) * (SCHEDULE.get(year, 0) / left if left else 1)
        cash_buyout = BUYOUT / 4 if (not bonds and i < 4) else 0.0
        before = market + bond
        market += rate * market - operating - sales + redeemed + cash_buyout
        bond += bond_rate * bond - redeemed
        bond = 0.0 if bond < 1e-6 else bond
        total = max(0.0, market + bond)
        rows.append(dict(year=year, tax=t, revenue=collected, spending=revenue - scheduled + add,
                         interest=interest, redeemed=redeemed, assets=sales, buyout=cash_buyout,
                         debt=total, deficit=total - before))
        if total <= 0:
            break
        if ceiling is not None:
            gap = total - (reference or {}).get(year, 0.0)
            if gap > max(behind, 0.0) + 1e-6:
                points = min(ceiling - tax, points + 1)
            elif gap < -1.0:
                points = max(0, points - 1)
            behind = gap
    return rows


def debts(rows):
    out = {2026: START}
    out.update({r['year']: r['debt'] for r in rows})
    return out


def payoff(rows):
    return rows[-1]['year'] if rows[-1]['debt'] <= 0 else None


def gdp(year):
    return 32.1 * 1.037 ** (year - 2026)


def rate_needed(target, **kw):
    for tenth in range(80, 801):
        y = payoff(run(tax=tenth / 10, **kw))
        if y and y <= target:
            return tenth / 10


def main():
    print(f'Base ${BASE / 1000:.2f}T; collected share of the old plan\'s revenue {BASE / OLD_BASE * COMPLIANCE:.1%}')
    for name, case in CASES.items():
        rows = run(**case)
        print(name, case, 'debt-free', payoff(rows), 'peak', round(max(r['debt'] for r in rows), 1))
    for r in (0.01, 0.02, 0.034, 0.044):
        print(f'rate {r:.1%}: tax needed for 2072 {rate_needed(2072, rate=r)}%')


if __name__ == '__main__':
    main()
