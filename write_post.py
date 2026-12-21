import json
R=json.load(open("results.json"));C=R["central"];I=R["interval_90"];K=R["checks"];L=K["level"];g1=lambda v:abs(round(v))
F,X,B=C["flat"],C["flat_benefit_exempt"],C["banded"]
gbp=lambda v:("−" if round(v)<0 else "+" if round(v)>0 else "")+f"£{abs(round(v))}"
pc=lambda v:f"{round(100*v)}%"
iv=lambda s,g,k:" to ".join(gbp(v) for v in I[f"{s}/{g}/{k}/avg"])
dec=[str(i) for i in range(1,11)]
rows="\n".join(f"| {'1 (lowest)' if k=='1' else '10 (highest)' if k=='10' else k} | {pc(F['decile'][k]['no_licence'])} | {pc(F['decile'][k]['lose'])} | {gbp(F['decile'][k]['avg'])} | {iv('flat','decile',k)} | {gbp(X['decile'][k]['avg'])} | {gbp(K['exempt_neutral']['decile'][k]['avg'])} | {gbp(B['decile'][k]['avg'])} |" for k in dec)
order=["Single working-age adult","Lone parent","Other working-age, no children","Couple or group with children","Single pensioner","Pensioner couple or group"]
trow=lambda g,k,n:f"| {n} | {pc(F[g][k]['no_licence'])} | {pc(F[g][k]['lose'])} | {gbp(F[g][k]['avg'])} | {iv('flat',g,k)} | {gbp(X[g][k]['avg'])} |"
M=R["meta"];VER=f"policyengine {M['policyengine']}, policyengine-uk {M['policyengine-uk']}, Microcosm UK build ec078bb0"
assert M["sha256"].startswith("50541929")  # build ec078bb0
SRC=f"PolicyEngine estimates ({VER}) and the Living Costs and Food Survey 2024-25"
block=lambda c:"```chart\n"+json.dumps(c,indent=2,ensure_ascii=False)+"\n```"
FM={"decimals":0,"prefix":"£","signed":True}; YL="Average change in budget (£ a year)"
S3=[{"key":"flat","name":"Flat £150","color":"primary"},{"key":"exempt","name":"Flat £150, benefit exemption","color":"secondary"},{"key":"band","name":"Levy by council tax band","color":"tertiary"}]
TN=[("private","Private renters"),("social","Social renters"),("mortgage","Owners with a mortgage"),("outright","Outright owners")]
CN=[("ENGLAND","England"),("SCOTLAND","Scotland"),("WALES","Wales"),("NORTHERN_IRELAND","Northern Ireland")]
def gchart(n,what,g,keys,**k):
    return block({"type":"bar","title":f"Figure {n}: Average change in household budgets by {what}, 2026-27","subtitle":"Average per household. Above zero, the household pays less than today.","xKey":"group","yLabel":YL,"format":FM,"valueLabels":False,"series":S3,"data":[{"group":n2,"flat":round(F[g][a]["avg"]),"exempt":round(X[g][a]["avg"]),"band":round(B[g][a]["avg"])} for a,n2 in keys],"source":SRC,**k})
nl=sorted([(n,F["type"][k]["no_licence"]) for k,n in ((k,k) for k in order)]+[(n,F["tenure"][k]["no_licence"]) for k,n in TN],key=lambda t:-t[1])
fig2=block({"type":"bar","title":"Figure 2: Share of households with no TV licence today, by household type and tenure","subtitle":"Estimated. Leaves out households with a free licence.","xKey":"group","yLabel":"Share of households (%)","format":{"decimals":0,"suffix":"%"},"orientation":"horizontal","legend":False,"series":[{"key":"v","name":"No licence today","color":"primary"}],"data":[{"group":n,"v":round(100*v)} for n,v in nl],"source":SRC})
TY=[("Single working-age adult","Single, working age"),("Lone parent","Lone parent"),("Other working-age, no children","Other, no children"),("Couple or group with children","With children"),("Single pensioner","Single pensioner"),("Pensioner couple or group","Pensioner couple")]
HS=R["households"]; money=lambda v:f"£{round(v):,}"
aw={"uc":"Universal Credit","pc":"Pension Credit"}
hb=lambda h:" and ".join(f"{aw[k]} {money(h[k])}" for k in("uc","pc") if h[k]>0) or "None"
h1="\n".join(f"| {h['name']} | {h['desc']} | {h['band']} | {money(h['net'])} | {hb(h)} |" for h in HS)
def hr(h,tv):
    paid=0 if h["free"] or not tv else 180
    return " | ".join([f"£{paid}"]+[gbp(paid-h["charge"][d]) for d in("flat","exempt","band")])
