"""
Parts 2 & 3 — Pairwise comparisons + multiple-comparisons correction
Lab: "In God we trust, everyone else bring the data"

Reads marketing_data.csv (from data_exploration.py).

Comparisons are run across TWO groupings to give the correction step enough tests
to be meaningful:
  - campaign (3 groups  -> 3 pairs)
  - age      (4 groups  -> 6 pairs)
Per metric family that is 9 comparisons; corrections are applied within each family.

Outputs: ttest_results.csv, fisher_results.csv, correction_summary.csv,
         metric_comparison_heatmap.png, rate_comparison.png, correction_comparison.png
"""

from itertools import combinations
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import ttest_ind, fisher_exact, false_discovery_control

sns.set_style("whitegrid")
ALPHA = 0.05


def cohens_d(a, b):
    diff = b.mean() - a.mean()
    pooled = np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
    return diff / pooled if pooled else np.nan


def interpret_d(d):
    ad = abs(d)
    return ("negligible" if ad < 0.2 else "small" if ad < 0.5
            else "medium" if ad < 0.8 else "large")


def pairwise_ttests(df, metric):
    """Independent t-tests on a continuous metric across both groupings."""
    rows = []
    for group_col in ["campaign", "age"]:
        clean = df[[group_col, metric]].dropna()
        clean = clean[np.isfinite(clean[metric])]
        for a, b in combinations(sorted(clean[group_col].unique()), 2):
            va = clean.loc[clean[group_col] == a, metric]
            vb = clean.loc[clean[group_col] == b, metric]
            if len(va) < 2 or len(vb) < 2:
                continue
            t, p = ttest_ind(va, vb, equal_var=False)
            diff = vb.mean() - va.mean()
            d = cohens_d(va, vb)
            rows.append(dict(grouping=group_col, group_a=a, group_b=b,
                             mean_a=round(va.mean(), 4), mean_b=round(vb.mean(), 4),
                             diff=round(diff, 4),
                             pct_diff=round(diff / va.mean() * 100, 1) if va.mean() else np.nan,
                             t_stat=round(t, 4), p_value=p,
                             cohens_d=round(d, 3), effect=interpret_d(d),
                             significant=p < ALPHA))
    return pd.DataFrame(rows)


def pairwise_fisher(df):
    """Fisher's exact test on conversions (approved) vs clicks across both groupings."""
    rows = []
    for group_col in ["campaign", "age"]:
        agg = df.groupby(group_col).agg(conversions=("conversions", "sum"),
                                        clicks=("clicks", "sum"))
        agg["non_conv"] = (agg["clicks"] - agg["conversions"]).clip(lower=0)
        for a, b in combinations(sorted(agg.index), 2):
            table = [[int(agg.loc[a, "conversions"]), int(agg.loc[a, "non_conv"])],
                     [int(agg.loc[b, "conversions"]), int(agg.loc[b, "non_conv"])]]
            odds, p = fisher_exact(table, alternative="two-sided")
            rate_a = agg.loc[a, "conversions"] / agg.loc[a, "clicks"]
            rate_b = agg.loc[b, "conversions"] / agg.loc[b, "clicks"]
            rows.append(dict(grouping=group_col, group_a=a, group_b=b,
                             rate_a=round(rate_a, 4), rate_b=round(rate_b, 4),
                             diff=round(rate_b - rate_a, 4),
                             pct_diff=round((rate_b - rate_a) / rate_a * 100, 1) if rate_a else np.nan,
                             odds_ratio=round(odds, 3), p_value=p,
                             significant=p < ALPHA))
    return pd.DataFrame(rows)


def apply_corrections(df, label):
    """Add Bonferroni and Benjamini-Hochberg FDR columns to a results frame."""
    n = len(df)
    if n == 0:
        return df
    alpha_bonf = ALPHA / n
    df = df.copy()
    df["alpha_bonferroni"] = round(alpha_bonf, 5)
    df["significant_bonferroni"] = df["p_value"] < alpha_bonf
    df["p_value_fdr"] = false_discovery_control(df["p_value"].values, method="bh")
    df["significant_fdr"] = df["p_value_fdr"] < ALPHA
    print(f"\n[{label}] {n} comparisons | expected false positives @0.05 = {n*ALPHA:.2f}")
    print(f"  uncorrected significant : {int(df['significant'].sum())}")
    print(f"  Bonferroni significant  : {int(df['significant_bonferroni'].sum())} (alpha={alpha_bonf:.4f})")
    print(f"  BH-FDR significant      : {int(df['significant_fdr'].sum())}")
    return df


