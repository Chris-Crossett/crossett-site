"""Cohort ledger estimate. Usage: python3 -I model.py DATA_DIR [cola_csv]   (env ANCHOR=age sets the age used to size each generation; default 52)
Paid in   = OASDI + HI payroll tax (worker+employer), split by age each year by workers x median earnings (4.B5 x 4.B6).
Received  = OASDI + HI benefits, minus income tax on benefits, split by age each year by
            population(age) x 2024 benefit-per-person profile (5.A10), population from cohort size (4.B5) x survival (life tables).
Balance per birth cohort, floored at zero."""
import csv, sys, collections
D=sys.argv[1]; COLA=sys.argv[2] if len(sys.argv)>2 else None
rd=lambda f: list(csv.DictReader(open(f"{D}/{f}")))
Y0,Y1=1937,2025
import os; ANCHOR=int(os.environ.get("ANCHOR","52"))
# ---- annual totals ($M)
tax=collections.Counter(); ben=collections.Counter(); tb=collections.Counter()
for r in rd('ssa_4a.csv'):
    y=int(r['year']); tax[y]+=int(r['oasi_tax'])+int(r['di_tax'] or 0); ben[y]+=int(r['oasi_ben'])+int(r['di_ben'] or 0)
for r in rd('ssa_8a1_hi.csv'):
    y=int(r['year']); tax[y]+=int(r['payroll']); ben[y]+=int(r['benefits']); tb[y]+=int(r['taxben'])
for r in rd('tr2026_hi_2015_2025.csv'):
    y=int(r['year']); tax[y]+=1000*float(r['payroll']); ben[y]+=1000*float(r['benefits']); tb[y]+=1000*float(r['taxben'])
for r in rd('ssa_taxben.csv'):
    y=int(r['year']); tb[y]+=int(r['oasi_taxben'])+int(r['di_taxben'])
# ---- earnings shares by single age
bands=[('u20',16,19),('20-24',20,24),('25-29',25,29),('30-34',30,34),('35-39',35,39),('40-44',40,44),('45-49',45,49),
       ('50-54',50,54),('55-59',55,59),('60-61',60,61),('62-64',62,64),('65-69',65,69),('70-71',70,71),('72+',72,79)]
W={int(r['year']):r for r in rd('ssa_4b5_workers_by_age.csv')}; M={int(r['year']):r for r in rd('ssa_4b6_median_by_age.csv')}
obs=sorted(W)
def band_mass(y):  # workers x median per band, for an observed year
    return {b:(float(W[y][b] or 0))*(float(M[y][b] or 0)) for b,_,_ in bands}
def interp(y):
    if y<=obs[0]: return band_mass(obs[0])
    if y>=obs[-1]: return band_mass(obs[-1])
    lo=max(o for o in obs if o<=y); hi=min(o for o in obs if o>=y)
    a,b=band_mass(lo),band_mass(hi); w=0 if hi==lo else (y-lo)/(hi-lo)
    sa,sb=sum(a.values()),sum(b.values())
    return {k:(1-w)*a[k]/sa+w*b[k]/sb for k in a}
def earn_age_share(y):
    m=interp(y); s=sum(m.values()); out={}
    for b,lo,hi in bands:
        for a in range(lo,hi+1): out[a]=m[b]/s/(hi-lo+1)
    return out
# ---- survival (unisex average of M,F); cohorts before 1900 use the 1900 table
Lt={}
for s in 'MF':
    for row in csv.reader(open(f"{D}/CohLifeTables_{s}_Alt2_TR2024.csv")):
        if row and row[0].isdigit():
            k=(int(row[0]),int(row[1])); Lt[k]=Lt.get(k,0)+int(row[3])/2
l=lambda c,a: Lt[(max(1900,min(2100,c)),min(a,119))]
# ---- cohort size: workers per single age at the observed year nearest to age 52
def cohort_size(c):  # people alive at birth-equivalent (scaled by survival)
    best=None
    for y in obs:
        a=y-c
        for b,lo,hi in bands[1:12]:
            if lo<=a<=hi:
                d=abs(a-ANCHOR)
                if best is None or d<best[0]: best=(d,float(W[y][b])/(hi-lo+1),a)
    if best is None: return None
    return best[1]/max(l(c,best[2]),1)*1e5
CS={}
for c in range(1840,2010):
    v=cohort_size(c)
    if v: CS[c]=v
lo_c,hi_c=min(CS),max(CS)
size=lambda c: CS[min(max(c,lo_c),hi_c)]
pop=lambda c,a: size(c)*l(c,a)/1e5
# ---- 2024 benefit dollars by age -> per-person profile
bp=[('u60',30,59),('60-61',60,61),('62-64',62,64),('65-69',65,69),('70-74',70,74),('75-79',75,79),('80-84',80,84),('85-89',85,89),('90-99',90,99),('100+',100,105)]
B24={r['age'].replace('under 60','u60'):float(r['monthly_dollars']) for r in rd('ssa_5a_benefits_by_age_dec2024.csv')}
prof={}
for b,lo,hi in bp:
    P=sum(pop(2024-a,a) for a in range(lo,hi+1))
    for a in range(lo,hi+1): prof[a]=B24[b]/P
def ben_age_share(y):
    m={a:pop(y-a,a)*prof[a] for a in prof}; s=sum(m.values()); return {a:v/s for a,v in m.items()}
# ---- growth factor: nominal until 1975, then COLA compounding (applied when cola file given)
grow=lambda y:1.0
if COLA:
    cola={int(r['year']):float(r['cola_pct']) for r in csv.DictReader(open(COLA))}  # COLA effective for payments in that year
    def grow(y):
        g=1.0
        for t in range(max(y+1,1975),max(cola)+1): g*=1+cola[t]/100  # face value to 1975, then every COLA after the year paid
        return g
# ---- ledger
paid=collections.Counter(); recv=collections.Counter()
for y in range(Y0,Y1+1):
    es=earn_age_share(y); bs=ben_age_share(y); g=grow(y)
    for a,s in es.items(): paid[y-a]+=tax[y]*s*g
    for a,s in bs.items(): recv[y-a]+=(ben[y]-tb[y])*s*g
coh=sorted(set(paid)|set(recv))
tot_pos=sum(max(0,paid[c]-recv[c]) for c in coh)
print(f"check: paid sum ${sum(paid.values())/1e6:.2f}T, received sum ${sum(recv.values())/1e6:.2f}T ({'COLA-adjusted' if COLA else 'nominal'})")
print(f"{'born':>6}{'paid $B':>10}{'recv $B':>10}{'balance $B':>12}")
for c in range(1880,2010,5):
    p=sum(paid[k] for k in range(c,c+5)); r=sum(recv[k] for k in range(c,c+5))
    print(f"{c}-{c+4%10}{p/1e3:10.0f}{r/1e3:10.0f}{(p-r)/1e3:12.0f}")
print(f"BUYOUT ESTIMATE (sum of positive cohort balances): ${tot_pos/1e6:.2f}T")
neg=[c for c in coh if paid[c]<recv[c]]; print("cohorts floored to zero: born",(f"{min(neg)}-{max(neg)}" if neg else "none"))
