import sqlite3
import pandas as pd

db_connect = sqlite3.connect('reliable_rentals.db')
cursor = db_connect.cursor()

def print_table(table_name):

    # Select data
    query = "SELECT * FROM " + table_name
    cursor.execute(query)

    # Extract column names from cursor
    column_names = [row[0] for row in cursor.description]  

    # Fetch data and load into a pandas dataframe
    table_data = cursor.fetchall()
    df = pd.DataFrame(table_data, columns = column_names)

    # Examine dataframe
    print(table_name + " table:")
    print(df)

def print_query(title, query, params = ()):
    df = pd.read_sql_query(query,db_connect, params = params)
    print(title + ":")
    print(df)

# Turn on foreign key enforcement (SQLite has it off by default)
cursor.execute("PRAGMA foreign_keys = ON")

# Remove existing views and tables so the script can be re-run 
cursor.execute("DROP TABLE IF EXISTS HireAgreement")
cursor.execute("DROP TABLE IF EXISTS Vehicle")
cursor.execute("DROP TABLE IF EXISTS Staff")
cursor.execute("DROP TABLE IF EXISTS Client")
cursor.execute("DROP TABLE IF EXISTS Outlet")

# Question 1

print("Question 1")

# Outlet Table 

query = """
    CREATE TABLE Outlet (
        outletNo VARCHAR(4) NOT NULL
            CONSTRAINT ValidOutletNo
            CHECK (outletNo GLOB 'O[0-9]*'
            AND outletNo NOT GLOB 'O*[^0-9]*'
            AND length(outletNo) <= 4),
        street VARCHAR(50) NOT NULL,
        city VARCHAR(30) NOT NULL,
        postCode VARCHAR(10) NOT NULL,
        phoneNo VARCHAR(15) NOT NULL
            CONSTRAINT ValidPhoneNo
            CHECK (phoneNo NOT GLOB '*[^0-9 +-]*'),
        faxNo VARCHAR(15) NOT NULL
            CONSTRAINT ValidFaxNo
            CHECK (faxNo NOT GLOB '*[^0-9 +-]*'),
        PRIMARY KEY (outletNo),
        CONSTRAINT UniqueOutletPhone UNIQUE(phoneNo),
        CONSTRAINT UniqueOutletFax UNIQUE(faxNo)
    )
"""
# Execute query, the result is stored in cursor
cursor.execute(query)
print_table("Outlet")

# Staff Table 

query = """
    CREATE TABLE Staff (
        staffNo VARCHAR(5) NOT NULL
            CONSTRAINT ValidStaffNo
            CHECK (staffNo GLOB 'S[0-9]*'
            AND staffNo NOT GLOB 'S*[^0-9]*'
            AND length(staffNo) <= 5),
        fName VARCHAR(30) NOT NULL,
        lName VARCHAR(30) NOT NULL,
        street VARCHAR(50) NOT NULL,
        city VARCHAR(30) NOT NULL,
        postCode VARCHAR(10) NOT NULL,
        homePhoneNo VARCHAR(15) NOT NULL
            CONSTRAINT ValidHomePhoneNo
            CHECK (homePhoneNo NOT GLOB '*[^0-9 +-]*'),
        dateOfBirth DATE NOT NULL,
        sex CHAR(1) NOT NULL 
            CONSTRAINT ValidSex
            CHECK (sex IN ('M', 'F')),
        dateJoined DATE NOT NULL
            CONSTRAINT ValidDateJoined
            CHECK (dateJoined <= CURRENT_DATE),
        jobTitle VARCHAR(30) NOT NULL, 
        salary DECIMAL (9,2) NOT NULL
            CONSTRAINT ValidSalary
            CHECK (salary > 0 ),
        outletNo VARCHAR(4) NOT NULL,
        PRIMARY KEY (staffNo),
        FOREIGN KEY (outletNo) REFERENCES Outlet ON DELETE NO ACTION ON UPDATE CASCADE
    )
"""
# Execute query, the result is stored in cursor
cursor.execute(query)
print_table("Staff")

