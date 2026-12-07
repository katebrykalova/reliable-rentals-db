import sqlite3
import sys

DB_FILE = sys.argv[1] if len(sys.argv) > 1 else "reliable_rentals.db"

Q1_TITLE = "Transaction 1: Vehicles kept at outlets in Miami"
Q1_SQL = """
    SELECT v.regNumber, v.make, v.model, v.dailyHireRate
    FROM Outlet o
    JOIN Vehicle v ON v.outletNo = o.outletNo
    WHERE o.city = ?
"""
Q1_PARAMS = ("Miami",)

Q2_TITLE = "Transaction 2: Hire agreements signed by client C101"
Q2_SQL = """
    SELECT h.hireNo, h.startDate, h.endDate, v.regNumber, v.make, v.model
    FROM Client c
    JOIN HireAgreement h ON h.clientNo = c.clientNo
    JOIN Vehicle v       ON v.regNumber = h.regNumber
    WHERE c.clientNo = ?
    ORDER BY h.startDate
"""
Q2_PARAMS = ("C101",)

Q3_TITLE = "Transaction 3: Complete hire agreement H5001"
Q3_SQL = """
    SELECT c.clientNo, c.fName, c.lName,
           c.street, c.city, c.postCode, c.phoneNo,
           v.regNumber, v.model, v.make,
           h.startDate, h.endDate,
           h.mileageBefore, h.mileageAfter,
           h.mileageAfter - h.mileageBefore AS totalMiles
    FROM HireAgreement h
    JOIN Client c  ON c.clientNo  = h.clientNo
    JOIN Vehicle v ON v.regNumber = h.regNumber
    WHERE h.hireNo = ?
"""
Q3_PARAMS = ("H5001",)

Q4_TITLE = "Transaction 4: Staff at the outlet where vehicle MIA-4821 is kept"
Q4_SQL = """
    SELECT s.fName, s.lName, s.jobTitle, s.homePhoneNo,
           o.phoneNo AS outletPhoneNo
    FROM Vehicle v
    JOIN Outlet o ON o.outletNo = v.outletNo
    JOIN Staff s  ON s.outletNo = o.outletNo
    WHERE v.regNumber = ?
"""
Q4_PARAMS = ("MIA-4821",)

Q5_TITLE = "Transaction 5: Vehicles at outlet O3 available on 2026-12-20"
Q5_SQL = """
    SELECT v.regNumber, v.make, v.model, v.capacity, v.dailyHireRate
    FROM Vehicle v
    WHERE v.outletNo = ?
      AND NOT EXISTS (
          SELECT 1
          FROM HireAgreement h
          WHERE h.regNumber = v.regNumber
            AND h.startDate <= ?
            AND h.endDate   >= ?
      )
"""
Q5_PARAMS = ("O3", "2026-12-20", "2026-12-20")

QUERIES = [
    (Q1_TITLE, Q1_SQL, Q1_PARAMS),
    (Q2_TITLE, Q2_SQL, Q2_PARAMS),
    (Q3_TITLE, Q3_SQL, Q3_PARAMS),
    (Q4_TITLE, Q4_SQL, Q4_PARAMS),
    (Q5_TITLE, Q5_SQL, Q5_PARAMS),
]

DISPLAY_FORMAT = {"salary": "{:.2f}", "dailyHireRate": "{:.2f}", "engineSize": "{:.1f}"}

def run_query(conn, title, sql, params):
    """Run one parameterized query and print the result as a table."""
    cur = conn.cursor()
    cur.execute(sql, params)
    columns = [d[0] for d in cur.description]
    rows = cur.fetchall()

    def fmt(col, v):
        if v is None:
            return "NULL"
        if col in DISPLAY_FORMAT:
            return DISPLAY_FORMAT[col].format(v)
        return str(v)

    cells = [[fmt(c, v) for c, v in zip(columns, row)] for row in rows]
    widths = [max([len(c)] + [len(r[i]) for r in cells]) for i, c in enumerate(columns)]

    print(f"\n{title}")
    print(f"({len(rows)} rows)")
    print("  ".join(c.ljust(w) for c, w in zip(columns, widths)))
    print("  ".join("-" * w for w in widths))
    for r in cells:
        print("  ".join(v.ljust(w) for v, w in zip(r, widths)))

if __name__ == "__main__":
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA foreign_keys = ON")
    for title, sql, params in QUERIES:
        run_query(conn, title, sql, params)
    conn.close()