"""Ideal Customer Profile (ICP) scoring and Account Book generation.

Score = fit (who they are) + intent (what just happened). Every point is explainable, because an SDR
has to say *why* an account is worth a call.
"""
from __future__ import annotations

import pandas as pd

# Weights are a starting point an SDR team would tune after each campaign review.
FIT_RULES = [
    ("employees 200-2,000 (mid-market sweet spot)", lambda a: 200 <= a.employees <= 2000, 25),
    ("employees 2,000+ (enterprise, longer cycle)", lambda a: a.employees > 2000, 12),
    ("15%+ of staff travel", lambda a: a.travel_share >= 0.15, 20),
    ("30%+ of staff travel", lambda a: a.travel_share >= 0.30, 10),
    ("3+ office locations", lambda a: a.office_locations >= 3, 10),
    ("on spreadsheets / manual process", lambda a: a.current_tool in {"Spreadsheets + email approvals",
                                                                       "Travel agency + manual expenses"}, 20),
    ("on a legacy or card-only tool", lambda a: a.current_tool in {"Legacy expense suite", "Card-only spend tool"}, 12),
]
INTENT_POINTS = {"New CFO / VP Finance hired": 15, "Raised a funding round": 12, "Opened new offices": 12,
                 "Hiring 10+ sales reps": 10, "Announced cost-cutting program": 15}

# Talking points mapped to the situation the account is in (used in the first line of outreach)
TALKING_POINTS = {
    "Spreadsheets + email approvals": "Finance is chasing receipts by email; one app for booking, expenses and approvals removes that.",
    "Travel agency + manual expenses": "Travel is booked through an agency but expenses are still manual; booking and expense in one flow closes the gap.",
    "Legacy expense suite": "Legacy expense tools handle claims but not booking or policy at the point of purchase.",
    "Card-only spend tool": "Cards control spend, but travel booking and per-diem policy still live elsewhere.",
    "Modern T&E platform": "Already on a modern platform: low priority unless renewal or dissatisfaction signals appear.",
}
TRIGGER_ANGLES = {
    "New CFO / VP Finance hired": "New finance leaders usually review spend controls in their first 90 days.",
    "Raised a funding round": "Post-funding headcount growth tends to make manual expense approval the bottleneck.",
    "Opened new offices": "More offices means more inter-office travel and more policies to enforce.",
    "Hiring 10+ sales reps": "A growing field sales team is the biggest driver of travel and expense volume.",
    "Announced cost-cutting program": "Travel is usually one of the top controllable costs in a cost-cutting program.",
}


def score_account(a) -> tuple[int, list[str]]:
    reasons, pts = [], 0
    for label, rule, p in FIT_RULES:
        if rule(a):
            pts += p
            reasons.append(f"+{p} {label}")
    if a.current_tool == "Modern T&E platform":
        pts -= 25
        reasons.append("-25 already on a modern T&E platform")
    trig = a.trigger_event if isinstance(a.trigger_event, str) else None
    if trig:
        pts += INTENT_POINTS[trig]
        reasons.append(f"+{INTENT_POINTS[trig]} trigger: {trig}")
    return max(pts, 0), reasons


def tier(score: int) -> str:
    return "A" if score >= 75 else "B" if score >= 50 else "C"


def score_all(accounts: pd.DataFrame) -> pd.DataFrame:
    out = accounts.copy()
    scored = [score_account(a) for a in out.itertuples()]
    out["icp_score"] = [s for s, _ in scored]
    out["score_reasons"] = ["; ".join(r) for _, r in scored]
    out["tier"] = out["icp_score"].map(tier)
    out["talking_point"] = out["current_tool"].map(TALKING_POINTS)
    out["trigger_angle"] = out["trigger_event"].map(TRIGGER_ANGLES).fillna("")
    return out.sort_values(["icp_score", "employees"], ascending=[False, False]).reset_index(drop=True)


def account_book(scored: pd.DataFrame, contacts: pd.DataFrame, tiers=("A", "B")) -> pd.DataFrame:
    """One row per contact at prioritised accounts, with the context an SDR needs before the first touch."""
    book = scored[scored.tier.isin(tiers)].merge(contacts, on="account_id")
    persona_rank = {"Controller / Finance Manager": 1, "Travel Manager / Office Admin": 2,
                    "CFO / VP Finance": 3, "HR / People Ops Head": 4}
    book["contact_order"] = book.persona.map(persona_rank)
    cols = ["tier", "icp_score", "company", "industry", "employees", "hq_state", "time_zone", "current_tool",
            "trigger_event", "persona", "first_name", "last_name", "email", "talking_point", "trigger_angle",
            "score_reasons"]
    return book.sort_values(["icp_score", "company", "contact_order"], ascending=[False, True, True])[cols]
