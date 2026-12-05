# Reliable Rentals – Part 3, Question 2: Sample Data

## 2. Create at least 5 tuples for each relation

The database was populated with 37 tuples, with at least 5 in every relation, using embedded SQL in Python (the `sqlite3` module). The code is in `code/insert_data.py` and runs after the schema script `code/Reliable-Rentals.py`.

**Approach**

1. The script connects to `reliable_rentals.db` and runs `PRAGMA foreign_keys = ON`. SQLite does not check foreign keys unless this is switched on for each connection.
2. The data for each relation is stored in Python as a list of tuples.
3. Each relation is filled with one parameterized `INSERT` statement run through `executemany`. The `?` placeholders are filled in by `sqlite3` from each tuple, so values are never pasted into the SQL text.
4. Parent relations are filled before child relations: Outlet and Client first, then Staff and Vehicle (which reference Outlet), then HireAgreement (which references Client and Vehicle). A child row can only be inserted once its parent row exists.
5. All inserts run in one transaction. If any row breaks a constraint, the transaction is rolled back and no rows are saved.
6. After inserting, the script runs `SELECT * FROM <relation>` on each of the five relations and prints the results. These are the queries used to show the table contents in the screenshots below.

Example of one embedded statement:

```python
cur.executemany(
    "INSERT INTO Vehicle (regNumber, model, make, engineSize, capacity, "
    "currentMileage, dailyHireRate, outletNo) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
    vehicles)
```

### Data inserted

| Relation | Tuples | What the data covers |
| --- | --- | --- |
| Outlet | 5 | O1–O5 in Miami (two outlets), Fort Lauderdale, Orlando and Tampa, each with a unique phone and fax number |
| Staff | 8 | S101–S108: managers, rental agents and a mechanic; every outlet has at least one staff member, and O1 has three |
| Vehicle | 9 | Nine vehicles from eight makes; every outlet has at least one vehicle, and O3 has four |
| Client | 6 | C101–C106, all adults with unique driving license numbers; every client has at least one hire agreement |
| HireAgreement | 9 | H5001–H5009: seven completed hires and two still in progress (mileageAfter is NULL) |
| **Total** | **37** | |

### Compliance with the integrity constraints

Every tuple satisfies the integrity constraints defined in Part 2, Question 4. The data was loaded into the schema from Question 1 with foreign keys enforced, and the database's own foreign-key check (`PRAGMA foreign_key_check`) reported no violations.

| Constraint (Part 2, Q4) | How the data satisfies it |
| --- | --- |
| Primary keys | All key values are unique and not null (O1–O5, S101–S108, nine registration numbers, C101–C106, H5001–H5009) |
| Referential integrity | Every outletNo in Staff and Vehicle, every clientNo and every regNumber in HireAgreement matches an existing parent row |
| Alternate keys | Outlet phone and fax numbers and client driving license numbers are all unique |
| Required data | Every required attribute has a value; only mileageAfter is NULL, for the two hires still in progress |
| Domains | IDs follow the O/S/C/H plus digits formats; phone numbers use digits, spaces, hyphens and a leading +; sex is M or F; salary and daily hire rate are positive with two decimals; capacity is 4–8 seats; mileages are whole numbers of 0 or more |
| Hire period | Every endDate is on or after its startDate |
| Mileage | Every recorded mileageAfter is greater than or equal to mileageBefore |
| No double booking | The only vehicle hired twice (MIA-4821) has non-overlapping periods: 1–5 Sep and 10–14 Oct 2026 |
| Mileage consistency | Each hire's mileageBefore equals the vehicle's mileage at that point: MIA-4821's second hire starts at 21,742, where the first ended. Each vehicle's currentMileage equals its last mileageAfter, or the mileageBefore of a hire still in progress |
| Client and staff age | Every client is at least 18 on the startDate of each hire, and every staff member was at least 18 on their dateJoined |
| Minimum participation | Every outlet has at least one staff member and one vehicle, and every client has at least one hire agreement |

### Support for the five user transactions

The data was chosen so that each of the five transactions from Part 2, Question 3 returns a meaningful result when implemented in Question 3.

| Transaction | Data that supports it | Expected result |
| --- | --- | --- |
| T1: Vehicles at outlets in Miami | Two outlets (O1, O2) are in Miami | MIA-4821, MIA-1033, MIA-2290 |
| T2: Hire history of client C101 | C101 signed three agreements for vehicles at two outlets | H5001, H5002, H5005, in order of startDate |
| T3: Complete hire agreement H5001 | H5001 is a completed hire with both mileage readings | Client Olivia Martinez, Toyota Camry MIA-4821, 442 miles driven |
| T4: Staff at the outlet of vehicle MIA-4821 | MIA-4821 is at O1, which has three staff members | S101, S102, S103 and O1's phone number |
| T5: Vehicles at O3 available on 20 December 2026 | O3 has four vehicles: two on hire over that date (H5006, H5007), one whose hire ended in November, and one never hired | FLL-3107, FLL-3468 |

T5 includes both a returned vehicle and a never-hired vehicle, so the query must check the hire dates and must also include vehicles with no hire agreements.

### Database contents

The screenshots below show the output of `SELECT * FROM <relation>` for each relation after running `python3 code/Reliable-Rentals.py` and then `python3 code/insert_data.py` from the repository root.

**Figure 2.1: Outlet (5 tuples)**

![Outlet table](../../output/screenshots/Outlet.png)

**Figure 2.2: Staff (8 tuples)**

![Staff table](../../output/screenshots/Staff.png)

**Figure 2.3: Vehicle (9 tuples)**

![Vehicle table](../../output/screenshots/Vehicle.png)

**Figure 2.4: Client (6 tuples)**

![Client table](../../output/screenshots/Client.png)

**Figure 2.5: HireAgreement (9 tuples)**

![HireAgreement table](../../output/screenshots/HireAgreement.png)

### Assumptions

1. All names, addresses, phone numbers and driving license numbers are fictional sample values.
2. The data reflects the state of the business on 5 December 2026. Hires H5006 and H5007 started before that date and end after it, so they are still in progress and have no mileageAfter yet.
3. Dates are stored as text in YYYY-MM-DD format, so SQLite compares them correctly in date order.
4. SQLite stores a value such as 79.00 as 79. The display code formats salary and dailyHireRate with two decimals and engineSize with one decimal, to match the domains from Part 2.
5. The script assumes an empty database. Running it a second time is rejected by the primary key and unique constraints and saves nothing; to reload the data, delete `reliable_rentals.db` and run both scripts again.
