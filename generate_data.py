"""
Creates clinic.db and the CSV files in /data for a made-up two-location clinic.

Everything here is random and fictional. No real patients, no real practice.
Run it with:  python generate_data.py
The random seed is fixed, so you get the same data every time.
"""
import csv
import os
import random
import sqlite3
from collections import defaultdict
from datetime import date, timedelta

random.seed(2026)

AS_OF = date(2026, 12, 15)          # the "today" that every report uses
WINDOW_START = date(2025, 12, 1)    # earliest visit in the data
HERE = os.path.dirname(os.path.abspath(__file__))

PROCEDURES = {
    "General": [("Filling", 240), ("Crown", 1350), ("Root canal", 1150),
                ("Deep cleaning", 480), ("Extraction", 310), ("Night guard", 520)],
    "Pediatric": [("Filling", 190), ("Sealants", 160), ("Baby tooth crown", 330),
                  ("Extraction", 180), ("Space maintainer", 410)],
}
CHECKUP_FEE = {"General": 215, "Pediatric": 165}


HOLIDAYS = {date(2025, 12, 25), date(2026, 1, 1), date(2026, 5, 25), date(2026, 7, 3),
            date(2026, 9, 7), date(2026, 11, 26), date(2026, 12, 25), date(2027, 1, 1)}


def weekday(d):
    """Move a weekend or holiday date to the next open day."""
    while d.weekday() >= 5 or d in HOLIDAYS:
        d += timedelta(days=1)
    return d


def days_after(d, low, high):
    return weekday(d + timedelta(days=random.randint(low, high)))


patients, appointments, treatments, payments = [], [], [], []


def add_appointment(pid, clinic, d, status, visit_type, fee, treatment_id=None):
    appointments.append([len(appointments) + 1, pid, clinic, treatment_id,
                         d.isoformat(), visit_type, status, fee])


# ---------- patients, visits, and treatment plans ----------
for pid in range(1, 1001):
    clinic = "General" if pid <= 620 else "Pediatric"
    birth_year = random.randint(1945, 2006) if clinic == "General" else random.randint(2011, 2023)
    phone_on_file = 0 if random.random() < 0.06 else 1

    visit = weekday(WINDOW_START + timedelta(days=random.randint(0, 370)))
    if visit >= AS_OF:
        visit = date(2026, 12, 14)
    patients.append([pid, clinic, birth_year, visit.isoformat(), phone_on_file])

    # checkups about every six months until the patient stops coming or we reach today
    visits = []
    while visit < AS_OF:
        visits.append(visit)
        add_appointment(pid, clinic, visit, "completed", "Checkup", CHECKUP_FEE[clinic])
        if random.random() < 0.18:
            break
        visit = days_after(visit, 165, 215)
        if visit < AS_OF and random.random() < 0.08:
            add_appointment(pid, clinic, visit, "missed", "Checkup", CHECKUP_FEE[clinic])
            visit = days_after(visit, 10, 45)
    else:
        # loop ended because the next checkup is in the future: most people book it
        if random.random() < 0.72:
            add_appointment(pid, clinic, max(visit, AS_OF + timedelta(days=1)),
                            "scheduled", "Checkup", CHECKUP_FEE[clinic])

    # some checkups lead to treatment
    for v in visits:
        if random.random() > 0.38:
            continue
        for _ in range(random.choice([1, 1, 1, 2])):
            name, base = random.choice(PROCEDURES[clinic])
            fee = base + random.choice([-20, 0, 0, 25, 40])
            tid = len(treatments) + 1
            outcome = random.choices(
                ["went_ahead", "never_booked", "fell_off", "declined"],
                [0.66, 0.17, 0.09, 0.08])[0]
            status = "planned"
            if outcome == "declined":
                status = "declined"
            elif outcome == "went_ahead":
                d = days_after(v, 7, 60)
                if d < AS_OF:
                    status = "completed"
                    add_appointment(pid, clinic, d, "completed", "Treatment", fee, tid)
                else:
                    add_appointment(pid, clinic, max(d, AS_OF + timedelta(days=1)),
                                    "scheduled", "Treatment", fee, tid)
            elif outcome == "fell_off":
                d = days_after(v, 7, 60)
                if d < AS_OF:   # it was booked, then missed or cancelled, and never rebooked
                    add_appointment(pid, clinic, d, random.choice(["missed", "cancelled"]),
                                    "Treatment", fee, tid)
            treatments.append([tid, pid, name, v.isoformat(), fee, status])

