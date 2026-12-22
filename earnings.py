"""Step 3c: the change across earnings, 2028-29, for the four working-age example
households, added to results.json. Only the first adult's earnings vary."""
import json, warnings; warnings.filterwarnings("ignore")
from concurrent.futures import ProcessPoolExecutor
from households import CASES, household
Y, FEE, LEVY, TIER, STEP, TOP = 2028, 180, 150, 100, 2000, 80000
WORK = {c[0]: c for c in CASES if c[0] in ("single", "lone", "family", "high")}
def point(key, e):
    import policyengine as pe
    _, _, _, band, people, hh = WORK[key]
    r = pe.uk.calculate_household(people=[{**people[0], "employment_income": e}, *people[1:]], year=Y,
        household=household(band, hh), extra_variables=["household_energy_payment"])
    net, uc = float(r.household.household_net_income)-float(r.household.household_energy_payment), float(r.benunit.universal_credit)
    p = dict(earnings=e, net=net, uc=uc); tier = TIER if uc > 0 else LEVY
    for k, paid in (("yes", FEE), ("no", 0)):
        p[f"{k}_flat"], p[f"{k}_tier"] = 100*(paid-LEVY)/net, 100*(paid-tier)/net
    return p
def around_cutoff(key, lo):
    """Points on the last whole pound of earnings with Universal Credit and on the next."""
    hi = lo+STEP
    while hi-lo > 1:
        mid = (lo+hi)//2
        lo, hi = (mid, hi) if point(key, mid)["uc"] > 0 else (lo, mid)
    return [point(key, lo), point(key, hi)]
if __name__ == "__main__":
    grid = [(k, e) for k in WORK for e in range(0, TOP+1, STEP)]
    R = json.load(open("results.json")); base = {h["key"]: h for h in R["households"]}; out = {}
    with ProcessPoolExecutor(4) as ex:
        pts = list(ex.map(point, *zip(*grid), chunksize=8))
        by = {k: [p for (g, _), p in zip(grid, pts) if g == k] for k in WORK}
        last = {k: max((p["earnings"] for p in P if p["uc"] > 0), default=None) for k, P in by.items()}
        cut = {k: ex.submit(around_cutoff, k, e) for k, e in last.items() if e is not None and e < TOP}
        for k, P in by.items():
            P = sorted({p["earnings"]: p for p in P+(cut[k].result() if k in cut else [])}.values(), key=lambda p: p["earnings"])
            end = max((p["earnings"] for p in P if p["uc"] > 0), default=None)
            assert all((p["uc"] > 0) == (end is not None and p["earnings"] <= end) for p in P)  # one cut-off
            e0 = WORK[k][4][0]["employment_income"]
            assert abs(next(p for p in P if p["earnings"] == e0)["net"]-base[k]["net"]) < 1  # matches Table 2
            out[k] = dict(name=base[k]["name"], uc_ends=end, points=P)
            print(k, "Universal Credit ends at", end, "| net at £0", round(P[0]["net"]), "| no licence, £150:", [round(p["no_flat"], 2) for p in (P[0], P[-1])])
    R["earnings"] = out; json.dump(R, open("results.json", "w"), indent=1)
