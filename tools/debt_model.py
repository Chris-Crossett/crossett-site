#!/usr/bin/env python3
"""The plan's debt model. Prints every debt figure used on the site.

Run:  python3 tools/debt_model.py [starting debt in $T]

The start is gross federal debt at the end of fiscal 2026: $40.17T on
September 30, 2026 (Monthly Treasury Statement, September 2026, Table 6; GAO-27-108795).
Year 1 is fiscal 2027. Interest is charged on the opening balance.
Copy the results into js/plan-data.js, plan.html and the pages that quote them.
"""
import sys

START = 40.17
BUYOUT = 33.53 / 4                       # a year, Years 1-4
OPERATING = [-0.16, 0.80, 1.12, 1.49, 0.87, 0.91, 0.95, 0.99, 1.03, 1.08]  # Years 1-10
LONG_RUN_GROWTH = 0.0393                 # surplus growth after Year 10
REVENUE = [1.84, 1.90, 1.97, 2.04, 2.11, 2.18, 2.26, 2.34, 2.42, 2.50]     # 10% NST, Years 1-10
REVENUE_GROWTH = 0.035                   # nominal GDP, after Year 10


def flows(assets):
    """Operating surplus + asset sales - buyout, Years 1-10."""
    return [s + (assets - BUYOUT if i < 4 else 0) for i, s in enumerate(OPERATING)]


def plan(start=START, rate=0.01, assets=0.525, growth=LONG_RUN_GROWTH, tax=10, collected=1.0):
    """Year-end debt by fiscal year, until it reaches zero (or 2300).

    tax: sales tax rate in %; collected: share of scheduled revenue collected.
    Spending is the same at every tax rate; the difference in revenue goes to debt.
    """
    extra = tax / 10 * collected - 1
    debt, year, out = start, 2026, {2026: start}
    surplus = OPERATING[-1]
    for f, revenue in zip(flows(assets), REVENUE):
        debt += rate * debt - f - extra * revenue
        year += 1
        out[year] = debt
    while debt > 0 and year < 2300:
        surplus *= 1 + growth
        year += 1
        more = extra * REVENUE[-1] * (1 + REVENUE_GROWTH) ** (year - 2036)
        debt = max(0.0, debt + rate * debt - surplus - more)
        out[year] = debt
    return out


def capped(start=START, rate=0.01, collected=1.0, ceiling=13, cushion=1.0, overrun=0.0, trigger=True,
           growth=LONG_RUN_GROWTH):
    """Another Option page: the plan plus a hard spending cap and an automatic trigger.

    Each year-end, actual debt is compared with the plan's schedule. Behind and
    falling further behind: the tax rises 1 point, up to `ceiling`. Ahead by
    `cushion` $T or more: it falls 1 point, down to 10. Otherwise it holds.
    overrun: spending above the cap, $T a year from Year 11.
    Returns (year-end debt by year, tax rate by year).
    """
    schedule = plan(start)
    debt, year, points, behind = start, 2026, 0, 0.0
    out, rates, surplus = {2026: start}, {}, OPERATING[-1]
    while debt > 0 and year < 2300:
        year += 1
        i = year - 2027
        if i < 10:
            flow, revenue = flows(0.525)[i], REVENUE[i]
        else:
            surplus *= 1 + growth
            flow, revenue = surplus - overrun, REVENUE[-1] * (1 + REVENUE_GROWTH) ** (year - 2036)
        rates[year] = 10 + points
        debt = max(0.0, debt + rate * debt - flow - ((10 + points) / 10 * collected - 1) * revenue)
        out[year] = debt
        gap = debt - schedule.get(year, 0.0)
        if trigger and gap > max(behind, 0.0) + 1e-6:
            points = min(ceiling - 10, points + 1)
        elif gap < -cushion:
            points = max(0, points - 1)
        behind = gap
    return out, rates


def smaller(level, start=START, rate=0.01, growth_of_extra=0.0):
    """A Smaller Government page: spend `level` $T a year on everything but
    Social Security, Medicare, Medicaid, interest and defense.

    The plan's schedule is $0.70T, $0.50T, $0.35T in Years 1-3, then $0.20T.
    Only spending above that schedule is added. After Year 10 the addition is
    held flat unless growth_of_extra is set.
    """
    schedule = [0.70, 0.50, 0.35, 0.20]
    debt, year, out, surplus = start, 2026, {2026: start}, OPERATING[-1]
    base = flows(0.525)
    while debt > 0 and year < 2300:
        year += 1
        i = year - 2027
        extra = max(0.0, level - schedule[min(i, 3)]) * (1 + growth_of_extra) ** max(0, year - 2036)
        if i < 10:
            flow = base[i] - extra
        else:
            surplus *= 1 + LONG_RUN_GROWTH
            flow = surplus - extra
        debt = max(0.0, debt + rate * debt - flow)
        out[year] = debt
    return out


