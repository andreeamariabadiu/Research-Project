from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FINDINGS = ROOT / "data" / "results" / "findings.csv"
MANUAL = ROOT / "data" / "results" / "manual_validation.csv"
COLUMNS = ["file", "test_id", "line", "severity", "true_positive", "reason"]


def main():
    if not FINDINGS.exists():
        print("findings.csv not found - run analyze.py first.")
        return

    findings = pd.read_csv(FINDINGS)

    # keep everything already validated by hand
    if MANUAL.exists():
        manual = pd.read_csv(MANUAL, dtype=str, keep_default_na=False)
    else:
        manual = pd.DataFrame(columns=COLUMNS)

    existing = set(zip(manual["file"], manual["test_id"], manual["line"].astype(str)))

    new_rows = []
    for _, r in findings.iterrows():
        key = (r["file"], r["test_id"], str(r["line"]))
        if key in existing:
            continue
        new_rows.append({
            "file": r["file"],
            "test_id": r["test_id"],
            "line": str(r["line"]),
            "severity": r["severity"],
            "true_positive": "",
            "reason": "",
        })
        print(f"NEW: {r['file']} | line {r['line']} | {r['test_id']} "
              f"({r['severity']}) | {r['text']}")

    if new_rows:
        manual = pd.concat([manual, pd.DataFrame(new_rows)], ignore_index=True)

    manual["_line"] = pd.to_numeric(manual["line"], errors="coerce")
    manual = manual.sort_values(["file", "_line"]).drop(columns="_line")
    manual.to_csv(MANUAL, index=False, encoding="utf-8")

    todo = (manual["true_positive"].str.strip() == "").sum()
    print(f"\nRows in manual_validation.csv: {len(manual)}")
    print(f"New rows added: {len(new_rows)}")
    print(f"Rows still waiting for your verdict: {todo}")


if __name__ == "__main__":
    main()