# Social Security and Medicare buyout: estimate from public data

This folder holds the data and the script behind the plan's buyout figure:

| | Buyout |
|---|---|
| Dollars as paid (nominal) | **$21.2 trillion** |
| Face value until 1975, then grown by each year's official SSA COLA through the COLA effective December 2026 | **$33.5 trillion** (the figure the plan uses) |

The exact figure comes from adding up every worker's own record, and only the Social Security Administration holds those records. This is an estimate from published totals.

## Run it

```
python3 model.py .                 # nominal dollars
python3 model.py . ssa_cola.csv    # face value to 1975, then COLA-adjusted
```

Python 3, standard library only.

## The rule being estimated

A person's balance is what they and their employer paid in Social Security and Medicare payroll taxes, minus what they and their spouse received in benefits. A balance below zero counts as zero; no one pays anything back. A living person's balance goes to their IRA (Social Security) or HSA (Medicare). A deceased person's remaining balance goes to their survivors or as their estate directs.

## Method

1. **Paid in.** Each year's payroll tax total (worker and employer; Social Security from 1937, Medicare Part A from 1966) is split by age using workers × median earnings for each age group (Tables 4.B5 × 4.B6), then assigned to birth year. Between the years the tables list, the age shares are interpolated. Check: in 2023 this split is within about one percentage point of SSA's actual taxable earnings by age (Table 4.B13) for every age group under 65; the 65+ share comes out 1.4 points low.
2. **Received.** Each year's benefits, minus the income tax paid back on benefits, are split by age. The split uses the December 2024 benefit per person at each age (Table 5.A10), applied to each generation's survivors that year. Generation size comes from worker counts (Table 4.B5) and is aged with SSA's cohort life tables, averaging men and women.
3. **Balance by birth year** = paid in − received. Negative balances count as zero.
4. **COLA version.** Amounts paid before 1975 are held at face value until 1975. From then on, an amount paid in a given year grows by every official COLA after that year, through the 2026 COLA (3.6%, effective December 2026).

## Results by birth year (COLA-adjusted, $ billions)

Run `python3 model.py . ssa_cola.csv` for the full table. Every generation born in 1950 or earlier nets to zero. In nominal dollars, every generation born in 1954 or earlier does.

## Checks

* The money is all accounted for. Paid in sums to $34.50 trillion nominal, the trust fund tables' total. Received sums to $34.76 trillion: $36.12 trillion in benefits minus $1.35 trillion in income tax on benefits.
* Control run: with benefits set to zero, the estimate equals everything paid in ($34.50 trillion nominal), so the result responds to its inputs.
* Sensitivity: changing the age used to measure generation size (42, 47, 52 or 57) moves the nominal result only between $21.1 and $21.3 trillion.
* Cross-source checks: OASI + DI matches the combined table (4.A3) to within $2 million in every year. In the Medicare Part A tables, the parts add to the totals in every year. The Trustees Report's sample years before 2015 match SSA's Table 8.A1.

## Limits

* **Too low:** netting whole generations hides individuals. A worker who died at 60 after 40 years of payroll tax has a positive balance, but here it is offset by a classmate who lived to 95.
* **Too high:** the estimate assumes every deceased person has heirs. Balances with no heirs would return to taxpayers.
* Assumptions that could not be tested against data:
  * Medicare Part A benefits are split by age the same way as Social Security benefits, because no age table for Part A was available.
  * The historical age pattern of benefits uses 2024's benefit per person by age.
  * Birth years before 1900 use the 1900 life table.
* Income from trust fund interest and general revenue transfers is not counted as "paid in". This includes the Treasury's payments that replaced the 2011–2012 payroll tax cut, since workers did not pay that money.

## Files and sources

| File | Source |
|---|---|
| `ssa_4a.csv` | SSA Office of the Chief Actuary, trust fund Tables 4.A1 (OASI 1937–2025), 4.A2 (DI 1957–2025), 4.A3 (combined): net payroll tax contributions and benefit payments, $ millions. https://www.ssa.gov/oact/STATS/table4a1.html, table4a2.html, table4a3.html |
| `ssa_taxben.csv` | Same tables: income from taxation of benefits, 1984–2025, $ millions |
| `ssa_8a1_hi.csv` | SSA *Annual Statistical Supplement, 2015*, Table 8.A1, Medicare Hospital Insurance, 1966–2014, $ millions. https://www.ssa.gov/policy/docs/statcomps/supplement/2015/8a.html |
| `tr2026_hi_2015_2025.csv` | *2026 Medicare Trustees Report*, Table III.B4, 2015–2025, $ billions. https://www.cms.gov/oact/tr/2026 |
| `ssa_4b5_workers_by_age.csv` | *Annual Statistical Supplement, 2025*, Table 4.B5, workers with taxable earnings by age, thousands. https://www.ssa.gov/policy/docs/statcomps/supplement/2025/4b.html |
| `ssa_4b6_median_by_age.csv` | Same, Table 4.B6, median earnings by age, dollars |
| `ssa_5a_benefits_by_age_dec2024.csv` | *Annual Statistical Supplement, 2025*, Tables 5.A1 and 5.A10, beneficiaries and monthly benefits by age, December 2024. https://www.ssa.gov/policy/docs/statcomps/supplement/2025/5a.html |
| `CohLifeTables_M_Alt2_TR2024.csv`, `CohLifeTables_F_Alt2_TR2024.csv` | SSA cohort life tables, 2024 Trustees Report intermediate assumptions (unchanged SSA files). https://www.ssa.gov/oact/HistEst/CohLifeTables/2024/CohLifeTables2024.html |
| `ssa_cola.csv` | SSA official cost-of-living adjustments, 1975–2026. https://www.ssa.gov/oact/cola/colaseries.html |

The tables were transcribed from the SSA and CMS pages and PDFs listed above. Each transcription was checked against the table's own totals as described under Checks.
