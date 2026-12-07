# Bank Account Fee Comparison Assistant

**Course:** `S1-26_AIMLCZG521` — Conversational AI (Phase I, Group 18 / Project #18)

A multi-turn conversational AI assistant that compares synthetic checking accounts based on user average daily balance and monthly transaction usage (out-of-network ATM withdrawals, outgoing domestic wire transfers, and overdrafts), calculates exact monthly and annual fees with waiver rules, and cites official policy clauses.

---

## Tech Stack
- **Language:** Python 3.10+
- **Interface & API:** CLI & FastAPI (`app.py`)
- **Knowledge Retrieval:** `scikit-learn` TF-IDF policy clause retriever (`src/knowledge_base.py`)
- **NLU & Dialogue State:** Rule/regex intent & slot extractor (`src/nlu.py`) + multi-turn session manager (`src/dialogue_manager.py`)
- **Fee & Waiver Calculator:** Deterministic fee engine with clause citations (`src/fee_engine.py`)
- **Testing:** `pytest` (`tests/`)

---

## Repository Structure
```text
├── app.py                     # CLI / FastAPI entry point
├── data/
│   └── mock_accounts.json     # Synthetic checking account definitions & policy clauses
├── src/
│   ├── knowledge_base.py      # Member 1: Account data loader & TF-IDF clause retriever
│   ├── nlu.py                 # Member 2: Intent classification & slot extraction
│   ├── dialogue_manager.py    # Member 2: Multi-turn conversation state & responses
│   └── fee_engine.py          # Member 3: Deterministic fee calculator, waivers & citations
├── tests/
│   └── test_fee_engine.py     # Unit tests for FeeEngine
├── requirements.txt
├── .env.example
└── README.md

```

## Setup & Usage

1. **Clone the repository and create a virtual environment (optional):**
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # On Windows: .venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the assistant:**
   ```bash
   python app.py
   ```

4. **Run unit tests:**
   ```bash
   pytest -v
   ```

---

## Example Prompts
- `"Compare accounts for $2,000 balance and 3 ATM withdrawals"`
- `"Actually, make the balance $5,500 and add 1 wire transfer"`
- `"What is the overdraft policy?"`
- `"Reset"`