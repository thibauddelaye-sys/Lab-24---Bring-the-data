# Executive Memo — Marketing Channel Performance Analysis

**TO:** Chief Marketing Officer
**FROM:** [Thibaud Delaye], Marketing Analytics
**DATE:** 4 June 2026
**DATASET:** Facebook Ad Campaign Conversion data (1,143 ad records, 3 campaigns; real anonymised advertiser data)
**PERIOD:** Not date-stamped — analysis is cross-sectional across ad records

## Executive Summary

We compared the three active ad campaigns (916, 936, 1178) on cost-per-acquisition (CPA) and conversion rate, with statistical testing, multiple-comparisons correction, and power analysis. The result is unambiguous on efficiency but comes with an important scale caveat: the smallest campaign is by far the most efficient, while the largest consumes almost the entire budget at the worst efficiency.

## Methodology

Each ad record carries impressions, clicks, spend and approved conversions, from which we computed CTR, conversion rate and CPA. We ran Welch's t-tests on per-ad CPA and Fisher's exact tests on aggregate conversions, across two groupings — the 3 campaigns and 4 age bands — giving 9 comparisons per metric (18 total). We applied both Bonferroni and Benjamini-Hochberg (FDR) corrections, ran a 1,000-iteration empirical power simulation for CPA, and computed bootstrap 95% confidence intervals. There is **no revenue column**, so ROAS and profit could not be assessed; the analysis is limited to cost-efficiency and conversion metrics.

## Results

Campaign efficiency differs enormously. Campaign **916** has an aggregate CPA of **$6.24** and a **21.2%** conversion rate; **936** sits at **$15.81** / **9.2%**; **1178** at **$63.83** / **2.4%**. Campaign 1178 alone accounts for roughly 95% of total spend ($55.7K of $58.7K) at the lowest efficiency. The CPA gap between 1178 and the other two is large and highly significant (Cohen's d ≈ 1.2–1.3, p < 1e-49); the difference between 916 and 936 is **not** statistically significant (p = 0.13). Every conversion-rate pair is significant on Fisher's test, but with tens of thousands of clicks even sub-percentage-point gaps reach significance — a reminder that statistical significance here is not the same as practical importance. Across age bands, CPA rises and conversion rate falls with age (30–34 is the most efficient segment).

## Caveats & Limitations

These findings hold for this dataset only and are not date-stamped, so seasonality and trend cannot be assessed. Multiple-comparisons correction barely changed the picture (CPA significant results 7→6 under Bonferroni, back to 7 under FDR; conversion rate 9→8→9), because the real effects are large — but with only three campaigns the correction is a light test. The decisive limitation is **volume**: campaign 916's excellent numbers rest on just 54 ads and **$150 of spend**, so its efficiency may not survive a large budget increase (diminishing returns, audience saturation). No revenue means we are optimising cost-efficiency, not profit. Bootstrap CIs (computed on per-ad CPA) confirm wide uncertainty for the small campaigns: 916 ≈ $3.1 [$1.6, $5.1], 936 ≈ $5.5 [$3.4, $8.2], 1178 ≈ $58.4 [$53.0, $64.4].

## Recommendation

Under these conditions, and treating this as a cost-efficiency (not profit) analysis, shift budget away from campaign 1178 and toward 916 and 936. A composite score (CPA and conversion rate weighted 50/50) ranks 916 > 936 > 1178; a constrained allocation of the $500K monthly budget (no channel below 10% or above 60%) gives **916 ≈ $250K (50%), 936 ≈ $167K (33%), 1178 ≈ $83K (17%)**. **Important:** do not execute this in one step. Because 916 is tiny today, scale it up gradually (e.g. 2–3× per period) and re-measure CPA at each step before committing more — efficiency at $150 spend is weak evidence for efficiency at $250K. Confidence: high on the *direction* of reallocation, moderate on the *magnitude*.

## Next Steps

Add revenue tracking so future analysis can optimise ROAS rather than CPA alone; run the 916 scale-up as a controlled test with explicit CPA guardrails; and re-run this analysis on date-stamped data to capture trend and seasonality. Power analysis confirms the current data is more than adequate to detect the observed gaps (power ≈ 1.0); detecting a small 5% CPA difference in future tests would require roughly 180 observations per group.
