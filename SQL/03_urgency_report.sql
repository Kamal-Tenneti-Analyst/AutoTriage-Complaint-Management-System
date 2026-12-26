USE AutoTriage;
SELECT Urgency, Team, COUNT(*) AS Total
FROM TriageResults
GROUP BY Urgency, Team
ORDER BY Urgency, Total DESC;