"""Generate SYNTHETIC prospect and campaign data for a B2B travel & expense (T&E) SaaS outbound team.

Everything is fictional: company names are generated, contacts use example.com, and the
campaign outcomes come from a simple model with a fixed seed. Nothing is scraped.
Run:  python data/generate_data.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 11
OUT = Path(__file__).resolve().parent
rng = np.random.default_rng(SEED)

PREFIX = ["Blue", "Summit", "Harbor", "Pioneer", "Granite", "Northstar", "Cedar", "Atlas", "Keystone", "Lumen",
          "Redwood", "Beacon", "Ironwood", "Silverline", "Crescent", "Maple", "Orion", "Prairie", "Vertex", "Willow"]
SUFFIX = ["Logistics", "Health", "Labs", "Systems", "Partners", "Energy", "Foods", "Analytics", "Builders", "Retail",
          "Networks", "Consulting", "Robotics", "Media", "Pharma", "Software", "Engineering", "Services"]
INDUSTRY = {  # industry: (share of employees who travel, weight in list)
    "IT Services & Consulting": (0.35, 0.16), "Software / SaaS": (0.20, 0.16), "Construction & Engineering": (0.30, 0.10),
    "Healthcare Services": (0.15, 0.10), "Manufacturing": (0.18, 0.12), "Logistics": (0.25, 0.08),
    "Professional Services": (0.40, 0.12), "Retail": (0.08, 0.08), "Media & Events": (0.30, 0.08),
}
STATES = {"CA": "Pacific", "WA": "Pacific", "TX": "Central", "IL": "Central", "MN": "Central", "CO": "Mountain",
          "AZ": "Mountain", "NY": "Eastern", "MA": "Eastern", "GA": "Eastern", "FL": "Eastern", "NC": "Eastern"}
TOOLS = ["Spreadsheets + email approvals", "Legacy expense suite", "Card-only spend tool", "Travel agency + manual expenses",
         "Modern T&E platform"]
TRIGGERS = ["New CFO / VP Finance hired", "Raised a funding round", "Opened new offices", "Hiring 10+ sales reps",
            "Announced cost-cutting program", None, None, None]
PERSONAS = ["CFO / VP Finance", "Controller / Finance Manager", "Travel Manager / Office Admin", "HR / People Ops Head"]
FIRST = ["Jordan", "Taylor", "Morgan", "Casey", "Riley", "Avery", "Jamie", "Quinn", "Parker", "Reese", "Drew", "Alex"]
LAST = ["Carter", "Nguyen", "Patel", "Brooks", "Garcia", "Kim", "Lopez", "Shah", "Murphy", "Bennett", "Reyes", "Ford"]


def accounts(n: int = 300) -> pd.DataFrame:
    names = set()
    rows = []
    ind_names = list(INDUSTRY)
    ind_w = np.array([INDUSTRY[i][1] for i in ind_names])
    while len(rows) < n:
        name = f"{rng.choice(PREFIX)} {rng.choice(SUFFIX)}"
        if name in names:
            name += f" {rng.choice(['Group', 'Inc', 'Co', 'Corp'])}"
            if name in names:
                continue
        names.add(name)
        ind = rng.choice(ind_names, p=ind_w / ind_w.sum())
        emp = int(np.clip(rng.lognormal(5.6, 0.9), 40, 6000))
        state = rng.choice(list(STATES))
        rows.append({
            "account_id": f"A{len(rows) + 1:04d}", "company": name, "industry": ind, "employees": emp,
            "hq_state": state, "time_zone": STATES[state],
            "office_locations": int(np.clip(rng.poisson(1 + emp / 600), 1, 25)),
            "travel_share": round(float(np.clip(rng.normal(INDUSTRY[ind][0], 0.06), 0.02, 0.7)), 2),
            "current_tool": rng.choice(TOOLS, p=[0.30, 0.25, 0.15, 0.18, 0.12]),
            "trigger_event": rng.choice(TRIGGERS),
            "website": name.lower().replace(" ", "") + ".example.com",
        })
    return pd.DataFrame(rows)


def contacts(acc: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for a in acc.itertuples():
        for p in rng.choice(PERSONAS, size=int(rng.integers(2, 4)), replace=False):
            f, l = rng.choice(FIRST), rng.choice(LAST)
            rows.append({"account_id": a.account_id, "persona": p, "first_name": f, "last_name": l,
                         "email": f"{f.lower()}.{l.lower()}@{a.website}"})
    return pd.DataFrame(rows)


def campaign(acc: pd.DataFrame, con: pd.DataFrame) -> pd.DataFrame:
    """One row per contact touched in a 3-week pilot campaign; outcomes depend on fit, persona, channel and timing."""
    from_score = acc.set_index("account_id")
    rows = []
    for c in con.itertuples():
        a = from_score.loc[c.account_id]
        fit = (min(a.employees, 2000) / 2000) * 0.4 + a.travel_share * 0.8 + (a.current_tool != "Modern T&E platform") * 0.3
        fit += 0.25 if a.trigger_event else 0
        variant = rng.choice(["A: cost-savings subject", "B: question subject"])
        channel_mix = rng.choice(["Email only", "Email + LinkedIn", "Email + LinkedIn + Call"], p=[0.35, 0.35, 0.30])
        persona_lift = {"CFO / VP Finance": 0.9, "Controller / Finance Manager": 1.2,
                        "Travel Manager / Office Admin": 1.3, "HR / People Ops Head": 0.7}[c.persona]
        p_reply = 0.04 * persona_lift * (1 + fit) * (1.35 if variant.startswith("B") else 1.0) \
            * {"Email only": 1.0, "Email + LinkedIn": 1.3, "Email + LinkedIn + Call": 1.7}[channel_mix]
        replied = rng.random() < p_reply
        positive = replied and rng.random() < 0.55
        meeting = positive and rng.random() < 0.6
        # calls: local hour at the prospect when the SDR dialled (SDR works 8 PM - 5 AM IST)
        call_attempts, connected, call_hour_local = 0, False, None
        if "Call" in channel_mix:
            call_attempts = int(rng.integers(1, 4))
            call_hour_local = int(rng.choice(range(9, 18)))
            p_connect = {9: .10, 10: .14, 11: .12, 12: .06, 13: .07, 14: .09, 15: .11, 16: .13, 17: .08}[call_hour_local]
            connected = rng.random() < 1 - (1 - p_connect) ** call_attempts
        rows.append({"account_id": c.account_id, "email": c.email, "persona": c.persona, "subject_variant": variant,
                     "channel_mix": channel_mix, "emails_sent": 4, "call_attempts": call_attempts,
                     "call_hour_local": call_hour_local, "call_connected": connected,
                     "replied": replied, "positive_reply": positive, "meeting_booked": meeting})
    return pd.DataFrame(rows)


def main() -> None:
    acc = accounts()
    con = contacts(acc)
    camp = campaign(acc, con)
    acc.to_csv(OUT / "accounts.csv", index=False)
    con.to_csv(OUT / "contacts.csv", index=False)
    camp.to_csv(OUT / "campaign_pilot.csv", index=False)
    print(f"{len(acc)} accounts, {len(con)} contacts, {len(camp)} campaign rows")


if __name__ == "__main__":
    main()
