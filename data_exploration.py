"""
Part 1 — Dataset Discovery & Exploration
Lab: "In God we trust, everyone else bring the data"

Dataset: Facebook Ad Campaign Conversion data (KAG_conversion_data.csv)
Source : Real anonymised data from an anonymous social-media advertising company,
         widely redistributed on Kaggle/GitHub for marketing-analytics practice.
         Mirror used: https://github.com/sssonu/Ad-Campaign-Performance-Optimization
Why    : It contains 1,143 real ad records across 3 distinct ad campaigns
         (xyz_campaign_id 916, 936, 1178) plus demographic breakdowns (age, gender,
         interest), with the spend / impressions / clicks / conversions needed to
         compute CPA, CTR and conversion rate and to run group comparisons.
Note   : There is no revenue column, so ROAS and profit cannot be computed. The
         analysis therefore focuses on CPA, CTR and conversion rate — the metrics
         the data actually supports.

Outputs: marketing_data.csv, group_metrics_overview.png, group_distributions.png
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_style("whitegrid")
RAW = "KAG_conversion_data.csv"


def load_and_clean() -> pd.DataFrame:
    df = pd.read_csv(RAW)
    # Friendly column names
    df = df.rename(columns={
        "xyz_campaign_id": "campaign",
        "Impressions": "impressions",
        "Clicks": "clicks",
        "Spent": "cost",
        "Total_Conversion": "total_conversions",
        "Approved_Conversion": "conversions",  # approved = the conversions that matter
    })
    df["campaign"] = df["campaign"].astype(str)  # treat campaign id as a label

    # Per-ad-row metrics. Division-by-zero -> inf -> NaN (handled per the lab tips).
    df["CTR"] = df["clicks"] / df["impressions"]
    df["conversion_rate"] = df["conversions"] / df["clicks"]
    df["CPA"] = df["cost"] / df["conversions"]
    df = df.replace([np.inf, -np.inf], np.nan)
    return df


def summarise(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("campaign").agg(
        n_ads=("ad_id", "count"),
        impressions=("impressions", "sum"),
        clicks=("clicks", "sum"),
        conversions=("conversions", "sum"),
        cost=("cost", "sum"),
    )
    g["CTR"] = g["clicks"] / g["impressions"]
    g["conversion_rate"] = g["conversions"] / g["clicks"]
    g["CPA"] = g["cost"] / g["conversions"]
    return g.round(4)


def plot_overview(summary: pd.DataFrame) -> None:
    metrics = [("CPA", "CPA (cost per approved conversion, $)"),
               ("conversion_rate", "Conversion rate (approved / click)"),
               ("CTR", "CTR (clicks / impression)"),
               ("conversions", "Total approved conversions"),
               ("cost", "Total cost ($)"),
               ("clicks", "Total clicks")]
    fig, axes = plt.subplots(2, 3, figsize=(16, 9))
    for ax, (col, title) in zip(axes.ravel(), metrics):
        summary[col].plot(kind="barh", ax=ax, color="#3b6ea5")
        ax.set_title(title, fontsize=11)
        ax.set_ylabel("campaign")
    fig.suptitle("Campaign performance overview — Facebook Ad Conversion data", fontsize=14)
    fig.tight_layout(rect=[0, 0, 1, 0.97])
    fig.savefig("group_metrics_overview.png", dpi=120)
    plt.close(fig)


def plot_distributions(df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(17, 5))
    for ax, col in zip(axes, ["CPA", "conversion_rate", "CTR"]):
        data = [df.loc[df["campaign"] == c, col].dropna() for c in sorted(df["campaign"].unique())]
        ax.boxplot(data, tick_labels=sorted(df["campaign"].unique()), showfliers=False)
        ax.set_title(f"{col} distribution by campaign")
        ax.set_xlabel("campaign")
    fig.suptitle("Per-ad metric distributions by campaign (outliers hidden)", fontsize=13)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig("group_distributions.png", dpi=120)
    plt.close(fig)


if __name__ == "__main__":
    df = load_and_clean()
    print("Shape:", df.shape)
    print("Campaigns (n ads):", df["campaign"].value_counts().to_dict())
    print("Age groups:", sorted(df["age"].unique()))
    print("Missing values per metric:",
          df[["CTR", "conversion_rate", "CPA"]].isna().sum().to_dict())

    summary = summarise(df)
    print("\n=== Campaign summary ===")
    print(summary.to_string())

    plot_overview(summary)
    plot_distributions(df)
    df.to_csv("marketing_data.csv", index=False)
    summary.to_csv("campaign_summary.csv")
    print("\nSaved: marketing_data.csv, campaign_summary.csv, "
          "group_metrics_overview.png, group_distributions.png")
