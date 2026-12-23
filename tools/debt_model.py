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
    a = adaptive(start)
    peak = max(a, key=a.get)
    print('Adaptive at 4.4%:', ', '.join(f'{y}: {a[y]:.0f}' for y in (2031, 2036, 2046, 2056, 2070, 2102, 2112, 2117, 2119) if y in a),
          f'| peak {a[peak]:.0f} in {peak}; paid off {max(a)}')


if __name__ == '__main__':
    main()
