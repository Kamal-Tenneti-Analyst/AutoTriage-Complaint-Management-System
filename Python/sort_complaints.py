import pyodbc

SERVER = "localhost"   # use the same value as in load_data.py

HIGH = ["fraud", "identity theft", "unauthorized", "stolen", "scam", "foreclosure"]
MEDIUM = ["late fee", "charged", "refund", "payment", "dispute"]

# The first word found in the product name decides the team
TEAMS = [("mortgage", "Home Loans"), ("debt collection", "Collections"),
         ("credit report", "Credit Reporting"), ("card", "Cards"),
         ("account", "Banking"), ("loan", "Loans"), ("money", "Payments")]

def get_urgency(text):
    text = text.lower()
    if any(word in text for word in HIGH):
        return "High"
    if any(word in text for word in MEDIUM):
        return "Medium"
    return "Low"

def get_team(product):
    product = product.lower()
    for word, team in TEAMS:
        if word in product:
            return team
    return "General Support"

driver = [d for d in pyodbc.drivers() if "SQL Server" in d][-1]
conn = pyodbc.connect(f"DRIVER={{{driver}}};SERVER={SERVER};DATABASE=AutoTriage;"
                      "Trusted_Connection=yes;TrustServerCertificate=yes")
cursor = conn.cursor()
total = 0

while True:
    # 1. Pick up the next new complaints
    cursor.execute("SELECT TOP (1000) ComplaintID, Product, ComplaintText "
                   "FROM Complaints WHERE Status = 'New' ORDER BY ComplaintID")
    batch = cursor.fetchall()
    if not batch:
        break

    # 2. Decide urgency and team
    results = [(r.ComplaintID, get_urgency(r.ComplaintText), get_team(r.Product))
               for r in batch]

    # 3. Save the results and update the status together
    try:
        cursor.executemany("INSERT INTO TriageResults (ComplaintID, Urgency, Team, SortedBy) "
                           "VALUES (?, ?, ?, 'Rules')", results)
        cursor.executemany("UPDATE Complaints SET Status = 'Triaged' WHERE ComplaintID = ?",
                           [(r[0],) for r in results])
        conn.commit()
    except pyodbc.Error:
        conn.rollback()   # undo this batch if anything fails
        raise

    total += len(results)
    print("Sorted", total)

conn.close()
print("Done. Complaints sorted:", total)