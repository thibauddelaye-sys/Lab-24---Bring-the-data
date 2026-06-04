# Reflection

## What surprised me

The scale of the efficiency gap. Campaign 1178 absorbs about 95% of all spend yet has the worst CPA ($63.83 vs $6.24 for campaign 916) and the worst conversion rate (2.4% vs 21.2%). I expected differences, not a near-tenfold CPA spread. The other surprise was how readily Fisher's exact test flagged *everything* as significant: with tens of thousands of clicks, even a 0.7-percentage-point conversion-rate gap between age bands came back significant. That made the statistical-vs-practical-significance distinction concrete rather than theoretical.

## How multiple-comparisons correction changed my conclusions

Honestly, very little — and that itself is the lesson. Because the real effects are large, Bonferroni removed only one borderline CPA comparison (age 40–44 vs 45–49, p = 0.017 against a corrected threshold of 0.0056) and one conversion-rate pair, while FDR retained everything. With only three campaigns the correction is a gentle test; the framework would bite much harder with 7+ channels and dozens of comparisons. The practical takeaway is that correction protects against false positives without erasing genuine, large effects.

## Limitations

No revenue column, so I could only optimise cost-efficiency, not profit — a channel with a high CPA could still be the most profitable if its customers are worth more. The data is not date-stamped, so seasonality and trend are invisible. Most importantly, campaign 916's headline efficiency rests on just 54 ads and $150 of spend; bootstrap CIs show real uncertainty, and there is no guarantee that efficiency survives a large budget increase.

## Communicating to non-technical stakeholders

I would lead with the one-sentence business consequence ("we are spending most of our money on our least efficient campaign") and a single chart of CPA by campaign, not the p-values. I would translate the statistics into decisions and risk: "the efficiency difference is real and large, not noise" rather than "p < 1e-49," and I would foreground the scale caveat as an action ("grow the efficient campaign gradually and re-measure") rather than a disclaimer. Confidence intervals become "our best estimate, with a realistic range," and the recommendation is framed as a staged test, not a one-shot reallocation.
