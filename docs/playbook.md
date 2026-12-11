# SDR playbook: corporate travel & expense (T&E) SaaS, US mid-market

## 1. Ideal Customer Profile
| Dimension | Strong fit | Why |
|---|---|---|
| Size | 200-2,000 employees | Enough travel volume to feel the pain; buying decision still sits with 1-3 people |
| Travel intensity | 15%+ of staff travel (consulting, IT services, construction, field sales) | Travel and expense volume drives the value |
| Footprint | 3+ offices | Inter-office travel and multiple policies |
| Current process | Spreadsheets/email approvals, travel agency + manual expenses | Biggest gap, easiest story |
| Triggers | New CFO, funding round, new offices, sales hiring, cost-cutting | A reason to act *now* |
| Low priority | Already on a modern T&E platform | Revisit only near renewal |

Scoring weights are in `src/outbound/icp.py` and in the `Scoring rules` sheet of the Account Book.

## 2. Personas and what they care about
| Persona | Cares about | Lead with | Typical role in the deal |
|---|---|---|---|
| Controller / Finance Manager | Month-end close, receipts, audit trail | Fewer late or incomplete expense reports | Champion; feels the pain daily |
| Travel Manager / Office Admin | Booking requests, policy questions | Self-service booking inside policy | Champion / user |
| CFO / VP Finance | Spend visibility, control, savings | Policy enforced at booking time, one view of spend | Economic buyer |
| HR / People Ops | Employee experience, reimbursement speed | Faster reimbursements, simpler trips | Influencer |

## 3. Value proposition (one line per pain)
- **Control:** policy is applied when the trip is booked, not discovered after month-end.
- **Time:** booking, expenses, approvals and cards in one flow; receipts captured on the phone.
- **Visibility:** one dashboard for travel and expense spend by team, project and traveller.
- **Experience:** travellers book in minutes and get reimbursed faster.

## 4. Sequence (8 touches, 15 business days)
| Day | Channel | Purpose |
|---|---|---|
| 1 | Email | Personalised: trigger/situation + one pain + soft question |
| 2 | LinkedIn | Connection request, no pitch |
| 3 | Call | Best local window (see `reports/summary.md`); voicemail < 25 s |
| 5 | Email | Short example or benchmark |
| 8 | Call | Different window from call 1 |
| 9 | LinkedIn | Message referencing the email |
| 12 | Email | Second contact or new angle |
| 15 | Email | Break-up email, door left open |

The SDR shift (8 PM - 5 AM IST) covers 9:30 AM - 6:30 PM Eastern and 6:30 AM - 3:30 PM Pacific (standard time): call the East Coast first, then work westward.

## 5. Cold-call script (permission-based opener)
1. **Opener:** "Hi Jordan, this is <name> from <company>. I know I'm calling out of the blue - can I take 30 seconds to tell you why, and you can tell me if it's worth continuing?"
2. **Reason:** "I noticed <trigger / situation>. When that happens, finance teams usually end up <pain>."
3. **Question:** "How are you handling travel bookings and expense approvals today?"
4. **Listen, then dig:** "What happens when someone books outside policy?" / "How long does month-end take on expenses?"
5. **Ask:** "Would it make sense to spend 20 minutes with one of our specialists to see if this fits? Does Tuesday or Wednesday work better?"
6. **Confirm:** time zone, attendees, calendar invite, one-line agenda.

## 6. Objection handling
| Objection | Response approach |
|---|---|
| "We already have a tool." | "Makes sense - what do you like about it? Where does it still need manual work?" (booking vs expenses gap) |
| "Not a priority right now." | "Understood. What's on the priority list this quarter? If cost control is on it, travel is usually one of the biggest controllable lines." |
| "Send me an email." | "Happy to. So I send something useful - is the bigger issue booking, approvals or expense reports?" |
| "No budget." | "Most teams look at it when renewing their current tool or planning next year. When does that happen for you?" |
| "I'm not the right person." | "Thanks - who owns travel and expense policy? Would it be okay if I mention you suggested them?" |

## 7. Qualifying a meeting before handing to the Account Executive
- **Need:** a stated problem with booking, approvals, policy or expense reports
- **Authority:** decision-maker attending, or champion who will bring them
- **Timing:** a reason to look in the next 1-2 quarters (trigger, renewal, budget cycle)
- **Size:** travel volume that fits the ICP
Log all four in the CRM with the call notes; hand off with a short summary to the AE.

## 8. Weekly review (data-backed refinement)
Run `python run_pipeline.py` on the week's activity export and review: funnel by channel, persona and tier; subject-line A/B with a significance test (don't switch on noise); connect rate by local hour; adjust scoring weights if Tier A stops outperforming Tier C.
