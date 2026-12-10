# Bank Account Fee Comparison Assistant

A task-oriented, multi-turn conversational AI system for comparing synthetic bank accounts by average balance and monthly usage.

## Features

- Compares maintenance, ATM, wire-transfer, and overdraft fees.
- Maintains conversation state across turns.
- Requests missing balance and ATM usage information.
- Updates previously provided values.
- Returns exact policy clauses and fee citations.
- Provides both an interactive CLI and a FastAPI REST API.

## Project Structure

```text
data/
  mock_accounts.json
src/
  knowledge_base.py
  nlu.py
  dialogue_manager.py
  fee_engine.py
app.py
tests/
  test_assistant.py
requirements.txt
.env.example
```

## Setup

The project requires Python 3.10 or later.

### Windows PowerShell

```powershell
git clone <your-repository-url>
cd conversational_ai_assignment_1_G18-main
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell script execution is blocked, use Command Prompt activation instead:

```bat
venv\Scripts\activate.bat
```

### macOS or Linux

```bash
git clone <your-repository-url>
cd conversational_ai_assignment_1_G18-main
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Optionally create a local environment file:

```bash
cp .env.example .env
```

The application runs deterministically without external API credentials.

## Run the Interactive CLI

```bash
python app.py --mode cli
```

Example input:

```text
Compare accounts for $2,000 balance and 3 ATM withdrawals
```

Type `quit` or `exit` to close the CLI.

## Run the REST API

```bash
python app.py --mode api
```

The API starts at:

- Base URL: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

You can also use Uvicorn directly:

```bash
uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

### API Endpoints

#### Health Check

```http
GET /health
```

#### Chat

```http
POST /chat
Content-Type: application/json

{
  "session_id": "demo-user",
  "message": "Compare accounts for $2,000 balance and 3 ATM withdrawals"
}
```

## Run Automated Tests

Run the complete test suite:

```bash
pytest -v
```

Run with concise output:

```bash
pytest -q
```

The suite contains five core scenario tests and three negative or edge-case tests.

## Example Conversation

```text
You: I keep a balance of $1,000
Assistant: How many out-of-network ATM withdrawals do you make per month?

You: I make 2 ATM withdrawals per month
Assistant: Returns the ranked account fees and applicable policy clauses.
```

## Limitations

- Conversation state is stored in memory and resets when the API process restarts.
- The NLU uses deterministic regex and rule-based parsing rather than an external LLM.
- The project uses synthetic account data and does not connect to real banking systems.
