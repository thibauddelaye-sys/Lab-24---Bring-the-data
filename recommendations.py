"""
Part 5 — Business recommendations
Lab: "In God we trust, everyone else bring the data"

Computes bootstrap 95% CIs for CPA per campaign, a composite performance score
(CPA + conversion rate, 50/50), and a $500K budget allocation with sanity
constraints. Outputs feed the executive_memo.md.

Outputs: bootstrap_ci.csv, allocation.csv
"""

import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
MONTHLY_BUDGET = 500_000
MIN_SHARE, MAX_SHARE = 0.10, 0.60   # no channel below 10% or above 60%


def bootstrap_ci(data, n_boot=2000, ci=0.95):
    data = np.asarray(data)
    means = [rng.choice(data, len(data), replace=True).mean() for _ in range(n_boot)]
    lo, hi = np.percentile(means, [(1 - ci) / 2 * 100, (1 + ci) / 2 * 100])
    return round(float(np.mean(data)), 2), round(float(lo), 2), round(float(hi), 2)


if __name__ == "__main__":
    df = pd.read_csv("marketing_data.csv")
    df["campaign"] = df["campaign"].astype(str)

    # Bootstrap CIs for CPA per campaign
    ci_rows = []
    for c in sorted(df["campaign"].unique()):
        vals = df.loc[(df["campaign"] == c), "CPA"].replace([np.inf, -np.inf], np.nan).dropna()
        mean, lo, hi = bootstrap_ci(vals)
        ci_rows.append(dict(campaign=c, n=len(vals), mean_CPA=mean, ci95_low=lo, ci95_high=hi))
    ci_df = pd.DataFrame(ci_rows)
    print("=== Bootstrap 95% CI for CPA ===")
    print(ci_df.to_string(index=False))
    ci_df.to_csv("bootstrap_ci.csv", index=False)

    # Composite score: rank CPA (lower better) + conversion rate (higher better), 50/50
    summary = df.groupby("campaign").agg(conversions=("conversions", "sum"),
                                         clicks=("clicks", "sum"),
                                         cost=("cost", "sum")).copy()
    summary["conversion_rate"] = summary["conversions"] / summary["clicks"]
    summary["CPA"] = summary["cost"] / summary["conversions"]
    summary["rank_cpa"] = summary["CPA"].rank(ascending=True)        # lower CPA = better
    summary["rank_cr"] = summary["conversion_rate"].rank(ascending=False)  # higher = better
    summary["composite"] = 0.5 * summary["rank_cpa"] + 0.5 * summary["rank_cr"]
    summary = summary.sort_values("composite")

    # Allocation proportional to inverse composite rank, then clip to [MIN,MAX]
    weight = (summary["composite"].max() + 1) - summary["composite"]
    share = (weight / weight.sum()).clip(MIN_SHARE, MAX_SHARE)
    share = share / share.sum()
    summary["budget_share"] = share.round(3)
    summary["budget_$"] = (share * MONTHLY_BUDGET).round(0)

    print("\n=== Composite ranking & suggested allocation ($500K/mo) ===")
    print(summary[["CPA", "conversion_rate", "composite", "budget_share", "budget_$"]]
          .round(4).to_string())
    summary.to_csv("allocation.csv")
    print("\nSaved: bootstrap_ci.csv, allocation.csv")