h2="\n".join((f"| {h['name']} | Free licence | {hr(h,True)} |" if h["free"] else f"| {h['name']} | Yes | {hr(h,True)} |\n| | No | {hr(h,False)} |") for h in HS)
drop=max(abs(K["drop75"]["decile"][k]-F["decile"][k]["avg"]) for k in dec)
r39=[round(3900/h) for h in (F["billed_m"],29.373,29.0,28.0/.96)]; revgap=max(abs(C["licence_revenue_bn"]/v-1) for v in (3.879,3.9))
base39=lambda homes:f"£{round(3900/homes)}"
chart={"type":"bar","title":"Figure 1: Average change from replacing the £180 TV licence with a flat £150 levy, by income decile, 2026-27","subtitle":"Average per household, by decile of people in the UK ranked by equivalised household net income (1 = lowest).","xKey":"decile","yLabel":"Average change in budget (£ a year)","format":{"decimals":0,"prefix":"£","signed":True},"valueLabels":False,"series":[{"key":"flat","name":"Flat £150","color":"primary"},{"key":"exempt","name":"Flat £150, Universal Credit and Pension Credit homes exempt","color":"secondary"}],"data":[{"decile":k,"flat":round(F["decile"][k]["avg"]),"exempt":round(X["decile"][k]["avg"])} for k in dec],"source":SRC}
m=lambda v:f"{v:.1f}"
exempt_m=F["billed_m"]-X["billed_m"]
d1w,d1o=g1(F["decile"]["1"]["avg"]),g1(K["student"]["decile_without_term"]["1"])
STU=f"£{d1w} with or without a separate term for them" if d1w==d1o else f"£{d1w} with a separate term for them and £{d1o} without"
post=f"""# Who would pay a £150 BBC levy on council tax?

**DRAFT for review, 11 December 2026. Not for publication until the white paper confirms a design.**

A £150 BBC levy is a press-reported option, and the UK Government has not announced it as policy. [Tax Policy Associates](https://taxpolicy.org.uk/2026/12/10/bbc-levy-council-tax-winners-losers/) attributes the figure to The Times, which reported that ministers are considering replacing the £180 TV licence with £150 from every household, collected through council tax.

The government's [December 2025 Green Paper](https://www.gov.uk/government/consultations/britains-story-the-next-chapter-the-bbc-royal-charter-review-green-paper-and-public-consultation/britains-story-the-next-chapter-bbc-royal-charter-review-green-paper-and-public-consultation) said it was not considering a new tax on households to fund the BBC. In December 2026 the Culture Secretary, Lisa Nandy, [told Sky News](https://www.newshub.co.uk/politics/2026/12/08/bbc-household-levy-under-consideration-what-it-could-mean/) that ministers had not ruled a levy out. Press reports expect a white paper in [the week of 14 December](https://www.aol.co.uk/articles/bbc-funded-could-change-taxpayers-164349000.html), with new funding from January 2028.

PolicyEngine estimates how the reported £150 levy would change household budgets by income, household type and nation, at 2026-27 prices.

Key results for a flat £150 levy that keeps today's free licence for people aged 75 or over on Pension Credit:

- {m(F['gain_m'])} million households that pay for a licence today would pay £30 less.
- {m(F['new_payers_m'])} million households would pay £150 for the first time. They pay for no licence today and do not hold a free one.
- {pc(F['decile']['1']['no_licence'])} of households in the lowest income decile have no licence, we estimate, against {pc(F['decile']['10']['no_licence'])} in the highest. The average household in the lowest decile would pay £{g1(F['decile']['1']['avg'])} a year more. That figure runs from £{g1(L['survey']['1'])} to £{g1(L['reach_falls']['1'])} across our tests of how many households have no licence. In the top three deciles the average would stay about the same.
- The levy would bill £{F['revenue_bn']:.2f} billion, against £{C['licence_revenue_bn']:.2f} billion from the licence. A flat rate of about £{round(F['neutral_rate'])} would bill the same amount as the licence raises.
- Exempting households on Universal Credit or Pension Credit would change the lowest decile's average from paying £{abs(round(F['decile']['1']['avg']))} more to paying £{round(X['decile']['1']['avg'])} less. At £150, that design bills £{C['licence_revenue_bn']-X['revenue_bn']:.1f} billion less than the licence. Matching the licence would take a rate of about £{round(X['neutral_rate'])}, and the lowest decile's average would then stay about the same.

## What would change

Today a household pays £180 a year if it watches live TV on any channel or uses BBC iPlayer. A levy would charge households whether or not they watch. Table 1 compares the licence with the three designs we model.

**Table 1: Before and after, annual charge per household**

| | Before: TV licence | After: flat £150 | After: flat, with benefit exemption | After: by council tax band |
| - | - | - | - | - |
| Watches live TV or iPlayer | £180 | £150 | £150 | £100 (band A) to £300 (band H) |
| Does not watch either | £0 | £150 | £150 | £100 to £300 |
| On Universal Credit, or Pension Credit under age 75 | £180 if it watches | £150 | £0 | £100 to £300 |
| Aged 75 or over on Pension Credit | £0 | £0 | £0 | £0 |
| Everyone a full-time student | £180 if it watches | £0 | £0 | £0 |
| How it is collected | TV Licensing | Council tax bill | Council tax bill | Council tax bill |

_Note: Band D pays £150 in the banded design. The first two rows describe households outside the groups below them._

In the flat design, a household that pays for a licence saves £30 and a household without one pays £150 more. The other two designs change the charge by benefit receipt or by council tax band.

The government has not confirmed any of these designs. The press reports we have read describe a flat charge, and council tax itself varies by band. The benefit exemption is our own illustration. We assume that people aged 75 or over on Pension Credit keep their free licence, and that student-only homes pay nothing because they are exempt from council tax. The government has not said whether Council Tax Reduction, the means-tested discount on council tax bills, would apply (see Methodology and limits).

## Example households

We calculate net income and benefits for six households in PolicyEngine, then apply each design. Table 2 describes the households.

**Table 2: Six example households, 2026-27**

| Household | Circumstances | Council tax band | Net income a year | Means-tested benefits a year |
| - | - | - | -: | -: |
{h1}

_Note: Households live in North West England. Net income is after income tax, National Insurance and benefits. It is before council tax and the licence, and leaves out the £100 household energy payment. We chose the bands for illustration._

Two of the six receive a benefit that the exemption would cover: the lone parent, through Universal Credit, and the single pensioner, through Pension Credit. Table 3 shows each household's change with and without a licence today.

**Table 3: Annual change in budget for the example households**

| Household | Has a TV licence today | Pays today | Flat £150 | With benefit exemption | By council tax band |
| - | - | -: | -: | -: | -: |
{h2}

_Note: In every table and chart, a plus sign means the household's budget rises because it pays less, and a minus sign means it falls._

Holding a licence matters more than income in the flat design. The single renter and the higher-earning couple each gain £30 with a licence and lose £150 without one. For the renter, £150 is {100*150/HS[0]['net']:.1f}% of net income. For the couple it is {100*150/HS[3]['net']:.1f}%.

The exemption changes the result for the lone parent, who saves the whole £180 with a licence and pays nothing without one. The banded design costs the higher-earning couple in band F £217, so they pay £37 more than the licence. The pensioner aged 78 keeps a free licence today and pays nothing in any design. If the levy ended that concession, they would pay £150 in the flat design.

## Results by income

We rank people by household net income, adjusted for household size, and split them into ten equal groups. Table 4 shows how many households in each decile have no licence, and how the average budget changes in each design.

**Table 4: Flat £150 levy by income decile, 2026-27**

| Income decile | No licence today | Would pay more | Average change in budget, flat | Sampling interval (90%) | Exemption at £150 | Exemption at £{round(X['neutral_rate'])} | By band |
| - | -: | -: | -: | -: | -: | -: | -: |
{rows}

_Note: Averages whose interval includes zero are not distinguishable from no change. "No licence" leaves out free licences. Student-only homes have no levy, so slightly fewer households pay more than have no licence._

The share without a licence falls from {pc(F['decile']['1']['no_licence'])} in the lowest decile to {pc(F['decile']['10']['no_licence'])} in the highest. Figure 1 plots the average change for the flat levy with and without the benefit exemption.

{block(chart)}

Two effects set each decile's average. Licence payers gain £30, and households without a licence lose £150, so a decile's average falls once more than about one household in six has no licence. The flat levy also bills £{round(1000*(F['revenue_bn']-C['licence_revenue_bn']))} million more than the licence, about £{round(1000*(F['revenue_bn']-C['licence_revenue_bn'])/K['homes_m'])} a household. At the revenue-neutral rate of about £{round(F['neutral_rate'])}, the lowest decile's average loss is £{g1(K['flat_neutral']['decile']['1']['avg'])}, and each of the top three deciles gains about £{g1(K['flat_neutral']['decile']['9']['avg'])} on average.

The benefit exemption covers a further {m(exempt_m)} million households. {pc(X['decile']['1']['lose'])} of the lowest decile would still pay more, because they have no licence and receive neither benefit. At £150, this design bills £{X['revenue_bn']:.2f} billion, £{C['licence_revenue_bn']-X['revenue_bn']:.1f} billion less than the licence. At the matching rate of about £{round(X['neutral_rate'])}, licence payers outside the exemption save about £{round(180-X['neutral_rate'])} a year, and average budgets fall by £{g1(K['exempt_neutral']['decile']['9']['avg'])} in the ninth decile and £{g1(K['exempt_neutral']['decile']['10']['avg'])} in the highest.

Under the banded design, {m(B['lose_m'])} million households would pay more. They are the {m(B['new_payers_m'])} million without a licence, and {m(B['lose_m']-B['new_payers_m'])} million licence payers in band E or above, where the charge exceeds £180 (£183 in band E). The average budget falls by £{abs(round(B['decile']['1']['avg']))} in the lowest decile, where more households have no licence, and by £{abs(round(B['decile']['10']['avg']))} in the highest, where more live in band E or above.

## Results by household type, tenure and nation

The share of households without a licence drives the flat levy's results. Figure 2 ranks household types and tenures by that share.

{fig2}

We estimate that {pc(F['tenure']['private']['no_licence'])} of private renters and {pc(F['type']['Single working-age adult']['no_licence'])} of single working-age adults have no licence, against {pc(F['type']['Pensioner couple or group']['no_licence'])} of pensioner couples. Figure 3 shows what that means for budgets by household type in the three designs.

{gchart(3,"household type","type",TY)}

Single working-age adults have the largest average loss from the flat levy, at £{g1(F['type']['Single working-age adult']['avg'])} a year (sampling interval {iv('flat','type','Single working-age adult')}). Pensioner couples gain £{g1(F['type']['Pensioner couple or group']['avg'])}. The exemption moves lone parents most, from a £{g1(F['type']['Lone parent']['avg'])} loss to a £{g1(X['type']['Lone parent']['avg'])} gain, because {pc(K['lone_parent_uc'])} of lone-parent households receive Universal Credit in our model. Treat that gain as an upper estimate, because the model puts more lone parents on Universal Credit than survey data does (see Methodology and limits). Figure 4 repeats the comparison by tenure.

{gchart(4,"tenure","tenure",TN)}

Private renters lose £{g1(F['tenure']['private']['avg'])} on average from the flat levy and social renters lose £{g1(F['tenure']['social']['avg'])}. The exemption turns the social renters' loss into a £{g1(X['tenure']['social']['avg'])} gain. Private renters still lose £{g1(X['tenure']['private']['avg'])} on average, because {pc(X['tenure']['private']['lose'])} of them have no licence and no exemption. Figure 5 shows the four nations.

{gchart(5,"nation","country",CN)}

The average household loses £{g1(F['country']['SCOTLAND']['avg'])} in Scotland, £{g1(F['country']['ENGLAND']['avg'])} in England, £{g1(F['country']['NORTHERN_IRELAND']['avg'])} in Northern Ireland and £{g1(F['country']['WALES']['avg'])} in Wales from the flat levy. The sampling intervals for neighbouring nations overlap or nearly touch. Our licence estimates allow for a separate Scottish effect. In Wales and Northern Ireland they reflect only the mix of incomes, ages, tenures and household types. Northern Ireland has no council tax, so the banded design charges its households the flat £150.

## How the estimates compare with other research

Other researchers have estimated the rate a household levy would need. Their figures differ partly because each raises a different sum from a different number of homes. Table 5 lists each published rate, then divides the same £3.9 billion by the number of homes each source would bill, assuming every bill is paid.

**Table 5: Flat levy needed to replace the licence fee, on a common basis**

| Source | Sum raised | Homes billed | Published rate | Rate to raise £3.9 billion, all bills paid |
| - | -: | -: | -: | -: |
| PolicyEngine | £{C['licence_revenue_bn']:.2f}bn | {m(F['billed_m'])}m | £{round(F['neutral_rate'])} | {base39(F['billed_m'])} |
| [Tax Policy Associates](https://taxpolicy.org.uk/2026/12/10/bbc-levy-council-tax-winners-losers/), December 2026 | £3.90bn | 29.4m | £139 | {base39(29.373)} |
| [Social Market Foundation](https://www.smf.co.uk/publications/valuing-the-bbc-the-potential-economic-and-social-consequences-of-withdrawing-the-bbc-licence-fee/), household levy or council tax option, September 2026 | £3.88bn | 29.0m | £134 | {base39(29.0)} |
| [Peter Kellner](https://kellnerp.substack.com/p/a-progressive-way-to-pay-for-the), December 2026 | £4.0bn | {m(28.0/.96)}m | £143 | {base39(28.0/.96)} |

_Note: The Tax Policy Associates homes are its 30.2 million less 827,000 free licences. The Social Market Foundation gives the same £11.15 a month for a household levy and for a charge added to council tax, and we multiply it by 12. The sum raised is that rate times its homes; its report rounds the licence fee to £3.8 billion. Its main proposal is a different one, a home internet levy of about £11 a month on 29.4 million connections. Peter Kellner divides £4 billion by the almost 28 million households that he says pay council tax, after exemptions and 4% non-payment. We add the 4% back to get the homes billed._

On the common basis, the other three rates are £{min(r39[1:])} to £{max(r39[1:])}, against our £{r39[0]}. Our rate is higher because we bill {m(F['billed_m'])} million homes, {29.0-F['billed_m']:.1f} to {29.373-F['billed_m']:.1f} million fewer than the other sources. We leave out {C['free_m']:.2f} million households with a free licence and {K['student']['model_homes_m']:.2f} million student-only homes, and we count main homes only. Tax Policy Associates also leaves out free licences, but it includes empty and second homes. The Social Market Foundation bills every household. Tax Policy Associates publishes £139 because it also allows for unpaid bills.

Table 6 checks our totals against official figures and Tax Policy Associates.

**Table 6: Licence and levy totals**

| Measure | PolicyEngine, 2026-27 | Official figure | Tax Policy Associates |
| - | -: | -: | -: |
| Licence fee revenue | £{C['licence_revenue_bn']:.2f}bn | £3.88bn in 2025-26 ([BBC](https://assets.publishing.service.gov.uk/media/6a578e479e63154454413739/Licence_Fee_Trust_Statement_Accessible.pdf)); £3.9bn forecast for 2026-27 ([OBR](https://www.gov.uk/government/publications/october-2026-economic-and-fiscal-outlook/economic-and-fiscal-outlook-october-2026)) | £3.90bn |
| Paid licences, and households that gain | {m(F['gain_m'])}m | 22.0m sold in 2025-26, including businesses (BBC) | 22.0m |
| Free licences, aged 75 or over on Pension Credit (ours: eligible households; others: licences issued) | {C['free_m']:.2f}m | 0.83m in 2025-26 (BBC) | 0.83m |
| Households that newly pay | {m(F['new_payers_m'])}m | None published | 6.7m |
| Revenue from a flat £150 | £{F['revenue_bn']:.2f}bn | None published | About £4.2bn |

_Note: The BBC's 22.0 million is 22.834 million licences sold less 827,000 free ones. Tax Policy Associates does not publish the 6.7 million. It is the sum of three groups in its chart: 3.3 million households that do not need a licence, 2.7 million that should have one but do not, and 0.7 million on Council Tax Reduction with no licence._

Our revenue is within {100*revgap:.1f}% of the BBC and OBR figures. Our free-licence count is {C['free_m']-0.827:.2f} million higher than the BBC's. Ours counts households that are eligible, and the BBC's counts licences issued. The BBC figure also leaves out 282,000 free licences issued under a separate scheme for residential care accommodation. The counts are not independent evidence on who pays, because we and Tax Policy Associates both scale to the BBC's licence statistics.

Two other designs are harder to compare. For a levy by council tax band, Peter Kellner estimates that £150 in band D would raise £4 billion, against £{B['revenue_bn']:.2f} billion in our model. Tax Policy Associates estimates £157 in band D to raise £3.90 billion, after Council Tax Reduction. For a flat levy with relief for low incomes, it estimates £151 with Council Tax Reduction. Our £{round(X['neutral_rate'])} is higher because the Universal Credit and Pension Credit exemption covers more households. We found no other published estimate by income decile.

## Methodology and limits

The code, results and this post's text are in the [uk-bbc-levy repository](https://github.com/PolicyEngine/uk-bbc-levy).

We run PolicyEngine UK for 2026-27 ({VER}). Nothing else in the model depends on the licence, so each household's change is the licence it pays today less the levy. We assume no behavioural response and full payment of the levy.

**Who has no licence.** We estimate it from the Living Costs and Food Survey 2024-25 (4,995 households). The survey records a weekly licence cost at a standard rate, at a reduced rate or at zero. We read a cost above zero as having a licence; it does not show what the household paid or when. A statistical model relates having a licence to income, age, tenure, household type, living in London or Scotland, and being a student-only home. We then scale to the BBC's 2025/26 [accounts](https://assets.publishing.service.gov.uk/media/6a578e479e63154454413739/Licence_Fee_Trust_Statement_Accessible.pdf): 87.22% of homes need a licence and 11.93% of those do not have one, so 76.8% hold one.

- The survey reports more licence holding than the BBC's figures: {pc(K['lcfs_none_share'])} of its households record no licence cost, including those with free licences. We use the BBC's level because it matches licence revenue. It gives £{C['licence_revenue_bn']:.2f} billion, against £3.88 billion in the BBC's 2025-26 accounts and the £3.9 billion the OBR forecasts for 2026-27. The survey's level would give £{L['survey']['licence_revenue_bn']:.1f} billion. It would also cut the lowest decile's average loss from £{g1(F['decile']['1']['avg'])} to £{g1(L['survey']['1'])}, and the number of households that newly pay from {m(F['new_payers_m'])} million to {m(L['survey']['new_payers_m'])} million.
- Moving the BBC-based share by two points either way gives a loss of £{g1(L['plus2']['1'])} to £{g1(L['minus2']['1'])} for the lowest decile. Licence holding could fall by more than that. The share of homes that need a licence fell from 89.96% to 87.22% in the latest year. The same fall again would lower licence holding by {100*(R['hold_share']-L['reach_falls']['hold']):.1f} points by 2026-27, and the lowest decile's loss would be £{g1(L['reach_falls']['1'])}.
- Student-only homes do not explain the lowest decile's result. {pc(K['student']['survey_none'])} of them have no licence in the survey, but there are only {K['student']['survey_homes']} in the sample. The lowest decile's average loss is {STU}.
- The survey cannot separate households that need no licence from those that evade it.
- Our main dataset now carries its own licence flags, imputed from the same survey with a different method. They put {pc(K['microcosm_flags']['none_share'])} of homes without a licence, against {pc(K['our_none_share'])} in our model, and spread them less by income: {pc(K['microcosm_flags']['decile_1']['no_licence'])} of the lowest decile, against {pc(F['decile']['1']['no_licence'])} in ours. On those flags the lowest decile would lose £{g1(K['microcosm_flags']['decile_1']['avg'])} a year on average, and {m(K['microcosm_flags']['new_payers_m'])} million households would newly pay. We keep our model because it follows the survey's pattern by income more closely.
- We have read the survey's 2020-21 questionnaire, not the 2024-25 one. It counts a household as having no licence if someone outside it pays, and a licence paid through the rent may be missed. Both could overstate the share without one, most plausibly among renters.
- The survey identifies free licences imperfectly. Leaving out households with anyone aged 75 or over when we fit the model changes the deciles' averages by up to £{drop:.2f} (the second decile), and lowers pensioner couples' average gain from £{g1(F['type']['Pensioner couple or group']['avg'])} to £{g1(K['drop75']['type']['Pensioner couple or group'])}.
- The intervals reflect sampling in both surveys. They leave out uncertainty in the BBC's totals and in the model's form.

**Council Tax Reduction.** We do not model it as an exemption. Our data gives an award to {m(K['ctr_homes_m'])} million households, against about 4.4 million recipients in Great Britain. That total is [458,950 in Scotland](https://www.gov.scot/publications/council-tax-reduction-scotland-2025-2026/) and [257,306 households in Wales](https://www.gov.wales/sites/default/files/publications/2026-08/council-tax-reduction-scheme-annual-report-2025-to-2026.pdf), both in March 2026, plus 3.65 million in England, which Tax Policy Associates takes from the government's table "Local Council Tax Support, snapshot as at 30 September 2026", in its [live tables on local government finance](https://www.gov.uk/government/statistical-data-sets/live-tables-on-local-government-finance). Working-age schemes differ by council in England. The benefit exemption covers a different and larger group: {m(K['benefit_homes_m'])} million households receive Universal Credit or Pension Credit in our model. It should not be read as an estimate of Council Tax Reduction.

**Lone parents on Universal Credit.** In our model {pc(K['lone_parent_uc'])} of lone-parent households receive Universal Credit. In the Family Resources Survey 2024-25, {pc(K['frs']['lone_parent_homes_uc'])} of one-adult households with children report it. Our data is weighted to the Department for Work and Pensions' count of 2.14 million Universal Credit households made up of a single person with children ([Stat-Xplore](https://stat-xplore.dwp.gov.uk/), Great Britain, December 2025). That is more than the {K['frs']['lone_parent_families_gb_m']:.2f} million lone-parent families the survey finds in Great Britain in total, so the model puts nearly every lone parent on Universal Credit. The £{g1(X['type']['Lone parent']['avg'])} average gain from the benefit exemption is therefore an upper estimate.

**Coverage.** We count households in their main homes, so second and empty homes are left out. We bill {m(K['zero_bill']['homes_m'])} million households in Great Britain whose survey record shows no council tax. Leaving them out would cut the lowest decile's average loss to £{g1(K['zero_bill']['decile']['1'])}. Northern Ireland has no council tax; we charge its households £150 in every design. The banded design uses England's band ratios in all of Great Britain. We leave out the half-price licence for blind people.

**Poverty.** We do not report poverty effects. The official income measure deducts council tax but not the licence fee, so if statisticians treated the levy as council tax, measured income would fall even for households that pay less.
"""
open("draft-post.md","w").write(post)
