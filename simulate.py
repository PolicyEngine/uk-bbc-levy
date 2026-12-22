"""Step 1: one current-law run on Microcosm UK. Writes record-level frames to
frames/ (git-ignored: never publish). Run inside an environment with
policyengine 6.30.0, whose certified UK dataset is Microcosm build ec078bb0.
MICROCOSM_UK is that file; YEAR is the financial year to run (2028 = 2028-29)."""
import os, sys, json, hashlib, warnings
from importlib.metadata import version
import numpy as np, pandas as pd
warnings.filterwarnings("ignore"); sys.setrecursionlimit(10000)
import policyengine as pe
D = os.environ["MICROCOSM_UK"]; Y = int(os.environ.get("YEAR", 2028)); OUT = f"frames/{Y}"
s = pe.uk.managed_microsimulation(dataset=D, allow_unmanaged=True)  # the bundle's own file, checked by sha256 below
H = ["household_id","household_weight","household_count_people","household_net_income","hbai_household_net_income",
     "equiv_household_net_income","country","region","tenure_type","council_tax_band","council_tax","council_tax_reduction",
     "universal_credit","pension_credit","housing_benefit","income_support","esa_income","jsa_income",
     "tv_licence","household_owns_tv","would_evade_tv_licence_fee","tv_licence_free_licence_share"]
P = ["person_id","age","is_in_full_time_education","is_SP_age","is_blind"]
hh = pd.DataFrame({v: np.asarray(s.calculate(v, Y, map_to="household").values) for v in H})
pp = pd.DataFrame({v: np.asarray(s.calculate(v, Y).values) for v in P})
pp["household_id"] = np.asarray(s.calculate("household_id", Y, map_to="person").values)
pp["person_benunit_id"] = np.asarray(s.calculate("benunit_id", Y, map_to="person").values)
with pd.HDFStore(D, "r") as st: src = st["household"][["household_id","source_household_id"]]
hh = hh.merge(src, on="household_id", how="left", validate="1:1")
os.makedirs(OUT, exist_ok=True); hh.to_pickle(f"{OUT}/hh.pkl"); pp.to_pickle(f"{OUT}/pp.pkl")
json.dump({"year":Y,"sha256":hashlib.sha256(open(D,"rb").read()).hexdigest(),
  **{p:version(p) for p in("policyengine","policyengine-uk","policyengine-core")}}, open(f"{OUT}/meta.json","w"), indent=1)
print(open(f"{OUT}/meta.json").read(), hh.shape, pp.shape, "missing source", hh.source_household_id.isna().sum())
w=hh.household_weight; z=(hh.council_tax<=0)
print(hh.region.value_counts().index.tolist(), hh.tenure_type.unique().tolist())
stu=pp.assign(s=pp.is_in_full_time_education.astype(bool)).groupby("household_id").s.all(); allstu=hh.household_id.map(stu)&(hh.household_id.map(pp.groupby("household_id").age.max())>=18)
print("GB zero council tax m",(w*(z&(hh.country!="NORTHERN_IRELAND"))).sum()/1e6,"of which on UC/PC",(w*(z&(hh.country!="NORTHERN_IRELAND")&((hh.universal_credit>0)|(hh.pension_credit>0)))).sum()/1e6,"all-student homes",(w*allstu).sum()/1e6,"zero&student",(w*(z&allstu)).sum()/1e6, "student-only n>=30",allstu.sum()>=30)
