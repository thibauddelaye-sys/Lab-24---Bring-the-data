# Lab: In God we trust, everyone else bring the data

Statistically rigorous analysis of marketing channel performance, to inform allocation of a $500K monthly budget. Built for the Ironhack AI Bootcamp.

## Dataset

- **Name:** Facebook Ad Campaign Conversion data (`KAG_conversion_data.csv`)
- **Source:** Real anonymised data from a social-media advertising company, widely redistributed for marketing-analytics practice. Mirror used: https://github.com/sssonu/Ad-Campaign-Performance-Optimization (originally a Kaggle dataset).
- **Why chosen:** 1,143 real ad records across 3 distinct campaigns (IDs 916, 936, 1178) plus age/gender/interest breakdowns, with impressions, clicks, spend and conversions — enough to compute CPA, CTR and conversion rate and to run group comparisons.
- **Limitation:** no revenue column, so ROAS/profit are not computed; the analysis focuses on CPA, CTR and conversion rate.

## How to run

```bash
pip install -U numpy pandas matplotlib seaborn "scipy>=1.11"
python data_exploration.py      # clean + metrics + overview/distribution plots
python statistical_analysis.py  # t-tests, Fisher, Cohen's d, multiple-comparisons correction
python power_analysis.py         # empirical power curves + sample-size planning
python recommendations.py        # bootstrap CIs, composite ranking, budget allocation
```

Run them in this order — each later script reads `marketing_data.csv` produced by `data_exploration.py`.

## File map

| File | What it is |
|------|-----------|
| `KAG_conversion_data.csv` | Raw input dataset |
| `data_exploration.py` | Part 1 — load, clean, compute metrics, summary + plots |
| `statistical_analysis.py` | Parts 2–3 — pairwise t-tests, Fisher's exact, Bonferroni + BH-FDR correction |
| `power_analysis.py` | Part 4 — empirical power simulation, sample-size planning |
| `recommendations.py` | Part 5 — bootstrap CIs, composite score, $500K allocation |
| `executive_memo.md` | One-page executive memo with findings, caveats, recommendation |
| `reflection.md` | Reflection on results, correction effect, limitations, communication |
| `marketing_data.csv` | Cleaned per-ad dataset with computed metrics (generated) |
| `campaign_summary.csv`, `ttest_results.csv`, `fisher_results.csv`, `correction_summary.csv`, `power_table.csv`, `bootstrap_ci.csv`, `allocation.csv` | Result tables (generated) |
| `*.png` | Visualisations (generated): overview, distributions, p-value heatmap, rate comparison, correction comparison, power curves |

Narrative overview and key findings live in `executive_memo.md`.