# Vehicle Table 

query = """
    CREATE TABLE Vehicle (
        regNumber VARCHAR(10) NOT NULL,
        model VARCHAR(30) NOT NULL,
        make VARCHAR(30) NOT NULL,
        engineSize DECIMAL (3,1) NOT NULL
            CONSTRAINT ValidEngineSize
            CHECK (engineSize > 0 ),
        capacity INTEGER NOT NULL
            CONSTRAINT ValidCapacity
            CHECK (capacity BETWEEN 1 AND 15),
        currentMileage INTEGER NOT NULL
            CONSTRAINT ValidCurrentMileage
            CHECK (currentMileage >= 0),
        dailyHireRate DECIMAL (9,2) NOT NULL
            CONSTRAINT ValidDailyHireRate
            CHECK (dailyHireRate > 0 ),
        outletNo VARCHAR(4) NOT NULL,
        PRIMARY KEY (regNumber),
        FOREIGN KEY (outletNo) REFERENCES Outlet ON DELETE NO ACTION ON UPDATE CASCADE
    )
"""
# Execute query, the result is stored in cursor
cursor.execute(query)
print_table("Vehicle")

# Client Table 

query = """
    CREATE TABLE Client (
        clientNo VARCHAR(5) NOT NULL
            CONSTRAINT ValidClientNo
            CHECK (clientNo GLOB 'C[0-9]*'
            AND clientNo NOT GLOB 'C*[^0-9]*'
            AND length(clientNo) <= 5), 
        fName VARCHAR(30) NOT NULL,
        lName VARCHAR(30) NOT NULL,
        street VARCHAR(50) NOT NULL,
        city VARCHAR(30) NOT NULL,
        postCode VARCHAR(10) NOT NULL,
        phoneNo VARCHAR(15) NOT NULL
            CONSTRAINT ValidClientPhoneNo
            CHECK (phoneNo NOT GLOB '*[^0-9 +-]*'),
        dateOfBirth DATE NOT NULL,
        driverLicenseNumber VARCHAR(20) NOT NULL,
        PRIMARY KEY (clientNo),
        CONSTRAINT UniqueLicense UNIQUE(driverLicenseNumber)
    )
"""
# Execute query, the result is stored in cursor
cursor.execute(query)
print_table("Client")

# Hire Agreement Table 

query = """
    CREATE TABLE HireAgreement (
        hireNo VARCHAR(6) NOT NULL
            CONSTRAINT ValidHireNo
            CHECK (hireNo GLOB 'H[0-9]*'
            AND hireNo NOT GLOB 'H*[^0-9]*'
            AND length(hireNo) <= 6),
        startDate DATE NOT NULL,
        endDate DATE NOT NULL,
        mileageBefore INTEGER NOT NULL
            CONSTRAINT ValidMileageBefore
            CHECK (mileageBefore >= 0),
        mileageAfter INTEGER
            CONSTRAINT ValidMileageAfter
            CHECK (mileageAfter >= 0),
        clientNo VARCHAR(5) NOT NULL,
        regNumber VARCHAR(10) NOT NULL,
        PRIMARY KEY (hireNo),
        CONSTRAINT ValidEndDate CHECK (endDate >= startDate),
        CONSTRAINT ValidMileage CHECK (mileageAfter >= mileageBefore),
        FOREIGN KEY (clientNo) REFERENCES Client ON DELETE NO ACTION ON UPDATE CASCADE,
        FOREIGN KEY (regNumber) REFERENCES Vehicle ON DELETE NO ACTION ON UPDATE CASCADE
    )
"""
# Execute query, the result is stored in cursor
cursor.execute(query)
print_table("HireAgreement")

# Commit any changes to the database
db_connect.commit()

# Close the connection
db_connect.close()
