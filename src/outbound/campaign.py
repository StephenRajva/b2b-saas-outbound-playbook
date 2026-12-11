"""Campaign performance analysis: funnel, A/B test on subject lines, channel mix, persona and call timing."""
from __future__ import annotations

import math

import pandas as pd
from scipy.stats import norm

IST_OFFSET_FROM = {"Eastern": 10.5, "Central": 11.5, "Mountain": 12.5, "Pacific": 13.5}  # hours to add to US local (standard time)


def funnel(df: pd.DataFrame, by: str | None = None) -> pd.DataFrame:
    g = df.groupby(by) if by else df.assign(_all="All").groupby("_all")
    out = g.agg(contacts=("email", "size"), replies=("replied", "sum"), positive=("positive_reply", "sum"),
                meetings=("meeting_booked", "sum"))
    out["reply_rate_pct"] = (100 * out.replies / out.contacts).round(1)
    out["positive_rate_pct"] = (100 * out.positive / out.contacts).round(1)
    out["meeting_rate_pct"] = (100 * out.meetings / out.contacts).round(2)
    out["meetings_per_100"] = (100 * out.meetings / out.contacts).round(1)
    return out.reset_index().rename(columns={"_all": "segment"})


def two_proportion_ztest(x1: int, n1: int, x2: int, n2: int) -> tuple[float, float]:
    """Two-sided z-test for a difference in proportions (e.g. reply rates of two subject lines)."""
    p = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return 0.0, 1.0
    z = (x1 / n1 - x2 / n2) / se
    return z, 2 * (1 - norm.cdf(abs(z)))


def ab_test(df: pd.DataFrame) -> dict:
    a = df[df.subject_variant.str.startswith("A")]
    b = df[df.subject_variant.str.startswith("B")]
    z, p = two_proportion_ztest(int(b.replied.sum()), len(b), int(a.replied.sum()), len(a))
    ra, rb = a.replied.mean(), b.replied.mean()
    return {"variant_a_reply_pct": round(100 * ra, 1), "variant_b_reply_pct": round(100 * rb, 1),
            "relative_lift_pct": round(100 * (rb - ra) / ra, 1) if ra else None, "z": round(z, 2),
            "p_value": round(p, 4), "significant_at_5pct": bool(p < 0.05), "n_a": len(a), "n_b": len(b)}


def call_windows(df: pd.DataFrame, accounts: pd.DataFrame) -> pd.DataFrame:
    """Connect rate by prospect-local hour, and the matching IST time on the SDR's 8 PM - 5 AM shift."""
    calls = df[df.call_attempts > 0].merge(accounts[["account_id", "time_zone"]], on="account_id")
    out = calls.groupby("call_hour_local").agg(dials=("call_attempts", "sum"), contacts=("email", "size"),
                                               connected=("call_connected", "sum")).reset_index()
    out["connect_rate_pct"] = (100 * out.connected / out.contacts).round(1)
    out["ist_if_eastern"] = out.call_hour_local.map(lambda h: _fmt((h + IST_OFFSET_FROM["Eastern"]) % 24))
    out["ist_if_pacific"] = out.call_hour_local.map(lambda h: _fmt((h + IST_OFFSET_FROM["Pacific"]) % 24))
    return out


def _fmt(h: float) -> str:
    hh, mm = int(h), int(round((h - int(h)) * 60))
    return f"{hh:02d}:{mm:02d}"


def by_tier(df: pd.DataFrame, scored: pd.DataFrame) -> pd.DataFrame:
    return funnel(df.merge(scored[["account_id", "tier"]], on="account_id"), "tier")
