# AI-Powered B2B Outreach Engine

Writing personalized cold emails for every B2B lead takes hours of manual research and writing. This AI-powered outreach automation system solves that. Built with Python, CrewAI, Google Gemini API, Streamlit, and SQLite, it automates company research, personalized cold email generation, and lead management, with human approval before any email is sent.

## Features

- CSV-based lead upload
- AI-powered company research (live web search via Serper)
- Personalized cold email generation
- Email preview and manual approval
- Gmail SMTP email integration
- SQLite-based CRM history
- Duplicate lead detection
- Live campaign progress tracking

## Application Preview

![AI Outreach Engine Dashboard](dashboard.png)

## How It Works

1. Upload a CSV file containing company names and target email addresses.
2. Check existing SQLite CRM records to identify previously contacted companies.
3. Research target companies using AI agents and available web search tools.
4. Generate personalized cold email drafts using CrewAI and Google Gemini.
5. Email preview with manual approval/rejection through Streamlit UI.
6. Human approval required before sending emails.
7. Send approved emails through Gmail SMTP.
8. Store successful outreach records in the SQLite database.

## Tech Stack

- **Language:** Python
- **AI Agents:** CrewAI
- **LLM:** Google Gemini API
- **Web Research:** Serper API
- **Frontend:** Streamlit
- **Data Processing:** Pandas
- **Database:** SQLite
- **Email Integration:** Gmail SMTP

## Project Structure

```text
AI-Outreach-Engine/
├── .gitignore
├── .env.example
├── app.py
├── README.md
└── requirements.txt
```

 Note: Local files such as `.env`, `leads.csv`, and `outreach_memory.db` are excluded from version control.

## CSV Format

Upload a CSV file with these required column headers:

```csv
company_name,target_email
Demo Company,demo@example.com
Example Business,contact@example.com
```

## Installation (Windows)

### 1. Clone the repository

```powershell
git clone https://github.com/ishwargdr98-del/AI-Outreach-Engine.git
cd AI-Outreach-Engine
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` and rename the copy to `.env`.

Add your own credentials:

- GEMINI_API_KEY
- SERPER_API_KEY
- SENDER_EMAIL
- APP_PASSWORD

### 5. Run the application

```powershell
python -m streamlit run app.py
```

Open the Local URL shown in your terminal.

## Notes & Limitations

- Uses Gmail SMTP, so sending limits and email deliverability should be considered.
- Human approval is required before sending generated email drafts.
- AI-generated research and email content should be reviewed for accuracy.
- Keep API keys, passwords, local databases, and private lead data out of version control.
- Gemini and Serper API usage may be subject to provider-specific quotas, rate limits, and charges depending on the selected plan.

## Future Improvements

- Cloud deployment
- Advanced lead analytics
- Campaign performance reporting
- Automated follow-up workflows

---

**Built as a practical AI automation project to demonstrate Python development, AI agent workflows, API integration, and database management.**
