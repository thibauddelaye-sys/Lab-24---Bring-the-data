"""
Part 4 — Power analysis & sample-size planning
Lab: "In God we trust, everyone else bring the data"

NOTE: this dataset has no date column, so there is no natural "per day" unit. We
therefore treat the sample-size axis as "number of ad observations per group"
rather than days, and simulate CPA samples accordingly. The methodology is the
power simulation requested by the lab.

Outputs: power_analysis_cpa.png, power_table.csv
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import ttest_ind

rng = np.random.default_rng(42)
BASE_CPA = 15.8          # reference CPA (~ campaign 936), a realistic mid value
EFFECTS = [0.05, 0.10, 0.15, 0.20]
SAMPLE_SIZES = [30, 60, 90, 120, 180]
TARGET_POWER = 0.80


def empirical_power_cpa(true_diff_pct, base_cpa, n, n_sim=1000, alpha=0.05):
    """Proportion of simulated experiments that detect a true CPA difference."""
    std = base_cpa * 0.15
    cap = base_cpa * 0.5
    hits = 0
    for _ in range(n_sim):
        a = np.clip(rng.normal(base_cpa, std, n), cap, None)
        b = np.clip(rng.normal(base_cpa * (1 + true_diff_pct), std, n), cap, None)
        _, p = ttest_ind(a, b, equal_var=False)
        hits += p < alpha
    return hits / n_sim


def build_power_table():
    rows = []
    for eff in EFFECTS:
        for n in SAMPLE_SIZES:
            rows.append(dict(effect_size_pct=int(eff * 100), n_per_group=n,
                             power=round(empirical_power_cpa(eff, BASE_CPA, n), 3)))
    return pd.DataFrame(rows)


def plot_curves(tbl):
    fig, ax = plt.subplots(figsize=(9, 6))
    for eff in EFFECTS:
        sub = tbl[tbl["effect_size_pct"] == int(eff * 100)]
        ax.plot(sub["n_per_group"], sub["power"], marker="o", label=f"{int(eff*100)}% difference")
    ax.axhline(TARGET_POWER, ls="--", color="grey", label="80% target")
    ax.set_xlabel("Sample size per group (ad observations)")
    ax.set_ylabel("Statistical power")
    ax.set_title(f"Empirical power to detect CPA differences (base CPA = ${BASE_CPA})")
    ax.legend(); ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig("power_analysis_cpa.png", dpi=120)
    plt.close(fig)


def min_sample_sizes(tbl):
    print("\n=== Minimum sample size per group for 80% power ===")
    for eff in EFFECTS:
        sub = tbl[(tbl["effect_size_pct"] == int(eff * 100)) & (tbl["power"] >= TARGET_POWER)]
        need = int(sub["n_per_group"].min()) if not sub.empty else None
        msg = f"{need} obs" if need else f">{max(SAMPLE_SIZES)} obs (not reached in tested range)"
        print(f"  {int(eff*100):>2}% effect -> {msg}")


def assess_current(df):
    """For each campaign pair significant after FDR, estimate power at current n."""
    print("\n=== Adequacy for observed CPA gaps (current data) ===")
    cpa = df[["campaign", "CPA"]].dropna()
    cpa = cpa[np.isfinite(cpa["CPA"])]
    from itertools import combinations
    for a, b in combinations(sorted(cpa["campaign"].unique()), 2):
        va = cpa.loc[cpa["campaign"] == a, "CPA"]; vb = cpa.loc[cpa["campaign"] == b, "CPA"]
        base = min(va.mean(), vb.mean())
        diff_pct = abs(vb.mean() - va.mean()) / base
        n = min(len(va), len(vb))
        pw = empirical_power_cpa(diff_pct, base, n, n_sim=500)
        print(f"  {a} vs {b}: observed gap {diff_pct*100:5.1f}%, n={n:>3}, "
              f"power={pw:.2f}{'  (adequate)' if pw >= 0.8 else '  (under-powered)'}")


if __name__ == "__main__":
    df = pd.read_csv("marketing_data.csv")
    df["campaign"] = df["campaign"].astype(str)

    tbl = build_power_table()
    print("=== Power table (CPA) ===")
    print(tbl.pivot(index="effect_size_pct", columns="n_per_group", values="power").to_string())
    tbl.to_csv("power_table.csv", index=False)

    plot_curves(tbl)
    min_sample_sizes(tbl)
    assess_current(df)
    print("\nSaved: power_analysis_cpa.png, power_table.csv")
