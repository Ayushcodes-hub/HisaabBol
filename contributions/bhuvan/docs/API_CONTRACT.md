

\# HisaabBol API Contract



Status: DRAFT — Pending Ayush's confirmation



\## 1. Project Information



Project: HisaabBol

Backend: Python + FastAPI

Frontend: React + TypeScript

Database: PostgreSQL

Validation: Pydantic



\## 2. Supporting API Endpoints



\### Reports

\- GET /api/reports/daily

\- GET /api/reports/summary

\- GET /api/reports/trends



\### Transactions

\- GET /api/transactions/search

\- GET /api/transactions/export



\### Customer Statements

\- GET /api/customers/{customer\_id}/statement



\### Payment Reminders

\- GET /api/reminders

\- POST /api/reminders/prepare



\## 3. Integration Requirements



\- Use Ayush's existing database models.

\- Use the core accounting services.

\- Never independently calculate authoritative balances.

\- Follow the agreed authentication mechanism.

\- Use consistent API response formats.

\- Validate request parameters.

\- Handle errors appropriately.



\## 4. Pending Decisions



\- Customer model: Awaiting confirmation.

\- Transaction model: Awaiting confirmation.

\- Database structure: Awaiting confirmation.

\- Authentication: Awaiting confirmation.

\- Existing core endpoints: Awaiting confirmation.

\- Accounting service interfaces: Awaiting confirmation.



\## 5. Integration Owner



Core application: Ayush

Supporting APIs and QA: Bhuvan



