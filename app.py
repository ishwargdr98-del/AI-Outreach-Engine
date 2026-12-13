
import os
import csv
import time
import sqlite3
import smtplib
import io

import pandas as pd
import streamlit as st

from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from dotenv import load_dotenv

from crewai import Agent, Task, Crew, LLM, Process
from crewai.tools import tool
from crewai_tools import SerperDevTool


# ==========================================
# STREAMLIT PAGE
# ==========================================

st.set_page_config(
    page_title="AI Outreach Engine",
    page_icon="🚀",
    layout="wide"
)

st.title("🚀 AI B2B Outreach Engine")
st.caption("Upload leads, run the existing AI outreach workflow, and monitor CRM history.")


# ==========================================
# 1. CONFIGURATION
# ==========================================

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
SERPER_API_KEY = os.getenv("SERPER_API_KEY")

SENDER_EMAIL = os.getenv("SENDER_EMAIL")
APP_PASSWORD = os.getenv("APP_PASSWORD")

DB_NAME = "outreach_memory.db"
# Current campaign results
campaign_results = {}


# ==========================================
# 2. DATABASE
# ==========================================

def initialize_database():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sent_leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT UNIQUE,
            recipient_email TEXT,
            subject TEXT,
            sent_at TEXT
        )
    """)

    conn.commit()
    conn.close()


def is_already_contacted(company_name):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT 1 FROM sent_leads
        WHERE LOWER(company_name) = LOWER(?)
        """,
        (company_name,)
    )

    exists = cursor.fetchone() is not None

    conn.close()

    return exists


def get_all_sent_leads():
    conn = sqlite3.connect(DB_NAME)

    df = pd.read_sql_query(
        """
        SELECT id, company_name, recipient_email, subject, sent_at
        FROM sent_leads
        ORDER BY id DESC
        """,
        conn
    )

    conn.close()
    return df


# ==========================================
# 3. EMAIL SENDING TOOL
# ==========================================


def send_email_now(company_name, recipient_email, subject, body):

    try:
        msg = MIMEMultipart()

        msg["From"] = SENDER_EMAIL
        msg["To"] = recipient_email
        msg["Subject"] = subject

        msg.attach(MIMEText(body, "plain"))

        # Gmail SMTP connection
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
            server.starttls()
            server.login(SENDER_EMAIL, APP_PASSWORD)
            server.send_message(msg)

        # Save successful email in database
        with sqlite3.connect(DB_NAME) as conn:
            sent_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            conn.execute(
                """
                INSERT INTO sent_leads
                (company_name, recipient_email, subject, sent_at)
                VALUES (?, ?, ?, ?)
                """,
                (company_name, recipient_email, subject, sent_time)
            )

        campaign_results[company_name.lower()] = "sent"

        return "EMAIL_SENT: Successfully sent and logged."

    except Exception as error:
        campaign_results[company_name.lower()] = "failed"

        return f"EMAIL_FAILED: {type(error).__name__}: {error}"


# ==========================================
# 4. CREWAI AGENT SETUP
# ==========================================

my_llm = LLM(
    model="gemini/gemini-2.5-flash",
    api_key=GEMINI_API_KEY,
    temperature=0.4
)
search_tool = SerperDevTool()


# Research Agent
researcher = Agent(

    role="Market Intelligence Analyst",

    goal=(
        "Research {company_name} and find "
        "2 recent and relevant company news updates."
    ),

    backstory=(
        "You are an expert corporate researcher. "
        "You use live web search and verify information "
        "before reporting it."
    ),

    tools=[search_tool],

    llm=my_llm,

    verbose=False
)


# Email Writing and Outreach Agent
outreach_manager = Agent(

    role="AI Sales and CRM Manager",

    goal=(
        "Write a personalized professional email for "
        "{company_name} and send it to {target_email} "
        "using the email tool after showing the preview."
    ),

    backstory=(
        "You are an expert B2B outreach manager. "
        "You write concise, relevant and honest emails. "
        "You never invent company facts."
    ),

    tools=[],

    llm=my_llm,

    verbose=False
)


# ==========================================
# 5. RESEARCH TASK
# ==========================================