# ---------- payments ----------
for appt in appointments:
    _, pid, clinic, _, d, _, status, fee = appt
    if status != "completed":
        continue
    d = date.fromisoformat(d)
    insured = random.random() < 0.7
    parts = []
    if insured:
        covered = round(fee * random.choice([0.5, 0.8, 0.8, 1.0]), 2)
        parts.append(("Insurance EFT", covered, days_after(d, 10, 30)))
        if fee - covered > 0:
            parts.append((random.choice(["Card", "Card", "Card", "Check"]), round(fee - covered, 2), d))
    else:
        parts.append((random.choice(["Card", "Card", "Card", "Check"]), float(fee), d))
    for method, amount, paid in parts:
        if paid < AS_OF:
            payments.append([len(payments) + 1, pid, clinic, paid.isoformat(), method, amount])

# ---------- deposit report (what the bank or processor says came in) ----------
totals = defaultdict(float)
for _, _, clinic, d, method, amount in payments:
    totals[(d, clinic, method)] += amount

keys = sorted(totals)
recent = [k for k in keys if k[0] >= "2026-11-01"]
problem_days = random.sample(recent, 14)
for i, key in enumerate(problem_days):
    if i < 6:       # a payment was posted but never reached the deposit
        one = random.choice([p for p in payments if (p[3], p[2], p[4]) == key])
        totals[key] -= one[5]
    elif i < 10:    # the deposit was keyed in wrong
        totals[key] += random.choice([-90, -27, 18, 45, 63])
    else:           # money came in but nobody posted it
        totals[key] += random.choice([165, 215, 240, 310])

deposits = []
for (d, clinic, method) in keys:
    amount = round(totals[(d, clinic, method)], 2)
    if amount > 0:
        deposits.append([len(deposits) + 1, d, clinic, method, amount])

# ---------- write everything out ----------
TABLES = {
    "patients": ("patient_id INTEGER PRIMARY KEY, clinic TEXT, birth_year INTEGER, "
                 "first_visit_in_data TEXT, phone_on_file INTEGER", patients),
    "treatment_plans": ("treatment_id INTEGER PRIMARY KEY, patient_id INTEGER REFERENCES patients, "
                        "procedure_name TEXT, planned_date TEXT, fee REAL, status TEXT", treatments),
    "appointments": ("appointment_id INTEGER PRIMARY KEY, patient_id INTEGER REFERENCES patients, "
                     "clinic TEXT, treatment_id INTEGER REFERENCES treatment_plans, appt_date TEXT, "
                     "visit_type TEXT, status TEXT, fee REAL", appointments),
    "payments": ("payment_id INTEGER PRIMARY KEY, patient_id INTEGER REFERENCES patients, clinic TEXT, "
                 "payment_date TEXT, method TEXT, amount REAL", payments),
    "deposits": ("deposit_id INTEGER PRIMARY KEY, deposit_date TEXT, clinic TEXT, method TEXT, amount REAL",
                 deposits),
    "report_date": ("as_of TEXT", [[AS_OF.isoformat()]]),
}

os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
db_path = os.path.join(HERE, "clinic.db")
if os.path.exists(db_path):
    os.remove(db_path)
con = sqlite3.connect(db_path)
for name, (columns, rows) in TABLES.items():
    con.execute(f"CREATE TABLE {name} ({columns})")
    con.executemany(f"INSERT INTO {name} VALUES ({','.join('?' * len(rows[0]))})", rows)
    headers = [c[1] for c in con.execute(f"PRAGMA table_info({name})")]
    with open(os.path.join(HERE, "data", f"{name}.csv"), "w", newline="") as f:
        csv.writer(f).writerows([headers] + rows)
    print(f"{name}: {len(rows)} rows")
con.commit()
con.close()
