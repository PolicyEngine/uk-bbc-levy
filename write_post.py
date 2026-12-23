import json
R=json.load(open("results.json"));DWP=json.load(open("sources/dwp_uc_single_with_children_2025.json"));PC75=json.load(open("sources/pension_credit_aged_75_or_over.json"));C=R["central"];K=R["checks"];Q=K["obr_calibrated"];Z=K["bench_2026"];g1=lambda v:abs(round(v))
assert .45<K["evade_today_m"]/C["flat"]["new_payers_m"]<.55  # "about half" of new payers evade today
F,X,U=C["flat"],C["tier_benefits"],C["tier_under25"];E=K["evasion"]
gbp=lambda v:("−" if round(v)<0 else "+" if round(v)>0 else "")+f"£{abs(round(v))}"
pc=lambda v:f"{round(100*v)}%"
dec=[str(i) for i in range(1,11)]
row=lambda k:f"| {'1 (lowest)' if k=='1' else '10 (highest)' if k=='10' else k} | {pc(F['decile'][k]['gain'])} | {pc(F['decile'][k]['lose'])} | {pc(F['decile'][k]['same'])} | {gbp(F['decile'][k]['avg'])} | {gbp(X['decile'][k]['avg'])} | {gbp(U['decile'][k]['avg'])} |"
rows="\n".join(row(k) for k in dec)
order=["Single working-age adult","Lone parent","Other working-age, no children","Couple or group with children","Single pensioner","Pensioner couple or group"]
M=R["meta"];VER=f"policyengine {M['policyengine']}, policyengine-uk {M['policyengine-uk']}"
assert M["sha256"].startswith("50541929")  # build ec078bb0
SRC=f"PolicyEngine estimates ({VER})"
block=lambda c:"```chart\n"+json.dumps(c,indent=2,ensure_ascii=False)+"\n```"
FM={"decimals":0,"prefix":"£","signed":True}; YL="Average change in budget (£ a year)"
SEL={"label":"Licence design","default":"flat"}
S3=[{"key":"flat","name":"£150 licence","color":"primary"},{"key":"ben","name":"£100 tier: Universal Credit and Pension Credit homes","color":"secondary"},{"key":"young","name":"£100 tier: under-25 homes","color":"tertiary"}]
TN=[("private","Private renters"),("social","Social renters"),("mortgage","Owners with a mortgage"),("outright","Outright owners")]
CN=[("ENGLAND","England"),("SCOTLAND","Scotland"),("WALES","Wales"),("NORTHERN_IRELAND","Northern Ireland")]
def gchart(n,what,g,keys,**k):
    return block({"type":"bar","title":f"Figure {n}: Average change in household budgets by {what}, 2028-29","subtitle":"Average per household. Above zero, the household pays less than today.","xKey":"group","yLabel":YL,"format":FM,"select":SEL,"series":S3,"data":[{"group":n2,"flat":round(F[g][a]["avg"]),"ben":round(X[g][a]["avg"]),"young":round(U[g][a]["avg"])} for a,n2 in keys],"source":SRC}|k)
