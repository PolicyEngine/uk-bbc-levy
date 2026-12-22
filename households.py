"""Step 3b: example households, current law 2028-29, added to results.json."""
import json, warnings; warnings.filterwarnings("ignore")
import policyengine as pe
Y = 2028
CASES = [
 ("single", "Young single adult", "Aged 23, earns £24,000", "B", [dict(age=23, employment_income=24000)], {}),
 ("lone", "Lone parent, two children", "Aged 34, children aged 5 and 8, earns £16,000, rents at £800 a month", "A", [dict(age=34, employment_income=16000), dict(age=8), dict(age=5)], dict(rent=9600)),
 ("family", "Couple, two children", "Both aged 40, children aged 7 and 10, earn £38,000 and £24,000", "D", [dict(age=40, employment_income=38000), dict(age=40, employment_income=24000), dict(age=10), dict(age=7)], {}),
 ("high", "Higher-earning couple", "Both aged 45, earn £70,000 and £45,000", "F", [dict(age=45, employment_income=70000), dict(age=45, employment_income=45000)], {}),
 ("pcouple", "Pensioner couple", "Both aged 70, each with £12,500 of State Pension, one with £8,000 of private pension", "E", [dict(age=70, state_pension_reported=12500, private_pension_income=8000), dict(age=70, state_pension_reported=12500)], {}),
 ("pc", "Single pensioner on Pension Credit", "Aged 78, £9,600 of State Pension and £200 of Winter Fuel Payment", "A", [dict(age=78, state_pension_reported=9600)], {}),
]
def household(band, hh): return dict(region="NORTH_WEST", household_owns_tv=False, council_tax=0, council_tax_band=band, **hh)
if __name__ == "__main__":
    out = []
    for key, name, desc, band, people, hh in CASES:
        h = household(band, hh)
        r = pe.uk.calculate_household(people=people, household=h, year=Y, extra_variables=["tv_licence","household_energy_payment"])
        b = r.benunit; uc, pc = float(b.universal_credit), float(b.pension_credit)
        ni = float(r.household.household_net_income)-float(r.household.household_energy_payment);  # leaves out the one-off £100
        tv = float(getattr(r.household, "tv_licence", 0))
        sp = sum(float(getattr(p, "state_pension", 0)) for p in r.person)
        free = key == "pc" and pc > 0; ben = uc > 0 or pc > 0; young = max(p["age"] for p in people) < 25
        c = {"flat": 0 if free else 150, "tier_benefits": 0 if free else 100 if ben else 150, "tier_under25": 0 if free else 100 if young else 150}
        out.append(dict(key=key, name=name, desc=desc, band=band, net=ni, uc=uc, pc=pc, tv=tv, free=free, charge=c))
        print(key, band, "net", round(ni), "UC", round(uc), "PC", round(pc), "tv", tv, "state pension", round(sp), c)
    R = json.load(open("results.json")); R["households"] = out; json.dump(R, open("results.json","w"), indent=1)
