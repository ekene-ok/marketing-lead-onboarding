"""Did the onboarding program change how new reps work marketing leads?

Compares new reps hired before and after the 1 April 2026 launch, in teams that got the program (wave 1)
against teams that didn't yet (wave 2). The change in wave 2 shows what would have happened anyway;
the extra change in wave 1 is credited to the program. Ranges come from resampling reps 2,000 times.

Run: python src/run_analysis.py   (makes the data first if it is missing)
"""
from pathlib import Path
import sys
import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, SQL, RES = ROOT / "data", ROOT / "sql", ROOT / "results"
sys.path.insert(0, str(ROOT / "src"))
OUTCOMES = {"share_worked_within_a_day": "Worked within a day", "share_never_worked": "Never worked",
            "opportunities_per_100_leads": "Opportunities per 100 leads"}
BOOT, SEED = 2000, 7


def did(df, col):
    m = df.groupby(["wave", "hired_after_launch"])[col].mean()
    return (m[(1, True)] - m[(1, False)]) - (m[(2, True)] - m[(2, False)])


def main():
    if not (DATA / "leads.csv").exists():
        import generate_data
        generate_data.main()
    con = duckdb.connect()
    con.execute(f"CREATE TABLE reps AS SELECT * FROM read_csv_auto('{DATA / 'reps.csv'}')")
    con.execute(f"CREATE TABLE leads AS SELECT * FROM read_csv_auto('{DATA / 'leads.csv'}')")
    RES.mkdir(exist_ok=True)
    out = {}
    for f in sorted(SQL.glob("*.sql")):
        stem = f.stem.split("_", 1)[1]
        df = con.execute(f.read_text()).df()
        df.to_csv(RES / f"{stem}.csv", index=False)
        con.register(stem, df)
        out[stem] = df

    reps = out["rep_first_90_days"]
    rng = np.random.default_rng(SEED)
    cells = [g for _, g in reps.groupby(["wave", "hired_after_launch"])]
    rows = []
    for col, label in OUTCOMES.items():
        est = did(reps, col)
        draws = [did(pd.concat([c.sample(len(c), replace=True, random_state=rng.integers(1e9)) for c in cells]), col)
                 for _ in range(BOOT)]
        lo, hi = np.percentile(draws, [2.5, 97.5])
        naive = reps.loc[reps.trained, col].mean() - reps.loc[~reps.trained, col].mean()
        rows.append(dict(outcome=label, effect=round(est, 4), low=round(lo, 4), high=round(hi, 4),
                         simple_trained_vs_untrained=round(naive, 4)))
    eff = pd.DataFrame(rows)
    eff.to_csv(RES / "program_effect.csv", index=False)

    # What the extra opportunities are worth, per 10 trained new reps over their first 90 days
    leads = con.execute("SELECT l.*, r.business FROM leads l JOIN reps r USING (rep)").df()
    money = leads[leads.opportunity].groupby("business").agg(win=("won", "mean"))
    money["value"] = leads[leads.won].groupby("business").won_value.mean()
    per_opp = float((money.win * money.value).mean())
    leads_per_rep = reps.leads.mean()
    opp = eff.set_index("outcome").loc["Opportunities per 100 leads"]
    value = {k: opp[k] / 100 * leads_per_rep * 10 * per_opp for k in ("effect", "low", "high")}
    four = out["four_groups"].set_index(["wave", "hired_after_launch"])
    h = {
        "new_reps": len(reps), "trained_reps": int(reps.trained.sum()), "leads": int(reps.leads.sum()),
        "leads_per_rep_90_days": round(leads_per_rep, 1),
        "value_per_opportunity": round(per_opp),
        "value_per_10_reps_likely": round(value["effect"]), "value_per_10_reps_low": round(value["low"]),
        "value_per_10_reps_high": round(value["high"]),
        "wave1_after_no_reason": float(four.loc[(1, True), "share_disqualified_no_reason"]),
        "others_no_reason": round(float(reps.loc[~reps.trained, "share_disqualified_no_reason"].mean()), 3),
    }
    pd.Series(h).to_csv(RES / "headline_numbers.csv", header=["value"])
    print(eff.to_string(index=False))
    for k, v in h.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
