# HisaabBol — Your Voice-First Digital Khata

<p align="center">
  <strong>Hisab rakho. Business badhao.</strong>
  <br />
  A smarter way for small businesses to manage customers, credit, repayments and everyday business records — simply by speaking.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black" alt="React" />
  <img src="https://img.shields.io/badge/TypeScript-7-3178C6?logo=typescript&logoColor=white" alt="TypeScript" />
  <img src="https://img.shields.io/badge/FastAPI-Python-009688?logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Supabase-Authentication-3FCF8E?logo=supabase&logoColor=white" alt="Supabase" />
  <img src="https://img.shields.io/badge/Deployment-Vercel%20%7C%20Render-black" alt="Deployment" />
</p>

<p align="center">
  <a href="https://hisaabbol.vercel.app">Live Application</a> •
  <a href="https://hisaabbol-api-3jna.onrender.com">Backend API</a> •
  <a href="https://hisaabbol-api-3jna.onrender.com/docs">API Documentation</a>
</p>

---

## Overview

**HisaabBol** is a voice-first digital bookkeeping and business management platform designed to simplify everyday financial record-keeping for Indian small businesses, shopkeepers and local merchants.

Traditional bookkeeping often depends on handwritten notebooks, manual calculations and remembering who owes what. HisaabBol brings these activities into one digital workspace.

Instead of navigating complicated forms to record every transaction, users can communicate naturally with the application. The voice assistant interprets business commands, identifies customers, extracts monetary values and prepares transactions for confirmation.

From managing customer records to tracking outstanding credit and repayments, HisaabBol aims to make digital bookkeeping accessible, intuitive and efficient.

**Aap bolo. HisaabBol sambhalega.**

## The Problem

Millions of small businesses rely on informal bookkeeping methods to manage customer credit and repayments.

Common challenges include:

- Maintaining handwritten khata books.
- Forgetting outstanding customer balances.
- Manually calculating credit and repayment totals.
- Spending time searching through old transaction records.
- Managing customer information across multiple notebooks.
- Difficulty adopting complicated accounting software.
- Language and usability barriers in traditional digital tools.

## Our Solution

HisaabBol combines conversational interaction, digital bookkeeping, customer management and automated financial calculations in one application.

| Challenge | HisaabBol approach |
|---|---|
| Manual bookkeeping | Centralized digital khata |
| Time-consuming transaction entry | Voice-assisted transaction interpretation |
| Forgotten customer balances | Customer-wise outstanding balance tracking |
| Scattered customer records | Organized customer management |
| Manual financial summaries | Automated dashboard calculations |
| Complicated user experience | Simple, intuitive interface |
| Unauthorized access | Supabase authentication |

---

## Key Features

### 1. Voice-First Business Assistant

Interact with your digital khata using voice commands or typed instructions.

The application uses browser speech recognition to capture spoken commands and sends the resulting text to the backend for interpretation.

The assistant can interpret supported requests involving:

- Customer identification.
- Credit transactions.
- Repayment transactions.
- Monetary amounts.
- Customer balance enquiries.
- Missing information and clarification.

**Example commands:**

```text
"Add 500 rupees credit for Rahul"

"Rahul paid 200 rupees"

"What is Rahul's balance?"
```

The backend interprets the command and returns a structured response. Transactions requiring confirmation are presented for user approval before being saved.

### 2. Smart Digital Khata

Maintain digital records of customer credit and repayments.

- Record credit transactions.
- Record customer repayments.
- Track outstanding balances.
- Maintain transaction descriptions.
- View transaction history.
- Associate every transaction with its customer.

### 3. Customer Management

Manage customer information in one organized workspace.

- Add customers.
- Store customer names and phone numbers.
- Search customers by name or phone number.
- View individual customer details.
- Access customer-specific transaction history.
- Prevent duplicate normalized customer names.

### 4. Financial Dashboard

Get an overview of business activity through a centralized dashboard.

The application tracks key business indicators, including:

- Total customers.
- Outstanding balance.
- Total credit.
- Total repayments.
- Today's credit.
- Today's repayments.

### 5. Authentication and Account Management

HisaabBol uses Supabase Authentication to support:

- Email and password registration.
- User login.
- Session management.
- Logout.
- Email verification workflows supported by Supabase.

Authenticated requests are verified by the backend using the user's Supabase access token.

### 6. Responsive Application Experience

The frontend is built with React and designed around a straightforward business-management workflow.

It includes:

- Dashboard navigation.
- Customer management.
- Voice assistant interface.
- Transaction summaries.
- Customer details.
- Loading and error states.
- Icon-based interactions.

---

## Technology Stack

HisaabBol brings together modern frontend engineering, backend API development, relational database management, authentication and AI-assisted interaction.

### Frontend

| Technology | Purpose |
|---|---|
| React 19 | Component-based user interface |
| TypeScript | Type safety and maintainable frontend code |
| Vite 8 | Development server and production build tooling |
| React Router | Frontend routing dependency |
| Axios | HTTP communication with the backend |
| Supabase JavaScript SDK | Authentication and session management |
| Tailwind CSS 4 | Styling framework available in the frontend toolchain |
| Lucide React | Consistent interface icons |
| Recharts | Data visualization library |
| Browser Web Speech API | Speech recognition |
| Web Speech Synthesis API | Spoken responses |

