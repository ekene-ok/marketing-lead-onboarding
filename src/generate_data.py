"""Made-up leads worked by new reps in their first 90 days at Ashgrove Research, a fictional membership research firm.

The onboarding program launched on 1 April 2026 in four of the seven sales teams (wave 1). The other three
start in 2027 (wave 2), so their new reps are the comparison. Effects planted at known sizes:
- new reps are slow in their first weeks and speed up with time, trained or not
- trained reps work more leads, and work them faster, with the gap largest early on
- trained reps give a reason when they disqualify a lead far more often
- every team improves a little over the year anyway, which a simple before-and-after would wrongly credit to training

Writes data/reps.csv and data/leads.csv. Run: python src/generate_data.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 2026
ROOT = Path(__file__).resolve().parents[1]
LAUNCH = pd.Timestamp("2026-04-01")
TEAMS = {  # team: business, wave, how well the team works leads (log-odds), how often it skips leads (log-odds)
    "Acquisition East":       ("Acquisition", 1, 0.6, -1.9),
    "Acquisition Central":    ("Acquisition", 2, 0.3, -1.5),
    "Acquisition West":       ("Acquisition", 1, -0.5, -0.7),
    "Acquisition US":         ("Acquisition", 2, -0.1, -1.1),
    "Customer Enterprise":    ("Customer", 1, -0.6, -0.8),
    "Customer Mid-market":    ("Customer", 2, -0.9, -0.5),
    "Customer Public Sector": ("Customer", 1, 0.4, -1.7),
}
TYPES = {  # lead type: business, share, best-case opportunity rate
    "Demo request": ("Acquisition", 0.14, 0.46), "Free research trial": ("Acquisition", 0.20, 0.27),
    "Webinar attendee": ("Acquisition", 0.30, 0.12), "Content download": ("Acquisition", 0.26, 0.07),
    "Event visitor": ("Acquisition", 0.10, 0.15), "Member asked for an analyst": ("Customer", 0.22, 0.42),
    "Usage points to expansion": ("Customer", 0.28, 0.24), "Member webinar": ("Customer", 0.30, 0.11),
    "Member event": ("Customer", 0.20, 0.13),
}
WIN = {"Acquisition": 0.26, "Customer": 0.41}
VALUE = {"Acquisition": 36_000, "Customer": 17_000}
HIRES_PER_TEAM = 18
TRAIN_FAST, TRAIN_WORKED = 0.55, 0.50       # planted training effects, in log-odds


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def speed_factor(hours):
    return np.select([hours <= 1, hours <= 4, hours <= 24, hours <= 72], [1.0, 0.86, 0.70, 0.50], 0.34)


def main():
    rng = np.random.default_rng(SEED)
    reps, leads = [], []
    for team, (biz, wave, skill, skip) in TEAMS.items():
        names = [k for k, v in TYPES.items() if v[0] == biz]
        p_type = np.array([TYPES[k][1] for k in names]); p_type /= p_type.sum()
        for i in range(HIRES_PER_TEAM):
            hired = pd.Timestamp("2025-10-01") + pd.Timedelta(days=int(rng.integers(0, 272)))
            trained = wave == 1 and hired >= LAUNCH
            rep_fast, rep_skip = rng.normal(0, 0.45), rng.normal(0, 0.35)
            rep_id = f"{team.split()[0][:3]}-{team.split()[-1][:3]}-{i + 1:02d}"
            score = int(rng.binomial(10, 0.84)) if trained else None
            reps.append(dict(rep=rep_id, team=team, business=biz, wave=wave, hired=hired.date(),
                             trained=trained, knowledge_check=score))
            n = rng.poisson(6 * 13)
            day = rng.integers(0, 91, n)
            week = day // 7 + 1
            when = hired + pd.to_timedelta(day, unit="D")
            months_in = (when - pd.Timestamp("2025-10-01")).days / 30.4
            trend = 0.025 * months_in                                  # everyone gets a little better over the year
            ramp = -1.3 * np.exp(-week / 4)                            # new reps start slow
            boost = trained * (0.6 * np.exp(-week / 6) + 1)            # training helps most early on
            p_never = sigmoid(skip + 0.9 * np.exp(-week / 5) + rep_skip - trend - TRAIN_WORKED * boost)
            worked = rng.random(n) >= p_never
            p_day = sigmoid(skill + ramp + rep_fast + trend + TRAIN_FAST * boost)
            fast = rng.random(n) < p_day
            hours = np.where(fast, np.round(rng.uniform(0.2, 24, n), 1), np.round(rng.uniform(24.5, 240, n), 1))
            hours = np.where(worked, hours, np.nan)
            ltype = rng.choice(names, n, p=p_type)
            base = np.array([TYPES[k][2] for k in ltype])
            opp = worked & (rng.random(n) < base * speed_factor(np.nan_to_num(hours, nan=999)))
            won = opp & (rng.random(n) < WIN[biz])
            value = np.where(won, np.round(rng.lognormal(np.log(VALUE[biz]), 0.35, n), -2), 0)
            disq = worked & ~opp & (rng.random(n) < 0.5)
            no_reason = disq & (rng.random(n) < (0.12 if trained else 0.38))
            leads.append(pd.DataFrame(dict(rep=rep_id, created_at=when.date, tenure_week=week, lead_type=ltype,
                                           worked=worked, hours_to_first_touch=hours, opportunity=opp, won=won,
                                           won_value=value, disqualified=disq, no_reason=no_reason)))
    (ROOT / "data").mkdir(exist_ok=True)
    reps = pd.DataFrame(reps)
    leads = pd.concat(leads).sort_values(["rep", "created_at"])
    leads.insert(0, "lead_id", [f"N{i:06d}" for i in range(1, len(leads) + 1)])
    reps.to_csv(ROOT / "data" / "reps.csv", index=False)
    leads.to_csv(ROOT / "data" / "leads.csv", index=False)
    print(f"{len(reps)} new reps ({reps.trained.sum()} trained), {len(leads):,} leads in their first 90 days")


if __name__ == "__main__":
    main()