def heatmap_pvalues(tt, metric_grouping="campaign", metric="CPA"):
    sub = tt[(tt["grouping"] == metric_grouping)]
    groups = sorted(set(sub["group_a"]) | set(sub["group_b"]))
    mat = pd.DataFrame(np.ones((len(groups), len(groups))), index=groups, columns=groups)
    for _, r in sub.iterrows():
        mat.loc[r["group_a"], r["group_b"]] = r["p_value"]
        mat.loc[r["group_b"], r["group_a"]] = r["p_value"]
    fig, ax = plt.subplots(figsize=(6, 5))
    sns.heatmap(mat, annot=True, fmt=".3f", cmap="RdYlGn_r", vmin=0, vmax=0.1,
                cbar_kws={"label": "p-value (red < 0.05 = significant)"}, ax=ax)
    ax.set_title(f"{metric} t-test p-values — {metric_grouping}s")
    fig.tight_layout()
    fig.savefig("metric_comparison_heatmap.png", dpi=120)
    plt.close(fig)


def rate_bar(df):
    agg = df.groupby("campaign").agg(conversions=("conversions", "sum"),
                                     clicks=("clicks", "sum"))
    agg["rate"] = agg["conversions"] / agg["clicks"]
    agg = agg.sort_values("rate")
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.barh(agg.index, agg["rate"], color="#3b6ea5")
    for bar, v in zip(bars, agg["rate"]):
        ax.text(v, bar.get_y() + bar.get_height() / 2, f" {v*100:.1f}%", va="center")
    ax.set_xlabel("Conversion rate (approved conversions / click)")
    ax.set_title("Conversion rate by campaign")
    fig.tight_layout()
    fig.savefig("rate_comparison.png", dpi=120)
    plt.close(fig)


def correction_bar(cpa, rate):
    methods = ["Uncorrected", "Bonferroni", "BH-FDR"]
    cpa_counts = [cpa["significant"].sum(), cpa["significant_bonferroni"].sum(), cpa["significant_fdr"].sum()]
    rate_counts = [rate["significant"].sum(), rate["significant_bonferroni"].sum(), rate["significant_fdr"].sum()]
    x = np.arange(len(methods)); w = 0.35
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(x - w/2, cpa_counts, w, label="CPA (t-test)", color="#3b6ea5")
    ax.bar(x + w/2, rate_counts, w, label="Conversion rate (Fisher)", color="#c0504d")
    ax.set_xticks(x); ax.set_xticklabels(methods)
    ax.set_ylabel("# significant comparisons")
    ax.set_title("Effect of multiple-comparisons correction")
    ax.legend()
    for i, (c, r) in enumerate(zip(cpa_counts, rate_counts)):
        ax.text(i - w/2, c, str(int(c)), ha="center", va="bottom")
        ax.text(i + w/2, r, str(int(r)), ha="center", va="bottom")
    fig.tight_layout()
    fig.savefig("correction_comparison.png", dpi=120)
    plt.close(fig)


if __name__ == "__main__":
    df = pd.read_csv("marketing_data.csv")
    df["campaign"] = df["campaign"].astype(str)

    print("=== Pairwise t-tests on CPA ===")
    cpa = pairwise_ttests(df, "CPA")
    print(cpa.to_string(index=False))

    print("\n=== Fisher's exact on conversion rates ===")
    fisher = pairwise_fisher(df)
    print(fisher.to_string(index=False))

    cpa = apply_corrections(cpa, "CPA comparisons")
    fisher = apply_corrections(fisher, "Conversion-rate comparisons")

    cpa.to_csv("ttest_results.csv", index=False)
    fisher.to_csv("fisher_results.csv", index=False)

    summary = pd.DataFrame({
        "metric": ["CPA (t-test)", "Conversion rate (Fisher)"],
        "n_comparisons": [len(cpa), len(fisher)],
        "uncorrected": [cpa["significant"].sum(), fisher["significant"].sum()],
        "bonferroni": [cpa["significant_bonferroni"].sum(), fisher["significant_bonferroni"].sum()],
        "fdr_bh": [cpa["significant_fdr"].sum(), fisher["significant_fdr"].sum()],
    })
    summary.to_csv("correction_summary.csv", index=False)
    print("\n=== Correction summary ===")
    print(summary.to_string(index=False))

    heatmap_pvalues(cpa)
    rate_bar(df)
    correction_bar(cpa, fisher)
    print("\nSaved: ttest_results.csv, fisher_results.csv, correction_summary.csv, "
          "metric_comparison_heatmap.png, rate_comparison.png, correction_comparison.png")