### Backend

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| FastAPI | REST API framework |
| Uvicorn | ASGI application server |
| SQLAlchemy | Database connectivity and SQL execution |
| Pydantic | Request validation and data models |
| Psycopg 3 | PostgreSQL database driver |
| HTTPX | Asynchronous HTTP requests |
| Groq SDK | AI integration dependency |
| Python-dotenv | Environment configuration |
| Python Multipart | Multipart request support |

### Database and Authentication

| Technology | Purpose |
|---|---|
| PostgreSQL | Relational database |
| Supabase | Managed backend platform |
| Supabase Auth | User authentication |
| Supabase PostgreSQL | Persistent business records |
| SQLAlchemy | Backend database access |

### AI and Voice Technologies

| Technology | Purpose |
|---|---|
| Groq | AI integration for language-processing workflows |
| Browser Speech Recognition | Converts spoken commands into text |
| Speech Synthesis | Converts assistant responses into spoken output |
| Python text processing | Normalizes customer names, phrases and monetary values |
| Pydantic | Validates structured assistant inputs |

### Deployment and Developer Tools

| Technology | Purpose |
|---|---|
| Git | Version control |
| GitHub | Source code hosting |
| Vercel | Frontend deployment |
| Render | Backend deployment |
| Supabase | Managed database and authentication infrastructure |
| npm | Frontend dependency management |
| Python virtual environments | Backend dependency isolation |

---

## System Architecture

HisaabBol follows a frontend-backend architecture with managed authentication and PostgreSQL persistence.

```mermaid
flowchart TD
    A["User"] --> B["React + TypeScript Frontend"]
    B --> C["Voice Input / Typed Command"]
    C --> D["Browser Speech Recognition"]
    D --> E["FastAPI Backend"]
    E --> F["Voice Interpretation"]
    F --> G["Groq AI Integration"]
    F --> H["Structured Command Processing"]
    H --> I["Confirmation Workflow"]
    I --> J["Transaction API"]
    J --> K["SQLAlchemy"]
    K --> L["Supabase PostgreSQL"]

    B --> M["Supabase Auth"]
    M --> N["Access Token"]
    N --> E

    L --> O["Dashboard and Customer Records"]
    O --> B
```

### Application Workflow

1. A user registers or logs in through Supabase Authentication.
2. The frontend obtains the current authentication session.
3. The user enters a command through voice or text.
4. The frontend sends the command to the FastAPI backend.
5. The backend interprets the command and extracts relevant information.
6. The application requests clarification when required.
7. The user confirms a transaction before it is recorded.
8. The backend validates the request and stores the transaction in PostgreSQL.
9. Dashboard and customer information are refreshed from the backend.

---

## Project Structure

```text
HisaabBol/
│
├── backend/
│   ├── app/
│   │   └── main.py
│   │
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── api.ts
│   │   ├── supabase.ts
│   │   ├── index.css
│   │   └── ...
│   │
│   ├── package.json
│   └── ...
│
├── README.md
└── .gitignore
```

---

## Getting Started

Follow these instructions to run HisaabBol locally.

### Prerequisites

Install the following:

- Python 3.10 or newer.
- Node.js and npm.
- Git.
- A Supabase project.
- A PostgreSQL database configured for the project.
- A Groq API key if using the AI-powered interpretation functionality.

### 1. Clone the Repository

```bash
git clone https://github.com/Ayushcodes-hub/HisaabBol.git
cd HisaabBol
```

### 2. Configure the Backend

Navigate to the backend:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create your environment file:

```powershell
Copy-Item .env.example .env
```

Configure the backend environment variables:

```env
DATABASE_URL=postgresql://USER:PASSWORD@HOST:PORT/DATABASE

SUPABASE_URL=https://YOUR_PROJECT.supabase.co

SUPABASE_ANON_KEY=YOUR_SUPABASE_PUBLISHABLE_OR_ANON_KEY

FRONTEND_ORIGIN=http://localhost:5173

GROQ_API_KEY=YOUR_GROQ_API_KEY
GROQ_MODEL=YOUR_CONFIGURED_GROQ_MODEL
```

Use the connection string provided by Supabase. URL-encode special characters in the database password.

Never commit `.env` files, database passwords, private API keys or other credentials.

**Database setup:** Configure the PostgreSQL schema required by the application before running business operations. The backend expects tables and database objects including `shops`, `customers`, `customer_balances` and transaction records.

Start the backend:

```bash
uvicorn app.main:app --reload
```

Backend address:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 3. Configure the Frontend

Open a second terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create a `.env` file in the frontend directory:

```env
VITE_API_URL=http://127.0.0.1:8000

VITE_SUPABASE_URL=https://YOUR_PROJECT.supabase.co

VITE_SUPABASE_ANON_KEY=YOUR_SUPABASE_PUBLISHABLE_OR_ANON_KEY
```

