# AutoTriage: Complaint Management System
![image alt](https://github.com/Kamal-Tenneti-Analyst/AutoTriage-Complaint-Management-System/blob/842762f1b3dd1a78ce1b5ae803170e568d871cad/WatsonX%20agent/Screenshot%202026-12-26%20153912.png)
> A rules engine sorts, a person decides.

## Problem
Large volumes of complaints need to reach the right team, with urgent ones handled first.

## How it works
1. `load_data.py` loads 40,000 complaints into SQL Server.
2. `sort_complaints.py` picks up new complaints, assigns urgency and team using keyword rules, and marks them Triaged.
3. `app.py` (Streamlit) lists open high-urgency complaints by team.
4. A reply is drafted by a watsonx Orchestrate agent (copied across by hand).
5. A person checks the reply, then approves and closes the complaint.

## Tools
- Python
- pandas
- pyodbc
- SQL Server
- Streamlit
- IBM watsonx Orchestrate (trial)

## Data
Consumer Complaint Database on Kaggle, sourced from the US Consumer Financial Protection Bureau. The data file is not included here.

## Setup
1. Install:
   ```bash
   pip install -r requirements.txt
   ```
2. Run `01_setup.sql` in SSMS.
3. In `load_data.py`, set the path to the downloaded CSV. Set `SERVER` in the Python files.
4. Run:
   ```bash
   python load_data.py
   python sort_complaints.py
   ```
5. Run `02_add_reply.sql`.
6. Run:
   ```bash
   streamlit run app.py
   ```

`03_urgency_report.sql` shows counts by urgency and team.

## Results
- 40,000 complaints loaded and sorted
- 3,034 marked High urgency
- One complaint taken through the full flow: drafted reply, review, close

## Limitations
- Keyword rules can be wrong; their accuracy has not been measured.
- The agent is not connected by API.
- Replies are saved but not sent.
- This is a prototype that runs on one computer.