def adaptive(start=START):
    """Sources, Why 1% note 8: 4.4%, surplus = 4% of GDP - $150B after Year 5."""
    debt, year, out = start, 2026, {2026: start}
    while debt > 0:
        year += 1
        if year <= 2031:
            surplus = flows(0.525)[year - 2027]
        else:
            surplus = 0.04 * 29.7 * 1.035 ** (year - 2027) - 0.15
        debt = max(0.0, debt * 1.044 - surplus)
        out[year] = debt
    return out


def main():
    start = float(sys.argv[1]) if len(sys.argv) > 1 else START
    d = plan(start)
    print('Year  opening  interest  ending')
    for y in range(2027, 2037):
        print(f'{y}  {d[y-1]:7.2f}  {d[y-1]*0.01:8.3f}  {d[y]:6.2f}')
    print('Milestones:', ', '.join(f'{y}: {d[y]:.1f}' for y in (2046, 2056, 2066, 2069, 2070, 2071) if y in d))
    print(f'Peak {max(d.values()):.2f}; paid off {max(d)}; break-even {OPERATING[-1] / d[2036]:.2%}')
    for rate in (0.01, 0.0157, 0.02, 0.03, 0.034, 0.044):
        p = plan(start, rate=rate)
        top = max(p, key=p.get)
        print(f'  at {rate:.2%}: peak {p[top]:.1f} in {top}; paid off {max(p)}')
    alt = plan(start, assets=1.0)
    print(f'With $4T of asset sales: peak {max(alt.values()):.2f}; Year 10 {alt[2036]:.2f}; 2071 {alt.get(2071, 0):.2f}; '
          f'paid off {max(alt)}; break-even {OPERATING[-1] / alt[2036]:.2%}')
    base = sum(d.values()) * 0.01
    for tax in (10, 11, 12, 15, 20):
        p = plan(start, tax=tax)
        print(f'NST {tax}%: Year 1 revenue {REVENUE[0] * tax / 10:.2f}; peak {max(p.values()):.1f}; paid off {max(p)}; '
              f'interest saved {base - sum(p.values()) * 0.01:.1f}; paid off with 10% lower collections '
              f'{max(plan(start, tax=tax, collected=0.9))}, at 2% interest {max(plan(start, rate=0.02, tax=tax))}, '
              f'at 3% {max(plan(start, rate=0.03, tax=tax))}')
    print('Another Option (cap and trigger):')
    cases = (('as modeled', {}), ('collections 10% lower', {'collected': 0.9}), ('2% interest', {'rate': 0.02}),
             ('2% and 10% lower', {'rate': 0.02, 'collected': 0.9}), ('3% interest', {'rate': 0.03}),
             ('3.4% interest', {'rate': 0.034}))
    for name, kw in cases:
        off, _ = capped(start, trigger=False, **kw)
        for ceiling in (11, 12, 13):
            on, rates = capped(start, ceiling=ceiling, **kw)
            r = list(rates.values())
            print(f'  {name}, ceiling {ceiling}%: paid off {max(off)} -> {max(on)}; peak {max(off.values()):.1f} -> '
                  f'{max(on.values()):.1f}; years above 10%: {sum(v > 10 for v in r)} of {len(r)}; highest {max(r)}%')
    for over in (0.25, 0.5, 1.0):
        print(f'  spending ${over}T a year over the cap from Year 11: paid off {max(capped(start, overrun=over, trigger=False)[0])}')
    for g in (0.035, 0.045):
        print(f'  surplus growth {g:.1%} after Year 10: paid off {max(capped(start, growth=g, trigger=False)[0])}')
    print('A Smaller Government (everything else, $T a year):')
    for level in (0.20, 0.625, 0.90):
        p = smaller(level, start)
        print(f'  ${level}T: paid off {max(p)}; peak {max(p.values()):.1f}; extra grows 3.5%: '
              f'{max(smaller(level, start, growth_of_extra=0.035))}; at 2% interest {max(smaller(level, start, rate=0.02))}')
    a = adaptive(start)
    peak = max(a, key=a.get)
    print('Adaptive at 4.4%:', ', '.join(f'{y}: {a[y]:.0f}' for y in (2031, 2036, 2046, 2056, 2070, 2102, 2112, 2117, 2119) if y in a),
          f'| peak {a[peak]:.0f} in {peak}; paid off {max(a)}')


if __name__ == '__main__':
    main()
