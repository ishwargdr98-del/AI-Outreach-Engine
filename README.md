# AI-Powered B2B Outreach Engine

An AI-powered B2B outreach automation system built with Python, CrewAI, Google Gemini API, Streamlit, and SQLite. It helps automate company research, personalized cold email generation, and lead management with human approval before sending emails.

## Features

- CSV-based lead upload
- AI-powered company research
- Personalized cold email generation
- Email preview and manual approval
- Gmail SMTP email integration
- SQLite-based CRM history
- Duplicate lead detection
- Live campaign progress tracking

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

## Note: Local files such as `.env`, `leads.csv`, and `outreach_memory.db` are excluded from version control.

## CSV Format

Upload a CSV file with these required column headers:

```csv
company_name,target_email
Demo Company,demo@example.com
Example Business,contact@example.com
```

## Setup & How to Run

### 1. Clone the repository

```bash
git clone https://github.com/ishwargdr98-del/AI-Outreach-Engine.git
cd AI-Outreach-Engine
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project directory using `.env.example` as a template.

Add your credentials:

```env
GEMINI_API_KEY=your_gemini_api_key
SERPER_API_KEY=your_serper_api_key
SENDER_EMAIL=your_email@gmail.com
APP_PASSWORD=your_gmail_app_password
```

Never upload your actual `.env` file or credentials to GitHub.

### 4. Run the application

```bash
streamlit run app.py
```

## Notes & Limitations

- Uses Gmail SMTP, so sending limits and email deliverability should be considered.
- Human approval is required before sending generated email drafts.
- AI-generated research and email content should be reviewed for accuracy.
- Keep API keys, passwords, local databases, and private lead data out of version control.

## Future Improvements

- Cloud deployment
- Advanced lead analytics
- Campaign performance reporting
- Automated follow-up workflows

---

**Built as a practical AI automation project to demonstrate Python development, AI agent workflows, API integration, and database management.**