bw=sorted([("Couple or group, no children" if k=="Other working-age, no children" else k,F["type"][k]) for k in order]+[(n,F["tenure"][k]) for k,n in TN],key=lambda t:t[1]["lose"],reverse=True)
share=lambda v:int(102400*v)/1024  # 1024ths of a percent add up exactly, so stacked bars stop at 100
stack=lambda v:{"better":share(v["gain"]),"same":100-share(v["gain"])-share(v["lose"]),"worse":share(v["lose"])}
assert all(sum(stack(v).values())==100 and round(stack(v)["same"])==round(100*v["same"]) and round(stack(v)["better"])==round(100*v["gain"]) and round(stack(v)["worse"])==round(100*v["lose"]) for _,v in bw)
fig3=block({"type":"bar","title":"Figure 3: Share of households better off and worse off under the £150 licence, by household type and tenure, 2028-29","subtitle":"Share of all households in each group. Households with no change hold a free licence.","xKey":"group","format":{"decimals":0,"suffix":"%"},"orientation":"horizontal","stacked":True,"segmentLabels":True,"series":[{"key":"better","name":"Better off","color":"primary"},{"key":"same","name":"No change","color":"quinary"},{"key":"worse","name":"Worse off","color":"secondary"}],"data":[{"group":n,**stack(v)} for n,v in bw],"source":SRC})
TY=[("Single working-age adult","Single adult"),("Lone parent","Lone parent"),("Other working-age, no children","Couple, no children"),("Couple or group with children","Couple, children"),("Single pensioner","Single pensioner"),("Pensioner couple or group","Pensioner couple")]
HS=R["households"]; money=lambda v:f"£{round(v):,}"
aw={"uc":"Universal Credit","pc":"Pension Credit"}
hb=lambda h:" and ".join(f"{aw[k]} {money(h[k])}" for k in("uc","pc") if h[k]>0) or "None"
h1="\n".join(f"| {h['name']} | {h['desc']} | {money(h['net'])} | {hb(h)} |" for h in HS)
def hr(h,tv):
    paid=0 if h["free"] or not tv else 180
    return " | ".join([f"£{paid}"]+[gbp(paid-h["charge"][d]) for d in("flat","tier_benefits","tier_under25")])
h2="\n".join((f"| {h['name']} | Free licence | {hr(h,True)} |" if h["free"] else f"| {h['name']} | Yes | {hr(h,True)} |\n| | No | {hr(h,False)} |") for h in HS)
revgap=max(abs(Z["licence_revenue_bn"]/v-1) for v in (3.879,3.9)); topd=[F["decile"][k]["avg"] for k in ("8","9","10")]
EA=R["earnings"]; LP=EA["lone"]["points"]; UCEND=round(EA["lone"]["uc_ends"],-2)
at=lambda e,k="lone":next(p for p in EA[k]["points"] if p["earnings"]==e)
PARTNER={"family":" (partner earns £24,000)","high":" (partner earns £45,000)"}
assert EA["high"]["uc_ends"] is None
LN=("yes_tier","yes_flat","no_tier","no_flat")
def pounds(p,x):
    v=p[x]*p["net"]/100
    assert abs(v-round(v))<.01 and round(v) in (30,80,-150,-100)  # charges are whole pounds
    return round(v)
def view(k,v):
    e=v["uc_ends"]
    d={"key":k,"name":v["name"]+PARTNER.get(k,""),"data":[{"earnings":p["earnings"],**{f"{x}_pct":round(p[x],3) for x in LN},**{f"{x}_gbp":pounds(p,x) for x in LN}} for p in v["points"]]}
    if e is not None and e<80000:
        assert any(p["earnings"]==e+1 and p["uc"]==0 for p in v["points"])  # so the line drops straight down
        d["markers"]=[{"x":e,"label":f"Universal Credit ends at about £{round(e,-2):,}"}]
    return d
