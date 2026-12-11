"""Persona-based outreach sequences and personalised first-touch drafts (drafts only - nothing is sent)."""
from __future__ import annotations

PERSONA_PAINS = {
    "CFO / VP Finance": ("visibility and control of travel spend", "Out-of-policy bookings usually surface only after month-end, when it is too late to change them."),
    "Controller / Finance Manager": ("month-end close and receipt chasing", "Expense reports that arrive late or without receipts are usually what delays close."),
    "Travel Manager / Office Admin": ("booking requests and policy questions", "Booking on behalf of travellers over email is slow for everyone."),
    "HR / People Ops Head": ("employee experience on business trips", "Reimbursement delays are one of the most common complaints from travelling staff."),
}

# 8 touches over ~15 business days; day numbers are business days from the start.
SEQUENCE = [
    (1, "Email", "Personalised first touch: trigger or situation + one pain + soft question"),
    (2, "LinkedIn", "Connection request, no pitch"),
    (3, "Call", "Call 1 at the best local window; voicemail if no answer (under 25 seconds)"),
    (5, "Email", "Value follow-up: one short customer-style example or benchmark"),
    (8, "Call", "Call 2, different time window from call 1"),
    (9, "LinkedIn", "Message referencing the email thread"),
    (12, "Email", "Different persona angle or loop in a second contact at the account"),
    (15, "Email", "Polite break-up email, leave the door open"),
]

TRIGGER_PHRASE = {
    "New CFO / VP Finance hired": "recently brought in a new finance leader",
    "Raised a funding round": "recently raised a funding round",
    "Opened new offices": "has opened new offices",
    "Hiring 10+ sales reps": "is hiring a number of sales reps",
    "Announced cost-cutting program": "is focusing on cost efficiency this year",
}

SUBJECTS = {
    "A: cost-savings subject": "Cutting travel costs at {company}",
    "B: question subject": "Question about travel approvals at {company}",
}


def first_touch(row, variant: str = "B: question subject") -> dict:
    """Draft the day-1 email for one Account Book row (a mapping with the Account Book columns)."""
    focus, insight = PERSONA_PAINS[row["persona"]]
    trig = row.get("trigger_event")
    if isinstance(trig, str) and trig in TRIGGER_PHRASE:
        opener = f"I saw that {row['company']} {TRIGGER_PHRASE[trig]}. {row['trigger_angle']}"
    else:
        opener = row["talking_point"]
    body = (
        f"Hi {row['first_name']},\n\n"
        f"{opener}\n\n"
        f"I work with finance and admin teams on {focus}. {insight}\n\n"
        f"Would it be worth 20 minutes to see how {row['company']} could book travel, manage expenses and enforce "
        f"policy in one place? If this isn't on your radar, who would be the right person to speak with?\n\n"
        f"Best,\n<SDR name>"
    )
    return {"to": row["email"], "subject": SUBJECTS[variant].format(company=row["company"]), "body": body,
            "word_count": len(body.split())}
