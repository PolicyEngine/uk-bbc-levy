# UK BBC levy: the national media licence

PolicyEngine's estimates of replacing the £180 TV licence with the £150 national media licence in the government's [BBC Charter Review White Paper](https://www.gov.uk/government/publications/our-national-broadcaster-personal-local-universal-the-bbc-royal-charter-review-white-paper/our-national-broadcaster-personal-local-universal-the-bbc-royal-charter-review-white-paper) (16 December 2026), in 2028-29, the first full financial year of the new Charter. Every household pays; TV Licensing collects it; the existing concessions stay.

**Status: published 22 December 2026, on policyengine 6.30.0 and Microcosm UK build ec078bb0.**

## Results

Assuming every household pays:

- 22.4 million households are better off by £30, and 5.9 million newly pay £150.
- The lowest income decile loses £21 a year on average: 70% of its households are better off and 28% worse off. The top three deciles gain £2 to £9 on average.
- The licence raises £4.24 billion, against £4.03 billion from the TV licence. About £143 would raise the same amount.
- At today's evasion rate of 11.93% among all the households charged, it raises £3.73 billion.
- 3.0 million of the households that newly pay evade a licence they need today.
- Calibrated to the OBR's £3.9 billion of licence revenue for 2026-27, 6.5 million newly pay and the lowest decile loses £24.

`results.json` holds every figure, for four designs: the £150 licence, the same without the free licence for over-75s on Pension Credit, and two illustrations of the £100 basic tier (households on Universal Credit or Pension Credit, and households in which everyone is under 25). The white paper leaves the tier's scope to consultation.

## Method

Who has a licence today comes from Microcosm UK's own flags. Microcosm imputes them from the Living Costs and Food Survey (LCFS) 2024-25 and levels them to the BBC's 2024-25 accounts ([microcosm#2048](https://github.com/PolicyEngine/microcosm/pull/2048), [microcosm#2180](https://github.com/PolicyEngine/microcosm/pull/2180)). `checks.py` adds three checks: a calibration to the OBR's revenue forecast, non-payment by new payers, and our earlier model, fitted on the LCFS and scaled to the BBC's 2025-26 rates (6.8 million new payers; the lowest decile loses £39). The licence designs are applied in these scripts, not in policyengine-uk. Blind households pay half, today and under the new licence. The post's methodology section lists the limits.

## Run

Run in this order, because `analyse.py` rewrites `results.json`:

| Step | Script | What it does | Needs |
| - | - | - | - |
| 1 | `simulate.py` | One current-law run a year; writes `frames/<year>/`. Run it with `YEAR=2028` (results) and `YEAR=2026` (comparison with official totals) | `MICROCOSM_UK`: path to the certified Microcosm UK file |
| 2 | `analyse.py` | Scenarios, and the earlier survey model | `LCFS_DIR`: folder with the LCFS 2024-25 files |
| 3 | `checks.py` | Revenue-neutral rates and sensitivities | `LCFS_DIR`; `FRS_DIR`: folder with the Family Resources Survey 2024-25 files |
| 4 | `households.py` | Six example households | |
| 5 | `earnings.py` | The working-age example households' change across earnings (after `households.py`) | |
| 6 | `write_post.py` | Writes `draft-post.md` from `results.json` | |

Install with `pip install -r requirements.txt`. The results use policyengine 6.30.0, whose bundle pins policyengine-uk 3.0.1 and Microcosm UK build ec078bb0.

## Data

None of the survey inputs is in this repository. Microcosm UK is access-controlled, and the LCFS and Family Resources Survey are licensed through the UK Data Service. `frames/` holds household records and is git-ignored: never commit it. `results.json` holds aggregates only.

`sources/` holds the published DWP count the post cites, with where we took it from.

## Open question

- The LCFS 2024-25 question wording: we read the 2020-21 questionnaire.
