# UK BBC levy: the national media licence

PolicyEngine's estimates of replacing the £180 TV licence with the £150 national media licence in the government's [BBC Charter Review White Paper](https://www.gov.uk/government/publications/our-national-broadcaster-personal-local-universal-the-bbc-royal-charter-review-white-paper/our-national-broadcaster-personal-local-universal-the-bbc-royal-charter-review-white-paper) (16 December 2026), at 2026-27 incomes and prices. Every household pays; TV Licensing collects it; the existing concessions stay.

**Status: draft, 21 December 2026, on Microcosm UK build ec078bb0.** The post (`draft-post.md`) awaits review.

## Results

Assuming every household pays:

- 21.4 million households pay £30 less, and 6.8 million newly pay £150.
- The lowest income decile loses £39 a year on average (90% sampling interval £32 to £46). The top three deciles are about even.
- The licence bills £4.22 billion, against £3.85 billion from the TV licence. About £137 would bill the same amount.
- At today's evasion rate among households that newly pay, it raises £4.10 billion and the lowest decile loses £33.

`results.json` holds every figure, for four designs: the £150 licence, the same without the free licence for over-75s on Pension Credit, and two illustrations of the £100 basic tier (households on Universal Credit or Pension Credit, and households in which everyone is under 25). The white paper leaves the tier's scope to consultation.

## Method

We fit licence holding on the Living Costs and Food Survey (LCFS) 2024-25, scale it to the BBC's 2025/26 accounts (87.22% of homes need a licence, and 11.93% of those evade), and apply it to Microcosm UK. The BBC's level matches licence revenue; the survey's own level would cut the lowest decile's loss to £16 a year. Microcosm UK's own licence flags (imputed from the LCFS since build 7007b4f8) spread licences less by income, so we keep our fit and report them as a check in `checks.py`. The licence designs are applied in these scripts, not in policyengine-uk. Blind households pay half, today and under the new licence. The post's methodology section lists the limits.

## Run

Run in this order, because `analyse.py` rewrites `results.json`:

| Step | Script | What it does | Needs |
| - | - | - | - |
| 1 | `simulate.py` | One current-law run; writes `frames/` | `MICROCOSM_UK`: path to the certified Microcosm UK file |
| 2 | `analyse.py` | Licence model, scenarios and 200 bootstrap draws | `LCFS_DIR`: folder with the LCFS 2024-25 files |
| 3 | `checks.py` | Revenue-neutral rates and sensitivities | `LCFS_DIR`; `FRS_DIR`: folder with the Family Resources Survey 2024-25 files |
| 4 | `households.py` | Six example households | |
| 5 | `write_post.py` | Writes `draft-post.md` from `results.json` | |

Install with `pip install -r requirements.txt`. The results use policyengine 6.28.5, policyengine-uk 3.0.1 and Microcosm UK build ec078bb0. That build is certified for policyengine-uk 3.0.1 (PolicyEngine/policyengine.py#850) but no policyengine release carries it yet: 6.28.5's bundle defaults to e735f9c8. Pass the ec078bb0 file as `MICROCOSM_UK`; `simulate.py` loads it directly.

## Data

None of the survey inputs is in this repository. Microcosm UK is access-controlled, and the LCFS and Family Resources Survey are licensed through the UK Data Service. `frames/` holds household records and is git-ignored: never commit it. `results.json` holds aggregates only.

## Before publishing

- Match the white paper's design.
- Read the Times report that gave the £150 figure. We cite it through Tax Policy Associates.
- Check the LCFS 2024-25 question wording. We read the 2020-21 questionnaire.
- Add a cover image.
