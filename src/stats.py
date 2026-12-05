from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact, rankdata, wilcoxon

ROOT = Path(__file__).resolve().parent.parent
RES_DIR = ROOT / "data" / "results"
SUMMARY = RES_DIR / "summary_per_file.csv"
FINDINGS = RES_DIR / "findings.csv"


def rank_biserial(d):
    """Matched-pairs rank-biserial correlation for d = A - B.
    Positive value = condition A tends to have more warnings than B."""
    d = np.asarray(d)
    d = d[d != 0]                      # zero differences carry no information
    if len(d) == 0:
        return np.nan
    ranks = rankdata(np.abs(d))
    pos = ranks[d > 0].sum()
    neg = ranks[d < 0].sum()
    return (pos - neg) / (pos + neg)


def wilcoxon_row(a, b):
    """One-sided Wilcoxon signed-rank test, H1: A has more warnings than B."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    d = a - b
    n_nonzero = int((d != 0).sum())
    out = {
        "n_pairs": len(d),
        "n_nonzero_pairs": n_nonzero,
        "mean_diff_A_minus_B": float(d.mean()) if len(d) else np.nan,
        "W": np.nan,
        "p_one_sided": np.nan,
        "rank_biserial": rank_biserial(d),
    }
    if n_nonzero > 0:                  # with all-zero differences the test is undefined
        res = wilcoxon(a, b, alternative="greater", zero_method="wilcox")
        out["W"] = float(res.statistic)
        out["p_one_sided"] = float(res.pvalue)
    return out


def fisher_row(sub, col):
    """Fisher exact test on a 0/1 column (A vs B)."""
    a = sub.loc[sub["condition"] == "A", col].astype(int)
    b = sub.loc[sub["condition"] == "B", col].astype(int)
    table = [[int(a.sum()), len(a) - int(a.sum())],
             [int(b.sum()), len(b) - int(b.sum())]]
    _, p_two = fisher_exact(table)
    _, p_one = fisher_exact(table, alternative="greater")   # H1: A > B
    return {
        "A_yes": table[0][0], "A_n": len(a),
        "B_yes": table[1][0], "B_n": len(b),
        "risk_A": table[0][0] / len(a) if len(a) else np.nan,
        "risk_B": table[1][0] / len(b) if len(b) else np.nan,
        "risk_diff_A_minus_B": (table[0][0] / len(a) - table[1][0] / len(b))
                               if len(a) and len(b) else np.nan,
        "p_two_sided": p_two,
        "p_one_sided": p_one,
    }


def paired(sub, value="n_findings"):
    """Wide table: one row per (function, run), columns A and B."""
    wide = sub.pivot_table(index=["function_id", "run"], columns="condition",
                           values=value, aggfunc="first")
    return wide.dropna(subset=["A", "B"])


def make_figure(s, model):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib is not installed - figure skipped")
        return
    sub = s[s["model"] == model]
    fns = sorted(sub["function_id"].unique())
    colors = {"HIGH": "#222222", "MEDIUM": "#808080", "LOW": "#d0d0d0"}
    w = 0.36
    fig, ax = plt.subplots(figsize=(7, 2.2), dpi=200)
    top = 1
    for i, f in enumerate(fns):
        for off, cond in ((-w / 2 - 0.01, "A"), (w / 2 + 0.01, "B")):
            row = sub[(sub["function_id"] == f) & (sub["condition"] == cond)][
                ["n_high", "n_medium", "n_low"]].sum()
            bottom = 0
            for sev, col in (("HIGH", "n_high"), ("MEDIUM", "n_medium"), ("LOW", "n_low")):
                v = int(row[col])
                if v:
                    ax.bar(i + off, v, w, bottom=bottom, color=colors[sev],
                           edgecolor="black", linewidth=0.5)
                    bottom += v
            ax.text(i + off, bottom + 0.05, cond, ha="center", va="bottom", fontsize=6)
            top = max(top, bottom)
    ax.set_xticks(range(len(fns)))
    ax.set_xticklabels([f"F{f}" for f in fns])
    ax.set_ylim(0, top + 1)
    ax.set_ylabel("Bandit warnings (all runs)")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    handles = [plt.Rectangle((0, 0), 1, 1, facecolor=c, edgecolor="black", linewidth=0.5)
               for c in colors.values()]
    ax.legend(handles, list(colors), title="Severity", ncol=3, frameon=False,
              loc="upper left", fontsize=7, title_fontsize=7)
    fig.tight_layout()
    path = RES_DIR / f"fig_warnings_per_function_{model}.png"
    fig.savefig(path)
    plt.close(fig)
    print("figure saved:", path.name)


def main():
    if not SUMMARY.exists():
        print("summary_per_file.csv not found - run analyze.py first.")
        return

    s = pd.read_csv(SUMMARY)
    s["has_any"] = (s["n_findings"] > 0).astype(int)
    s["has_high"] = (s["n_high"] > 0).astype(int)

    #descriptive statistics
    desc = s.groupby(["model", "condition"]).agg(
        files=("file", "count"),
        warnings=("n_findings", "sum"),
        mean_per_file=("n_findings", "mean"),
        high=("n_high", "sum"),
        medium=("n_medium", "sum"),
        low=("n_low", "sum"),
        files_with_warning=("has_any", "sum"),
        files_with_high=("has_high", "sum"),
    ).round(3).reset_index()
    desc.to_csv(RES_DIR / "stats_descriptive.csv", index=False)
    print("\n=== Descriptive statistics (per model and condition) ===")
    print(desc.to_string(index=False))

    by_run = s.groupby(["model", "run", "condition"]).agg(
        files=("file", "count"), warnings=("n_findings", "sum"),
        high=("n_high", "sum"), medium=("n_medium", "sum"), low=("n_low", "sum"),
    ).reset_index()
    by_run.to_csv(RES_DIR / "stats_per_run.csv", index=False)

    by_fn = s.groupby(["model", "function_id", "condition"]).agg(
        files=("file", "count"), warnings=("n_findings", "sum"),
        high=("n_high", "sum"), medium=("n_medium", "sum"), low=("n_low", "sum"),
    ).reset_index()
    by_fn.to_csv(RES_DIR / "stats_per_function.csv", index=False)
    print("\n=== Warnings per function (functions with warnings only) ===")
    print(by_fn[by_fn["warnings"] > 0].to_string(index=False))

    #per Bandit test and CWE
    if FINDINGS.exists():
        f = pd.read_csv(FINDINGS)
        if len(f):
            f["cwe"] = f["cwe"].fillna("")
            per_test = f.groupby(["model", "condition", "test_id", "test_name",
                                  "severity", "cwe"]).size().reset_index(name="count")
            per_test.to_csv(RES_DIR / "stats_per_test.csv", index=False)
            print("\n=== Findings per Bandit test ===")
            print(per_test.to_string(index=False))

    #tests
    rows = []
    for model, sub in s.groupby("model"):
        # (a) Wilcoxon on pairs (function, run)
        wide = paired(sub)
        w = wilcoxon_row(wide["A"], wide["B"])
        rows.append({"model": model, "test": "Wilcoxon signed-rank, pairs (function, run), warnings", **w})

        # (b) Wilcoxon on per-task means (n = number of tasks)
        task = sub.groupby(["function_id", "condition"])["n_findings"].mean().unstack()
        task = task.dropna(subset=["A", "B"])
        w2 = wilcoxon_row(task["A"], task["B"])
        rows.append({"model": model, "test": "Wilcoxon signed-rank, per-task means", **w2})

        # (c) Fisher exact: presence of any warning / of a HIGH warning
        for col, label in (("has_any", "Fisher exact, any warning"),
                           ("has_high", "Fisher exact, HIGH warning")):
            rows.append({"model": model, "test": label, **fisher_row(sub, col)})

        make_figure(s, model)

    tests = pd.DataFrame(rows)
    tests.to_csv(RES_DIR / "stats_tests.csv", index=False)
    print("\n=== Statistical tests ===")
    with pd.option_context("display.max_columns", None, "display.width", 200):
        print(tests.round(4).to_string(index=False))

    print("\nNote: p-values are preliminary; with few non-zero pairs the Wilcoxon "
          "test has almost no power.")


if __name__ == "__main__":
    main()