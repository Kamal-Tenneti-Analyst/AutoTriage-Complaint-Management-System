from pathlib import Path
import pandas as pd
import pyodbc

SERVER = "localhost"      # change to the server name shown in SSMS
ROWS = 40000

COLUMNS = ["Complaint ID", "Date received", "Product", "Issue",
           "Consumer complaint narrative", "Company", "State"]

# 1. Read the big file in pieces and keep rows that have complaint text
file = Path(r"D:\SDE projects\AutoTriage\archive\rows.csv")
pieces = []
for chunk in pd.read_csv(file, usecols=COLUMNS, chunksize=100000):
    chunk = chunk.dropna(subset=["Complaint ID", "Date received", "Product",
                                 "Consumer complaint narrative"])
    pieces.append(chunk.sample(frac=0.2, random_state=1))
data = pd.concat(pieces)
data = data.drop_duplicates("Complaint ID")
data = data.sample(n=min(ROWS, len(data)), random_state=1)

# 2. Prepare the values for SQL Server
data["Date received"] = pd.to_datetime(data["Date received"]).dt.date
data = data[COLUMNS].astype(object)
data = data.where(data.notna(), None)
rows = [(int(r[0]),) + tuple(r[1:]) for r in data.itertuples(index=False, name=None)]
print("Rows ready:", len(rows))

# 3. Insert into SQL Server
driver = [d for d in pyodbc.drivers() if "SQL Server" in d][-1]
conn = pyodbc.connect(f"DRIVER={{{driver}}};SERVER={SERVER};DATABASE=AutoTriage;"
                      "Trusted_Connection=yes;TrustServerCertificate=yes")
cursor = conn.cursor()
sql = """INSERT INTO Complaints (ComplaintID, DateReceived, Product, Issue,
         ComplaintText, Company, State) VALUES (?, ?, ?, ?, ?, ?, ?)"""
for start in range(0, len(rows), 1000):
    cursor.executemany(sql, rows[start:start + 1000])
    conn.commit()
    print("Inserted", min(start + 1000, len(rows)))
conn.close()