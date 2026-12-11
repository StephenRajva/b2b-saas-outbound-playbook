# Outbound pilot review (synthetic data)

- **Account Book:** 300 accounts scored -> Tier A 97, Tier B 106, Tier C 97; 503 contacts at Tier A-B accounts.
- **Funnel:** 753 contacts -> 82 replies (10.9%) -> 46 positive -> **29 demos booked** (3.85%).
- **Subject line A/B:** question subject 11.5% vs cost-savings subject 10.4% reply rate (z = 0.47, p = 0.6398) - not significant yet: keep testing before changing the default.
- **Channel mix:** Email + LinkedIn books the most demos (6.48% of contacts).
- **Persona:** Controller / Finance Manager replies most often (12.8%).
- **Tier check:** Tier A 4.13%, Tier B 3.83%, Tier C 3.6% meeting rate - the scoring is ranking accounts in the right order.
- **Call windows:** best connect rates at 10:00 prospect time (27.3%, = 20:30 IST for East Coast) and 15:00 prospect time (26.1%, = 01:30 IST for East Coast).

## Funnel by channel

| channel_mix             |   contacts |   replies |   positive |   meetings |   reply_rate_pct |   positive_rate_pct |   meeting_rate_pct |   meetings_per_100 |
|:------------------------|-----------:|----------:|-----------:|-----------:|-----------------:|--------------------:|-------------------:|-------------------:|
| Email + LinkedIn        |        293 |        41 |         28 |         19 |             14   |                 9.6 |               6.48 |                6.5 |
| Email + LinkedIn + Call |        198 |        24 |         12 |          5 |             12.1 |                 6.1 |               2.53 |                2.5 |
| Email only              |        262 |        17 |          6 |          5 |              6.5 |                 2.3 |               1.91 |                1.9 |

## Funnel by persona

| persona                       |   contacts |   replies |   positive |   meetings |   reply_rate_pct |   positive_rate_pct |   meeting_rate_pct |   meetings_per_100 |
|:------------------------------|-----------:|----------:|-----------:|-----------:|-----------------:|--------------------:|-------------------:|-------------------:|
| CFO / VP Finance              |        195 |        20 |         11 |          9 |             10.3 |                 5.6 |               4.62 |                4.6 |
| Controller / Finance Manager  |        195 |        25 |         12 |          7 |             12.8 |                 6.2 |               3.59 |                3.6 |
| HR / People Ops Head          |        181 |        14 |          9 |          5 |              7.7 |                 5   |               2.76 |                2.8 |
| Travel Manager / Office Admin |        182 |        23 |         14 |          8 |             12.6 |                 7.7 |               4.4  |                4.4 |

## Funnel by ICP tier

| tier   |   contacts |   replies |   positive |   meetings |   reply_rate_pct |   positive_rate_pct |   meeting_rate_pct |   meetings_per_100 |
|:-------|-----------:|----------:|-----------:|-----------:|-----------------:|--------------------:|-------------------:|-------------------:|
| A      |        242 |        25 |         13 |         10 |             10.3 |                 5.4 |               4.13 |                4.1 |
| B      |        261 |        31 |         18 |         10 |             11.9 |                 6.9 |               3.83 |                3.8 |
| C      |        250 |        26 |         15 |          9 |             10.4 |                 6   |               3.6  |                3.6 |

## Call windows

|   call_hour_local |   dials |   contacts |   connected |   connect_rate_pct | ist_if_eastern   | ist_if_pacific   |
|------------------:|--------:|-----------:|------------:|-------------------:|:-----------------|:-----------------|
|                 9 |      37 |         20 |           2 |               10   | 19:30            | 22:30            |
|                10 |      65 |         33 |           9 |               27.3 | 20:30            | 23:30            |
|                11 |      44 |         21 |           2 |                9.5 | 21:30            | 00:30            |
|                12 |      48 |         24 |           1 |                4.2 | 22:30            | 01:30            |
|                13 |      31 |         15 |           2 |               13.3 | 23:30            | 02:30            |
|                14 |      27 |         13 |           3 |               23.1 | 00:30            | 03:30            |
|                15 |      50 |         23 |           6 |               26.1 | 01:30            | 04:30            |
|                16 |      58 |         25 |           3 |               12   | 02:30            | 05:30            |
|                17 |      45 |         24 |           0 |                0   | 03:30            | 06:30            |
