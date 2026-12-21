"""Step 2: who has no TV licence (fitted on the 2024-25 Living Costs and Food
Survey, scaled to the published total), then the levy scenarios. Writes
results.json (aggregates only). LCFS_DIR points at the licensed survey files."""
import os, json, numpy as np, pandas as pd
np.seterr(all="ignore")  # spurious matmul warnings from Accelerate on macOS
FEE, LEVY = 180.0, 150.0
# BBC Trust Statement 2025/26, as cited by Tax Policy Associates: 87.22% of homes
# need a licence, 11.93% of those evade, so 76.8% of homes hold one.
HOLD = 0.8722 * (1 - 0.1193)  # counts free licences as held, as the BBC does
BAND = dict(A=6,B=7,C=8,D=9,E=11,F=13,G=15,H=18,I=21)
rng = np.random.default_rng(20261211)

def decile(inc, w, n):
    o = np.argsort(inc, kind="stable"); c = np.cumsum((w*n)[o]); r = np.empty(len(o)); r[o] = c/c[-1]
    return r, np.minimum((r*10).astype(int)+1, 10)
def design(rank, dec, tenure, maxage, adults, kids, region, student):
    cols = [np.ones(len(rank)), rank, dec==1, dec==2, tenure=="social", tenure=="private", tenure=="mortgage",
            maxage<35, (maxage>=35)&(maxage<50), (maxage>=65)&(maxage<75), maxage>=75,
            (adults==1)&(kids==0), (adults==1)&(kids>0), (adults>1)&(kids>0), region=="LONDON", region=="SCOTLAND", student]
    return np.column_stack([np.asarray(c, float) for c in cols])
sig = lambda z: 1/(1+np.exp(-z))
def fit(X, y, w, ridge=1.0):
    w = w/w.mean(); b = np.zeros(X.shape[1]); R = ridge*np.eye(X.shape[1]); R[0,0] = 0
    for _ in range(50):
        p = sig(X@b); s = np.linalg.solve((X*(w*p*(1-p))[:,None]).T@X+R, X.T@(w*(y-p))-R@b); b += s
        if abs(s).max()<1e-8: break
    return b

# --- survey
L = os.environ["LCFS_DIR"]
d = pd.read_csv(f"{L}/dvhh_uk_anon_v3_2024.tab", sep="\t", low_memory=False); d.columns = d.columns.str.lower()
p = pd.read_csv(f"{L}/dvper_uk_anon_2024.tab", sep="\t", low_memory=False); p.columns = p.columns.str.lower()
p["age"] = pd.to_numeric(p.a005p); g = p.groupby("case")
d["maxage"] = d.case.map(g.age.max()); d["kids"] = d.case.map((p.age<18).groupby(p.case).sum()); d["ad"] = d.a049-d.kids
pc = next(c for c in ("p038","p038p","b3651") if c in p.columns)
d["free"] = (d.maxage>=75) & d.case.map((pd.to_numeric(p[pc], errors="coerce").fillna(0)>0).groupby(p.case).any())
# homes where everyone is in full-time education get their own term in the fit
d["student"] = d.case.map((p.a007>0).groupby(p.case).all()) & (d.maxage>=18)
w = d.cal_weight_annual.to_numpy(); paid = (d.b181>0).to_numpy(float)
r, dec = decile(d.eqincdmp.to_numpy(), w, d.a049.to_numpy()); d["dec"] = dec
ten = d.a121.map({1:"social",2:"social",3:"private",4:"private",8:"private",5:"mortgage",6:"mortgage",7:"outright"}).fillna("private").to_numpy()
reg = d.gorx.map({7:"LONDON",11:"SCOTLAND"}).fillna("OTHER").to_numpy()
print("LCFS region shares %", (d.groupby("gorx").cal_weight_annual.sum()/w.sum()*100).round(1).to_dict(), "PC var", pc)
XL = design(r, dec, ten, d.maxage.to_numpy(), d.ad.to_numpy(), d.kids.to_numpy(), reg, d.student.to_numpy()); k = ~d.free.to_numpy()
print("free 75+ PC homes m", round(w[~k].sum()/1000,2), "share of them paying", round(np.average(paid[~k],weights=w[~k]),2))

