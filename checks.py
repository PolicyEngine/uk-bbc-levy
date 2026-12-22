"""Step 3: revenue-neutral rates and sensitivities, added to results.json so
the draft takes every figure from one file. Aggregates only."""
import io, contextlib, json, numpy as np
s = open("analyse.py").read().split("# --- output")[0]; n = {}
with contextlib.redirect_stdout(io.StringIO()): exec(s, n)
W, w, h, d, main, G = (n[k] for k in ("W","w","h","d","main","G")); pay = n["flags"]; out = {}
D = lambda r: {k: v["avg"] for k, v in r["decile"].items()}
LV0 = dict(n["LV"]); flat = LV0["flat"]; free = n["free"]; none = ((1-pay)*~free)
def only(**kw): n["LV"].clear(); n["LV"].update(kw)
only(fn=flat*main["flat"]["neutral_rate"]/150); out["flat_neutral"] = n["summarise"](W, pay)["fn"]
only(flat=flat)
# TV licence totals at 2026-27, the year the official figures cover (YEAR=2026 frames)
import pandas as pd
h26 = pd.read_pickle("frames/2026/hh.pkl"); q26 = pd.read_pickle("frames/2026/pp.pkl"); W26 = h26.household_weight.to_numpy(float)
assert json.load(open("frames/2026/meta.json"))["sha256"] == json.load(open(f"{n['FR']}/meta.json"))["sha256"]
f26 = (h26.tv_licence_free_licence_share>0).to_numpy(); bl26 = h26.household_id.map(q26.is_blind.astype(bool).groupby(q26.household_id).any()).fillna(False).to_numpy(bool)
p26 = (h26.household_owns_tv.astype(bool) & ~h26.would_evade_tv_licence_fee.astype(bool)).to_numpy() & ~f26
B26 = out["bench_2026"] = {"licence_revenue_bn": float((W26*p26*180*np.where(bl26,.5,1)).sum()/1e9), "paying_m": float((W26*p26).sum()/1e6),
                           "free_m": float((W26*f26).sum()/1e6), "homes_m": float(W26.sum()/1e6)}
# Calibration to the OBR: scale every payer's chance of paying so 2026-27 licence revenue is the forecast £3.9bn
OBR = 3.9; f = OBR/B26["licence_revenue_bn"]; x = n["summarise"](W, pay*f); xf = x["flat"]
out["obr_calibrated"] = {"factor": f, "target_bn": OBR, "licence_revenue_bn": x["licence_revenue_bn"], "gain_m": xf["gain_m"], "new_payers_m": xf["new_payers_m"],
                         "neutral_rate": xf["neutral_rate"], "decile": D(xf)}
# Our earlier model: fitted on the survey and scaled to the BBC's 2025-26 rates
alt = n["prob"](n["b0"], W); xf = n["summarise"](W, alt)["flat"]
out["survey_model"] = {"new_payers_m": xf["new_payers_m"], "decile": D(xf), "worse_d1": xf["decile"]["1"]["lose"]}
# Non-payment: households without a licence today keep not paying at today's evasion rate (11.93%)
E = .1193; due_new = (flat>0)*(1-pay); keep = pay + due_new*(1-E)
chg = pay*n["FEEH"] - flat*keep
out["evasion"] = {"rate": E, "revenue_bn": float((W*flat*keep).sum()/1e9), "new_payers_m": float((W*due_new*(1-E)).sum()/1e6),
                  "decile": {str(a): float((chg*W)[ix].sum()/W[ix].sum()) for a, ix in G["decile"].items()}}
# The same rate applied to every household charged, the basis on which the TV licence revenue is counted
out["evasion"]["revenue_all_bn"] = float((W*flat).sum()*(1-E)/1e9)
# Households that newly pay, split by Microcosm's flags: evade a licence they need today, or need none
evade = (h.household_owns_tv.astype(bool) & h.would_evade_tv_licence_fee.astype(bool)).to_numpy() & ~free
out["evade_today_m"] = float((W*evade).sum()/1e6); out["need_none_m"] = float((W*((1-pay)*~free - evade)).sum()/1e6)
out["benefit_homes_m"] = float((W*n["benefit"]).sum()/1e6)
lp = (h.type=="Lone parent").to_numpy(); out["lone_parent_uc"] = float((W*lp*(h.universal_credit>0)).sum()/(W*lp).sum())
out["homes_m"] = float(W.sum()/1e6)
# decile 1's share without a licence relative to the average, among households without a free licence
ix1 = np.asarray(G["decile"][1]); nf = ~free
def ratio(none): return float(((none*W)[ix1][nf[ix1]].sum()/W[ix1][nf[ix1]].sum()) / ((none*W)[nf].sum()/W[nf].sum()))
kk1 = n["k"]; dd = d.dec.to_numpy()
sv = lambda m: 1-np.average(n["paid"][m], weights=w[m])
out["decile1_ratio"] = {"survey": float(sv(kk1&(dd==1))/sv(kk1)), "microcosm": ratio(1-pay), "survey_model": ratio(1-alt)}
n["LV"].clear(); n["LV"].update(LV0)
# Universal Credit among lone parents in the Family Resources Survey 2024-25 (FRS_DIR: licensed survey files)
import os, pandas as pd
def frs(name):
    t = pd.read_csv(f"{os.environ['FRS_DIR']}/{name}.tab", sep="\t", low_memory=False); t.columns = t.columns.str.upper(); return t
a, c, hf, bu, ben = (frs(x) for x in ("adult", "child", "househol", "benunit", "benefits")); uc = ben[ben.BENEFIT==95]; B = ["SERNUM", "BENUNIT"]
hf = hf.set_index("SERNUM"); one = (a.groupby("SERNUM").size().reindex(hf.index)==1) & hf.index.isin(c.SERNUM)
bu = bu.set_index(B); lone = (a.groupby(B).size().reindex(bu.index)==1) & bu.index.isin(pd.MultiIndex.from_frame(c[B])); gb = bu.index.get_level_values(0).map(hf.GVTREGNO)!=13
out["frs"] = {"lone_parent_homes_uc": float(np.average(hf.index.isin(uc.SERNUM)[one], weights=hf.GROSS4[one])), "lone_parent_families_gb_m": float(bu.GROSS4[lone&gb].sum()/1e6)}
R = json.load(open("results.json")); R["checks"] = out; json.dump(R, open("results.json","w"), indent=1)
print({k:(v if not isinstance(v,dict) else {a:(round(b) if isinstance(b,float) else "…") for a,b in (v.get("decile",v)).items()}) for k,v in out.items()})
