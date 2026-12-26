import pyodbc
import streamlit as st

SERVER = "localhost"   # use the same value as in load_data.py

def connect():
    driver = [d for d in pyodbc.drivers() if "SQL Server" in d][-1]
    return pyodbc.connect(f"DRIVER={{{driver}}};SERVER={SERVER};DATABASE=AutoTriage;"
                          "Trusted_Connection=yes;TrustServerCertificate=yes")

def query(sql, *values):
    conn = connect()
    rows = conn.cursor().execute(sql, *values).fetchall()
    conn.close()
    return rows

def close_complaint(complaint_id, reply):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("UPDATE TriageResults SET ApprovedReply = ? WHERE ComplaintID = ?",
                   reply, complaint_id)
    cursor.execute("UPDATE Complaints SET Status = 'Closed' WHERE ComplaintID = ?",
                   complaint_id)
    conn.commit()
    conn.close()

st.title("AutoTriage")

# 1. Counts by status
for row in query("SELECT Status, COUNT(*) AS Total FROM Complaints GROUP BY Status"):
    st.write(f"**{row.Status}:** {row.Total}")

# 2. Choose a team
teams = [r.Team for r in query("SELECT DISTINCT Team FROM TriageResults ORDER BY Team")]
team = st.selectbox("Team", teams)

# 3. Open high-urgency complaints for that team
cases = query("""SELECT TOP (50) c.ComplaintID, c.Product, c.ComplaintText
                 FROM Complaints AS c
                 JOIN TriageResults AS t ON t.ComplaintID = c.ComplaintID
                 WHERE t.Team = ? AND t.Urgency = 'High' AND c.Status = 'Triaged'
                 ORDER BY c.DateReceived""", team)
if not cases:
    st.info("No open high-urgency complaints for this team.")
    st.stop()

by_id = {r.ComplaintID: r for r in cases}
complaint_id = st.selectbox("Complaint ID", list(by_id))
case = by_id[complaint_id]

st.write(f"**Product:** {case.Product}")
st.write("**Complaint** (copy this into your agent)")
st.code(case.ComplaintText, language=None, wrap_lines=True)

# 4. A person checks the reply before closing
reply = st.text_area("Suggested reply (paste, check and edit)", key=f"reply_{complaint_id}")
if st.button("Approve and close"):
    if not reply.strip():
        st.warning("Add a reply first.")
    else:
        close_complaint(complaint_id, reply.strip())
        st.rerun()