# --- model
h = pd.read_pickle("frames/hh.pkl"); q = pd.read_pickle("frames/pp.pkl"); g = q.groupby("household_id")
h["maxage"] = h.household_id.map(g.age.max()); h["kids"] = h.household_id.map((q.age<18).groupby(q.household_id).sum())
h["adults"] = h.household_id.map(g.size())-h.kids
h["student"] = h.household_id.map(q.is_in_full_time_education.astype(bool).groupby(q.household_id).all()) & (h.maxage>=18)
W = h.household_weight.to_numpy(float); N = h.household_count_people.to_numpy(float); inc = h.household_net_income.to_numpy(float)
R, D = decile(h.equiv_household_net_income.to_numpy(float), W, N); h["decile"] = D
T = h.tenure_type.map({"RENT_FROM_COUNCIL":"social","RENT_FROM_HA":"social","RENT_PRIVATELY":"private","OWNED_WITH_MORTGAGE":"mortgage","OWNED_OUTRIGHT":"outright"}).to_numpy()
XM = design(R, D, T, h.maxage.to_numpy(), h.adults.to_numpy(), h.kids.to_numpy(), h.region.to_numpy(), h.student.to_numpy())
free = (h.tv_licence_free_licence_share>0).to_numpy(); stu = h.student.to_numpy()
benefit = ((h.universal_credit>0)|(h.pension_credit>0)).to_numpy()
blind = h.household_id.map(q.is_blind.astype(bool).groupby(q.household_id).any()).fillna(False).to_numpy(bool)
BL = np.where(blind, .5, 1.); FEEH = FEE*BL      # registered blind: half price, today and under the new licence
young = (h.maxage<25).to_numpy()                 # everyone in the household is under 25
h["type"] = np.select([h.maxage>=200],["x"],"")
pens = h.household_id.map(q.is_SP_age.astype(bool).groupby(q.household_id).all()).to_numpy()
h["type"] = np.select([pens&(h.adults==1), pens, (h.kids>0)&(h.adults==1), h.kids>0, h.adults==1],
  ["Single pensioner","Pensioner couple or group","Lone parent","Couple or group with children","Single working-age adult"], "Other working-age, no children")
h["tenure"] = T

def prob(b, W):
    z = XM@b; need = HOLD*W.sum()-(W*free).sum(); lo, hi = -10, 10
    for _ in range(60):
        m = (lo+hi)/2; lo, hi = (m,hi) if (W*~free*sig(z+m)).sum()<need else (lo,m)
    return np.where(free, 0, sig(z+m))        # probability of PAYING for a licence today
# National media licence (BBC Charter Review White Paper, December 2026): every household pays;
# existing concessions kept. The £100 basic tier's scope is for consultation: two illustrations.
due = np.ones(len(h), bool)
LV = {"flat": LEVY*BL*~free, "flat_no_concession": LEVY*BL,
      "tier_benefits": np.where(benefit, 100., LEVY)*BL*~free, "tier_under25": np.where(young, 100., LEVY)*BL*~free}

def summarise(W, pay):
    out = {}
    paying = {s:(v>0) for s,v in LV.items()}
    base = (W*pay*FEEH).sum(); out["licence_revenue_bn"] = base/1e9
    out["paying_m"] = (W*pay).sum()/1e6; out["free_m"] = (W*free).sum()/1e6; out["none_m"] = (W*(1-pay)*~free).sum()/1e6
    for s, v in LV.items():
        rev = (W*v).sum(); e = {"revenue_bn":rev/1e9, "neutral_rate":LEVY*base/rev, "billed_m":(W*(v>0)).sum()/1e6}
        # each home pays FEE with probability pay: gains if FEE>levy while paying, loses if levy>FEE or not paying
        gain = np.where(v<FEEH, pay, 0); loss = np.where(v>FEEH, 1, np.where(v>0, 1-pay, 0))
        new = np.where(v>0, 1-pay, 0)
        chg = pay*FEEH - v
        e["gain_m"], e["lose_m"], e["new_payers_m"] = (W*gain).sum()/1e6, (W*loss).sum()/1e6, (W*new).sum()/1e6
        for grp in ("decile","type","tenure","country"):
            for key, ix in G[grp].items():
                ww = W[ix]; S = ww.sum()
                e.setdefault(grp, {})[str(key)] = dict(no_licence=((1-pay)*~free*W)[ix].sum()/S, gain=(gain*W)[ix].sum()/S, lose=(loss*W)[ix].sum()/S,
                    avg=(chg*W)[ix].sum()/S, pct=100*(chg*W)[ix].sum()/(inc*W)[ix].sum(), homes_m=S/1e6)
        out[s] = e
    return out