fig1=block({"type":"line","title":"Figure 1: Change in budget by earnings and household type, 2028-29","subtitle":"The working-age households in Table 2, at earnings from £0 to £80,000 a year. In couples, one adult's earnings vary and the partner's stay the same.","xKey":"earnings","xLabel":"Earnings (£ a year)","measureSelect":{"label":"Show change as","default":"pct"},"measures":[{"key":"pct","name":"% of net income","yLabel":"Change as a share of net income (%)","format":{"decimals":2,"suffix":"%","signed":True}},{"key":"gbp","name":"£ a year","yLabel":"Change in budget (£ a year)","format":{"decimals":0,"prefix":"£","signed":True}}],"xFormat":{"decimals":0,"prefix":"£","separator":True},"series":[{"key":"yes_tier","name":"Licence today, £100 tier","color":"secondary"},{"key":"yes_flat","name":"Licence today, £150 licence","color":"primary"},{"key":"no_tier","name":"No licence today, £100 tier","color":"tertiary"},{"key":"no_flat","name":"No licence today, £150 licence","color":"quinary"}],"select":{"label":"Household type","default":"lone"},"views":[view(k,EA[k]) for k in("single","lone","family","high")],"source":SRC})
chart={"type":"bar","title":"Figure 2: Average change from replacing the £180 TV licence with the £150 national media licence, by income decile, 2028-29","subtitle":"Average per household, by decile of people in the UK ranked by equivalised household net income (1 = lowest).","xKey":"decile","yLabel":"Average change in budget (£ a year)","format":{"decimals":0,"prefix":"£","signed":True},"select":SEL,"series":S3,"data":[{"decile":k,"flat":round(F["decile"][k]["avg"]),"ben":round(X["decile"][k]["avg"]),"young":round(U["decile"][k]["avg"])} for k in dec],"source":SRC}
m=lambda v:f"{v:.1f}"
paying_share=Z["paying_m"]/Z["homes_m"]; holding_share=(Z["paying_m"]+Z["free_m"])/Z["homes_m"]
post=f"""# Who would pay the £150 national media licence?

On 16 December 2026 the UK Government published its [BBC Charter Review White Paper](https://www.gov.uk/government/publications/our-national-broadcaster-personal-local-universal-the-bbc-royal-charter-review-white-paper/our-national-broadcaster-personal-local-universal-the-bbc-royal-charter-review-white-paper). It plans to replace the £180 TV licence with a **£150 national media licence that all households pay**, whether or not they watch live TV or use BBC iPlayer. TV Licensing would collect it through the payment channels it uses today. The new Charter is expected to come into force on 1 January 2028 and will set out transition arrangements for the changes. The fee starts at £150 and then rises with inflation (white paper, section 5.1).

The white paper keeps the existing concessions: free licences for people aged 75 or over who receive [Pension Credit](https://www.gov.uk/pension-credit), a 50% discount for people registered blind or severely sight impaired, and reduced-cost licences in care homes and sheltered housing. It also proposes a £100 basic tier and leaves its scope to a consultation in the coming months. The options it names are an introductory deal for under-25s, hardship funding provided by the BBC, and households unable to make full use of BBC services.

PolicyEngine estimates how the national media licence would change household budgets by income, household type and nation, in 2028-29, the first full financial year of the new Charter.

Key results, assuming every household pays:

- **{m(F['gain_m'])} million households ({pc(F['gain_m']/K['homes_m'])}) would be better off.** They pay for a licence today and would pay £30 less.
- **{m(F['new_payers_m'])} million households ({pc(F['lose_m']/K['homes_m'])}) would be worse off.** They pay for no licence today, do not hold a free one, and would pay £150 for the first time. About half of them ({m(K['evade_today_m'])} million) need a licence today and evade it, and the rest do not need one. [MoneyWeek](https://moneyweek.com/personal-finance/tv-licence-fee-lisa-nandy) reports about 6 million, without giving a method.
- **{m(C['free_m'])} million households aged 75 or over on Pension Credit would see no change**, because they keep a free licence. About {round(1000*C['blind_homes_m'])},000 households registered blind pay half, so they save £15 or newly pay £75.
- In the lowest income decile, {pc(F['decile']['1']['gain'])} of households would be better off and {pc(F['decile']['1']['lose'])} worse off, and **the average household would pay £{g1(F['decile']['1']['avg'])} a year more**. In the highest decile, {pc(F['decile']['10']['gain'])} would be better off and {pc(F['decile']['10']['lose'])} worse off. In the top three deciles the average household would pay £{round(min(topd))} to £{round(max(topd))} less.
- **If every household paid, the licence would raise £{F['revenue_bn']:.2f} billion, against £{C['licence_revenue_bn']:.2f} billion from the £180 TV licence**, which counts only the households that pay today. With every household paying, a rate of about £{round(F['neutral_rate'])} would raise as much as the TV licence does. For a levy collected through council tax, [Tax Policy Associates](https://taxpolicy.org.uk/2026/12/10/bbc-levy-council-tax-winners-losers/) put that rate at £139 and [Peter Kellner](https://kellnerp.substack.com/p/a-progressive-way-to-pay-for-the) at £143.
- At today's evasion rate of {100*E['rate']:.2f}% ([BBC](https://assets.publishing.service.gov.uk/media/6a578e479e63154454413739/Licence_Fee_Trust_Statement_Accessible.pdf); about 12% in the [white paper](https://www.gov.uk/government/publications/our-national-broadcaster-personal-local-universal-the-bbc-royal-charter-review-white-paper/our-national-broadcaster-personal-local-universal-the-bbc-royal-charter-review-white-paper)) among all the households charged, **the licence would raise £{E['revenue_all_bn']:.2f} billion, £{C['licence_revenue_bn']-E['revenue_all_bn']:.2f} billion less than the TV licence**. If only the {m(F['new_payers_m'])} million households that newly pay had that evasion rate, the licence would raise £{E['revenue_bn']:.2f} billion and the lowest decile's average loss would be £{g1(E['decile']['1'])}.
- **A £100 tier for households on [Universal Credit](https://www.gov.uk/universal-credit) or Pension Credit**, our own illustration that uses benefit receipt to stand in for the hardship support the white paper names, would change the lowest decile's average **from paying £{g1(F['decile']['1']['avg'])} more to paying £{g1(X['decile']['1']['avg'])} more**. It would bill £{X['revenue_bn']:.2f} billion. A £100 tier for the {C['young_homes_m']:.2f} million households in which everyone is under 25 would bill £{1000*(F['revenue_bn']-U['revenue_bn']):.0f} million less than the £150 licence.

## What would change

Today a household pays £180 a year if it watches live TV on any channel or uses BBC iPlayer. The national media licence charges households whether or not they watch. Table 1 compares the TV licence with the national media licence and two illustrations of the £100 basic tier.

**Table 1: Before and after, annual charge per household**

| | Before: TV licence | After: £150 licence | After, with £100 tier for Universal Credit and Pension Credit homes | After, with £100 tier for under-25 homes |
| - | - | - | - | - |
| Watches live TV or iPlayer | £180 | £150 | £150 | £150 |
| Does not watch either | £0 | £150 | £150 | £150 |
| On Universal Credit, or Pension Credit under age 75 | £180 if it watches | £150 | £100 | £150 |
| Everyone in the household under 25 | £180 if it watches | £150 | £150 | £100 |
| Aged 75 or over on Pension Credit | £0 | £0 | £0 | £0 |
| How it is collected | TV Licensing | TV Licensing | TV Licensing | TV Licensing |

_Note: The first two rows describe households outside the groups below them. A household that is both under 25 and on Universal Credit would pay £100 under either tier. A household registered blind pays half of each charge._

The white paper sets the £150 rate and keeps the concessions. It leaves the basic tier's scope to consultation. Our two tiers are our own illustrations of two options it names: under-25s, and hardship support, for which we use receipt of Universal Credit or Pension Credit. We found no rule in the white paper for student-only homes, second homes or empty homes. We charge every household in its main home, student-only homes included.

## Example households

We calculate net income and benefits for six households in PolicyEngine, then apply each design. Table 2 describes the households.

**Table 2: Six example households, 2028-29**

| Household | Circumstances | Net income a year | Means-tested benefits a year |
| - | - | -: | -: |
{h1}

_Note: Households live in North West England. Earnings and pensions are the amounts shown, in 2028-29. Net income is after income tax, National Insurance and benefits. It is before rent and council tax, and leaves out Council Tax Reduction and the £100 household energy payment._

Table 3 shows each household's change with and without a licence today.

**Table 3: Annual change in budget for the example households**

| Household | Has a TV licence today | Pays today | £150 licence | £100 tier for Universal Credit and Pension Credit homes | £100 tier for under-25 homes |
| - | - | -: | -: | -: | -: |
{h2}

_Note: In every table and chart, a plus sign means the household's budget rises because it pays less, and a minus sign means it falls._

For these households, **the change depends on whether they hold a licence today**, not on their income. The young single adult and the higher-earning couple each gain £30 with a licence and lose £150 without one. For the young adult, £150 is {100*150/HS[0]['net']:.1f}% of net income. For the couple it is {100*150/HS[3]['net']:.1f}%.

The tiers change the result for the households they cover. The young adult, aged 23, would pay £100 under the under-25 tier, and the lone parent, through Universal Credit, would pay £100 under the other tier. Each would then save £80 with a licence today and pay £100 more without one. The pensioner aged 78 keeps a free licence and pays nothing in any design.

Figure 1 varies earnings for the four working-age households and shows each change as a share of net income or in pounds a year. Its menu switches between household types, and the buttons switch between percentages and pounds. The £100 tier in the figure is the one for Universal Credit and Pension Credit homes.

{fig1}

The £150 charge is the same at every level of earnings, so its share of net income falls as earnings rise. For the lone parent without a licence today, the £150 licence takes {abs(at(0)['no_flat']):.2f}% of net income at no earnings, {abs(at(16000)['no_flat']):.2f}% at £16,000 and {abs(at(80000)['no_flat']):.2f}% at £80,000. The £100 tier applies while the household receives Universal Credit, up to earnings of about £{UCEND:,.0f}. One pound above that point, the charge rises by £50 and the two designs become the same. For the young single adult, £150 is {abs(at(0,'single')['no_flat']):.1f}% of net income at no earnings and {abs(at(80000,'single')['no_flat']):.1f}% at £80,000. The higher-earning couple receives no Universal Credit at any level shown, so the two designs are the same for it.

## Results by income

We rank people by household net income, adjusted for household size, and split them into ten equal groups. Table 4 shows the share of households in each decile that would be better off and worse off, and how the average budget changes in each design.

**Table 4: The £150 national media licence by income decile, 2028-29**

| Income decile | Better off | Worse off | No change | Average change in budget, £150 licence | £100 tier for Universal Credit and Pension Credit homes | £100 tier for under-25 homes |
| - | -: | -: | -: | -: | -: | -: |
{rows}

_Note: The first three columns are shares of households under the £150 licence. The same households are better off and worse off under the two tiers, by different amounts. "No change" is households aged 75 or over on Pension Credit, who keep a free licence. Shares may not sum to 100% because of rounding._

**In every decile more households would be better off than worse off.** The share worse off falls from {pc(F['decile']['1']['lose'])} in the lowest decile to {pc(F['decile']['10']['lose'])} in the highest. Figure 2 plots the average change. Its menu switches between the £150 licence and the two tiers, as in Figures 4 to 6.

{block(chart)}

Two effects set each decile's average. Licence payers gain £30, and households without a licence lose £150, so a decile's average falls once more than one household in six of those charged has no licence today. The £150 licence also bills £{round(1000*(F['revenue_bn']-C['licence_revenue_bn']))} million more than the TV licence, about £{round(1000*(F['revenue_bn']-C['licence_revenue_bn'])/K['homes_m'])} a household. At the revenue-neutral rate of about £{round(F['neutral_rate'])}, the lowest decile's average loss is £{g1(K['flat_neutral']['decile']['1']['avg'])}.

The tier for Universal Credit and Pension Credit homes lowers the charge for the {m(K['benefit_homes_m']-C['free_m'])} million households that receive either benefit and do not hold a free licence. The lowest decile still loses £{g1(X['decile']['1']['avg'])} on average, because some households there have no licence and receive neither benefit. It bills £{X['revenue_bn']:.2f} billion, £{round(1000*(C['licence_revenue_bn']-X['revenue_bn']))} million less than the TV licence raises. The under-25 tier changes each decile's average by up to £{max(abs(U['decile'][k]['avg']-F['decile'][k]['avg']) for k in dec):.2f}, because few households consist only of people under 25.

## Results by household type, tenure and nation

Figure 3 shows the share of households better off and worse off by household type and tenure, ranked by the share worse off.

{fig3}

{pc(F['type']['Lone parent']['lose'])} of lone parents, {pc(F['tenure']['private']['lose'])} of private renters and {pc(F['tenure']['social']['lose'])} of social renters would be worse off, against {pc(F['type']['Pensioner couple or group']['lose'])} of pensioner couples or groups. {pc(F['type']['Single pensioner']['same'])} of single pensioners would see no change, because they hold a free licence. Figure 4 shows what that means for average budgets by household type.

{gchart(4,"household type","type",TY,subtitle="Average per household. Above zero, the household pays less than today. Single adults are of working age. Couples include larger groups of adults.")}

**Lone parents have the largest average loss from the £150 licence, at £{g1(F['type']['Lone parent']['avg'])} a year**, followed by single working-age adults at £{g1(F['type']['Single working-age adult']['avg'])}. Pensioner couples or groups gain £{g1(F['type']['Pensioner couple or group']['avg'])}. The tier for Universal Credit and Pension Credit homes moves lone parents most, to an average gain of £{g1(X['type']['Lone parent']['avg'])}, because {pc(K['lone_parent_uc'])} of lone-parent households receive Universal Credit in our model. That gain may be overstated, because the model puts more lone parents on Universal Credit than survey data does (see Methodology and limits). Figure 5 repeats the comparison by tenure.

{gchart(5,"tenure","tenure",TN)}

**Private renters lose £{g1(F['tenure']['private']['avg'])} on average from the £150 licence and social renters lose £{g1(F['tenure']['social']['avg'])}.** With the tier for Universal Credit and Pension Credit homes, social renters gain £{g1(X['tenure']['social']['avg'])} on average. Private renters still lose £{g1(X['tenure']['private']['avg'])}, because {pc(F['tenure']['private']['lose'])} of them have no licence today and those on neither benefit pay £150. Figure 6 shows the four nations.

{gchart(6,"nation","country",CN)}

The average household loses £{g1(F['country']['SCOTLAND']['avg'])} in Scotland, £{g1(F['country']['ENGLAND']['avg'])} in England, £{g1(F['country']['NORTHERN_IRELAND']['avg'])} in Northern Ireland and £{g1(F['country']['WALES']['avg'])} in Wales from the £150 licence. {pc(F['country']['SCOTLAND']['lose'])} of households in Scotland would be worse off, against {pc(F['country']['ENGLAND']['lose'])} in England.

## How the estimates compare with official figures

Every estimate of the national media licence in this post is for 2028-29. Table 5 also checks our count of today's TV licence against official figures. Those rows use 2026-27, because the official figures cover 2025-26 and 2026-27.

**Table 5: Licence totals**

| Measure | PolicyEngine | Other figures |
| - | -: | -: |
| TV licence revenue today | £{Z['licence_revenue_bn']:.2f}bn in 2026-27 | £3.88bn in 2025-26 ([BBC](https://assets.publishing.service.gov.uk/media/6a578e479e63154454413739/Licence_Fee_Trust_Statement_Accessible.pdf)); £3.9bn forecast for 2026-27 ([OBR](https://www.gov.uk/government/publications/october-2026-economic-and-fiscal-outlook/economic-and-fiscal-outlook-october-2026)) |
| Households that pay for a licence today | {m(Z['paying_m'])}m, {pc(paying_share)} of households; {pc(holding_share)} including free licences, in 2026-27 | 23 million licence fee payers, and 80% of households paying ([government](https://www.gov.uk/government/news/first-cut-to-licence-fee-in-history-brings-price-down-for-millions-of-households)); fewer than 80% of households contributing (white paper); 22.0m paid licences sold in 2025-26, including businesses (BBC) |
| Free licences, aged 75 or over on Pension Credit | {Z['free_m']:.2f}m eligible households in 2026-27 | 0.83m licences issued in 2025-26, and another 0.28m in care homes and sheltered housing, with or without Pension Credit (BBC) |
| Households that newly pay for a £150 licence | {m(F['new_payers_m'])}m in 2028-29 | About 6 million ([MoneyWeek](https://moneyweek.com/personal-finance/tv-licence-fee-lisa-nandy), no method given) |
| Revenue from a £150 licence, if every household pays | £{F['revenue_bn']:.2f}bn in 2028-29 | None published |

_Note: The BBC's 22.0 million is 22.834 million licences sold less 827,000 free ones._

Our revenue for 2026-27 is {100*(Z['licence_revenue_bn']/3.9-1):.0f}% above the OBR's forecast and {100*(Z['licence_revenue_bn']/3.879-1):.0f}% above the BBC's 2025-26 figure, when the fee was £174.50. Our results use the licence holding in Microcosm UK as it is, with no adjustment to the OBR's forecast. If we scale down the number of paying households in the same data to match the OBR's £3.9 billion, {m(Q['new_payers_m'])} million households would newly pay in 2028-29 instead of {m(F['new_payers_m'])} million, and the average household in the lowest decile would pay £{g1(Q['decile']['1'])} a year more instead of £{g1(F['decile']['1']['avg'])}.

The white paper says fewer than 80% of households contribute. We find that {pc(paying_share)} pay for a licence and {pc(holding_share)} hold one, free licences included. The government's announcement gives 23 million payers and does not say how it counts them. The BBC's licence sales include licences bought by businesses and other non-domestic premises, which we do not model.

Our count of free licences is {100*(Z['free_m']/0.827-1):.0f}% above the BBC's 0.83 million. We count every household with someone aged 75 or over on Pension Credit, including any that have not claimed a free licence, and we treat all of them as seeing no change. Our data uses official counts of Pension Credit claimants as targets. {PC75['great_britain']['value']/1e6:.2f} million claimants were aged 75 or over in Great Britain on average in 2025 ([Department for Work and Pensions](https://stat-xplore.dwp.gov.uk/)), and {PC75['northern_ireland']['value']/1e6:.2f} million in Northern Ireland in May 2026 ([Department for Communities](https://www.communities-ni.gov.uk/publications/benefits-statistics-summary-publication-accredited-official-statistics-may-2026)). The count for Great Britain includes people who live outside private households, such as care home residents ([Department for Work and Pensions](https://www.gov.uk/government/statistics/income-related-benefits-estimates-of-take-up-financial-year-ending-2024/background-information-and-methodology-for-financial-year-ending-2024)). The BBC's 0.83 million leaves out another 0.28 million free licences in care homes and sheltered housing, where it gives one to residents aged 75 or over with or without Pension Credit. We do not model that rule.

Before the white paper, [Tax Policy Associates](https://taxpolicy.org.uk/2026/12/10/bbc-levy-council-tax-winners-losers/) and [Peter Kellner](https://kellnerp.substack.com/p/a-progressive-way-to-pay-for-the) modelled a levy collected through council tax, and found that £139 and £143 a household would raise the licence's revenue. Our equivalent rate is £{round(F['neutral_rate'])}. Collection through council tax changes who pays, so their distributional figures are not directly comparable. We found no other published estimate of the national media licence by income decile.

## Methodology and limits

The code, results and this post's text are in the [uk-bbc-levy repository](https://github.com/PolicyEngine/uk-bbc-levy).

We run [PolicyEngine UK](https://github.com/PolicyEngine/policyengine-uk) for 2028-29 ({VER}), on the [Microcosm UK](https://github.com/PolicyEngine/microcosm) dataset. We hold other incomes fixed, so each household's change is the licence it pays today less the new one. We assume no behavioural response. Our main results assume that every household pays. The [white paper](https://www.gov.uk/government/publications/our-national-broadcaster-personal-local-universal-the-bbc-royal-charter-review-white-paper/our-national-broadcaster-personal-local-universal-the-bbc-royal-charter-review-white-paper) aims to reduce evasion, which was about 12% in 2025/26. The key results also apply today's evasion rate, first to every household charged and then only to those that would pay for the first time.

**Timing.** The new Charter is expected to come into force on 1 January 2028, and the government will set out when the new licence begins. We assume it applies throughout 2028-29. We compare the £150 licence with today's £180 fee, as the government does, and project neither forward. Incomes, benefits and the population are for 2028-29.

**Who has no licence.** Microcosm UK records whether each household needs a TV licence and whether it evades one. PolicyEngine [imputes](https://github.com/PolicyEngine/microcosm/pull/2048) this from the [Living Costs and Food Survey](https://www.ons.gov.uk/peoplepopulationandcommunity/personalandhouseholdfinances/incomeandwealth/methodologies/livingcostsandfoodsurvey) 2024-25, which shows whether a household has a licence. A machine learning model estimates each household's chance of paying for a licence from its characteristics, including the age of its oldest member. Households aged 75 or over on Pension Credit hold a free licence. The imputation sets the overall level to the BBC's [accounts](https://assets.publishing.service.gov.uk/media/6a578e479e63154454413739/Licence_Fee_Trust_Statement_Accessible.pdf) for 2024-25, when 89.96% of homes needed a licence and 12.29% of those evaded it, so 78.9% held one.

- Licence holding could be lower by 2028. The BBC's accounts show the share of homes that need a licence falling to 87.22% in 2025-26. If it is lower, more households would newly pay.
- The imputation spreads households without a licence more evenly by income than the survey does. Among households without a free licence, the lowest decile's share is {K['decile1_ratio']['survey']:.1f} times the average in the survey and {K['decile1_ratio']['microcosm']:.1f} times in our data. Our estimate of the lowest decile's average loss, £{g1(F['decile']['1']['avg'])}, may therefore be too low. As a check, we ran our earlier model, fitted to the survey and scaled to the BBC's 2025-26 rates. Its ratio is {K['decile1_ratio']['survey_model']:.1f}. It has {m(K['survey_model']['new_payers_m'])} million households newly paying and an average loss of £{g1(K['survey_model']['decile']['1'])} in the lowest decile.
- The survey cannot separate households that need no licence from those that evade it. The split in the key results therefore rests on the BBC's rates, not on survey answers.
- We changed how we estimate who has a licence. A draft of this post from 15 December 2026, which [The Spectator](https://spectator.com/article/burnhams-bbc-tax-is-regressive/) quoted, used the earlier model, an earlier dataset and 2026-27. It put the share without a licence at 38% in the lowest decile and 46% among private renters. This post's estimates are {pc(F['decile']['1']['no_licence'])} and {pc(F['tenure']['private']['no_licence'])}.
- We have read the survey's 2020-21 questionnaire, not the 2024-25 one. It counts a household as having no licence if someone outside it pays, and a licence paid through the rent may be missed. Both could overstate the share without one.

**Lone parents on Universal Credit.** In our model {pc(K['lone_parent_uc'])} of lone-parent households receive Universal Credit. In the [Family Resources Survey 2024-25](https://www.gov.uk/government/statistics/family-resources-survey-financial-year-2024-to-2025), {pc(K['frs']['lone_parent_homes_uc'])} of one-adult households with children report it. Our data uses as a target the Department for Work and Pensions' count of {DWP['value']/1e6:.2f} million Universal Credit households made up of a single person with children (Great Britain, monthly average for 2025, from [Stat-Xplore](https://stat-xplore.dwp.gov.uk/); we keep the [figure and its source](https://github.com/PolicyEngine/uk-bbc-levy/blob/main/sources/dwp_uc_single_with_children_2025.json) with our code). That is more than the {K['frs']['lone_parent_families_gb_m']:.2f} million lone-parent families the survey finds in Great Britain in total, so the model puts nearly every lone parent on Universal Credit. The £{g1(X['type']['Lone parent']['avg'])} average gain from the tier for Universal Credit and Pension Credit homes may therefore be overstated.

**Coverage.** We count private households in their main homes, so second homes, empty homes and businesses are left out. The survey does not cover care homes, so we leave out their reduced-cost licences. We give the 50% discount to the {1000*C['blind_homes_m']:.0f},000 households in which someone is blind in our data, today and under the new licence. Northern Ireland, Scotland and Wales pay the same licence as England.

**Poverty.** We do not report poverty effects. PolicyEngine's net income measure for poverty follows the Department for Work and Pensions' [Households Below Average Income](https://www.gov.uk/government/collections/households-below-average-income-hbai--2) definition: it deducts council tax but not the TV licence, and it counts a free licence as income. We have not estimated how the national media licence would change measured poverty.
"""
open("draft-post.md","w").write(post)
