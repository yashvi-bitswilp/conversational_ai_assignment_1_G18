import argparse
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel

from src.knowledge_base import KnowledgeBase
from src.nlu import NLUParser
from src.fee_engine import FeeEngine
from src.dialogue_manager import DialogueManager


PROJECT_ROOT = Path(__file__).resolve().parent
kb = KnowledgeBase(str(PROJECT_ROOT / "data" / "mock_accounts.json"))
nlu = NLUParser()
engine = FeeEngine()
dm = DialogueManager(kb, nlu, engine)

app = FastAPI(title="Bank Account Fee Comparison Assistant", version="1.0.0")


class ChatRequest(BaseModel):
    session_id: str = "default"
    message: str


@app.post("/chat")
def chat_endpoint(req: ChatRequest):
    """Send one message to the dialogue manager for a conversation session."""
    return dm.handle_message(req.session_id, req.message)


@app.get("/health")
def health_check():
    """Report API availability and the number of loaded mock accounts."""
    return {"status": "ok", "accounts_loaded": len(kb.get_all_accounts())}


def run_cli():
    print("Bank Account Fee Comparison Assistant (type 'quit' to exit)")
    session_id = "cli_user"

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if user_input.lower() in {"quit", "exit"}:
            break

        result = dm.handle_message(session_id, user_input)
        print(f"\nAssistant:\n{result['response']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["cli", "api"], default="cli")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    if args.mode == "api":
        uvicorn.run(app, host=args.host, port=args.port)
    else:
        run_cli()
