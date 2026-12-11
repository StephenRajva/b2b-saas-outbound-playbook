"""Score accounts -> build the Account Book -> draft first touches -> analyse the pilot campaign."""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from outbound import campaign as C, icp, messaging as M  # noqa: E402


def main(out: Path = ROOT / "reports") -> dict:
    out.mkdir(parents=True, exist_ok=True)
    acc = pd.read_csv(ROOT / "data" / "accounts.csv")
    con = pd.read_csv(ROOT / "data" / "contacts.csv")
    camp = pd.read_csv(ROOT / "data" / "campaign_pilot.csv")

    scored = icp.score_all(acc)
    book = icp.account_book(scored, con)
    rules = pd.DataFrame([(l, p) for l, _, p in icp.FIT_RULES] + [("already on a modern T&E platform", -25)]
                         + [(f"trigger: {k}", v) for k, v in icp.INTENT_POINTS.items()], columns=["rule", "points"])
    with pd.ExcelWriter(out / "Account_Book.xlsx", engine="openpyxl") as xw:
        book.to_excel(xw, sheet_name="Account Book (Tier A-B)", index=False)
        scored.drop(columns=["talking_point", "trigger_angle"]).to_excel(xw, sheet_name="All accounts scored", index=False)
        rules.to_excel(xw, sheet_name="Scoring rules", index=False)
        for ws in xw.sheets.values():
            ws.freeze_panes = "A2"
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = min(48, max(len(str(c.value or "")) for c in col[:60]) + 2)

    top = book[book.tier == "A"].drop_duplicates("company").head(5)
    drafts = ["# First-touch drafts (Tier A, top 5 accounts)", "",
              "Drafts generated from the Account Book. Review and edit before sending; nothing is sent automatically.", ""]
    for _, r in top.iterrows():
        d = M.first_touch(r)
        drafts += [f"## {r['company']} - {r['persona']}", f"**To:** {d['to']}  ", f"**Subject:** {d['subject']}  ",
                   f"*({d['word_count']} words)*", "", "```", d["body"], "```", ""]
    (out / "first_touch_drafts.md").write_text("\n".join(drafts), encoding="utf-8")

    res = {
        "tiers": scored.tier.value_counts().sort_index(),
        "overall": C.funnel(camp),
        "by_channel": C.funnel(camp, "channel_mix"),
        "by_persona": C.funnel(camp, "persona"),
        "by_tier": C.by_tier(camp, scored),
        "ab": C.ab_test(camp),
        "calls": C.call_windows(camp, acc),
    }

    fig = out / "figures"
    fig.mkdir(exist_ok=True)
    ax = res["by_channel"].set_index("channel_mix")[["reply_rate_pct", "meeting_rate_pct"]] \
        .rename(columns={"reply_rate_pct": "Reply %", "meeting_rate_pct": "Meeting booked %"}) \
        .plot.bar(figsize=(7, 3.6), rot=0, color=["#9DB4C9", "#1F4E78"])
    ax.set_title("Pilot campaign by channel mix (synthetic data)"); ax.set_xlabel("")
    plt.tight_layout(); plt.savefig(fig / "channel_mix.png", dpi=130); plt.close()
    cw = res["calls"]
    ax = cw.plot.bar(x="call_hour_local", y="connect_rate_pct", legend=False, figsize=(7, 3.6), color="#1F4E78", rot=0)
    ax.set_title("Call connect rate by prospect local hour"); ax.set_xlabel("prospect local hour"); ax.set_ylabel("% connected")
    plt.tight_layout(); plt.savefig(fig / "call_windows.png", dpi=130); plt.close()

    ov, ab, ch, pe, tr = res["overall"].iloc[0], res["ab"], res["by_channel"], res["by_persona"], res["by_tier"]
    best_ch = ch.sort_values("meeting_rate_pct").iloc[-1]
    best_pe = pe.sort_values("reply_rate_pct").iloc[-1]
    best_hours = cw.sort_values("connect_rate_pct", ascending=False).head(2)
    lines = [
        "# Outbound pilot review (synthetic data)", "",
        f"- **Account Book:** {len(scored)} accounts scored -> Tier A {res['tiers'].get('A', 0)}, Tier B {res['tiers'].get('B', 0)}, "
        f"Tier C {res['tiers'].get('C', 0)}; {len(book)} contacts at Tier A-B accounts.",
        f"- **Funnel:** {int(ov.contacts)} contacts -> {int(ov.replies)} replies ({ov.reply_rate_pct}%) -> "
        f"{int(ov.positive)} positive -> **{int(ov.meetings)} demos booked** ({ov.meeting_rate_pct}%).",
        f"- **Subject line A/B:** question subject {ab['variant_b_reply_pct']}% vs cost-savings subject "
        f"{ab['variant_a_reply_pct']}% reply rate (z = {ab['z']}, p = {ab['p_value']}) - "
        + ("significant: make the question subject the default." if ab["significant_at_5pct"]
           else "not significant yet: keep testing before changing the default."),
        f"- **Channel mix:** {best_ch.channel_mix} books the most demos ({best_ch.meeting_rate_pct}% of contacts).",
        f"- **Persona:** {best_pe.persona} replies most often ({best_pe.reply_rate_pct}%).",
        "- **Tier check:** " + ", ".join(f"Tier {r.tier} {r.meeting_rate_pct}%" for r in tr.itertuples())
        + " meeting rate - the scoring is ranking accounts in the right order." if tr.set_index("tier").meeting_rate_pct.is_monotonic_decreasing
        else "- **Tier check:** meeting rate does not fall from Tier A to C - revisit the scoring weights.",
        "- **Call windows:** best connect rates at "
        + " and ".join(f"{int(r.call_hour_local)}:00 prospect time ({r.connect_rate_pct}%, = {r.ist_if_eastern} IST for East Coast)"
                       for r in best_hours.itertuples()) + ".",
        "", "## Funnel by channel", "", ch.to_markdown(index=False),
        "", "## Funnel by persona", "", pe.to_markdown(index=False),
        "", "## Funnel by ICP tier", "", tr.to_markdown(index=False),
        "", "## Call windows", "", cw.to_markdown(index=False),
    ]
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:10]))
    return res


if __name__ == "__main__":
    main()