G = {c:{k:v for k,v in h.groupby(c).indices.items()} for c in ("decile","type","tenure","country")}
b0 = fit(XL[k], paid[k], w[k]); main = summarise(W, prob(b0, W))
names = ["const","rank","d1","d2","social","private","mortgage","<35","35-49","65-74","75+","single adult","lone parent","couple+kids","London","Scotland","student-only"]
print("coefs (paying)", dict(zip(names, b0.round(2))))
fitp = sig(XL@b0); print("LCFS no-licence by decile, actual vs fitted", {i:(round(1-np.average(paid[k&(dec==i)],weights=w[k&(dec==i)]),3), round(1-np.average(fitp[k&(dec==i)],weights=w[k&(dec==i)]),3)) for i in range(1,11)})

# --- uncertainty: resample survey homes and Microcosm's survey households together
def leaves(o, pre=()):
    for a, b in o.items():
        yield from leaves(b, pre+(a,)) if isinstance(b, dict) else [(pre+(a,), b)]
src, code = np.unique(h.source_household_id.to_numpy(), return_inverse=True); idx = np.flatnonzero(k); B = 200; draws = []
for _ in range(B):
    c = np.bincount(rng.choice(idx, len(idx)), minlength=len(w)); m = c>0
    Wb = W*np.bincount(rng.integers(0, len(src), len(src)), minlength=len(src))[code]; Wb *= W.sum()/Wb.sum()
    draws.append(dict(leaves(summarise(Wb, prob(fit(XL[m], paid[m], w[m]*c[m]), Wb)))))
A = pd.DataFrame(draws); lohi = {"/".join(c):[float(A[c].quantile(.05)), float(A[c].quantile(.95))] for c in A.columns}
main["lcfs_decile_no_licence"] = {str(i): {"actual": float(1-np.average(paid[k&(dec==i)],weights=w[k&(dec==i)])), "fitted": float(1-np.average(fitp[k&(dec==i)],weights=w[k&(dec==i)]))} for i in range(1,11)}
main["blind_homes_m"] = float(W[blind].sum()/1e6); main["young_homes_m"] = float(W[young].sum()/1e6)
main["young_source_households"] = int(h.source_household_id[young].nunique()); main["student_homes_m"] = float(W[stu].sum()/1e6)
main["min_source_households_in_a_cell"] = "30+" if min(h.iloc[ix].source_household_id.nunique() for x in G.values() for ix in x.values())>=30 else "<30"
import datetime; meta = {**json.load(open("frames/meta.json")), "analysed": datetime.date.today().isoformat()}
json.dump({"meta":meta, "fee":FEE, "levy":LEVY, "hold_share":HOLD, "central":main, "interval_90":lohi}, open("results.json","w"), indent=1)

rd = lambda x: round(float(x),3)
for a in ("licence_revenue_bn","paying_m","free_m","none_m"): print(a, rd(main[a]))
print("min cell", main["min_source_households_in_a_cell"], "young source households", main["young_source_households"])
for s in LV: print(s, {a:rd(v) for a,v in main[s].items() if not isinstance(v,dict)})
for grp in G:
    print("==",grp)
    for key in main["flat"][grp]:
        f = main["flat"][grp][key]; lo,hi = lohi[f"flat/{grp}/{key}/avg"]; nl = lohi[f"flat/{grp}/{key}/no_licence"]
        print(f"{key:32s} homes {f['homes_m']:.2f} nolic {f['no_licence']:.1%} [{nl[0]:.0%},{nl[1]:.0%}] gain {f['gain']:.0%} lose {f['lose']:.0%} avg £{f['avg']:.0f} [{lo:.0f},{hi:.0f}] {f['pct']:.2f}% | UC/PC tier £{main['tier_benefits'][grp][key]['avg']:.0f} | under-25 tier £{main['tier_under25'][grp][key]['avg']:.0f}")
