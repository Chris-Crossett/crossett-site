#!/usr/bin/env python3
"""Render the two-page brief (plan-summary.pdf) and the share image. Needs Node with Playwright."""
import pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import rebuilt_model as m

c = m.CASES[m.HEADLINE]
rows = m.run(**c)
year = m.payoff(rows)
low, today = m.rate_needed(2072, rate=0.01), m.rate_needed(2072, rate=0.034)
when = 'at today’s 3.4% average interest rate' if m.HEADLINE == 'today' else 'if interest falls to 1%'

CSS = '''@font-face{font-family:Inter;src:url(../../fonts/inter-var.woff2) format("woff2");font-weight:100 900}
@font-face{font-family:SS4;src:url(../../fonts/source-serif-4-var.woff2) format("woff2");font-weight:200 900}
@page{size:Letter;margin:0.6in 0.65in}body{margin:0;font:10.4pt/1.45 Inter,sans-serif;color:#1b2430}
h1{font:700 21pt/1.12 SS4,serif;margin:0 0 4pt}h2{font:700 12.5pt SS4,serif;color:#0f3d75;margin:13pt 0 4pt}p{margin:0 0 6pt}ul{margin:0 0 6pt;padding-left:14pt}
table{width:100%;border-collapse:collapse;font-size:9.4pt;font-variant-numeric:tabular-nums}td,th{border-bottom:1px solid #dde2e8;padding:3pt 4pt;text-align:right}td:first-child,th:first-child{text-align:left}
.sub{color:#4a5563}.break{break-before:page}.foot{border-top:1px solid #dde2e8;margin-top:10pt;padding-top:5pt;font-size:8.4pt;color:#4a5563}'''

need = ''.join('<tr><td>%s</td>%s</tr>' % (n, ''.join(f'<td>{m.rate_needed(2072, rate=r, **kw):.1f}%</td>' for r in (0.01, 0.02, 0.034, 0.044)))
               for n, kw in (('As estimated', {}), ('Worse evasion (75% paid)', {'compliance': 0.75}), ('Without earned retirement benefits', {'level': 0.2})))
sched = ''.join(f'<tr><td>{r["year"]}</td><td>{r["revenue"]:.2f}</td><td>{r["spending"]:.2f}</td><td>{r["interest"]:.2f}</td><td>{r["debt"]:.1f}</td></tr>' for r in rows[:10])

brief = f'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><title>Debt-free by {year}: a two-page brief</title><style>{CSS}</style></head><body>
<h1>Debt-free by {year}: one tax, a hard cap, an honest ledger</h1>
<p class="sub">A two-page brief · Chris Crossett, 25-year accounting and finance professional, MBA · chris.crossett.net</p>
<h2>The problem</h2>
<p>Federal debt passed $40 trillion in 2026. That year the government spent $7.4 trillion, collected $5.4 trillion and paid $1.14 trillion in net interest, more than defense. The Social Security trust funds are projected to run out in 2034, cutting benefits about 17%.</p>
<h2>The proposal</h2>
<ul>
<li><b>One tax.</b> A {c["tax"]}% national sales tax, groceries exempt, replaces income, payroll, corporate, excise and estate taxes.</li>
<li><b>A constitutional spending cap.</b> Defense at $0.35 trillion by Year 4, then 3% of GDP; $0.20 trillion of other government; Medicaid ends. Veterans’ compensation and federal retirement already earned (about $425 billion a year) are still paid.</li>
<li><b>An honest ledger.</b> What people paid into Social Security and Medicare, less what they received ($33.5 trillion, estimated), becomes a bond in their name, paid into an IRA or HSA at 67. Both programs then close.</li>
<li><b>Retire the debt.</b> $2.1 trillion of asset sales and every surplus go to it.</li>
</ul>
<h2>A test within ten years</h2>
<p>A deficit under 3% of GDP, from about 6% today.</p>
<h2>The rate is what the arithmetic needs</h2>
<p>Sales tax rate needed to be debt-free by 2072, by average interest rate:</p>
<table><tr><th>Case</th><th>1%</th><th>2%</th><th>3.4% today</th><th>4.4%</th></tr>{need}</table>
<p>The headline {c["tax"]}% is {when}.</p>
<h2 class="break">The first ten years ($ trillions, fiscal years)</h2>
<table><tr><th>Year</th><th>Tax revenue</th><th>Spending</th><th>Interest</th><th>Debt</th></tr>{sched}</table>
<p class="sub">Debt includes the contributor bonds from day one ($73.7 trillion opening).</p>
<h2>How the tax base was built</h2>
<p>Of $20.9 trillion of 2025 consumer spending (BEA), we remove homeowners’ notional rent, free banking services, nonprofits’ own consumption, groceries and net spending abroad, leaving $15.6 trillion, and assume 15% of the tax is not paid.</p>
<h2>What could break it</h2>
<ul>
<li>The spending cuts are very deep, and most of the plan depends on them.</li>
<li>A sales tax falls harder on lower incomes. There is no rebate in the plan yet.</li>
<li>A high rate, plus state sales taxes, invites avoidance beyond what is assumed.</li>
<li>Earned benefits are held flat after Year 10. If they grow, the rate rises.</li>
<li>Surpluses must grow for decades, through recessions.</li>
</ul>
<h2>What we ask</h2>
<p>Cosponsor a 3%-of-GDP deficit goal and a bipartisan fiscal commission in the 120th Congress, and put this plan, and every alternative, to the same published arithmetic.</p>
<div class="foot">Estimates from our own model, not official scores. Sources, model code and a spreadsheet: chris.crossett.net/numbers.html</div>
</body></html>'''

og = f'''<!DOCTYPE html><meta charset="UTF-8"><style>{CSS}
body{{width:1200px;height:630px;background:#0c1117;color:#f3f5f8;box-sizing:border-box;padding:110px 120px;font-size:30px}}
.e{{color:#f0b54a;letter-spacing:.14em;font-size:22px}}.h{{font:600 100px/1.15 SS4,serif;margin:40px 0}}.h b{{color:#f0b54a;font-weight:600}}</style>
<body><div class="e">THE PLAN</div><div class="h">$40 Trillion → <b>Zero</b><br>by {year}</div><div>One {c["tax"]}% national sales tax and a hard spending cap.</div><div class="e" style="margin-top:60px;text-align:right">CHRIS.CROSSETT.NET</div></body>'''

tmp = ROOT / 'tools' / 'summary'
(tmp / 'plan-summary.html').write_text(brief, encoding='utf-8')
(tmp / 'og-image.html').write_text(og, encoding='utf-8')
RENDER = """
const { chromium } = require('playwright');
const root = process.argv[1];
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
  await page.goto('file://' + root + '/tools/summary/og-image.html');
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: root + '/og-image.png' });
  await page.goto('file://' + root + '/tools/summary/plan-summary.html');
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: root + '/plan-summary.pdf', preferCSSPageSize: true, printBackground: true });
  await browser.close();
})();
"""
subprocess.run(['node', '-e', RENDER, str(ROOT)], check=True)
(tmp / 'og-image.html').unlink()
