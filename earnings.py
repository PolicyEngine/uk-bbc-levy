"""Step 3c: the example lone parent's change across earnings, 2028-29, added to
results.json. Same household as in households.py; only earnings vary."""
import json, warnings; warnings.filterwarnings("ignore")
from concurrent.futures import ProcessPoolExecutor
Y, FEE, LEVY, TIER = 2028, 180, 150, 100
def point(e):
    import policyengine as pe
    r = pe.uk.calculate_household(people=[dict(age=34, employment_income=e), dict(age=8), dict(age=5)], year=Y,
        household=dict(region="NORTH_WEST", household_owns_tv=False, council_tax=0, council_tax_band="A", rent=9600), extra_variables=["household_energy_payment"])
    return dict(earnings=e, net=float(r.household.household_net_income)-float(r.household.household_energy_payment), uc=float(r.benunit.universal_credit))
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: P = list(ex.map(point, range(0, 80001, 1000), chunksize=9))
    for p in P:
        tier = TIER if p["uc"] > 0 else LEVY
        for k, paid in (("yes", FEE), ("no", 0)):
            p[f"{k}_flat"], p[f"{k}_tier"] = 100*(paid-LEVY)/p["net"], 100*(paid-tier)/p["net"]
    R = json.load(open("results.json")); base = R["households"][1]
    assert abs(next(p for p in P if p["earnings"]==16000)["net"]-base["net"]) < 1  # matches Table 2
    R["earnings"] = P; json.dump(R, open("results.json","w"), indent=1)
    print("Universal Credit ends above", max(p["earnings"] for p in P if p["uc"]>0))
    for p in P[::8]: print({k: round(v,2) for k,v in p.items()})
