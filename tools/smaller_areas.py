#!/usr/bin/env python3
"""Writes the area pages under A Smaller Government (smaller-*.html).

Edit AREAS below, then run:  python3 tools/smaller_areas.py && python3 tools/build.py
Amounts are $ billions. FY2026 figures are Treasury net outlays, rounded and
grouped by this site. Year 1 targets add up to $275B and later targets to $200B,
outside the two earned-benefit areas (Option B).
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Each area: slug, name, FY2026, Year 1, Year 2 on (None = paid as due), summary,
# parts [(name, $B)], keeps, ends or moves, laws, phases (4), people affected / risks.
AREAS = [
 dict(slug='veterans-care', name='Veterans health care and other veterans programs', short='Veterans Affairs, other than compensation and pensions',
  now=192, y1=55, later=40,
  summary='Veterans with service-connected conditions keep care, bought from private providers with a voucher. The federal hospital system winds down.',
  parts=[('Health care: medical services, support and facilities',113),('Education and readjustment benefits',18),('Home loan program',4),('Administration, technology and other',57)],
  keeps=['Care for service-connected conditions','Education benefits already earned','Claims processing for compensation'],
  ends=['VA-run hospitals and clinics, closed or transferred region by region','New education benefit commitments','New home loan guarantees'],
  laws='Title 38 of the U.S. Code sets eligibility and the VA health system. Congress has to amend it.',
  phases=['Audit enrollment by priority group and service-connected rating. Set the voucher terms. Freeze new construction.','Open vouchers to all service-connected veterans. Move care without a service connection to other coverage. Stop new loan guarantees.','Close or transfer hospitals where private capacity exists. Keep federal centers only where it does not, such as spinal cord injury and blast rehabilitation.','Finish transfers, sell surplus property and fold what remains into one small benefits and care agency.'],
  risks='Rural veterans may have few private providers. Specialized care for amputation, spinal injury and post-traumatic stress needs a named replacement before any site closes.',
  staff='Veterans Affairs as a whole would go from about 445,000 employees to 150,000.'),
 dict(slug='income-aid', name='Food, income, housing and unemployment aid', short=None,
  now=501, y1=15, later=0,
  summary='Federal aid programs end and each state decides what to replace, with its own taxes. This is the largest cut and the hardest one.',
  parts=[('SNAP (food assistance)',95),('School meals',33),('WIC',8),('Supplemental Security Income',70),('Refundable tax credits',100),('TANF, child care, foster care and family services',72),('Housing and Urban Development',68),('Labor, mostly unemployment insurance',55)],
  keeps=['A one-year wind-down fund for people already enrolled','Records and data handed to the states'],
  ends=['SNAP, school meals and WIC grants','SSI payments','Refundable credits, which end with the income tax','TANF, child care and foster care grants','Rent vouchers and public housing funding','Federal unemployment funding and rules'],
  laws='The Food and Nutrition Act, the National School Lunch Act, the Social Security Act (SSI, TANF, foster care, unemployment), the U.S. Housing Act of 1937 and the Internal Revenue Code (credits).',
  phases=['Give states formal notice. Publish each state’s current federal dollars by program. Stop new multi-year housing commitments.','Pass the repeal package with the sales tax. Pay only the wind-down fund. Credits end with the last income tax year.','States run whatever they choose to replace. Public housing is transferred to local authorities or sold with tenant protections.','Close out remaining contracts and the last federal payments.'],
  risks='Tens of millions of people use these programs. A one-year wind-down is very short for states to legislate and fund replacements, especially for disabled people on SSI and families with housing vouchers. A longer ramp costs part of the payoff schedule.',
  staff='Most staff sit in Agriculture, Housing, Labor and the Social Security Administration, which closes.'),
 dict(slug='health', name='Other health programs', short='Other health: marketplace subsidies, NIH, CDC, FDA and more',
  now=243, y1=18, later=10,
  summary='Federal subsidies for insurance end. A small agency keeps outbreak response and drug and food safety, partly paid for by fees.',
  parts=[('Marketplace premium subsidies, net',126),('Children’s Health Insurance Program',25),('National Institutes of Health',46),('Health Resources and Services Administration',15),('Indian Health Service',10),('Centers for Disease Control and Prevention',10),('Substance abuse and mental health grants',8),('Food and Drug Administration, net of fees',3)],
  keeps=['Outbreak surveillance and response','Drug, device and food approval, with higher user fees','A transition path for Indian Health Service obligations'],
  ends=['Premium subsidies','CHIP matching funds','Most research grants','Community health and behavioral health grants'],
  laws='Internal Revenue Code section 36B (premium credits), Title XXI of the Social Security Act (CHIP) and the Public Health Service Act. Treaty and trust duties govern Indian health.',
  phases=['Notice to insurers, states and grantees. No new multi-year research grants. Consult tribes.','End subsidies at a plan-year boundary. Merge surveillance and safety work into one agency. Raise FDA user fees.','Run off existing research grants. Universities, industry and foundations take over funding.','Settle the long-term arrangement for tribal health and close remaining offices.'],
  risks='Ending subsidies raises premiums for people who buy their own coverage. Cutting research funding has effects that show up years later. Indian health care carries legal obligations that may not allow the target.',
  staff='Health and Human Services would go from about 73,000 employees to 15,000.'),
 dict(slug='transportation', name='Transportation', short=None,
  now=124, y1=6, later=0,
  summary='Highways and transit return to the states. Air traffic control moves to a nonprofit paid for by the people who fly.',
  parts=[('Highways',66),('Federal Aviation Administration',26),('Transit',21),('Rail',7),('Other',4)],
  keeps=['Safety rules for aviation, pipelines and hazardous materials, funded by fees'],
  ends=['Federal highway, transit and airport grants','Federal fuel taxes, already replaced by the sales tax','Rail subsidies'],
  laws='Title 23 (highways) and Title 49 (transportation) of the U.S. Code, and the laws authorizing the Highway and Airport trust funds.',
  phases=['No new discretionary grants. Charter the air traffic nonprofit. Give states their highway baseline.','Highway and transit programs move to states, which set their own fuel taxes or tolls.','Air traffic control transfers to the nonprofit with user fees, on the Canadian model. Amtrak assets are sold or handed to state compacts.','Close the remaining grant offices. Keep a small safety regulator.'],
  risks='Large rural states have many road miles and few taxpayers. Interstate quality may diverge without a shared standard.',
  staff='Transportation would go from about 53,000 employees to 5,000.'),
 dict(slug='education', name='Education', short=None,
  now=75, y1=4, later=0,
  summary='The Department of Education closes. Schools are funded by states and localities, and new federal student lending stops.',
  parts=[('Student loans (direct and guaranteed)',50),('Student aid, mainly Pell grants',41),('K-12 grants to high-poverty schools',19),('Special education',15),('Other grants and programs',14),('Loan re-estimates and other offsets',-64)],
  keeps=['Servicing or sale of existing loans, handled by Treasury','Civil rights enforcement, moved to Justice'],
  ends=['New student loans and Pell grants','K-12 and special education grants','The department itself'],
  laws='The Higher Education Act, the Elementary and Secondary Education Act, the Individuals with Disabilities Education Act and the Department of Education Organization Act.',
  phases=['Notice to states and colleges. Honor the current award year. Value the loan portfolio.','Stop new loans and grants. States take over K-12 funding, including special education.','Sell loan portfolios where the price beats holding them. Move civil rights work to Justice.','Close the department and leave loan run-off with Treasury.'],
  risks='Federal law guarantees students with disabilities certain services; states would need their own guarantee. The loan portfolio may sell only at a large discount.',
  staff='About 2,300 employees today.'),
 dict(slug='homeland', name='Homeland Security', short=None,
  now=110, y1=58, later=50,
  summary='The border, immigration and the Coast Guard stay. Airports pay for screening and states take the lead on disasters.',
  parts=[('Customs and Border Protection',29),('FEMA, mostly disaster relief',33),('Immigration and Customs Enforcement',22),('Coast Guard',14),('Transportation Security Administration',8),('Citizenship and Immigration Services',6),('Secret Service',4),('Management, other and fee offsets',-6)],
  keeps=['Border and port security','Immigration enforcement and processing','Coast Guard','Secret Service','Cybersecurity for federal systems'],
  ends=['Federal airport screeners, replaced by private screening paid by airports','Most preparedness grants','Routine disaster funding, moved to states'],
  laws='The Homeland Security Act, the Stafford Act (disasters) and the Aviation and Transportation Security Act (screening).',
  phases=['Freeze grants. Inventory overlap with Justice and Defense.','Expand private airport screening. Raise the threshold for federal disaster declarations.','Finish the screening handoff. States set up pooled disaster reserves. Merge headquarters functions.','Combine security agencies with intelligence functions under Defense, as proposed in Non-Financial Reforms.'],
  risks='One large hurricane or earthquake can exceed a state’s reserves. A federal backstop for catastrophes would add cost in bad years.',
  staff='Homeland Security would go from about 226,000 employees to 140,000.'),
 dict(slug='justice-courts', name='Justice, courts and Congress', short=None,
  now=62, y1=39, later=35,
  summary='Core functions of the Constitution stay. Grants to state and local police and overlapping agencies go.',
  parts=[('Justice Department',45),('Federal courts',10),('Congress and its agencies',7)],
  keeps=['Federal courts','U.S. Attorneys and core litigation','FBI and federal prisons','Congress'],
  ends=['Grants to state and local police','Duplicate law enforcement units','Some support offices of Congress'],
  laws='Annual appropriations, plus the statutes creating grant programs. Judges’ pay cannot be reduced while they serve.',
  phases=['Freeze grant awards. Map duplicated investigative work.','End most grants. Cut headquarters and legislative branch budgets.','Fold drug and firearms enforcement into the FBI. Review federal crimes that states can prosecute.','Settle prison capacity and court staffing at the new caseload.'],
  risks='Court and prison workloads do not fall just because budgets do. Narrowing federal criminal law has to come first.',
  staff='Justice would go from about 107,000 employees to 85,000.'),
 dict(slug='foreign-affairs', name='State Department and foreign aid', short=None,
  now=49, y1=17, later=15,
  summary='Diplomacy and consular services stay. Most foreign aid ends.',
  parts=[('State Department',29),('International assistance programs',20)],
  keeps=['Embassies and consulates','Passports and visas, funded by fees','Treaty commitments'],
  ends=['Most development and health aid','Most voluntary contributions to international bodies','Grant military financing, unless a signed commitment requires it'],
  laws='The Foreign Assistance Act, the Arms Export Control Act and annual appropriations.',
  phases=['Inventory signed commitments. No new multi-year aid.','End discretionary aid. Raise consular fees to cover cost.','Close or combine small posts. Run off remaining awards.','Settle the permanent post network.'],
  risks='Sudden exits from health programs cost lives abroad and can cede influence to rivals. Allies with signed security commitments need notice.',
  staff='State would be a smaller, mostly fee-supported service.'),
 dict(slug='energy', name='Energy', short=None,
  now=52, y1=29, later=28,
  summary='Nuclear weapons and the cleanup of old weapons sites stay. Energy subsidies and most applied research end.',
  parts=[('Nuclear weapons',21),('Science research',8),('Defense environmental cleanup',7),('Energy efficiency and renewables',4),('Energy supply',3),('Other',9)],
  keeps=['Nuclear weapons and naval reactors','Cleanup the government is legally bound to do'],
  ends=['Energy subsidies and loan programs','Most applied research','Federal power marketing, sold or transferred'],
  laws='The Atomic Energy Act, the Department of Energy Organization Act and court-backed cleanup agreements with states.',
  phases=['Stop new loan guarantees and subsidy awards.','End applied programs. Offer national laboratories to universities and industry.','Sell power marketing assets. Move weapons work under Defense oversight.','Close what remains of the civilian department.'],
  risks='Cleanup deadlines are enforceable. National laboratories support both weapons and civilian science and are hard to split.',
  staff='About 13,000 employees today.'),
 dict(slug='tax-administration', name='Tax administration and other Treasury payments', short='Treasury tax administration and other',
  now=55, y1=12, later=8,
  summary='With no income or payroll tax, the IRS closes. A small agency collects the sales tax through the states.',
  parts=[('IRS operations',14),('Interest paid on tax refunds',10),('Other IRS payments and credits',31)],
  keeps=['A sales tax agency that works through state collectors','Audit and collection of prior income tax years until they close','Debt management and federal payments'],
  ends=['Income, payroll and corporate tax administration','Tax credit programs run through the tax code'],
  laws='The Internal Revenue Code is repealed and replaced by the National Sales Tax statute.',
  phases=['Draft the sales tax law and state collection agreements.','Start collecting the sales tax. File the last income tax returns the following spring.','Finish audits and refunds for old years.','Close the IRS and keep the small agency.'],
  risks='Collecting a new national tax on time is the plan’s single biggest dependency. Refunds and disputes on old years run past Year 1.',
  staff='Treasury would go from about 84,000 employees to 20,000.'),
 dict(slug='agriculture-science', name='Agriculture, natural resources, commerce and science', short='Other agriculture, Interior, Commerce, EPA, NASA, science, SBA, Corps of Engineers',
  now=184, y1=22, later=14,
  summary='Farm and business support ends and much land moves to the states. Weather, patents, the census and basic safety rules stay.',
  parts=[('Agriculture, other than food aid',81),('NASA',23),('EPA',17),('Interior',16),('Commerce',15),('Small Business Administration',12),('Corps of Engineers',11),('National Science Foundation',9)],
  keeps=['Weather forecasting','Patents and trademarks, funded by fees','The census','Food inspection and basic environmental rules across state lines'],
  ends=['Crop insurance subsidies and farm payments','New SBA lending','Most research grants and crewed exploration spending','Water project construction'],
  laws='The Federal Crop Insurance Act, the farm bill, the Small Business Act, the major environmental laws and the statutes governing federal land.',
  phases=['Honor the current crop year. No new loans or projects.','End farm and business programs. Start land transfer talks with states.','Transfer land, parks and water projects, or lease them. Buy launch and satellite services commercially.','Merge the remaining work into one small department.'],
  risks='Farm income and land values adjust when support ends. States may not want land that costs more to manage than it earns, especially fire-prone forest.',
  staff='Agriculture would go from about 78,000 employees to 10,000, Interior from 60,000 to 20,000 and Commerce from 41,000 to 12,000.'),
 dict(slug='veterans-pensions', name='Veterans’ compensation and pensions', short=None,
  now=224, y1=None, later=None,
  summary='These are earned. Current awards are paid in full. Changes apply only to new claims.',
  parts=[('Compensation and pensions',224)],
  keeps=['Every existing award','Survivor benefits'],
  ends=['Nothing already awarded. Rules tighten for new claims only.'],
  laws='Title 38 of the U.S. Code.',
  phases=['Publish the count of recipients by rating and projected cost.','Keep paying. Draft updated rating rules for new claims.','Apply the new rules to new claims and improve accuracy reviews.','Report the cost each year against the plan.'],
  risks='Cost has grown quickly and may keep growing. The payoff years assume it is held flat, or grows 3.5% a year in the stress case.',
  staff='Claims staff stay within Veterans Affairs.'),
 dict(slug='federal-retirement', name='Federal and military retirement', short='Federal and military retirement and retiree health',
  now=201, y1=None, later=None,
  summary='Pensions already earned are paid. New hires get a savings plan and no pension.',
  parts=[('Civil service retirement, retiree health and related',136),('Military retirement and related',65)],
  keeps=['Earned pensions and retiree health coverage'],
  ends=['New pension accrual for new civilian and military hires'],
  laws='Title 5 (civil service) and Title 10 (military) of the U.S. Code.',
  phases=['Get an actuarial valuation of each plan.','Close pensions to new hires. Offer a matching savings plan.','Offer voluntary lump sums where they cost less than the pension.','Report the run-off each year.'],
  risks='Closing pensions can hurt military recruiting and retention. Savings arrive over decades, not in the first ten years.',
  staff='Handled by a small benefits office.'),
]

PHASE_NAMES = ['First 100 days', 'Year 1', 'Years 2 and 3', 'Years 4 and 5']


def money(n):
    return f'−{-n:,}' if n < 0 else f'{n:,}'


def check():
    paid = [a for a in AREAS if a['later'] is None]
    cut = [a for a in AREAS if a['later'] is not None]
    for a in AREAS:
        assert sum(v for _, v in a['parts']) == a['now'], a['slug']
    assert sum(a['y1'] for a in cut) == 275
    assert sum(a['later'] for a in cut) == 200
    assert sum(a['now'] for a in paid) == 425


def page(i, a, base):
    title = f"{a['name']} — A Smaller Government"
    if len(title) > 60:  # search results cut titles off at about 60 characters
        title = a['name']
    head = base
    head = head.replace('A Smaller Government — Three Ways to Cut the Rest', title)
    head = head.replace('A Smaller Government: Three Ways to Cut the Rest', title)
    head = re.sub(r'((?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*', lambda m: m.group(1) + a['summary'], head)
    head = re.sub(r'("description": ")[^"]*', lambda m: m.group(1) + a['summary'], head)
    head = head.replace('smaller-government.html"\n<', 'smaller-government.html"\n<')
    for key in ('og:url" content=', 'rel="canonical" href=', '"url": ', '"mainEntityOfPage": '):
        head = head.replace(f'{key}"https://chris.crossett.net/smaller-government.html"',
                            f'{key}"https://chris.crossett.net/smaller-{a["slug"]}.html"')
    ul = lambda xs: '<ul>\n' + '\n'.join(f'<li>{x}</li>' for x in xs) + '\n</ul>'
    parts = '\n'.join(f'    <tr><td>{n}</td><td>{money(v)}</td></tr>' for n, v in a['parts'])
    if a['later'] is None:
        stats = f"<p>Spending in fiscal 2026 was ${a['now']} billion. It is paid as due, outside the $200 billion core.</p>"
    else:
        cut = round(100 * (1 - a['later'] / a['now']))
        stats = ('<div class="table-scroll"><table>\n  <thead><tr><th>Fiscal 2026</th><th>Year 1</th><th>Year 2 on</th><th>Cut</th></tr></thead>\n'
                 f"  <tbody><tr><td>${a['now']}B</td><td>${a['y1']}B</td><td><strong>${a['later']}B</strong></td><td>{cut}%</td></tr></tbody>\n</table></div>")
    phases = '\n'.join(f'<li><strong>{n}:</strong> {t}</li>' for n, t in zip(PHASE_NAMES, a['phases']))
    prev, nxt = AREAS[i - 1] if i else None, AREAS[i + 1] if i + 1 < len(AREAS) else None
    link = lambda x, label: (f'<a href="smaller-{x["slug"]}.html"><div class="post-nav-label">{label}</div><div class="post-nav-title">{x["name"]}</div></a>'
                             if x else f'<a href="smaller-government.html#departments"><div class="post-nav-label">{label}</div><div class="post-nav-title">All areas</div></a>')
    body = f'''<main id="main">
<header class="page-head">
  <div class="wrap narrow">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a> <span aria-hidden="true">›</span> <a href="smaller-government.html">A Smaller Government</a> <span aria-hidden="true">›</span> {a['name']}</nav>
    <p class="eyebrow">A Smaller Government</p>
    <h1>{a['name']}</h1>
    <p class="lede">{a['summary']}</p>
  </div>
</header>
<section class="article"><div class="wrap"><div class="article-content">
{stats}
<p>Targets and timing are proposals, not official estimates. Across all areas, Year 1 targets add to $275 billion, which with $425 billion of earned benefits matches the $700 billion in <a href="plan.html">The 10-Year Plan</a>. From Year 2 the total is $625 billion, <a href="smaller-government.html#options">Option B</a>.</p>

<h2>Where the money goes now</h2>
<div class="table-scroll"><table>
  <thead><tr><th>Fiscal 2026</th><th>$ billions</th></tr></thead>
  <tbody>
{parts}
    <tr><td><strong>Total</strong></td><td><strong>{money(a['now'])}</strong></td></tr>
  </tbody>
</table></div>
<p>Treasury net outlays, grouped and rounded for this page.<sup><a href="sources.html#small-2" class="footnote-ref" role="doc-noteref">2</a></sup></p>

<h2>What stays</h2>
{ul(a['keeps'])}

<h2>What ends or moves</h2>
{ul(a['ends'])}

<h2>Phases</h2>
<ol>
{phases}
</ol>

<h2>Law that has to change</h2>
<p>{a['laws']}</p>

<h2>People</h2>
<p>{a['staff']}</p>

<h2>Risks to settle first</h2>
<p>{a['risks']}</p>

<div class="post-nav">
  {link(prev, '← Previous')}
  {link(nxt, 'Next →')}
</div>
</div></div></section>
'''
    return head[:head.index('<main id="main">')] + body + head[head.index('</main>'):]


def main():
    check()
    base = (ROOT / 'smaller-government.html').read_text(encoding='utf-8')
    for i, a in enumerate(AREAS):
        (ROOT / f"smaller-{a['slug']}.html").write_text(page(i, a, base), encoding='utf-8')

    # Link each row of the main table to its page.
    main_page = base
    for a in AREAS:
        label = a['short'] or a['name']
        linked = f'<strong><a href="smaller-{a["slug"]}.html">{label}</a></strong>'
        if linked not in main_page:
            assert f'<strong>{label}</strong>' in main_page or f'<td>{label}' in main_page, label
            if f'<strong>{label}</strong>' in main_page:
                main_page = main_page.replace(f'<strong>{label}</strong>', linked)
            else:
                main_page = main_page.replace(f'<td>{label}', f'<td>{linked}', 1)
    (ROOT / 'smaller-government.html').write_text(main_page, encoding='utf-8')

    sitemap = (ROOT / 'sitemap.xml').read_text(encoding='utf-8')
    for a in AREAS:
        url = f"https://chris.crossett.net/smaller-{a['slug']}.html"
        if url not in sitemap:
            sitemap = sitemap.replace('</urlset>', f'  <url><loc>{url}</loc><lastmod>2026-12-25</lastmod><changefreq>monthly</changefreq><priority>0.6</priority></url>\n</urlset>')
    (ROOT / 'sitemap.xml').write_text(sitemap, encoding='utf-8')
    print(len(AREAS), 'area pages written')


if __name__ == '__main__':
    main()
