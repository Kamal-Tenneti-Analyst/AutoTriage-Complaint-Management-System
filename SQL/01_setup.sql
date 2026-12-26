-- AutoTriage: tables for real consumer complaint data
IF DB_ID('AutoTriage') IS NULL CREATE DATABASE AutoTriage;
GO
USE AutoTriage;
GO

CREATE TABLE Complaints (
    ComplaintID   BIGINT        NOT NULL PRIMARY KEY,
    DateReceived  DATE          NOT NULL,
    Product       NVARCHAR(150) NOT NULL,
    Issue         NVARCHAR(200) NULL,
    ComplaintText NVARCHAR(MAX) NOT NULL,
    Company       NVARCHAR(200) NULL,
    State         NVARCHAR(50)  NULL,
    Status        VARCHAR(10)   NOT NULL DEFAULT 'New'
);
CREATE TABLE TriageResults (
    ComplaintID BIGINT        NOT NULL PRIMARY KEY REFERENCES Complaints(ComplaintID),
    Urgency     VARCHAR(10)   NOT NULL,
    Team        NVARCHAR(100) NOT NULL,
    Summary     NVARCHAR(600) NULL,
    SortedBy    VARCHAR(10)   NOT NULL,   -- 'Rules' or 'Agent'
    TriagedAt   DATETIME2     NOT NULL DEFAULT SYSDATETIME()
);
