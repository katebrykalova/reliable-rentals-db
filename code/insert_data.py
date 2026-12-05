"""
Reliable Rentals - Part 3, Question 2
Insert at least 5 tuples into each relation, then display every table.

Run this AFTER the schema script has created the tables:
    python insert_data.py                # uses reliable_rentals.db
    python insert_data.py my_file.db     # or another database file

The data was chosen so that it satisfies every constraint from Part 2, Q4
(keys, required data, domains and general constraints) and so that each of
the five user transactions from Part 2, Q3 returns meaningful results.
"""

import sqlite3
import sys

DB_FILE = sys.argv[1] if len(sys.argv) > 1 else "reliable_rentals.db"

# ---------------------------------------------------------------------------
# Data
# Parents come before children: Outlet and Client first, then Staff and
# Vehicle (which reference Outlet), then HireAgreement (which references
# Client and Vehicle). Otherwise the foreign key checks would reject rows.
# ---------------------------------------------------------------------------

# Outlet(outletNo, street, city, postCode, phoneNo, faxNo)
# O1 and O2 are both in Miami (used by Transaction 1).
outlets = [
    ("O1", "1200 Brickell Ave",       "Miami",           "33131", "+1 305-555-0101", "+1 305-555-0191"),
    ("O2", "8800 NW 36th St",         "Miami",           "33178", "+1 305-555-0102", "+1 305-555-0192"),
    ("O3", "450 E Las Olas Blvd",     "Fort Lauderdale", "33301", "+1 954-555-0103", "+1 954-555-0193"),
    ("O4", "9100 International Dr",   "Orlando",         "32819", "+1 407-555-0104", "+1 407-555-0194"),
    ("O5", "4100 W Kennedy Blvd",     "Tampa",           "33609", "+1 813-555-0105", "+1 813-555-0195"),
]

# Staff(staffNo, fName, lName, street, city, postCode, homePhoneNo,
#       dateOfBirth, sex, dateJoined, jobTitle, salary, outletNo)
# Every outlet has at least one staff member. O1 has three (Transaction 4).
staff = [
    ("S101", "Maria",   "Lopez",    "22 SW 8th St",          "Miami",           "33130", "+1 305-555-1101", "1982-04-15", "F", "2015-03-01", "Manager",      72000.00, "O1"),
    ("S102", "James",   "Carter",   "1450 Collins Ave",      "Miami Beach",     "33139", "+1 305-555-1102", "1995-09-02", "M", "2021-06-14", "Rental Agent", 41000.00, "O1"),
    ("S103", "Andre",   "Baptiste", "300 NE 2nd Ave",        "Miami",           "33132", "+1 305-555-1103", "1988-12-20", "M", "2018-01-08", "Mechanic",     48500.00, "O1"),
    ("S104", "Priya",   "Shah",     "7500 SW 104th St",      "Pinecrest",       "33156", "+1 305-555-1104", "1985-07-11", "F", "2016-09-19", "Manager",      70500.00, "O2"),
    ("S105", "Daniel",  "Kim",      "18 SE 3rd Ave",         "Fort Lauderdale", "33301", "+1 954-555-1105", "1979-02-27", "M", "2012-05-21", "Manager",      74000.00, "O3"),
    ("S106", "Sofia",   "Reyes",    "905 N Federal Hwy",     "Fort Lauderdale", "33304", "+1 954-555-1106", "1999-11-30", "F", "2023-02-06", "Rental Agent", 39500.00, "O3"),
    ("S107", "Ethan",   "Brooks",   "6200 Sand Lake Rd",     "Orlando",         "32819", "+1 407-555-1107", "1990-05-09", "M", "2019-10-01", "Manager",      68000.00, "O4"),
    ("S108", "Grace",   "Okafor",   "2100 W Swann Ave",      "Tampa",           "33606", "+1 813-555-1108", "1987-03-18", "F", "2017-04-24", "Manager",      69000.00, "O5"),
]

