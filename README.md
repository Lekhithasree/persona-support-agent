# Persona-Adaptive Customer Support Agent

## Project Overview

This project is an AI-powered customer support agent that adapts its response style based on the customer's communication persona.

The system classifies a customer as a Technical Expert, Frustrated User, or Business Executive. It then retrieves relevant support content from a local knowledge base and generates a persona-specific response.

The system also escalates sensitive or low-confidence issues to a human support agent and generates a structured human handoff JSON.

## Main Features

* Customer persona classification
* Retrieval-Augmented Generation using local knowledge-base files
* Support for `.txt`, `.md`, and `.pdf` documents
* ChromaDB local vector database
* Persona-adaptive response generation
* Escalation detection for sensitive issues
* Human handoff JSON generation
* Streamlit web interface

## Supported Personas

### 1. Technical Expert

For users who mention APIs, logs, headers, tokens, databases, integrations, configs, or error codes.

### 2. Frustrated User

For users who show urgency, dissatisfaction, emotional language, repeated issues, refund demands, or account problems.

### 3. Business Executive

For users who focus on uptime, business impact, SLA, timeline, operations, revenue, priority, or timelines.

## Architecture

```text
User Message
    ↓
Persona Classifier
    ↓
Persona Tag
    ↓
RAG Pipeline
    ↓
Knowledge Base Retrieval
    ↓
Adaptive Response Generator
    ↓
Escalation Check
    ↓
Final Response or Human Handoff JSON
```

## Project Structure

```text
persona-support-agent/
│
├── data/
│   ├── account_security.md
│   ├── api_troubleshooting.md
│   ├── billing_policy.txt
│   ├── data_export.md
│   ├── email_notifications.txt
│   ├── login_troubleshooting.md
│   ├── password_reset_guide.pdf
│   ├── service_status.txt
│   ├── subscription_management.txt
│   └── webhook_integration.md
│
├── src/
│   ├── __init__.py
│   ├── classifier.py
│   ├── config.py
│   ├── escalator.py
│   ├── generator.py
│   └── rag_pipeline.py
│
├── app.py
├── create_password_pdf.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Technology Stack

* Python
* Streamlit
* ChromaDB
* Google Gemini SDK
* LangChain Text Splitters
* PyPDF
* Python Dotenv
* ReportLab

## Setup Instructions

### 1. Open the project

```bash
cd persona-support-agent
```

### 2. Create virtual environment

```bash
python -m venv venv
```

### 3. Activate virtual environment

For Windows PowerShell:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Add Gemini API key

Create a `.env` file and add:

```env
GEMINI_API_KEY="your_actual_gemini_api_key_here"
```

The app also includes fallback logic, so it can run without the API key for demo purposes.

### 6. Run the Streamlit app

```bash
python -m streamlit run app.py
```

## Knowledge Base

The knowledge base contains realistic support documents covering:

* API troubleshooting
* Billing and refunds
* Password reset
* Login issues
* Account security
* Subscription management
* Webhook integrations
* Email notifications
* Data export
* Service status and incidents

## Example Test Cases

### Technical Expert Test

Input:

```text
Our production API key stopped working with a 401 Unauthorized error. Please check the logs.
```

Expected behavior:

* Persona: Technical Expert
* Retrieved source: `api_troubleshooting.md`
* Response style: Technical and step-by-step

### Frustrated User Escalation Test

Input:

```text
My billing statement has unexpected duplicate charges. I demand an immediate refund!
```

Expected behavior:

* Persona: Frustrated User
* Retrieved source: `billing_policy.txt`
* Escalation: Yes
* Human handoff JSON generated

### PDF Retrieval Test

Input:

```text
I forgot my password and I am not receiving the reset email. What should I do?
```

Expected behavior:

* Retrieved source: `password_reset_guide.pdf`
* Response includes password reset steps and email troubleshooting guidance

### Business Executive Test

Input:

```text
Our operational uptime is decreasing. We need a timeline for when this service issue will be resolved and what the business impact is.
```

Expected behavior:

* Persona: Business Executive
* Retrieved source: `service_status.txt`
* Response style: concise, business-focused, impact-oriented

## Escalation Rules

The system escalates when:

* Retrieval confidence is low
* The query contains sensitive keywords
* The user asks about refunds, duplicate charges, legal concerns, privacy deletion, account ownership, or billing disputes

## Human Handoff JSON Example

```json
{
  "handoff_required": true,
  "customer_persona": "Frustrated User",
  "escalation_reason": "Sensitive issue detected. Human support review required.",
  "customer_issue_summary": "My billing statement has unexpected duplicate charges.",
  "retrieved_sources": [
    {
      "source": "billing_policy.txt",
      "score": 0.437,
      "chunk_index": 0
    }
  ],
  "recommended_human_action": "Review the customer's issue, verify account or billing details if needed, and respond with a confirmed resolution path."
}
```

## Current Status

The project includes:

* Working Streamlit UI
* Persona detection
* Local RAG retrieval
* PDF parsing
* Adaptive responses
* Human escalation logic
* Human handoff JSON


