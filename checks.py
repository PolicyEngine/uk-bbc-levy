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
def level(H):
    n["HOLD"] = H; r = D(n["summarise"](W, n["prob"](n["b0"], W))["flat"]); n["HOLD"] = .8722*(1-.1193); return r
out["lcfs_none_share"] = float(1-np.average(n["paid"], weights=w))
out["level"] = {"survey": level(1-out["lcfs_none_share"]), "plus2": level(n["HOLD"]+.02), "minus2": level(n["HOLD"]-.02)}
k = (d.maxage<75).to_numpy(); b = n["fit"](n["XL"][k], n["paid"][k], w[k]); x = n["summarise"](W, n["prob"](b, W))["flat"]
out["drop75"] = {"decile": D(x), "type": {a: v["avg"] for a, v in x["type"].items()}}
z = ((h.council_tax<=0)&(h.country!="NORTHERN_IRELAND")&~h.student).to_numpy(); n["LV"]["flat"] = 150.*(due_flat&~z)
out["zero_bill"] = {"homes_m": float(W[z].sum()/1e6), "decile": D(n["summarise"](W, pay)["flat"])}
out["benefit_homes_m"] = float((W*n["benefit"]).sum()/1e6); out["ctr_homes_m"] = float((W*(h.council_tax_reduction>0)).sum()/1e6)
lp = (h.type=="Lone parent").to_numpy(); out["lone_parent_uc"] = float((W*lp*(h.universal_credit>0)).sum()/(W*lp).sum())
out["homes_m"] = float(W.sum()/1e6)
R = json.load(open("results.json")); R["checks"] = out; json.dump(R, open("results.json","w"), indent=1)
print({k:(v if not isinstance(v,dict) else {a:(round(b) if isinstance(b,float) else "…") for a,b in (v.get("decile",v)).items()}) for k,v in out.items()})
