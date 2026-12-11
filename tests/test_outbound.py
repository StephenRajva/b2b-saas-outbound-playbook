import sys
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))
from outbound import campaign as C, icp, messaging as M  # noqa: E402


def acct(**kw):
    base = dict(employees=600, travel_share=0.35, office_locations=4, current_tool="Spreadsheets + email approvals",
                trigger_event="New CFO / VP Finance hired")
    base.update(kw)
    return SimpleNamespace(**base)


def test_ideal_account_scores_tier_a_with_reasons():
    score, reasons = icp.score_account(acct())
    assert score == 25 + 20 + 10 + 10 + 20 + 15
    assert icp.tier(score) == "A"
    assert any("trigger" in r for r in reasons)


def test_modern_platform_is_deprioritised():
    score, _ = icp.score_account(acct(current_tool="Modern T&E platform", trigger_event=None))
    assert icp.tier(score) == "C"


def test_score_never_negative():
    score, _ = icp.score_account(acct(employees=50, travel_share=0.05, office_locations=1,
                                      current_tool="Modern T&E platform", trigger_event=float("nan")))
    assert score == 0


def test_two_proportion_ztest_known_values():
    z, p = C.two_proportion_ztest(60, 500, 40, 500)
    assert z == pytest.approx(2.108, abs=0.01)
    assert p == pytest.approx(0.035, abs=0.002)
    assert C.two_proportion_ztest(0, 10, 0, 10) == (0.0, 1.0)


def test_funnel_rates():
    df = pd.DataFrame({"email": list("abcd"), "replied": [1, 1, 0, 0], "positive_reply": [1, 0, 0, 0],
                       "meeting_booked": [1, 0, 0, 0], "persona": ["x"] * 4})
    f = C.funnel(df).iloc[0]
    assert (f.contacts, f.reply_rate_pct, f.meeting_rate_pct) == (4, 50.0, 25.0)


def test_first_touch_is_personalised_and_short():
    row = {"first_name": "Jordan", "company": "Cedar Labs", "persona": "Controller / Finance Manager",
           "email": "jordan@cedarlabs.example.com", "trigger_angle": "", "talking_point": icp.TALKING_POINTS["Legacy expense suite"]}
    d = M.first_touch(row)
    assert d["body"].startswith("Hi Jordan") and "Cedar Labs" in d["subject"]
    assert "Legacy expense tools" in d["body"]
    assert d["word_count"] < 120  # short cold emails get read


def test_ist_conversion():
    assert C._fmt((9 + C.IST_OFFSET_FROM["Eastern"]) % 24) == "19:30"
    assert C._fmt((17 + C.IST_OFFSET_FROM["Pacific"]) % 24) == "06:30"


def test_end_to_end(tmp_path):
    import run_pipeline
    res = run_pipeline.main(out=tmp_path)
    assert (tmp_path / "Account_Book.xlsx").exists() and (tmp_path / "first_touch_drafts.md").exists()
    book = pd.read_excel(tmp_path / "Account_Book.xlsx", sheet_name="Account Book (Tier A-B)")
    assert set(book.tier) <= {"A", "B"}
    assert res["overall"].iloc[0].contacts == len(pd.read_csv(ROOT / "data" / "campaign_pilot.csv"))
