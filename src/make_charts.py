"""Charts for the README, from results/. Run with CHART_THEME=dark as well for the dark-mode versions."""
from pathlib import Path
import sys
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brand_style as b

ROOT = Path(__file__).resolve().parents[1]
RES, OUT = ROOT / "results", ROOT / "charts"
HL = b.PROJECT["marketing-lead-onboarding"]
SRC = "made-up Ashgrove Research data, 126 new reps and 9,728 leads in their first 90 days"


def main():
    OUT.mkdir(exist_ok=True)

    # 1. The ramp: trained and untrained new reps, week by week
    r = pd.read_csv(RES / "ramp_by_week.csv")
    t = r[r.reps == "Trained"].set_index("tenure_week").share_worked_within_a_day * 100
    u = r[r.reps == "Not trained"].set_index("tenure_week").share_worked_within_a_day * 100
    fig, ax = b.chart(height=4.6, label_in=0.45, xaxis=True, right_in=1.25)
    for s, col, lbl in [(u, b.CONTEXT, "Not trained"), (t, HL, "Trained")]:
        ax.plot(s.index, s.values, color=col, linewidth=2.4)
        ax.text(13.3, s.iloc[-1], f"{lbl}\n{s.iloc[-1]:.0f}%", va="center", fontsize=b.VALUE,
                color=b.INK if col == HL else b.MUTED)
    ax.scatter([1, 12], [t.loc[1], u.loc[12]], s=40, color=[HL, b.MUTED], zorder=3, linewidths=0)
    b.note(ax, 1.4, t.loc[1] - 5, f"week 1: {t.loc[1]:.0f}%", va="top")
    b.note(ax, 12, u.loc[12] - 12, f"untrained reps reach {u.loc[12]:.0f}% in week 12", ha="right", va="top")
    ax.set_xlim(0.7, 13.2)
    ax.set_xticks([1, 4, 8, 13])
    ax.set_xticklabels(["Week 1", "Week 4", "Week 8", "Week 13"])
    ax.set_ylim(0, 75)
    ax.set_yticks([25, 50, 75])
    ax.set_yticklabels(["25%", "50%", "75%"])
    ax.set_xlabel("Weeks since the rep started", color=b.MUTED, fontsize=9.5)
    b.line_axes(ax)
    b.titles(fig, "Trained reps start as fast as untrained reps are after three months",
             "Share of marketing leads worked within a day, by week since the rep started")
    b.credit(fig, SRC)
    b.save(fig, OUT / "01_new_rep_ramp.png")

    # 2. The program's effect, after allowing for change in teams without it
    e = pd.read_csv(RES / "program_effect.csv").set_index("outcome")
    scale = {"Worked within a day": 100, "Never worked": 100, "Opportunities per 100 leads": 1}
    order = ["Worked within a day", "Never worked", "Opportunities per 100 leads"]
    labels = ["Worked within a day", "Never worked", "Became an opportunity"]
    est = [e.loc[o, "effect"] * scale[o] for o in order]
    lo = [e.loc[o, "low"] * scale[o] for o in order]
    hi = [e.loc[o, "high"] * scale[o] for o in order]
    fig, ax = b.chart(height=3.9, label_in=1.9)
    b.dotrange(ax, labels, est, lo, hi, {0, 1, 2}, lambda v: f"{v:+.0f}", HL, xlim=(-22, 38),
               sublabels=["more leads per 100", "fewer leads per 100", "more leads per 100"])
    b.titles(fig, f"Trained reps work {est[0]:.0f} more of every 100 leads within a day",
             "Per 100 leads, beyond the change in teams without the program. Lines show the 95% range")
    b.credit(fig, SRC)
    b.save(fig, OUT / "02_program_effect.png")


if __name__ == "__main__":
    main()
