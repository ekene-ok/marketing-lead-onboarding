"""Run: python -m pytest tests"""
from pathlib import Path
import re
import subprocess
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import run_analysis


def test_pipeline_reproduces_the_effects():
    subprocess.run([sys.executable, "src/generate_data.py"], cwd=ROOT, check=True, capture_output=True)
    subprocess.run([sys.executable, "src/run_analysis.py"], cwd=ROOT, check=True, capture_output=True)
    e = pd.read_csv(ROOT / "results" / "program_effect.csv").set_index("outcome")
    assert round(e.loc["Worked within a day", "effect"], 3) == 0.224
    assert e.loc["Worked within a day", "low"] > 0 and e.loc["Never worked", "high"] < 0


def test_comparison_takes_out_the_change_in_other_teams():
    df = pd.DataFrame({"wave": [1, 1, 2, 2], "hired_after_launch": [False, True, False, True], "y": [0.3, 0.6, 0.3, 0.4]})
    assert abs(run_analysis.did(df, "y") - 0.2) < 1e-9


def test_only_wave_one_reps_hired_after_launch_are_trained():
    r = pd.read_csv(ROOT / "data" / "reps.csv")
    after = pd.to_datetime(r.hired) >= "2026-04-01"
    assert (r.trained == ((r.wave == 1) & after)).all()


def test_knowledge_check_answers_cover_every_question():
    text = (ROOT / "program" / "03_knowledge_check.md").read_text()
    questions = re.findall(r"^\s*(\d+)\. ", text.split("## Answers")[0], flags=re.M)
    answers = re.findall(r"(\d+) [a-d]", text.split("## Answers")[1])
    assert questions == answers == [str(i) for i in range(1, 11)]
