# Clinic Follow-Up Gaps

**[YOUR WORDS: 2 or 3 sentences. What goes wrong at a clinic when planned treatment never gets booked? Why did you want to build this?]**

All data in this project is made up. There are no real patients and no real practice.

## What each query answers

| Query | Question |
| --- | --- |
| `01_unscheduled_treatment.sql` | Which planned treatments have nothing on the schedule? |
| `02_no_next_visit.sql` | Who was last seen last month and has nothing booked? |
| `03_payment_mismatches.sql` | Which days do posted payments not match the deposit report? |
| `04_production_by_clinic.sql` | How far off is production when missed and cancelled visits are counted? |

## What it found

Reports run as of December 15, 2026.

| Check | General | Pediatric | Total |
| --- | --- | --- | --- |
| Planned treatments not scheduled | 116 | 68 | 184 |
| Value of that treatment | $81,380 | $18,455 | $99,835 |
| Last seen in November, nothing booked | 54 | 21 | 75 |
| November production overstated by | 32.2% | 8.5% | 26.0% |

14 payment and deposit totals didn't match.

**[YOUR WORDS: Which result would you act on first if you ran this clinic, and why?]**

## Dashboard

**[ADD: screenshot and Tableau Public link]**

## The data

| Table | Rows | What it holds |
| --- | --- | --- |
| `patients` | 1,000 | Clinic, birth year, whether a phone number is on file |
| `treatment_plans` | 701 | Procedure, date planned, fee, status |
| `appointments` | 2,458 | Date, visit type, status, fee |
| `payments` | 2,651 | Payments posted to patient accounts |
| `deposits` | 1,061 | Daily totals from the deposit report |
| `report_date` | 1 | The date every report treats as today |

The gaps and payment errors were planted on purpose, so the results show that the queries catch them. They don't say anything about how often this happens at a real clinic.

## How to run it

1. Download this repo and open `clinic.db` in [DB Browser for SQLite](https://sqlitebrowser.org).
2. Go to the Execute SQL tab, paste in a file from `queries`, and run it.

To rebuild the data, run `python generate_data.py`. It needs Python 3 and nothing else.

## What I learned

**[YOUR WORDS: Something you changed in a query, what happened, and what it taught you.]**

## Tools

SQL (SQLite), Python, Tableau Public

I used Claude to generate the data and draft the queries. **[YOUR WORDS: What you changed, tested, or built yourself.]**
