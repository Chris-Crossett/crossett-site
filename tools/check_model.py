#!/usr/bin/env python3
"""Compare js/model.js with tools/rebuilt_model.py on a set of cases. Needs node."""
import json, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import rebuilt_model as m

CASES = [{}, {'tax': 14, 'rate': 0.01}, {'tax': 10, 'rate': 0.01}, {'bonds': False}, {'level': 0.9, 'extra_growth': 0.035},
         {'rate': 0.044, 'ceiling': 22}, {'gov_health': False, 'compliance': 0.75}, {'overrun': 0.5, 'assets': 0}]
JS = {'gov_health': 'govHealth', 'extra_growth': 'extraGrowth'}


def main():
    reference = m.debts(m.run())
    cases = [dict(c, reference=reference) if 'ceiling' in c else c for c in CASES]
    js = [{JS.get(k, k): v for k, v in c.items()} for c in cases]
    code = ('const M=require(%s);console.log(JSON.stringify(%s.map(c=>M.run(c).map(r=>[r.year,r.debt]))))'
            % (json.dumps(str(ROOT / 'js' / 'model.js')), json.dumps(js)))
    got = json.loads(subprocess.check_output(['node', '-e', code]))
    for case, rows in zip(cases, got):
        want = [(r['year'], r['debt']) for r in m.run(**case)]
        assert len(want) == len(rows) and all(a[0] == b[0] and abs(a[1] - b[1]) < 1e-6 for a, b in zip(want, rows)), case
    print(f'{len(cases)} cases match')


if __name__ == '__main__':
    main()
