# Meeting Outcome Executor Agent

An AI-powered meeting productivity application that transforms meeting transcripts into concise summaries and structured action items using Google Gemini. The application identifies tasks, owners, deadlines, and priorities, then helps users track progress through an interactive dashboard.

## Features

- **AI-Powered Meeting Summaries:** Generate concise summaries from meeting transcripts.
- **Action Item Extraction:** Extract actionable tasks from meeting discussions.
- **Owner and Deadline Identification:** Identify responsible owners and deadlines when mentioned.
- **Priority Classification:** Categorize tasks as High, Medium, or Low priority.
- **Task Management:** Create, retrieve, update, and delete tasks.
- **Task Status Tracking:** Manage tasks using Pending, In Progress, and Completed statuses.
- **Search and Filtering:** Search tasks by details and filter them by status.
- **Dashboard:** View task statistics, completion progress, and recent action items.
- **Persistent Database:** Store tasks in PostgreSQL through the FastAPI backend.
- **Legacy Task Migration:** Attempt to migrate previously saved browser tasks into PostgreSQL.
- **Responsive Interface:** Navigate between the dashboard, meeting extraction, and task management pages.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Routing | React Router |
| HTTP Requests | Axios |
| Icons | Lucide React |
| Backend | Python, FastAPI, Uvicorn |
| Data Validation | Pydantic |
| AI Integration | Google Gemini API |
| Database | PostgreSQL |
| Configuration | python-dotenv |

## Project Structure

```text
meeting-outcome-agent/
├── backend/
│   ├── .env.example
│   ├── database.py
│   ├── extraction_agent.py
│   ├── main.py
│   ├── requirements.txt
│   ├── routes.py
│   └── task_routes.py
├── frontend/
│   ├── src/
│   │   ├── context/
│   │   │   └── TaskContext.jsx
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── ExtractMeeting.jsx
│   │   │   └── Tasks.jsx
│   │   ├── App.jsx
│   │   ├── api.js
│   │   ├── main.jsx
│   │   └── style.css
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── .gitignore
└── Readme.md
```

## Prerequisites

- Python 3.10 or newer
- Node.js and npm
- A valid Google Gemini API key
- Git (optional)

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Vaibhavi-14shetty/meeting-outcome-agent.git
cd meeting-outcome-agent
```

If you already have the repository locally, open the project folder instead.

### 2. Configure the Backend

Create and activate a Python virtual environment from the project root:

**Windows PowerShell**

```powershell
python -m venv backend\venv
.\backend\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
```

Create `backend/.env` and add your Gemini API key:

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY_HERE
```

Replace the placeholder with your own key. Never commit your real API key to version control.

### 3. Start the Backend

Run this command from the project root:

```powershell
.\backend\venv\Scripts\python.exe -m uvicorn main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```

The local backend will be available at:

- API base URL: http://127.0.0.1:8000
- Interactive API documentation: http://127.0.0.1:8000/docs
- Health endpoint, if enabled in the current backend: http://127.0.0.1:8000/health

The application connects to a Supabase PostgreSQL database using the DATABASE_URL environment variable configured in backend/.env. The database table is initialized automatically by the backend.

Keep the backend terminal running.

### 4. Start the Frontend

Open a second terminal from the project root:

```powershell
cd frontend
npm install
npm run dev -- --port 5174
```

Open the local URL printed by Vite, normally:

http://localhost:5174

Keep both development servers running while using the application.

## How to Use

1. Open the application in your browser.
2. Navigate to **Extract Meeting**.
3. Paste a meeting transcript or upload a supported transcript file.
4. Start extraction to generate a summary and proposed action items.
5. Review the extracted tasks, owners, deadlines, and priorities.
6. Select **Save tasks to workspace** to persist the tasks in PostgreSQL.
7. Open **Tasks** to search, filter, update statuses, or delete tasks.
8. Return to the dashboard to review task statistics and progress.

Review AI-generated output before relying on it.

## API Endpoints

The local API base URL is `http://127.0.0.1:8000`.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/extract/tasks` | Generate a meeting summary and extract action items |
| POST | `/extract/read-file` | Read a supported transcript file |
| GET | `/tasks` | Retrieve saved tasks |
| POST | `/tasks/bulk` | Save a batch of tasks |
| PATCH | `/tasks/{task_id}` | Update a task's status |
| DELETE | `/tasks/{task_id}` | Delete one task |
| DELETE | `/tasks` | Delete all tasks |

Use `/docs` to inspect request schemas and try the endpoints.

### Example: Extract Meeting Tasks

Request to `POST /extract/tasks`:

```json
{
  "transcript": "Priya will prepare the project timeline by Friday."
}
```

The backend sends the transcript to Google Gemini and returns a structured response containing a summary and extracted tasks. Exact results depend on the transcript and AI output.

### Example: Retrieve Tasks

Request:

```http
GET /tasks
```

The response contains the tasks currently stored in the PostgreSQL database.

## Database and Persistence

The application uses PostgreSQL for task persistence, with FastAPI providing the API layer between the frontend and database.

- Tasks are stored in a Supabase PostgreSQL database.
- Task creation, retrieval, status updates, and deletion use backend API endpoints.
- Task records persist across page refreshes and backend restarts, as verified during local testing.
- The application includes a migration mechanism for legacy tasks previously stored in browser `localStorage`.
- By default, the database path is `backend/tasks.db`; `DATABASE_PATH` can be used to configure a different path.

The database file should generally not be committed to Git. Ensure the project `.gitignore` excludes the database and any sensitive environment files.

## Configuration and Security

- Store the Gemini API key in `backend/.env`.
- Use `backend/.env.example` as a configuration template.
- Never commit API keys, credentials, or other secrets.
- Meeting transcripts are sent to the configured Google Gemini service for analysis. Do not submit confidential information unless authorized.
- The current application does not implement user authentication or multi-user access controls.

## Current Limitations

- AI-generated summaries, owners, deadlines, and priorities may require manual review.
- A valid Gemini API key and network access to the AI service are required for extraction.
- The current application does not implement authentication or multi-user collaboration.
- Local PostgreSQL persistence does not automatically synchronize data across separate deployments or databases.
- Production deployment requires correct CORS configuration, environment variables, and persistent storage for the PostgreSQL database.

## Future Improvements

- User authentication and personalized workspaces.
- Exporting tasks to CSV.
- Calendar and project management integrations.
- Automated tests and improved error handling.
- Production deployment with persistent database storage.

## Author

**Vaibhavi Shetty**

- GitHub: https://github.com/Vaibhavi-14shetty
- Repository: https://github.com/Vaibhavi-14shetty/meeting-outcome-agent

---

*Built to turn meeting conversations into clear, organized, and actionable work.*