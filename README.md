# UK BBC levy

PolicyEngine's estimates of replacing the £180 TV licence with a £150 household levy collected through council tax, in 2026-27. The levy is a press-reported option, not announced government policy.

**Status: draft, 11 December 2026; rerun on policyengine 6.28.3 on 15 December.** The post (`draft-post.md`) awaits review and the BBC white paper.

## Results

For a flat £150 levy that keeps the free licence for people aged 75 or over on Pension Credit:

- 21.4 million households pay £30 less, and 6.7 million newly pay £150.
- The lowest income decile loses £36 a year on average (90% sampling interval £28 to £43). The top three deciles are about even.
- The levy bills £4.20 billion, against £3.86 billion from the licence. About £138 would bill the same amount.

`results.json` holds every figure, for four designs: flat, flat without the free licence, flat with a Universal Credit and Pension Credit exemption, and by council tax band.

## Method

Microcosm UK assigns TV ownership and evasion at random, so it cannot show which households have no licence. We fit licence holding on the Living Costs and Food Survey (LCFS) 2024-25, scale it to the BBC's 2025/26 accounts (87.22% of homes need a licence, and 11.93% of those evade), and apply it to Microcosm UK. The BBC's level matches licence revenue; the survey's own level would cut the lowest decile's loss to £13 a year. The levy is applied in these scripts, not in policyengine-uk. The post's methodology section lists the limits.

## Run

Run in this order, because `analyse.py` rewrites `results.json`:

| Step | Script | What it does | Needs |
| - | - | - | - |
| 1 | `simulate.py` | One current-law run; writes `frames/` | `MICROCOSM_UK`: path to the certified Microcosm UK file |
| 2 | `analyse.py` | Licence model, scenarios and 200 bootstrap draws | `LCFS_DIR`: folder with the LCFS 2024-25 files |
| 3 | `checks.py` | Revenue-neutral rates and sensitivities | `LCFS_DIR`; `FRS_DIR`: folder with the Family Resources Survey 2024-25 files |
| 4 | `households.py` | Six example households | |
| 5 | `write_post.py` | Writes `draft-post.md` from `results.json` | |

Install with `pip install -r requirements.txt`. The results use policyengine 6.28.3, policyengine-uk 3.0.1 and Microcosm UK build e735f9c8.

## Data

None of the survey inputs is in this repository. Microcosm UK is access-controlled, and the LCFS and Family Resources Survey are licensed through the UK Data Service. `frames/` holds household records and is git-ignored: never commit it. `results.json` holds aggregates only.

## Before publishing

- Match the white paper's design.
- Read the Times report that gave the £150 figure. We cite it through Tax Policy Associates.
- Check the LCFS 2024-25 question wording. We read the 2020-21 questionnaire.
- Add a cover image.
