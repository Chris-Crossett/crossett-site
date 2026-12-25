#!/usr/bin/env python3
"""Write plan-model.xlsx: the rebuilt model with live formulas. Needs openpyxl."""
import pathlib, sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import rebuilt_model as m

BOLD = Font(bold=True)
INPUT = PatternFill('solid', fgColor='FFF2CC')
BLUE = Font(color='0000FF')


def main():
    case = m.CASES[m.HEADLINE]
    wb = Workbook()
    s = wb.active
    s.title = 'Inputs'
    inputs = [
        ('Sales tax rate (%)', case['tax'], 'tax'), ('Average interest on the debt', case['rate'], 'rate'),
        ('Bond growth rate, never above the market rate', m.BOND_RATE, 'bond'),
        ('Share of tax due that is paid', m.COMPLIANCE, 'comp'),
        ('Government beyond defense, $T (0.625 plan; 0.20 without earned benefits)', m.PLAN_LEVEL, 'level'),
        ('Asset sales over Years 1-4, $T', 2.1, 'assets'), ('Spending above the cap from Year 11, $T', 0, 'over'),
        ('Surplus growth after Year 10', m.old.LONG_RUN_GROWTH, 'g'),
        ('Pay contributors by bond at 67 (1 yes, 0 cash in four years)', 1, 'bonds'),
        ('Count Medicare/Medicaid-paid health care in base (1 yes, 0 no)', 1, 'health'),
    ]
    ref = {}
    s.append(['Inputs (yellow cells can be changed)'])
    s['A1'].font = Font(bold=True, size=14)
    for i, (label, value, key) in enumerate(inputs, 3):
        s.cell(i, 1, label)
        c = s.cell(i, 2, value)
        c.fill, c.font = INPUT, BLUE
        ref[key] = f'Inputs!$B${i}'
        if key in ('rate', 'bond', 'comp', 'g'):
            c.number_format = '0.00%'
    s['A15'], s['A16'], s['A17'] = 'Debt-free in fiscal year', 'Peak debt, $T', 'Debt at end of Year 10, $T'
    for r in (15, 16, 17):
        s.cell(r, 1).font = BOLD
    s.column_dimensions['A'].width, s.column_dimensions['B'].width = 68, 14
    s['A19'] = 'The automatic trigger is not in this workbook; use the website for that.'

    b = wb.create_sheet('Tax base')
    b.append(['2025, $ billions (BEA NIPA Table 2.4.5)', 'Amount'])
    for name, v in m.BASE_LINES:
        b.append([name, v])
    n = len(m.BASE_LINES)
    b.append(['Taxable base', f'=SUM(B2:B{n + 1})'])
    b.append(['Health care paid by Medicare and Medicaid, removed if switched off', f'=-{m.GOV_HEALTH}*(1-{ref["health"]})'])
    b.append(['Base that pays', f'=(B{n + 2}+B{n + 3})*{ref["comp"]}'])
    b.append(['Base the first version of the plan assumed', m.OLD_BASE])
    b.append(['Share of first-version revenue', f'=B{n + 4}/B{n + 5}'])
    share = f"'Tax base'!$B${n + 6}"
    b.column_dimensions['A'].width, b.column_dimensions['B'].width = 74, 14
    for row in b.iter_rows(min_row=2):
        row[1].number_format = '#,##0'
    b.cell(n + 6, 2).number_format = '0.0%'

    w = wb.create_sheet('Model')
    head = ['Fiscal year', 'Plan year', 'Scheduled surplus', 'Scheduled revenue at 10%', 'Tax collected', 'Added spending',
            'Operating surplus', 'Asset sales', 'Open market debt', 'Open bonds', 'Interest', 'Bond due (face share)',
            'Bonds paid out', 'Cash buyout', 'Close market debt', 'Close bonds', 'Total debt', 'Deficit']
    w.append(head)
    last = 2027 + 250
    for r, year in enumerate(range(2027, last), 2):
        i = year - 2027
        p = r - 1
        done = None if i == 0 else f'OR($Q{p}="",N($Q{p})=0)'
        wrap = lambda f: f'={f}' if done is None else f'=IF({done},"",{f})'
        sched = m.old.OPERATING[i] if i < 10 else f'=C{p}*(1+{ref["g"]})'
        rev = m.old.REVENUE[i] if i < 10 else f'=D{p}*(1+{m.old.REVENUE_GROWTH})'
        row = [year, i + 1, sched, rev,
               wrap(f'{ref["tax"]}/10*{share}*D{r}'),
               wrap(f'MAX(0,{ref["level"]}-{[0.7, 0.5, 0.35, 0.2][min(i, 3)]})' + (f'+{ref["over"]}' if i >= 10 else '')),
               wrap(f'C{r}+E{r}-D{r}-F{r}'),
               wrap(f'{ref["assets"]}/4' if i < 4 else '0'),
               f'={m.START}' if i == 0 else wrap(f'O{p}'),
               f'={m.BUYOUT}*{ref["bonds"]}' if i == 0 else wrap(f'IF(P{p}<0.000001,0,P{p})'),
               wrap(f'{ref["rate"]}*I{r}+MIN({ref["rate"]},{ref["bond"]})*J{r}'),
               m.SCHEDULE.get(year, 0),
               wrap(f'IF(J{r}>0,J{r}*(1+MIN({ref["rate"]},{ref["bond"]}))*IF(SUM(L{r}:L${last})>0,L{r}/SUM(L{r}:L${last}),1),0)'),
               wrap(f'(1-{ref["bonds"]})*{m.BUYOUT}/4' if i < 4 else '0'),
               wrap(f'I{r}*(1+{ref["rate"]})-G{r}-H{r}+M{r}+N{r}'),
               wrap(f'J{r}*(1+MIN({ref["rate"]},{ref["bond"]}))-M{r}'),
               wrap(f'MAX(0,O{r}+P{r})'),
               wrap(f'Q{r}-(I{r}+J{r})')]
        w.append(row)
        for c in w[r][2:]:
            c.number_format = '#,##0.00'
    end = w.max_row
    s['B15'] = f'=IFERROR(INDEX(Model!A2:A{end},MATCH(0,Model!Q2:Q{end},0)),"Not within 250 years")'
    s['B16'] = f'=MAX(Model!Q2:Q{end})'
    s['B17'] = '=Model!Q11'
    s['B16'].number_format = s['B17'].number_format = '#,##0.0'
    for c in w[1]:
        c.font, c.alignment = BOLD, Alignment(wrap_text=True, vertical='top')
    for col in 'ABCDEFGHIJKLMNOPQR':
        w.column_dimensions[col].width = 13
    w.freeze_panes = 'B2'
    wb.save(ROOT / 'plan-model.xlsx')


if __name__ == '__main__':
    main()
