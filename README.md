# AI Production Support Assistant

An internal AI support tool for analyzing customer support tickets, production errors, and technical logs.

The application helps support or development teams triage incoming issues by generating a structured analysis with category, priority, responsible team, likely cause, missing information, recommended actions, internal summary, and a customer-facing reply.

## Overview

AI Production Support Assistant is designed as a prototype for software companies that maintain multiple client platforms.

Instead of using a general chatbot manually, this project wraps the LLM inside a controlled workflow:

1. A support operator pastes a customer ticket and optional technical log.
2. The backend sends the information to Gemini with a structured prompt.
3. The AI returns a JSON analysis.
4. The ticket and analysis are saved in SQLite.
5. The ticket appears in history.
6. A human can review the result and update the ticket status.

This makes the project closer to a real internal support workflow than a simple chatbot.

## Features

* Analyze customer support tickets
* Analyze optional error logs or production error messages
* Generate structured JSON output with fixed fields
* Classify issue category
* Estimate priority
* Suggest responsible team
* Detect missing information
* Generate likely technical cause
* Generate recommended internal actions
* Generate customer-facing reply in Romanian
* Save analyzed tickets in SQLite
* Display ticket history
* Load saved ticket details from history
* Update ticket status workflow
* FastAPI backend
* Simple HTML/CSS/JavaScript frontend
* Swagger documentation for API testing
* Error handling for Gemini quota and service errors

## Tech Stack

### Backend

* Python
* FastAPI
* Pydantic
* SQLite
* Google Gemini API
* Uvicorn

### Frontend

* HTML
* CSS
* JavaScript

### AI

* Gemini LLM
* Structured prompting
* JSON output parsing
* Business rule guidance inside the prompt

## Project Structure

```text
ai-production-support-assistant/
│
├── app/
│   ├── main.py          # FastAPI routes and API logic
│   ├── ai.py            # Gemini integration and ticket analysis prompt
│   └── database.py      # SQLite setup and ticket persistence
│
├── static/
│   ├── index.html       # Web interface
│   ├── style.css        # UI styling
│   └── script.js        # Frontend API calls and UI logic
│
├── data/
│   └── tickets.db       # Local SQLite database, ignored by Git
│
├── .env.example         # Example environment variables
├── .gitignore
├── requirements.txt
└── README.md
```

## How It Works

### 1. Ticket Input

A support operator enters:

* ticket title
* affected module
* customer description
* optional technical error log

Example:

```text
Title:
Eroare la generarea facturii lunare

Affected module:
Billing

Description:
Clientul nu poate genera factura lunară din aplicație. După apăsarea butonului Generează factură, apare o eroare generică.

Error log:
500 Internal Server Error - NullReferenceException in InvoiceService.generateMonthlyInvoice: customer.taxCode is null
```

### 2. AI Analysis

The backend sends the ticket to Gemini with a prompt that requires valid JSON output.

The AI returns fields such as:

```json
{
  "category": "billing",
  "priority": "high",
  "team": "backend",
  "confidence": 0.87,
  "customer_impact": "...",
  "likely_cause": "...",
  "missing_information": ["customer ID", "timestamp"],
  "internal_summary": "...",
  "recommended_actions": ["..."],
  "customer_reply": "..."
}
```

### 3. Persistence

After the AI analysis is generated, the ticket is saved in SQLite.

The local database file is created at:

```text
data/tickets.db
```

This file is ignored by Git because it contains generated local data.

### 4. Ticket History

The frontend calls:

```text
GET /tickets
```

and displays the saved ticket history.

Clicking a ticket loads the full saved analysis using:

```text
GET /tickets/{ticket_id}
```

### 5. Status Workflow

Each ticket has a status:

```text
new
in_review
escalated
resolved
```

The status can be updated from the UI and is saved in SQLite through:

```text
PATCH /tickets/{ticket_id}/status
```

## API Endpoints

### `GET /`

Serves the web interface.

### `GET /health`

Checks if the API is running.

Example response:

```json
{
  "status": "ok"
}
```

### `POST /tickets/analyze`

