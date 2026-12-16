# Clinic Follow-Up Gaps

When a patient cancels treatment and no one calls them back, their care gets delayed and may become more invasive. The practice also loses that revenue. I built this project to find those patients so someone can follow up.

All data in this project is made up. There are no real patients and no real practice.

## What each query answers

| Query | Question |
| --- | --- |
| `01_unscheduled_treatment.sql` | Which planned treatments have nothing on the schedule? |
| `02_no_next_visit.sql` | Who was last seen last month and has nothing booked? |
| `03_payment_mismatches.sql` | Which days do posted payments not match the deposit report? |
| `04_production_by_clinic.sql` | How far off is production when missed and cancelled visits are counted? |
| `05_rebooking_with_treatment.sql` | How many patients who didn't rebook also need treatment? |

## What it found

Reports run as of December 15, 2026.

| Check | General | Pediatric | Total |
| --- | --- | --- | --- |
| Planned treatments not scheduled | 116 | 68 | 184 |
| Value of that treatment | $81,380 | $18,455 | $99,835 |
| Last seen in November, nothing booked | 54 | 21 | 75 |
| November production overstated by | 32.2% | 8.5% | 26.0% |

14 payment and deposit totals didn't match.

I would start with the 75 patients who left without rebooking. It is something the front desk can start right away, and it can become a monthly workflow so follow-up happens every time. It also helps with unscheduled treatment. 18 of those patients have treatment that was never scheduled, worth $10,625, and their care could become more invasive the longer it waits.

## Dashboard

![Dashboard](Dashboard.png)

[View the interactive dashboard on Tableau Public](https://public.tableau.com/views/ClinicFollow-UpGaps/Dashboard1)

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

I learned that having an appointment on record doesn't mean a patient is booked. My first query missed 61 treatments because those visits had been cancelled or missed, so I changed it to check for a scheduled status.

## Tools

SQL (SQLite), Python, Tableau Public

I used Claude to generate the data. I ran and tested each query, corrected an early version that skipped cancelled and missed visits, and built the Tableau dashboard.
