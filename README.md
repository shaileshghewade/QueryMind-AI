# QueryMind AI

### Natural Language to SQL Intelligence Platform

Developed by [ShaiNexa.AI](https://shainexa-portfolio.vercel.app/)

QueryMind AI is a Generative AI-powered application that allows
users to interact with a relational database using natural
language instead of manually writing SQL queries.

The application generates SQL, validates and executes read-only
queries, and presents the results with AI-generated explanations.

## Features

- Natural language to SQL conversion
- Multiple AI provider integration
- Automatic AI provider fallback
- SQL validation using SQLGlot
- Read-only SQLite query execution
- Query execution timeout
- Interactive query results table
- AI-generated SQL explanations
- CSV export
- One-click SQL copying
- Query history and reuse
- Dedicated database schema explorer
- API rate limiting
- Responsive dark interface with lightweight animations

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Backend programming |
| Flask | Web application and REST API |
| SQLite | Relational database |
| Pandas | Query result processing |
| SQLGlot | SQL parsing and validation |
| Requests | AI provider API integration |
| HTML | Frontend structure |
| CSS | Styling and animations |
| JavaScript | Frontend interactivity |
| Gunicorn | Production web server |
| Git & GitHub | Version control |

## AI Provider Architecture

QueryMind AI uses three AI providers with an automatic
fallback mechanism.

```mermaid
flowchart TD
    A[User Question] --> B[Google Gemini]
    B -->|Failure| C[Groq]
    C -->|Failure| D[OpenRouter]
    B -->|Success| E[SQL Validation]
    C -->|Success| E
    D -->|Success| E
    D -->|Failure| F[Error Response]
    E --> G[Read-only SQLite Execution]
    G --> H[Results and Explanation]
```

If the primary provider fails, the application automatically
attempts the next available provider.

## Database Schema

The application uses a fictional company database containing
45 sample records across three relational tables.

| Table | Columns | Records |
|-------|---------|---------|
| departments | 3 | 5 |
| employees | 6 | 30 |
| projects | 4 | 10 |

```mermaid
erDiagram
    DEPARTMENTS ||--o{ EMPLOYEES : contains
    DEPARTMENTS ||--o{ PROJECTS : manages

    DEPARTMENTS {
        int department_id PK
        text name
        text location
    }

    EMPLOYEES {
        int employee_id PK
        text name
        real salary
        text job_role
        text hire_date
        int department_id FK
    }

    PROJECTS {
        int project_id PK
        text name
        real budget
        int department_id FK
    }
```

Employee salaries represent monthly amounts in INR.
Project budgets are also expressed in INR.

## Application Views

### Workspace

- Natural language query input
- Suggested questions
- Animated AI engine
- Compact database explorer
- SQL results table
- AI-generated explanations
- CSV download

### Schema

- Database overview
- Horizontal database table cards
- Column names and data types
- Primary and foreign key indicators
- Database relationships

### History

- Recently completed queries
- Provider information
- Query reuse
- Clear history functionality

Query history stores up to ten successful queries during
the browser session.

## Security Controls

QueryMind AI implements several safeguards:

- Single-statement SELECT query validation
- Read-only SQLite connection
- Database table and function allowlists
- Restricted system table access
- SQL execution timeout
- Maximum 100 returned rows
- Maximum 2,000 characters per question
- Maximum 16 KB request size
- Rate limiting
- Concurrent request limits
- API keys stored in environment variables

These controls are intended for a small demonstration application,
not as a complete enterprise security solution.

The application-level rate limiter is process-local and resets
when the server restarts.

## Project Structure

```text
QueryMind-AI/
│
├── static/
│   ├── style.css
│   └── script.js
│
├── templates/
│   └── index.html
│
├── ai_provider.py
├── app.py
├── database.py
├── sql_utils.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

The SQLite database is generated automatically using database.py.
API keys and virtual environments are excluded from version control.

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/shaileshghewade/QueryMind-AI.git
cd QueryMind-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure environment variables

For a fresh installation, copy .env.example to a new .env file.

```powershell
Copy-Item .env.example .env
```

Configure your own API keys:

```env
GEMINI_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
OPENROUTER_API_KEY=your_openrouter_api_key
```

Never commit actual API keys to GitHub.

### 6. Initialize the database

```bash
python database.py
```

### 7. Run the application

```bash
python app.py
```

Open the application at:

http://127.0.0.1:5000

## Example Questions

- How many employees are there?
- Show the five highest-paid employees.
- What is the average employee salary?
- Show all employees in the IT department.
- Which department has the highest total project budget?
- What is the total budget of all projects?

## Production Deployment

The application is designed for deployment on Render using Gunicorn.

Build command:

```bash
pip install -r requirements.txt
```

Start command:

```bash
python database.py && gunicorn --workers 1 --threads 4 --timeout 120 --bind 0.0.0.0:$PORT app:app
```

Configure the AI provider API keys separately in the hosting
platform's environment variable settings.

## Limitations

- AI-generated SQL and explanations may occasionally be incorrect.
- Provider availability depends on API quotas and service uptime.
- The application operates on a predefined fictional dataset.
- The schema explorer displays predefined schema metadata.
- Query history is stored within the browser session.
- Rate limits are shared across visitors and reset on server restart.
- User questions are sent to external AI providers.
  Do not submit confidential information.

## Future Improvements

- User-provided database connections
- Dynamic database schema discovery
- Support for additional SQL dialects
- Persistent query history
- Query performance analysis
- User authentication
- Automated integration tests

## Developer

**Shailesh Ghewade**

B.E. Artificial Intelligence & Data Science

- Portfolio: https://shainexa-portfolio.vercel.app/
- GitHub: https://github.com/shaileshghewade
- LinkedIn: https://linkedin.com/in/shailesh-ghewade-b85889284

---

Designed and Developed by **ShaiNexa.AI**