# Vehicle(regNumber, model, make, engineSize, capacity, currentMileage,
#         dailyHireRate, outletNo)
# Every outlet has at least one vehicle. MIA-4821 is at O1 (Transaction 4).
# O3 has four vehicles in different situations (Transaction 5).
# currentMileage equals the mileageAfter of the vehicle's last returned hire,
# or the mileageBefore of a hire that is still in progress.
vehicles = [
    ("MIA-4821", "Camry",    "Toyota",    2.5, 5, 22105, 54.99, "O1"),
    ("MIA-1033", "CR-V",     "Honda",     1.5, 5, 34480, 62.50, "O1"),
    ("MIA-2290", "Explorer", "Ford",      2.3, 7, 15615, 79.00, "O2"),
    ("FLL-3107", "Altima",   "Nissan",    2.5, 5, 40388, 49.99, "O3"),
    ("FLL-3220", "Malibu",   "Chevrolet", 1.5, 5, 27500, 47.50, "O3"),
    ("FLL-3345", "Sienna",   "Toyota",    2.5, 8, 12840, 89.00, "O3"),
    ("FLL-3468", "Soul",     "Kia",       2.0, 5,  8920, 42.00, "O3"),
    ("ORL-5512", "Elantra",  "Hyundai",   2.0, 5, 51342, 44.99, "O4"),
    ("TPA-7781", "Wrangler", "Jeep",      3.6, 4, 31215, 85.00, "O5"),
]

# Client(clientNo, fName, lName, street, city, postCode, phoneNo,
#        dateOfBirth, driverLicenseNumber)
# Every client is an adult and has at least one hire agreement.
clients = [
    ("C101", "Olivia",  "Martinez", "540 Ocean Dr",        "Miami Beach",     "33139", "+1 305-555-2101", "1990-06-12", "M635-120-90-512-0"),
    ("C102", "Noah",    "Williams", "77 Biscayne Blvd",    "Miami",           "33132", "+1 305-555-2102", "1984-01-25", "W452-310-84-025-0"),
    ("C103", "Ava",     "Johnson",  "3100 Coral Way",      "Miami",           "33145", "+1 305-555-2103", "1998-10-03", "J525-640-98-803-0"),
    ("C104", "Liam",    "Nguyen",   "1600 SE 17th St",     "Fort Lauderdale", "33316", "+1 954-555-2104", "1993-03-14", "N250-720-93-074-0"),
    ("C105", "Emma",    "Davis",    "220 Hollywood Blvd",  "Hollywood",       "33019", "+1 954-555-2105", "1987-08-29", "D120-480-87-829-0"),
    ("C106", "Lucas",   "Silva",    "8000 Universal Blvd", "Orlando",         "32819", "+1 407-555-2106", "2001-12-07", "S410-210-01-447-0"),
]

# HireAgreement(hireNo, startDate, endDate, mileageBefore, mileageAfter,
#               clientNo, regNumber)
# mileageAfter is NULL (None) for hires that are still in progress.
# C101 has three agreements (Transaction 2). H5001 is a returned hire
# (Transaction 3). H5006 and H5007 cover 20 December 2026 at O3
# (Transaction 5). No vehicle has two overlapping agreements.
hire_agreements = [
    ("H5001", "2026-09-01", "2026-09-05", 21300, 21742, "C101", "MIA-4821"),
    ("H5002", "2026-10-02", "2026-10-06", 34050, 34480, "C101", "MIA-1033"),
    ("H5003", "2026-11-03", "2026-11-08", 15200, 15615, "C102", "MIA-2290"),
    ("H5004", "2026-10-10", "2026-10-14", 21742, 22105, "C103", "MIA-4821"),
    ("H5005", "2026-11-20", "2026-11-23", 40110, 40388, "C101", "FLL-3107"),
    ("H5006", "2026-12-01", "2026-12-22", 27500, None,  "C104", "FLL-3220"),
    ("H5007", "2026-12-03", "2026-12-28", 12840, None,  "C105", "FLL-3345"),
    ("H5008", "2026-11-15", "2026-11-18", 51000, 51342, "C106", "ORL-5512"),
    ("H5009", "2026-08-12", "2026-08-19", 30600, 31215, "C102", "TPA-7781"),
]

