#!/usr/bin/env python3
"""Write the five main pages, the header and footer, and the redirects for retired pages.

Every figure comes from tools/rebuilt_model.py. Edit the text here, then run:
    python3 tools/make_pages.py
"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import rebuilt_model as m

CASE = m.CASES[m.HEADLINE]
TAX, RATE = CASE['tax'], CASE['rate']
ROWS = m.run(**CASE)
YEAR = m.payoff(ROWS)
PEAK = max(r['debt'] for r in ROWS)
PEAK_YEAR = max(ROWS, key=lambda r: r['debt'])['year']
NEED_TODAY = m.rate_needed(2072, rate=0.034)
NEED_LOW = m.rate_needed(2072, rate=0.01)
TEN_YEAR = m.payoff(m.run(**m.CASES['ten']))
Y10 = ROWS[9]
DEF10 = max(0, Y10['deficit']) / m.gdp(Y10['year'])


def pct(x, d=1):
    return f'{x * 100:.{d}f}%'


def tr(cells, tag='td', cls=''):
    return f'<tr{" class=" + chr(34) + cls + chr(34) if cls else ""}>' + ''.join(f'<{tag}>{c}</{tag}>' for c in cells) + '</tr>'


def table(head, rows):
    return ('<div class="table-scroll"><table><thead>' + tr(head, 'th') + '</thead><tbody>'
            + ''.join(tr(r) for r in rows) + '</tbody></table></div>')


RATE_CASE = ('at today’s average interest rate of 3.4%' if m.HEADLINE == 'today'
             else 'if the average interest rate falls to 1%')
OTHER = (f'If interest fell to 1%, about {NEED_LOW:.0f}% would be enough.' if m.HEADLINE == 'today'
         else f'At today’s 3.4% average rate, it takes about {NEED_TODAY:.1f}%.')
if m.HEADLINE == 'ten':
    OTHER = f'To be done by 2072 it takes about {NEED_LOW:.1f}% at 1% interest, or {NEED_TODAY:.1f}% at today’s 3.4%.'


def page(name, title, desc, body, scripts=(), og='og-image.png'):
    url = 'https://chris.crossett.net/' + ('' if name == 'index.html' else name)
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'description': desc, 'url': url,
                     'dateModified': '2026-12-25', 'author': {'@type': 'Person', 'name': 'Chris Crossett'}})
    img = 'https://chris.crossett.net/' + og
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<!-- @head -->
<!-- /@head -->
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="author" content="Chris Crossett">
<meta property="og:site_name" content="Chris Crossett">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{img}">
<link rel="canonical" href="{url}">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<!-- @header -->
<!-- /@header -->
<main id="main">
{body}
</main>
<!-- @footer -->
<!-- /@footer -->
''' + ''.join(f'<script src="{s}" defer></script>\n' for s in scripts) + '</body>\n</html>\n'
    (ROOT / name).write_text(html, encoding='utf-8')


def head(eyebrow, h1, lede, extra=''):
    return (f'<header class="page-head"><div class="wrap narrow"><p class="eyebrow">{eyebrow}</p><h1>{h1}</h1>'
            f'<p class="lede">{lede}</p>{extra}</div></header>')


def article(inner):
    return f'<section class="article"><div class="wrap"><div class="article-content">{inner}</div></div></section>'


# ------------------------------------------------------------------ 1. The problem
CHART_SCRIPTS = ('vendor/echarts.min.js', 'js/charts.js', 'js/model.js')
index = f'''<header class="page-head home-hero"><div class="wrap">
<p class="eyebrow">The problem</p>
<h1>The country owes <em>$40 trillion</em>, and the bill is growing</h1>
<p class="lede">In fiscal 2026 the federal government spent $7.4 trillion, collected $5.4 trillion and borrowed the difference. Interest alone now costs more than defense.</p>
<div class="btn-row"><a href="plan.html" class="btn btn-primary">See the plan</a><a href="try.html" class="btn btn-ghost">Try your own numbers</a></div>
</div></header>

<section class="section"><div class="wrap">
<div class="key-figures stat-row">
<div class="stat-item"><div class="number">$1.99T</div><div class="desc">FY2026 deficit, about 6% of the economy<sup><a href="sources.html#figures" class="footnote-ref">↗</a></sup></div></div>
<div class="stat-item"><div class="number">$1.14T</div><div class="desc">FY2026 net interest<sup><a href="sources.html#figures" class="footnote-ref">↗</a></sup></div></div>
<div class="stat-item"><div class="number">$297,000</div><div class="desc">Debt per household<sup><a href="sources.html#households" class="footnote-ref">↗</a></sup></div></div>
<div class="stat-item"><div class="number">2034</div><div class="desc">Social Security trust funds run out; benefits cut about 17%<sup><a href="sources.html#home-3" class="footnote-ref">3</a></sup></div></div>
</div>
<h2>Two paths</h2>
<div class="chart-container">
<div class="chart-title">National debt, today’s course and the plan</div>
<div class="chart-subtitle">Gross federal debt, fiscal years 2026 to {YEAR}</div>
<div class="chart tall" id="choiceChart" data-tax="{TAX}" data-rate="{RATE}"></div>
<div class="chart-source">Today’s course: CBO long-term projections (February 2026), converted to gross debt, extended after 2056 at its final trend. Plan: a {TAX}% sales tax {RATE_CASE}. The plan line starts higher because it puts the $33.5 trillion owed to Social Security and Medicare contributors on the books on day one. <a href="numbers.html">How it is calculated</a>.</div>
</div>
<div class="concept-block"><div class="label">From the Founders</div><div class="value">“…we must not let our rulers load us with perpetual debt.”</div><p style="margin-top:8px;font-size:0.85rem;">Thomas Jefferson, 1816 · <a href="founders.html">What the Founders said about debt</a></p></div>
</div></section>

<section class="section section-alt"><div class="wrap">
<p class="section-label">The answer we propose</p>
<h2>One tax, a hard cap, an honest ledger</h2>
<p class="section-intro">Replace every federal tax with one national sales tax, cap spending, pay people back what they put into Social Security and Medicare, and retire the debt. {RATE_CASE[0].upper() + RATE_CASE[1:]}, a <strong>{TAX}% tax</strong> does it by <strong>{YEAR}</strong>. {OTHER}</p>
<div class="card-grid">
<a class="card" href="plan.html"><h3>The plan</h3><p>What changes, and the questions people ask.</p><span class="card-link">Read</span></a>
<a class="card" href="numbers.html"><h3>The numbers</h3><p>The tax base line by line, the schedule and a spreadsheet.</p><span class="card-link">Check them</span></a>
<a class="card" href="try.html"><h3>Try it</h3><p>Change the rate, interest or spending and see the result.</p><span class="card-link">Try it</span></a>
<a class="card" href="act.html"><h3>Take action</h3><p>Ask your members of Congress for a plan.</p><span class="card-link">Act</span></a>
</div>
</div></section>'''
page('index.html', 'National Debt: A Sales Tax Plan to Pay Off $40 Trillion',
     f'Federal debt passed $40 trillion. A plan to replace federal taxes with one {TAX}% sales tax and be debt-free by {YEAR}.',
     index, CHART_SCRIPTS + ('js/home-charts.js',))

# ------------------------------------------------------------------ 2. The plan
q = lambda a, b: f'<details class="faq-item"><summary>{a}</summary><div class="faq-a"><p>{b}</p></div></details>'
plan = head('The plan', f'Debt-free by <em>{YEAR}</em>',
            f'One {TAX}% national sales tax replaces every federal tax. Spending is capped. Social Security and Medicare contributions are returned. Every surplus dollar retires debt.') + article(f'''
<div class="stat-row">
<div class="stat-item"><div class="number">{TAX}%</div><div class="desc">National sales tax, groceries exempt</div></div>
<div class="stat-item"><div class="number">${ROWS[0]["revenue"]:.1f}T</div><div class="desc">Year 1 revenue after evasion</div></div>
<div class="stat-item"><div class="number">${PEAK:.0f}T</div><div class="desc">Peak debt, {PEAK_YEAR}, including what contributors are owed</div></div>
<div class="stat-item"><div class="number">{YEAR}</div><div class="desc">Debt reaches zero, {RATE_CASE}</div></div>
</div>
<p><strong>The rate is whatever the arithmetic needs.</strong> We fixed the goal, debt-free in about 45 years, and solved for the tax. {OTHER}</p>

<h2>The 10-year goal</h2>
<p>Long plans need a near test. Ours: <strong>a deficit under 3% of the economy within ten years</strong>, down from about 6% today. On the plan’s figures it is near 3% in Year 1 and {pct(DEF10)} in Year 10. A <a href="https://www.congress.gov/bill/119th-congress/house-resolution/981/text">bipartisan House resolution</a> proposed the same 3% goal in 2026.</p>

<h2>Four parts</h2>
<h3>1. One tax</h3>
<p>Income, payroll, corporate, excise, and estate and gift taxes are repealed. A {TAX}% tax on purchases replaces them, collected at the register. Groceries are exempt. No one files a federal return.</p>
<h3>2. A hard cap on spending</h3>
<p>Spending follows a schedule written into the Constitution. Defense falls from $0.92 trillion to $0.35 trillion by Year 4, then holds at 3% of GDP. All other government falls to $0.20 trillion. Medicaid ends. These are the hardest cuts in the plan; <a href="smaller-government.html">what a smaller government looks like, area by area</a>.</p>
<p>On top of that, the plan keeps paying what has already been earned: veterans’ compensation and federal and military retirement, about $425 billion a year. In all, government beyond defense comes to $625 billion from Year 2.</p>
<h3>3. An honest ledger for Social Security and Medicare</h3>
<p>Each person’s contributions, less benefits received, are credited to them as a federal bond, $33.5 trillion in all. The bond grows with inflation and is paid into an IRA or Health Savings Account at 67. People already 67 are paid over ten years. Both programs and their payroll taxes then close. No year needs more than about ${max(r["redeemed"] for r in ROWS):.1f} trillion of redemptions; paying it all in four years, as first proposed, needed $8.4 trillion a year. Chile used “recognition bonds” of this kind when it reformed its pensions in 1981.</p>
<h3>4. Retire the debt</h3>
<p>About $2.1 trillion of <a href="privatization.html">federal asset sales</a> and every surplus go to the debt. When it is gone, the tax can fall.</p>

<h2>If things go wrong</h2>
<p>If debt is behind schedule and falling further behind, the tax rises one point the next year, to no more than {TAX + 3}%. It comes back down when the debt is $1 trillion ahead. <a href="try.html">Test it</a>.</p>

<h2 id="questions">Questions people ask</h2>
<div class="faq-list">
{q('Is this a tax cut or a tax increase?', f'In total the government collects much less: about ${ROWS[0]["revenue"]:.1f} trillion in Year 1 against $5.4 trillion in fiscal 2026. It also provides much less. What it means for your household depends on what you spend and what you pay now; the <a href="try.html#household">household estimate</a> compares them.')}
{q('Does it fall harder on lower incomes?', 'Yes, more than the income tax it replaces, because lower-income households spend more of what they earn. The grocery exemption softens this. The plan has no rebate, and that is its most open question: a rebate would raise the rate needed.')}
{q('What does the tax apply to?', 'Purchases by households other than groceries: rent, health care, services and goods. It does not apply to the rent a homeowner is imagined to pay themselves or to banking services with no fee, which the first version of this plan counted by mistake.')}
{q('How is this different from the FairTax?', 'The <a href="https://www.taxpolicycenter.org/briefing-book/what-fair-tax">FairTax</a> is a national sales tax that would keep funding today’s government. It sets a 23% tax-inclusive rate, about 30% added at the register, and pays every household a monthly rebate. It has been filed in Congress for more than 25 years without passing. Our lessons: cut spending along with the tax change, publish the rate the arithmetic needs, and win a near-term goal first.')}
{q('What about state sales taxes?', 'They come on top. A combined rate well above 20% invites evasion, so the estimate assumes 15% of the tax due is not paid, and the <a href="try.html">try-it page</a> lets you assume worse.')}
{q('Can one Congress bind the next?', 'Only by amending the Constitution. A cap set by ordinary law can be raised by ordinary law.')}
</div>
<p><a href="plan-summary.pdf">Download the two-page brief (PDF)</a></p>''')
page('plan.html', f'The Plan: Debt-Free by {YEAR}',
     f'One {TAX}% sales tax, a hard spending cap, bonds for Social Security and Medicare contributions, and no debt by {YEAR}.', plan)

# ------------------------------------------------------------------ 3. The numbers
base_rows = [(n, f'{v:,.0f}') for n, v in m.BASE_LINES] + [('<strong>Taxable base</strong>', f'<strong>{m.BASE:,.0f}</strong>'),
             (f'Less 15% not paid ({pct(m.COMPLIANCE, 0)} compliance)', f'{-m.BASE * (1 - m.COMPLIANCE):,.0f}'),
             ('<strong>Base that pays</strong>', f'<strong>{m.BASE * m.COMPLIANCE:,.0f}</strong>')]
need_rows = []
for label, kw in (('As estimated (85% paid)', {}), ('Worse evasion (75% paid)', {'compliance': 0.75}),
                  ('Health care Medicare and Medicaid pay for drops out of the base', {'gov_health': False}),
                  ('If earned veterans’ and federal retirement benefits were not paid', {'level': 0.2})):
    need_rows.append([label] + [f'{m.rate_needed(2072, rate=r, **kw):.1f}%' for r in (0.01, 0.02, 0.034, 0.044)])
sched_years = [r for r in ROWS if r['year'] <= 2036]
sched = [(r['year'], f'{r["revenue"]:.2f}', f'{r["spending"]:.2f}', f'{r["interest"]:.2f}', f'{r["redeemed"]:.2f}',
          f'{r["assets"]:.2f}', f'{r["debt"]:.1f}') for r in sched_years]
marks = [(r['year'], f'${r["debt"]:.1f}T') for r in ROWS if r['year'] in (2046, 2056, 2066, YEAR)]
numbers = head('The numbers', 'Check our work',
               'The tax base, the rate, the schedule and the weak points, with a spreadsheet you can change.',
               '<div class="btn-row"><a class="btn btn-primary" href="plan-model.xlsx">Download the spreadsheet</a></div>') + article(f'''
<h2 id="tax-base">The tax base</h2>
<p>The first version of this plan taxed about $18 trillion of consumer spending. That official total includes things no register collects. Rebuilt from 2025 figures, in billions of dollars (<a href="https://fred.stlouisfed.org/release/tables?eid=44183&rid=53">BEA Table 2.4.5</a>):</p>
{table(['Line', '$ billions'], base_rows)}
<p>That is {pct(m.BASE * m.COMPLIANCE / m.OLD_BASE, 0)} of the revenue first assumed at any rate. At 10%, even with 1% interest, debt would not be gone until {TEN_YEAR}. Compliance is set at the <a href="https://irs.gov/newsroom/irs-releases-2022-tax-gap-projections-voluntary-compliance-rate-among-taxpayers-remains-steady">IRS voluntary rate for 2022</a>, which measures today’s taxes, not a new sales tax.</p>

<h2 id="rate">The rate needed to be debt-free by 2072</h2>
{table(['Case', 'Interest 1%', '2%', '3.4% (today)', '4.4% (CBO)'], need_rows)}

<h2 id="schedule">The first ten years</h2>
<p>A {TAX}% tax {RATE_CASE}. $ trillions; Year 1 is fiscal 2027. Debt opens at $73.7 trillion: $40.17 trillion owed at September 30, 2026, plus $33.5 trillion of contributor bonds.</p>
{table(['Year', 'Tax revenue', 'Spending', 'Interest', 'Bonds paid out', 'Asset sales', 'Debt'], sched)}
<p>Bonds paid out are borrowing that replaces borrowing, so they do not change the total.</p>
<h3>Later years</h3>
{table(['Year', 'Debt'], marks)}

<h2 id="interest">Interest rates</h2>
<p>The first version needed the whole debt refinanced at 1%. The average rate today is about 3.4%, and nothing in the plan can set it. The plan now works at 3.4% by charging a higher tax. Contributor bonds grow at 2.5%, or the market rate if that is lower. Lower rates are upside, not a requirement. The arguments for and against rates near 1%, including Japan and the Federal Reserve’s independence, are weaker than the plan should rest on.</p>

<h2 id="limits">What could break this</h2>
<ul>
<li><strong>The cuts.</strong> Defense falls more than 60% by Year 4 and most other programs end. Without them the rate is far higher.</li>
<li><strong>Earned benefits.</strong> About $425 billion a year, held flat after Year 10. If it grew 3.5% a year instead, the rate needed at 3.4% would be {m.rate_needed(2072, rate=0.034, extra_growth=0.035):.1f}%.</li>
<li><strong>Behavior.</strong> People may buy less or avoid more as the rate rises. The model does not estimate this.</li>
<li><strong>Who pays.</strong> No estimate by income group, and no rebate.</li>
<li><strong>Health care.</strong> The base counts care now paid by Medicare and Medicaid as if households keep buying it.</li>
<li><strong>Growth.</strong> Surpluses must grow 3.93% a year after Year 10, for decades, through recessions.</li>
<li><strong>Transition.</strong> Price effects of switching taxes and state administration are not modeled.</li>
<li><strong>Bond ages.</strong> The payout schedule uses five-year birth groups from our <a href="https://github.com/Chris-Crossett/crossett-site/tree/main/data/ledger">ledger estimate</a>.</li>
</ul>
<p>Think a figure is wrong? <a href="act.html#challenge">Try to break it</a>.</p>
<p><a href="sources.html">All sources</a> · Model code: <a href="https://github.com/Chris-Crossett/crossett-site/blob/main/tools/rebuilt_model.py">rebuilt_model.py</a></p>''')
page('numbers.html', 'The Numbers: Tax Base, Rate and Schedule',
     'The taxable base line by line, the sales tax rate needed at each interest rate, the schedule, and a spreadsheet.', numbers)

# ------------------------------------------------------------------ 4. Try it
def rng(i, label, lo, hi, step, val):
    return (f'<div class="field"><label for="{i}">{label}: <strong id="{i}-v"></strong></label>'
            f'<input type="range" id="{i}" min="{lo}" max="{hi}" step="{step}" value="{val}"></div>')


def box(i, label, on):
    return f'<div class="field"><label><input type="checkbox" id="{i}"{" checked" if on else ""}> {label}</label></div>'


money = lambda i, label, hint: (f'<div class="field"><label for="{i}">{label}</label><div class="money"><input id="{i}" name="{i}" '
                                f'inputmode="decimal" autocomplete="off" placeholder="0"></div><span class="hint">{hint}</span></div>')
tryit = head('Try it', 'Balance it yourself', 'Move the levers. Payoff year, debt and the rate needed update as you go.') + f'''
<section class="section"><div class="wrap">
<div class="calc">
<form class="calc-form" id="levers" onsubmit="return false" data-tax="{TAX}" data-rate="{RATE * 100:g}">
{rng("tax", "Sales tax rate", 8, 35, 0.5, TAX)}
{rng("rate", "Average interest on the debt", 1, 6, 0.1, f"{RATE * 100:g}")}
<div class="field"><label for="level">Government beyond defense</label><select id="level">
<option value="0.625">$625 billion: the plan, with earned veterans’ and federal retirement</option><option value="0.2">$200 billion: core government only</option><option value="0.9">$900 billion: a broader core</option></select></div>
{rng("compliance", "Share of the tax actually paid", 65, 100, 1, 85)}
{rng("assets", "Federal asset sales, $ trillions", 0, 4, 0.1, 2.1)}
{rng("overrun", "Spending above the cap from Year 11, $ billions a year", 0, 1000, 50, 0)}
{box("bonds", "Pay contributors by bond at 67 (off: all cash in four years)", True)}
{box("health", "Count health care now paid by Medicare and Medicaid", True)}
{box("trigger", "Automatic trigger: up to 3 more points if debt falls behind", False)}
<button type="button" class="btn btn-primary" id="reset">Back to the plan</button>
</form>
<div class="calc-result" aria-live="polite">
<p class="result-caption">Debt-free in</p><div class="result-hero" id="r-year"></div>
<div id="r-lines"></div>
</div>
</div>
<div class="chart-container"><div class="chart-title">National debt under your settings</div><div class="chart tall" id="tryChart"></div></div>

<h2 id="household">What would your household pay?</h2>
<div class="calc">
<form class="calc-form" data-calc data-output="calc-out" data-tax="{TAX}" novalidate>
{money("spend", "Monthly spending, everything", "Include rent. Leave out mortgage payments, savings and taxes.")}
{money("groceries", "Of that, groceries", "Food and drink to eat at home. Exempt.")}
{money("income", "Federal income tax per month", "From your pay stub, or last year’s Form 1040 total divided by 12.")}
{money("payroll", "Social Security and Medicare tax per month (optional)", "These end under the plan.")}
</form>
<div class="calc-result" aria-live="polite"><div id="calc-out"></div></div>
</div>
<p class="chart-source">An estimate from your own numbers, not tax advice. Excludes state taxes, price changes and benefits you would lose. Nothing you type leaves your browser.</p>
</div></section>'''
page('try.html', 'Try It: Balance the National Debt Yourself',
     'Change the sales tax rate, interest, spending and compliance and see when the debt is paid off.',
     tryit, CHART_SCRIPTS + ('js/try.js', 'js/calculator.js'))

# ------------------------------------------------------------------ 5. Take action
letter = ('I am writing about the national debt, now over $40 trillion. Will you cosponsor a resolution to bring the deficit '
          'to 3% of GDP, and a bipartisan fiscal commission, in the new Congress? Please send me your answer and your plan.')
act = head('Take action', 'Ask for a plan', 'A new Congress meets in January 2027. Ask your members early what they will sponsor.') + article(f'''
<h2 id="congress">1. Write to your members of Congress</h2>
<p><a href="https://www.house.gov/representatives/find-your-representative">Find your Representative</a> · <a href="https://www.senate.gov/senators/senators-contact.htm">Find your Senators</a></p>
<p>Two measures had sponsors from both parties in 2025–2026 and need to be filed again: the 3% of GDP deficit resolution and the <a href="https://www.crfb.org/blogs/beyond-gridlock-bipartisan-fiscal-solutions">Fiscal Commission Act</a>. Neither endorses this plan; both are first steps.</p>
<p>Copy this and put it in your own words:</p>
<blockquote id="letter">{letter}</blockquote>
<p><button class="btn btn-primary" type="button" onclick="navigator.clipboard.writeText(document.getElementById('letter').textContent).then(()=>this.textContent='Copied')">Copy the letter</button></p>
<h2 id="share">2. Share it</h2>
<p><a href="plan-summary.pdf">Two-page brief (PDF)</a> · <a href="mailto:?subject=A%20plan%20to%20pay%20off%20the%20national%20debt&amp;body=https%3A%2F%2Fchris.crossett.net%2F">Send by email</a></p>
<h2 id="challenge">3. Try to break it</h2>
<p>If a figure or assumption is wrong, <a href="mailto:chris@crossett.net?subject=A%20problem%20with%20the%20numbers">tell Chris</a>. Errors get fixed and noted. The <a href="plan-model.xlsx">spreadsheet</a> shows every step.</p>
<h2 id="contact">4. Get in touch</h2>
<p><a href="mailto:chris@crossett.net">chris@crossett.net</a> · <a href="about.html">About Chris</a></p>''')
page('act.html', 'Take Action on the National Debt', 'Write to Congress, share the brief, and test the numbers.', act)

page('other-ideas.html', 'Other Ideas', 'Ideas about money and government that are not part of the debt plan.',
     head('Other ideas', 'Separate from the debt plan', 'None of these affects the tax, the spending schedule or the payoff figures.') + article('''
<h2>Term limits</h2><p>Five terms (10 years) for the House and two (12 years) for the Senate.</p>
<h2>Security agencies</h2><p>Combine Homeland Security, the CIA and the FBI under the Defense Department.</p>
<h2>Money</h2><ul><li>Recognize cryptocurrencies as legal tender.</li><li>Replace $1 and $5 bills with coins, and end the 1-cent coin.</li><li>A smart “coin card” for pocket change.</li></ul>
<h2>The Federal Reserve</h2><p>After the debt is paid off, end the Federal Reserve, liquidate its assets and base the money supply on a rules-based system using Bitcoin and other cryptocurrencies.</p>'''))

# ------------------------------------------------------------------ retired pages
MOVED = {'federal-reform.html': 'plan.html', 'federal-taxes.html': 'plan.html', 'national-sales-tax.html': 'numbers.html#tax-base',
         'federal-spending.html': 'numbers.html#schedule', 'another-option.html': 'try.html', 'calculator.html': 'try.html#household',
         'faq.html': 'plan.html#questions', 'contact.html': 'act.html#contact', 'why-1-percent.html': 'numbers.html#interest',
         'non-financial-changes.html': 'other-ideas.html'}
for old, new in MOVED.items():
    (ROOT / old).write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>This page has moved</title>
<meta http-equiv="refresh" content="0; url={new}"><meta name="robots" content="noindex">
<link rel="canonical" href="https://chris.crossett.net/{new.split("#")[0]}"></head>
<body><p>This page has moved to <a href="{new}">{new}</a>.</p></body></html>
''', encoding='utf-8')

# ------------------------------------------------------------------ header and footer
NAV = [('index.html', 'The problem'), ('plan.html', 'The plan'), ('numbers.html', 'The numbers'), ('try.html', 'Try it')]
hdr = (ROOT / 'tools/partials/header.html').read_text(encoding='utf-8')
a, b = hdr.index('<ul>'), hdr.index('</nav>')
items = ''.join(f'        <li><a href="{h}">{t}</a></li>\n' for h, t in NAV)
hdr = hdr[:a] + '<ul>\n' + items + '        <li><a href="act.html" class="nav-cta">Take action</a></li>\n      </ul>\n    ' + hdr[b:]
(ROOT / 'tools/partials/header.html').write_text(hdr, encoding='utf-8')

links = lambda pairs: ''.join(f'          <li><a href="{h}">{t}</a></li>\n' for h, t in pairs)
(ROOT / 'tools/partials/footer.html').write_text(f'''<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-about">
        <a href="index.html" class="brand">Chris <span>Crossett</span></a>
        <p>A sourced plan to replace federal taxes with one national sales tax and retire the national debt.</p>
      </div>
      <div>
        <h2>The plan</h2>
        <ul>
{links(NAV + [('act.html', 'Take action')])}        </ul>
      </div>
      <div>
        <h2>Background</h2>
        <ul>
{links([('smaller-government.html', 'A smaller government'), ('privatization.html', 'Asset sales'), ('founders.html', 'The Founders on debt'), ('sources.html', 'Sources')])}        </ul>
      </div>
      <div>
        <h2>More</h2>
        <ul>
{links([('about.html', 'About'), ('other-ideas.html', 'Other ideas'), ('plan-summary.pdf', 'Two-page brief (PDF)'), ('plan-model.xlsx', 'Spreadsheet')])}        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <span>&copy; 2026 Chris Crossett</span>
      <span>See <a href="sources.html">Sources</a>.</span>
    </div>
  </div>
</footer>
<script src="js/main.js"></script>
''', encoding='utf-8')

(ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'  <url><loc>https://chris.crossett.net/{p}</loc><lastmod>2026-12-25</lastmod></url>\n' for p in
              ['', 'plan.html', 'numbers.html', 'try.html', 'act.html', 'about.html', 'founders.html', 'sources.html', 'privatization.html',
               'other-ideas.html', 'plan-summary.pdf'] + sorted(f.name for f in ROOT.glob('smaller-*.html')))
    + '</urlset>\n', encoding='utf-8')
subprocess.run([sys.executable, '-B', str(ROOT / 'tools/build.py')], check=True)
