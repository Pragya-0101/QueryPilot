import sqlite3, random, os
from datetime import date, timedelta

random.seed(7)
p = "placements.db"
if os.path.exists(p):
    os.remove(p)
c = sqlite3.connect(p)
c.executescript("""
PRAGMA foreign_keys = ON;
CREATE TABLE students(
  id INTEGER PRIMARY KEY, name TEXT, branch TEXT, cgpa REAL, grad_year INTEGER);
CREATE TABLE companies(
  id INTEGER PRIMARY KEY, name TEXT, sector TEXT, hq_city TEXT);
CREATE TABLE jobs(
  id INTEGER PRIMARY KEY, company_id INTEGER REFERENCES companies(id),
  role TEXT, ctc_lpa REAL, min_cgpa REAL);
CREATE TABLE applications(
  id INTEGER PRIMARY KEY, student_id INTEGER REFERENCES students(id),
  job_id INTEGER REFERENCES jobs(id), status TEXT, applied_on TEXT);
CREATE TABLE interviews(
  id INTEGER PRIMARY KEY, app_id INTEGER REFERENCES applications(id),
  round INTEGER, mode TEXT, passed INTEGER);
""")

fn = "Aarav Riya Kabir Ananya Vihaan Isha Rohan Meera Arjun Diya Kunal Sneha Yash Tara Dev Nisha Ishaan Pooja Karan Aditi".split()
ln = "Sharma Verma Thakur Iyer Reddy Khan Patel Nair Gupta Joshi Mehta Das Singh Rao Kulkarni".split()
br = ["CSE", "AI&ML", "ECE", "IT", "Mech", "Civil"]
st = [(i, f"{random.choice(fn)} {random.choice(ln)}", random.choice(br),
       round(random.uniform(6.0, 9.8), 2), 2027) for i in range(1, 201)]
c.executemany("INSERT INTO students VALUES(?,?,?,?,?)", st)

co = [("Infosys", "IT Services", "Bengaluru"), ("TCS", "IT Services", "Mumbai"),
      ("Zerodha", "Fintech", "Bengaluru"), ("Razorpay", "Fintech", "Bengaluru"),
      ("Futures First", "Quant Finance", "Gurugram"), ("Arrowhead", "AI Startup", "Remote"),
      ("EY", "Consulting", "Mumbai"), ("Deloitte", "Consulting", "Hyderabad"),
      ("Flipkart", "E-commerce", "Bengaluru"), ("Swiggy", "Consumer Tech", "Bengaluru"),
      ("Tata Motors", "Automotive", "Pune"), ("L&T", "Infrastructure", "Mumbai"),
      ("Wipro", "IT Services", "Bengaluru"), ("Paytm", "Fintech", "Noida"),
      ("Sarvam AI", "AI Startup", "Bengaluru")]
c.executemany("INSERT INTO companies VALUES(?,?,?,?)", [(i + 1, *x) for i, x in enumerate(co)])

roles = ["SDE", "Data Analyst", "ML Engineer", "Business Analyst", "Quant Intern", "Support Engineer"]
jb = [(i, random.randint(1, len(co)), random.choice(roles),
       round(random.uniform(3.5, 28), 1), random.choice([6.0, 6.5, 7.0, 7.5, 8.0]))
      for i in range(1, 41)]
c.executemany("INSERT INTO jobs VALUES(?,?,?,?,?)", jb)

sts = ["applied", "shortlisted", "rejected", "selected"]
w = [0.25, 0.25, 0.35, 0.15]
d0 = date(2026, 8, 1)
ap = []
for i in range(1, 801):
    ap.append((i, random.randint(1, 200), random.randint(1, 40),
               random.choices(sts, w)[0], str(d0 + timedelta(days=random.randint(0, 90)))))
c.executemany("INSERT INTO applications VALUES(?,?,?,?,?)", ap)

iv, k = [], 1
for a in ap:
    if a[3] in ("shortlisted", "rejected", "selected"):
        for r in range(1, random.randint(1, 3) + 1):
            ok = 1 if a[3] != "rejected" or r == 1 else 0
            iv.append((k, a[0], r, random.choice(["online", "onsite", "phone"]), ok))
            k += 1
c.executemany("INSERT INTO interviews VALUES(?,?,?,?,?)", iv)

c.commit()
for t in ["students", "companies", "jobs", "applications", "interviews"]:
    print(t, c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])
c.close()