# ---------------------------------------------------------------------------
# Embedded SQL: parameterized INSERT statements (the ? marks are filled in
# by sqlite3 from each tuple, so values are never pasted into the SQL text).
# ---------------------------------------------------------------------------

INSERTS = [
    ("Outlet", outlets,
     "INSERT INTO Outlet (outletNo, street, city, postCode, phoneNo, faxNo) "
     "VALUES (?, ?, ?, ?, ?, ?)"),
    ("Client", clients,
     "INSERT INTO Client (clientNo, fName, lName, street, city, postCode, phoneNo, "
     "dateOfBirth, driverLicenseNumber) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"),
    ("Staff", staff,
     "INSERT INTO Staff (staffNo, fName, lName, street, city, postCode, homePhoneNo, "
     "dateOfBirth, sex, dateJoined, jobTitle, salary, outletNo) "
     "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"),
    ("Vehicle", vehicles,
     "INSERT INTO Vehicle (regNumber, model, make, engineSize, capacity, currentMileage, "
     "dailyHireRate, outletNo) VALUES (?, ?, ?, ?, ?, ?, ?, ?)"),
    ("HireAgreement", hire_agreements,
     "INSERT INTO HireAgreement (hireNo, startDate, endDate, mileageBefore, mileageAfter, "
     "clientNo, regNumber) VALUES (?, ?, ?, ?, ?, ?, ?)"),
]

# The order tables are displayed in for the report screenshots.
TABLES = ["Outlet", "Staff", "Vehicle", "Client", "HireAgreement"]

# SQLite drops trailing zeros (79.00 is stored as 79), so these columns are
# formatted for display to match their Part 2 domains.
DISPLAY_FORMAT = {"salary": "{:.2f}", "dailyHireRate": "{:.2f}", "engineSize": "{:.1f}"}


def insert_data(conn):
    """Insert every tuple. If any row breaks a constraint, nothing is saved."""
    cur = conn.cursor()
    try:
        for table, rows, sql in INSERTS:
            cur.executemany(sql, rows)
            print(f"Inserted {len(rows)} rows into {table}")
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        print(f"Insert failed, no rows were saved: {e}")
        print("If the data was already inserted, delete the database file, "
              "run the schema script again, then run this script.")
        sys.exit(1)


def show_table(conn, table):
    """Print every row of one table with its column names (for screenshots)."""
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM {table}")
    columns = [d[0] for d in cur.description]
    rows = cur.fetchall()

    # Work out how wide each column needs to be so the output lines up.
    def fmt(col, v):
        if v is None:
            return "NULL"
        if col in DISPLAY_FORMAT:
            return DISPLAY_FORMAT[col].format(v)
        return str(v)

    cells = [[fmt(c, v) for c, v in zip(columns, row)] for row in rows]
    widths = [max([len(c)] + [len(r[i]) for r in cells]) for i, c in enumerate(columns)]

    print(f"\n{table} ({len(rows)} rows)")
    print("  ".join(c.ljust(w) for c, w in zip(columns, widths)))
    print("  ".join("-" * w for w in widths))
    for r in cells:
        print("  ".join(v.ljust(w) for v, w in zip(r, widths)))


def show_all_tables(conn):
    for table in TABLES:
        show_table(conn, table)


if __name__ == "__main__":
    conn = sqlite3.connect(DB_FILE)
    # SQLite only enforces foreign keys when this is switched on,
    # and it has to be switched on for every new connection.
    conn.execute("PRAGMA foreign_keys = ON")
    insert_data(conn)
    show_all_tables(conn)
    conn.close()