Start the development server:

```bash
npm run dev
```

Open:

```text
http://localhost:5173
```

### 4. Production Build

Build the frontend:

```bash
npm run build
```

Run the production preview:

```bash
npm run preview
```

Run frontend linting:

```bash
npm run lint
```

---

## API Overview

The backend exposes REST endpoints for application health, authentication-protected shop management, customers, transactions, dashboard information and voice interpretation.

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/health` | GET | Application and database health check |
| `/api/shop` | GET | Retrieve the authenticated user's shop |
| `/api/shop` | POST | Update shop information |
| `/api/customers` | GET | Retrieve customers |
| `/api/customers` | POST | Create a customer |
| `/api/customers/{customer_id}` | GET | Retrieve customer details |
| `/api/customers/{customer_id}` | PUT | Update customer information |
| `/api/dashboard` | GET | Retrieve dashboard metrics |
| `/api/transactions` | GET | Retrieve transaction records |
| `/api/transactions` | POST | Create a confirmed transaction |
| `/api/voice/interpret` | POST | Interpret a voice or text command |

For the complete live API specification, visit:

**[HisaabBol Interactive API Documentation](https://hisaabbol-api-3jna.onrender.com/docs)**

---

## Security and Data Integrity

Financial records require careful handling. HisaabBol incorporates several important application-level safeguards:

- Supabase Authentication for account access.
- Backend verification of Supabase access tokens.
- User-specific shop ownership.
- Customer and transaction queries scoped to the authenticated shop.
- Pydantic request validation.
- Monetary value validation using Python's `Decimal`.
- Duplicate customer detection using normalized names.
- Transaction confirmation before saving voice-assisted transactions.
- Idempotency keys supplied when creating transactions.
- Environment-based configuration for credentials.
- Parameterized SQL queries through SQLAlchemy.

**Security principle:** Authentication and ownership checks must be enforced on the server, not merely in the frontend.

---

## Deployment

HisaabBol uses a separated deployment model.

### Frontend — Vercel

Production application:

**https://hisaabbol.vercel.app**

Configure these production environment variables in Vercel:

```env
VITE_API_URL=https://hisaabbol-api-3jna.onrender.com
VITE_SUPABASE_URL=YOUR_SUPABASE_URL
VITE_SUPABASE_ANON_KEY=YOUR_SUPABASE_PUBLISHABLE_OR_ANON_KEY
```

Build command:

```bash
npm run build
```

### Backend — Render

Production API:

**https://hisaabbol-api-3jna.onrender.com**

Configuration:

| Setting | Value |
|---|---|
| Root Directory | `backend` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Runtime | Python |

Configure the backend environment variables through the Render dashboard.

### Database — Supabase

Supabase provides the PostgreSQL database and authentication infrastructure.

The backend uses a PostgreSQL connection string configured through `DATABASE_URL`.

Keep database credentials and private keys out of source control.

---

## Testing and Quality Checks

Run frontend checks:

```bash
cd frontend
npm run lint
npm run build
```

Run backend tests:

```bash
cd backend
pytest
```

Check the deployed backend:

```text
https://hisaabbol-api-3jna.onrender.com/api/health
```

A successful database health check should return a healthy application status and a successful database query.

---

## Future Roadmap

HisaabBol is designed with room for continued development.

Potential improvements include:

- Multilingual voice commands for Indian languages.
- Improved conversational understanding of natural business language.
- More advanced AI-powered transaction extraction.
- Automated payment reminders.
- Customer-wise statements and downloadable reports.
- Exportable financial records.
- Advanced business analytics and visual reports.
- Offline-first transaction capture with reliable synchronization.
- Mobile-first application experience.
- Additional integrations with digital payment platforms.
- More comprehensive automated testing and monitoring.

---

## Contributing

Contributions, ideas and suggestions are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Run the relevant checks.
5. Submit a pull request with a clear explanation.

```bash
git checkout -b feature/your-feature
```

Please avoid committing credentials, `.env` files, generated build artifacts or unrelated changes.

---

## Project Information

| Detail | Information |
|---|---|
| Project | HisaabBol |
| Category | FinTech / Business Management / Conversational AI |
| Application Type | Voice-first digital bookkeeping platform |
| Frontend | React + TypeScript |
| Backend | Python + FastAPI |
| Database | PostgreSQL |
| Authentication | Supabase Auth |
| AI Integration | Groq SDK |
| Frontend Hosting | Vercel |
| Backend Hosting | Render |
| Repository | [Ayushcodes-hub/HisaabBol](https://github.com/Ayushcodes-hub/HisaabBol) |

---

## The Vision

Small businesses deserve technology that works the way they do.

HisaabBol aims to bridge the gap between traditional bookkeeping and modern digital business management by making financial record-keeping more accessible, conversational and efficient.

**Less paperwork. Less confusion. Better business management.**

<p align="center">
  <strong>HisaabBol — Aap bolo. HisaabBol sambhalega.</strong>
</p>
