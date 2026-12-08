# Reliable Rentals Database, CSC 423 group project

Database design and implementation for the **Reliable Rentals** case study:
a vehicle rental company with several outlets. Each outlet employs staff and
holds a fleet of vehicles, and clients hire vehicles through hire agreements.

## Project parts

| Part | Topic | What it covers |
|---|---|---|
| 1 | Conceptual design | Entities, relationships, multiplicities, attributes, keys, conceptual ER diagram |
| 2 | Logical design | Relations and foreign keys, normalization to 3NF, validation against 5 user transactions, integrity constraints, logical ER diagram |
| 3 | Implementation | Python + SQLite with embedded SQL: schema, sample data, the 5 queries |

## Relations

- **Outlet** (outletNo, street, city, postCode, phoneNo, faxNo)
- **Staff** (staffNo, fName, lName, street, city, postCode, homePhoneNo, dateOfBirth, sex, dateJoined, jobTitle, salary, outletNo)
- **Vehicle** (regNumber, model, make, engineSize, capacity, currentMileage, dailyHireRate, outletNo)
- **Client** (clientNo, fName, lName, street, city, postCode, phoneNo, dateOfBirth, driverLicenseNumber)
- **HireAgreement** (hireNo, startDate, endDate, mileageBefore, mileageAfter, clientNo, regNumber)

## Repository structure

```
reliable-rentals-db/
├── README.md
├── .gitignore
├── code/
│   ├── Reliable-Rentals.py         # Part 3 Q1: creates the schema
│   ├── insert_data.py              # Part 3 Q2: inserts sample data, prints every table
│   └── queries.py                  # Part 3 Q3: the 5 user-transaction queries
├── docs/
│   ├── Part1_Conceptual_Design.pdf
│   ├── Part2_Logical_Design.pdf
│   └── Part3_Implementation.pdf
└── output/
    ├── part3_q1_schema_output.txt  # output of Reliable-Rentals.py
    ├── part3_q2_insert_output.txt  # output of insert_data.py
    └── part3_q3_queries_output.txt # output of queries.py
```

## How to run

From the repo root, in this order:

```bash
rm -f reliable_rentals.db                 # start from an empty database
python3 code/Reliable-Rentals.py          # creates the schema
python3 code/insert_data.py               # inserts 37 sample tuples and prints every table
python3 code/queries.py                   # runs the 5 queries from Part 2, Q3
```

All scripts use `reliable_rentals.db` in the folder you run them from, so run
them all from the repo root. The database file is not committed (see `.gitignore`).

## Requirements

- Python 3 (`sqlite3` is built in)
- pandas, used by `code/Reliable-Rentals.py` to print the tables: `pip install pandas`

## Team

| Name | Contribution |
|---|---|
| Kate Brykalova | Part 3 Q1: schema |
| Amey Malhotra | Part 3 Q2: sample data |
| Fakhir Ahmed Aslam | Part 3 Q3: queries |

## Documentation

The full documentation (the reports for each part) is in [`docs/`](docs/).
The Part 3 report is in `docs/Part3_Implementation.pdf`.