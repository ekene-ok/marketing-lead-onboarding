# Does training new reps on marketing leads change how they work them?

**In one line:** new reps who took a two-week onboarding program worked 22 more of every 100 leads within a day, and turned about 4 more into sales.

New sales reps decide early how seriously to take marketing leads. I wrote a two-week [onboarding program](program/README.md) for Ashgrove Research, a made-up company that sells research memberships, and tested it on a year of made-up data. Four sales teams started the program in April; three waited until next year. Comparing new reps in both groups shows what the program changed, beyond what was improving anyway. It follows on from the [lead leakage review](https://github.com/ekene-ok/marketing-lead-leakage).

## What I found

- **Trained reps work leads faster:** 22 more of every 100 leads were worked within a day (likely between 10 and 35)
- **They start strong:** in their first week, trained reps worked 41% of leads within a day. Untrained reps took three months to reach that
- **Fewer leads go untouched, and more turn into sales:** 10 fewer of every 100 leads were left unworked, and about 4 more became sales opportunities. For every 10 new reps, that is worth about $257K in memberships in their first 90 days
- **They close the loop:** trained reps gave a reason for almost every lead they turned down. Only 11% had none, against 38% for other reps

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/01_new_rep_ramp_dark.png">
  <img alt="Trained reps start as fast as untrained reps are after three months" src="charts/01_new_rep_ramp.png">
</picture>

**How to read it:** each line shows how many leads new reps worked within a day, week by week after they started. The purple line is trained reps; grey is untrained.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/02_program_effect_dark.png">
  <img alt="Trained reps work 22 more of every 100 leads within a day" src="charts/02_program_effect.png">
</picture>

**How to read it:** each dot is the change per 100 leads that the program made, after taking out what changed in the teams without it. The line is the likely range. All three lines stay clear of zero.

## What I'd do

1. **Start the three remaining teams now** rather than next year
2. **Sign reps off on their practice week, not their quiz score.** Higher scores didn't mean faster follow-up, but working a real queue did
3. **Track each new group's first 90 days** in the monthly lead review, and update the play cards before every new campaign

## What's in the program

- [Four short sessions](program/01_curriculum.md) over two weeks, each with practice on the rep's own leads
- [A play card for each kind of lead](program/02_play_cards.md): what it signals, how fast to act, and the first move
- [A ten-question knowledge check](program/03_knowledge_check.md) and [a trainer guide](program/04_trainer_guide.md) for running and updating it

## Words used here

- **Marketing lead:** a person who showed interest through a campaign, such as a webinar or demo request
- **Worked:** a rep called or emailed the lead at least once
- **Sales opportunity:** a lead that turns into a real sales conversation about buying
- **Likely range:** where the true effect probably sits, given how much reps differ from one another

<details>
<summary><b>The full analysis: method, detail and how to run it</b> (for technical readers)</summary>

### Data

`src/generate_data.py` (seed 2026) writes synthetic data for 126 reps hired between October 2025 and June 2026, 18 per team, and the 9,728 leads they received in their first 90 days. The program launched on 1 April 2026 in four teams (wave 1: Acquisition East, Acquisition West, Customer Enterprise, Customer Public Sector). The other three (wave 2) start in 2027. 26 reps were trained. Planted:

- A ramp: every new rep starts slow and speeds up over their first weeks
- A program effect on speed and on leads left unworked, largest in the first weeks
- A small improvement for everyone over the year, which a plain before-and-after would credit to the program
- Fewer disqualified leads without a reason for trained reps
- Rep-to-rep differences, so some reps are faster than others whatever their training

### Method

The comparison is a difference in differences across the rollout waves:

(wave 1, hired after launch minus before) minus (wave 2, hired after launch minus before)

Each rep's first-90-day rates are averaged in the four groups. The 95% range comes from resampling reps within each group 2,000 times.

| Group | Reps | Worked within a day | Never worked | Opportunities per 100 leads | Disqualified, no reason |
|---|---|---|---|---|---|
| Wave 1, hired before launch | 46 | 34.6% | 27.0% | 8.0 | 38.0% |
| Wave 1, hired after (trained) | 26 | 56.6% | 15.3% | 11.1 | 10.5% |
| Wave 2, hired before launch | 41 | 31.0% | 29.5% | 7.8 | 37.2% |
| Wave 2, hired after | 13 | 30.7% | 27.6% | 7.1 | 39.6% |

| Outcome | Effect | 95% range | Trained vs all untrained, unadjusted |
|---|---|---|---|
| Worked within a day | +22.4 pts | +10.0 to +34.9 | +24.0 |
| Never worked | -9.7 pts | -18.5 to -0.7 | -12.8 |
| Opportunities per 100 leads | +3.8 | +1.1 to +6.5 | +3.3 |

Value: 3.8 extra opportunities per 100 leads, times 77 leads per rep in 90 days, times the average opportunity value ($8,784: win rate times first-year value, averaged across the two businesses), for 10 reps: about $257K (range $75K to $438K).

Knowledge check scores (trained reps only): 9 or 10 (16 reps) worked 57% of leads within a day; 8 (5 reps) 55%; 7 or less (5 reps) 59%. The groups are small, but nothing suggests the score predicts follow-up.

### Queries (DuckDB, in `sql/`)

| File | What it answers | Output |
|---|---|---|
| `01_rep_first_90_days.sql` | Each new rep's first 90 days | `results/rep_first_90_days.csv` |
| `02_four_groups.sql` | The four groups behind the comparison | `results/four_groups.csv` |
| `03_ramp_by_week.sql` | Speed by week since start, trained or not | `results/ramp_by_week.csv` |
| `04_knowledge_check.sql` | Speed by knowledge check score | `results/knowledge_check.csv` |

`src/run_analysis.py` runs them, then writes `results/program_effect.csv` and `results/headline_numbers.csv`.

### Where the planted effects come from

- Speed matters in published research too: in a Harvard Business Review audit of 2,241 US companies, firms that tried to reach a lead within an hour were nearly seven times as likely to qualify it as firms that tried an hour later (Oldroyd, McElheran and Elkington, "The Short Life of Online Sales Leads", 2011)
- Real Olist leads in the [lead leakage project](https://github.com/ekene-ok/marketing-lead-leakage/tree/main/real_data) show the same pattern: 55% of won deals closed within two weeks of first contact
- No public data tracks new reps before and after training, so the program effect itself is planted, and sized below what the research would suggest

### What would change the answer

- Teams were not chosen at random for wave 1. If wave 1 directors also changed something else in April, part of the effect is theirs
- Only 13 wave 2 reps were hired after launch, so the comparison group is small; the wide ranges reflect that
- The effect is measured over 90 days. Whether trained reps stay ahead after that needs a longer window

### How to run it

```bash
pip install -r requirements.txt
python src/generate_data.py        # data/
python src/run_analysis.py         # results/
python src/make_charts.py          # charts/
CHART_THEME=dark python src/make_charts.py   # dark-mode charts
python -m pytest tests
```

### Limits

- All data is made up; Ashgrove Research is fictional
- "Worked" means at least one call or email, which says nothing about the quality of the follow-up
- The program materials have not been tested with real reps

### Tools

SQL (DuckDB), Python (pandas, numpy, matplotlib), pytest.

</details>

MIT licence. Made by [Ekene Okafor](https://linkedin.com/in/cnokafor).