research_task = Task(

    description="""
    Research {company_name} using live web search.

    Find 2 recent company news updates.

    For each update provide:
    - News headline
    - Date, if available
    - Source URL

    Also identify:
    - What the company does
    - Its products or services
    - One genuine business opportunity related
      to the sender's service.

    Never invent information.
    If you cannot verify something, say so.
    """,

    expected_output="""
    Company overview and 2 recent news updates,
    with dates and source URLs where available.
    Include one relevant business opportunity.
    """,

    agent=researcher
)


# ==========================================
# 6. OUTREACH TASK
# ==========================================

outreach_task = Task(

    description="""
    Use the research from the previous task.

    Company: {company_name}
    Recipient Email: {target_email}

    Write a personalized B2B cold email.

    Rules:
    - Maximum 150 words.
    - Mention a relevant company fact.
    - Connect our service to a genuine opportunity.
    - Do not invent facts or relationships.
    - Include a polite opt-out sentence.
    - Create a suitable email subject.

    After writing the email:

- Do not send the email.
- Do not call any email sending tool.
- Return the email draft in this exact format:

EMAIL_SUBJECT: Your subject here

EMAIL_BODY:
Your complete email body here.

END_EMAIL

Wait for human approval before sending.
Never claim that the email was sent.
    """,

    expected_output="""
    A personalized email draft containing
    EMAIL_SUBJECT and EMAIL_BODY.
    No email should be sent by the agent.
    """,

    agent=outreach_manager,

    context=[research_task]
)


# ==========================================
# 7. CREW
# ==========================================

crew = Crew(

    agents=[
        researcher,
        outreach_manager
    ],

    tasks=[
        research_task,
        outreach_task
    ],

    process=Process.sequential,

    verbose=False
)


# ==========================================
# 8. CSV BATCH PROCESSING
# ==========================================

def run_batch_campaign(csv_text):

    st.subheader("Campaign progress")
    progress_bar = st.progress(0)
    status_message = st.empty()

    print("\nAI OUTREACH CAMPAIGN STARTED\n")

    initialize_database()

    if "pending_email" not in st.session_state:
        st.session_state.pending_email = None

    stats = {
        "sent": 0,
        "skipped": 0,
        "failed": 0,
        "rejected": 0
    }

    # Uploaded CSV is read from memory; no local leads.csv is required.
    reader = csv.DictReader(io.StringIO(csv_text))

    required_headers = {"company_name", "target_email"}

    if not required_headers.issubset(set(reader.fieldnames or [])):
        st.error("CSV headers must be: company_name,target_email")
        return

    rows = list(reader)
    total = len(rows)

    if total == 0:
        st.warning("The uploaded CSV has no lead rows.")
        return

    for index, row in enumerate(rows):

        company = (row.get("company_name") or "").strip()
        email = (row.get("target_email") or "").strip()

        if not company or not email:
            print("INVALID CSV ROW:", row)
            status_message.warning(f"Invalid CSV row: {row}")
            stats["failed"] += 1
            progress_bar.progress((index + 1) / total)
            continue

        # Duplicate check
        if is_already_contacted(company):
            print(f"SKIPPED: {company} was already contacted.")
            status_message.warning(f"Skipped {company}: already contacted.")
            stats["skipped"] += 1
            progress_bar.progress((index + 1) / total)
            continue

        print(f"\nPROCESSING: {company}")
        status_message.info(f"Processing: {company}")

        campaign_results.pop(company.lower(), None)

        try:
            result = crew.kickoff(
                inputs={
                    "company_name": company,
                    "target_email": email
                }
            )
            draft = str(result)

            st.session_state.pending_email = {
                "company_name": company,
                "recipient_email": email,
                "draft": draft
            }

            st.write("### Email Draft Preview")
            st.text_area("AI Generated Draft", draft, height=250)
            return

            status = campaign_results.get(company.lower())

            print("\nAGENT RESULT:")
            print(result)

            if status == "sent":
                stats["sent"] += 1
                status_message.success(f"Email sent: {company}")

            elif status == "rejected":
                stats["rejected"] += 1
                status_message.warning(f"Email rejected: {company}")

            else:
                stats["failed"] += 1
                status_message.error(f"Email failed: {company}")

        except Exception as error:
            print(
                f"FAILED: {company}: "
                f"{type(error).__name__}: {error}"
            )
            stats["failed"] += 1
            status_message.error(f"Failed: {company}: {error}")

        progress_bar.progress((index + 1) / total)
        time.sleep(5)

    # Final report
    print("\n" + "=" * 45)
    print("CAMPAIGN SUMMARY")
    print("=" * 45)

    print("Sent:", stats["sent"])
    print("Skipped:", stats["skipped"])
    print("Rejected:", stats["rejected"])
    print("Failed:", stats["failed"])

    print("=" * 45)

    st.subheader("Campaign summary")
    metric_cols = st.columns(4)
    metric_cols[0].metric("Sent", stats["sent"])
    metric_cols[1].metric("Skipped", stats["skipped"])
    metric_cols[2].metric("Rejected", stats["rejected"])
    metric_cols[3].metric("Failed", stats["failed"])

    status_message.success("Campaign processing completed.")