Analyzes a new support ticket and saves it in SQLite.

Example request:

```json
{
  "title": "Eroare la generarea facturii lunare",
  "description": "Clientul nu poate genera factura lunară din aplicație. După apăsarea butonului Generează factură, apare o eroare generică.",
  "error_log": "500 Internal Server Error - NullReferenceException in InvoiceService.generateMonthlyInvoice: customer.taxCode is null",
  "affected_module": "Billing"
}
```

Example response:

```json
{
  "ticket_id": 1,
  "analysis": {
    "category": "billing",
    "priority": "high",
    "team": "backend",
    "confidence": 0.87,
    "customer_impact": "...",
    "likely_cause": "...",
    "missing_information": ["customer ID", "timestamp"],
    "internal_summary": "...",
    "recommended_actions": ["..."],
    "customer_reply": "..."
  }
}
```

### `GET /tickets`

Returns all saved tickets in summary form.

Example response:

```json
{
  "tickets": [
    {
      "id": 1,
      "title": "Eroare la generarea facturii lunare",
      "affected_module": "Billing",
      "category": "billing",
      "priority": "high",
      "team": "backend",
      "confidence": 0.87,
      "status": "new",
      "created_at": "2026-06-19 12:00:00"
    }
  ]
}
```

### `GET /tickets/{ticket_id}`

Returns full details for a saved ticket.

### `PATCH /tickets/{ticket_id}/status`

Updates the workflow status of a ticket.

Example request:

```json
{
  "status": "in_review"
}
```

Allowed status values:

```text
new
in_review
escalated
resolved
```

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/ErickBomberick/AI-Production-Support-Assistant.git
cd AI-Production-Support-Assistant
```

### 2. Create a virtual environment

On Windows:

```bash
py -m venv .venv
.venv\Scripts\Activate.ps1
```

On macOS/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create the environment file

Create a `.env` file based on `.env.example`.

```env
GOOGLE_API_KEY=your_google_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

The `.env` file should not be committed to GitHub.

### 5. Run the application

```bash
uvicorn app.main:app --reload
```

Open the web interface:

```text
http://127.0.0.1:8000/
```

Open Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

## Example Demo Ticket

You can test the application with this example:

```text
Title:
Eroare la generarea facturii lunare

Affected module:
Billing

Description:
Clientul nu poate genera factura lunară din aplicație. După apăsarea butonului Generează factură, apare o eroare generică. Problema blochează procesul de facturare.

Error log:
500 Internal Server Error - NullReferenceException in InvoiceService.generateMonthlyInvoice: customer.taxCode is null
```

Expected behavior:

* category should likely be `billing`
* priority should likely be `high`
* team should likely be `backend`
* the assistant should mention missing customer or invoice details
* the customer reply should be polite and non-technical

## Why This Project Is Useful

This project is not intended as a public customer portal.

It is an internal support workflow prototype for teams that need to process incoming customer tickets more efficiently.

In a real company, the input could come from:

* support email
* CRM
* helpdesk platform
* internal admin panel
* Jira
* Zendesk
* Freshdesk
* production monitoring tools

The current UI simulates that internal workflow by allowing a support operator to paste a customer ticket manually.

## What I Learned

This project helped me practice:

* building FastAPI endpoints
* integrating Gemini with Python
* prompt engineering for structured JSON output
* validating and parsing AI responses
* combining LLM analysis with business rules
* storing AI-generated results in SQLite
* building a ticket history workflow
* adding status management for reviewed tickets
* creating a frontend without using Swagger
* designing AI tools for internal business workflows

## Future Improvements

Possible next improvements:

* add authentication
* add ticket deletion
* add ticket filtering by status, priority, or team
* add search across ticket history
* add email-style customer response export
* add Jira/GitHub issue creation
* add automated priority rules outside the LLM
* add confidence thresholds for human review
* add Docker support
* deploy the application online
* replace SQLite with PostgreSQL for production use

## Status

MVP completed.

The project currently supports AI ticket analysis, structured JSON output, SQLite persistence, ticket history, ticket detail loading, status workflow, and a custom web interface.
