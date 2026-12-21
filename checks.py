"""Step 3: revenue-neutral rates and sensitivities, added to results.json so
the draft takes every figure from one file. Aggregates only."""
import io, contextlib, json, numpy as np
s = open("analyse.py").read().split("# --- uncertainty")[0]; n = {}
with contextlib.redirect_stdout(io.StringIO()): exec(s, n)
W, w, h, d, main, G = (n[k] for k in ("W","w","h","d","main","G")); pay = n["prob"](n["b0"], W); out = {}
D = lambda r: {k: v["avg"] for k, v in r["decile"].items()}
def flat_at(rate, due): return rate*due
due_flat = n["due"]&~n["free"]; due_ex = due_flat&~n["benefit"]
n["LV"].clear(); n["LV"].update(fn=flat_at(main["flat"]["neutral_rate"], due_flat), en=flat_at(main["flat_benefit_exempt"]["neutral_rate"], due_ex))
r = n["summarise"](W, pay); out["flat_neutral"], out["exempt_neutral"] = r["fn"], r["en"]
n["LV"].clear(); n["LV"]["flat"] = 150.*due_flat
BBC = n["HOLD"]; free_share = float((W*n["free"]).sum()/W.sum())
def level(H):  # H counts free licences as held, so a survey share of paid licences needs the free share added
    n["HOLD"] = H; s = n["summarise"](W, n["prob"](n["b0"], W)); n["HOLD"] = BBC
    return {**D(s["flat"]), "hold": H, "licence_revenue_bn": s["licence_revenue_bn"], "new_payers_m": s["flat"]["new_payers_m"]}
out["lcfs_none_share"] = float(1-np.average(n["paid"], weights=w))
out["level"] = {"survey": level(1-out["lcfs_none_share"]+free_share), "plus2": level(n["HOLD"]+.02), "minus2": level(n["HOLD"]-.02),
                "reach_falls": level((.8722-(.8996-.8722))*(1-.1193))}  # the BBC's 2024/25 to 2025/26 fall repeated
k = (d.maxage<75).to_numpy(); b = n["fit"](n["XL"][k], n["paid"][k], w[k]); x = n["summarise"](W, n["prob"](b, W))["flat"]
out["drop75"] = {"decile": D(x), "type": {a: v["avg"] for a, v in x["type"].items()}}
X0, M0 = n["XL"], n["XM"]; n["XM"] = M0[:,:-1]  # without the student-only term
kk = n["k"]; x = n["summarise"](W, n["prob"](n["fit"](X0[kk][:,:-1], n["paid"][kk], w[kk]), W))["flat"]; n["XM"] = M0
st = d.student.to_numpy()
out["student"] = {"survey_homes": int(st.sum()), "survey_none": float(1-np.average(n["paid"][st], weights=w[st])), "model_homes_m": float((W*n["stu"]).sum()/1e6),
                  "decile_without_term": D(x), "no_licence_d1_without_term": x["decile"]["1"]["no_licence"]}
z = ((h.council_tax<=0)&(h.country!="NORTHERN_IRELAND")&~h.student).to_numpy(); n["LV"]["flat"] = 150.*(due_flat&~z)
out["zero_bill"] = {"homes_m": float(W[z].sum()/1e6), "decile": D(n["summarise"](W, pay)["flat"])}
out["benefit_homes_m"] = float((W*n["benefit"]).sum()/1e6); out["ctr_homes_m"] = float((W*(h.council_tax_reduction>0)).sum()/1e6)
lp = (h.type=="Lone parent").to_numpy(); out["lone_parent_uc"] = float((W*lp*(h.universal_credit>0)).sum()/(W*lp).sum())
out["homes_m"] = float(W.sum()/1e6)
# Microcosm UK's own licence flags (LCFS imputation, microcosm#2040), as a check on our model
mc = (h.household_owns_tv.astype(bool) & ~h.would_evade_tv_licence_fee.astype(bool)).to_numpy() & ~n["free"]
x = n["summarise"](W, mc.astype(float))["flat"]
out["microcosm_flags"] = {"none_share": float(((~mc)&~n["free"])@W/W.sum()), "new_payers_m": x["new_payers_m"],
    **{f"{g}_{k}": {"no_licence": x[g][k]["no_licence"], "avg": x[g][k]["avg"]} for g, k in (("decile","1"),("decile","10"),("tenure","private"),("type","Single working-age adult"),("type","Lone parent"))}}
out["our_none_share"] = float(((1-pay)*~n["free"])@W/W.sum())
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