# ==========================================
# 9. STREAMLIT APP
# ==========================================

initialize_database()

with st.sidebar:
    st.header("Configuration")

    config_items = {
        "Gemini API Key": GEMINI_API_KEY,
        "Serper API Key": SERPER_API_KEY,
        "Sender Gmail": SENDER_EMAIL,
        "Gmail App Password": APP_PASSWORD
    }

    for label, value in config_items.items():
        if value:
            st.success(f"{label}: configured")
        else:
            st.error(f"{label}: missing")

    st.caption("Credentials are loaded from your .env file.")


col1, col2 = st.columns([1, 1.2])

with col1:
    st.subheader("1. Upload target leads")

    uploaded_file = st.file_uploader(
        "Upload CSV with company_name and target_email columns",
        type=["csv"]
    )

    if uploaded_file is not None:
        csv_text = uploaded_file.getvalue().decode("utf-8-sig")
        preview_df = pd.read_csv(io.StringIO(csv_text))
        st.dataframe(preview_df, use_container_width=True)

        if st.button("Launch AI Outreach Campaign", type="primary"):
            if not all([
                GEMINI_API_KEY,
                SERPER_API_KEY,
                SENDER_EMAIL,
                APP_PASSWORD
            ]):
                st.error("Please configure all credentials in your .env file.")
            elif not {"company_name", "target_email"}.issubset(preview_df.columns):
                st.error("CSV must contain company_name and target_email columns.")
            else:
                run_batch_campaign(csv_text)

with col2:
    st.subheader("2. CRM memory (sent history)")

    history_df = get_all_sent_leads()
    st.metric("Total companies contacted", len(history_df))
    st.dataframe(history_df, use_container_width=True)

st.info(
    "Note: Email preview approval still uses the existing terminal input "
    "(y/n). The Streamlit page handles CSV upload, campaign launch, progress, "
    "summary, and CRM history."
)

if st.session_state.get("pending_email"):

    pending = st.session_state.pending_email

    st.subheader("3. Email Approval")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Approve & Send"):
            draft = pending["draft"]

            subject_line = next(
                (line for line in draft.splitlines()
                 if line.startswith("EMAIL_SUBJECT:")),
                ""
            )

            start = draft.find("EMAIL_BODY:")
            end = draft.find("END_EMAIL", start)

            subject = subject_line.replace(
                "EMAIL_SUBJECT:", "", 1
            ).strip()

            body = (
                draft[start + len("EMAIL_BODY:"):end].strip()
                if start != -1 and end != -1
                else ""
            )

            if subject and body:
                result = send_email_now(
                    pending["company_name"],
                    pending["recipient_email"],
                    subject,
                    body
                )

                if result.startswith("EMAIL_SENT"):
                    st.session_state.pending_email = None
                    st.success(result)
                else:
                    st.error(result)
            else:
                st.error("Invalid email draft format.")
    with col2:
        if st.button("❌ Reject Email"):
            st.session_state.pending_email = None
            st.success("Email rejected successfully.")
            st.rerun()
