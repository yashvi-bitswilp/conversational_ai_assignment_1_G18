from typing import Dict, Optional
from src.knowledge_base import KnowledgeBase
from src.nlu import NLUParser
from src.fee_engine import FeeEngine


class DialogueManager:
    """Manages multi-turn conversation state, missing slot clarification, and response generation."""

    def __init__(self, kb: KnowledgeBase, nlu: NLUParser, engine: FeeEngine):
        self.kb = kb
        self.nlu = nlu
        self.engine = engine
        self.sessions: Dict[str, Dict] = {}

    def _get_state(self, session_id: str) -> Dict:
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "balance": None,
                "atm_withdrawals": None,
                "wire_transfers": 0,
                "overdrafts": 0,
                "turn_count": 0,
            }
        return self.sessions[session_id]

    def handle_message(self, session_id: str, user_text: str) -> Dict:
        if not user_text or not user_text.strip():
            return {
                "response": "Please enter a question or your account usage details (e.g., balance and monthly ATM withdrawals).",
                "state": self._get_state(session_id),
            }

        state = self._get_state(session_id)
        state["turn_count"] += 1
        intent, slots = self.nlu.parse(user_text)

        # Edge-case: negative numeric values
        if "invalid_negative" in slots:
            return {
                "response": "Balances and usage counts cannot be negative. Please provide non-negative numbers.",
                "state": state,
            }

        if intent == "reset":
            self.sessions.pop(session_id, None)
            return {
                "response": "Session cleared. Tell me your average balance and monthly ATM/wire usage to start a new comparison.",
                "state": self._get_state(session_id),
            }

        if intent == "greeting":
            return {
                "response": (
                    "Hello! I am your Bank Account Fee Comparison Assistant. "
                    "Share your average balance and monthly usage (ATM withdrawals, wire transfers, or overdrafts) "
                    "and I will compare mock accounts with exact fee breakdowns and term citations."
                ),
                "state": state,
            }

        if intent == "help":
            return {
                "response": (
                    "You can ask me to:\n"
                    "1. Compare accounts (e.g., 'Compare accounts for $2,000 balance and 3 ATM withdrawals').\n"
                    "2. Update an input (e.g., 'Actually, make the balance $5,500').\n"
                    "3. Look up policy terms (e.g., 'What is the overdraft policy?')."
                ),
                "state": state,
            }

        if intent == "policy_query":
            matches = self.kb.retrieve_terms(user_text, top_k=3)
            if not matches:
                return {
                    "response": "I couldn't find a matching policy clause. Try asking about maintenance fees, ATM fees, wire transfers, or overdrafts.",
                    "state": state,
                }
            lines = ["Here are the relevant account terms:"]
            for acc_name, clause, _ in matches:
                lines.append(f"- **{acc_name}**: {clause}")
            return {"response": "\n".join(lines), "state": state}

        # Update state with any newly extracted slots
        for key in ["balance", "atm_withdrawals", "wire_transfers", "overdrafts"]:
            if key in slots and slots[key] is not None:
                state[key] = slots[key]

        if intent == "unknown" and not slots:
            return {
                "response": (
                    "I didn't quite catch that. I can compare mock bank accounts or explain fee terms. "
                    "Try telling me your average balance and monthly ATM withdrawals."
                ),
                "state": state,
            }

        # Ask for missing required slots (balance and atm_withdrawals)
        if state["balance"] is None:
            return {
                "response": "To compare accounts accurately, what is your expected average daily balance (in USD)?",
                "state": state,
            }

        if state["atm_withdrawals"] is None:
            return {
                "response": (
                    f"Got it — average balance of ${state['balance']:,.2f}. "
                    "How many out-of-network ATM withdrawals do you make per month? (Say '0 ATM' if none.)"
                ),
                "state": state,
            }

        # Run fee comparison
        ranked = self.engine.compare_all(self.kb.get_all_accounts(), state)
        best = ranked[0]

        lines = [
            f"### Fee Comparison (Balance: ${state['balance']:,.2f} | ATMs: {state['atm_withdrawals']} | Wires: {state['wire_transfers']} | Overdrafts: {state['overdrafts']})",
            f"**Recommended Account:** {best['name']} (${best['total_monthly_fee']:.2f}/month, ${best['total_annual_fee']:.2f}/year)\n",
        ]
        for item in ranked:
            b = item["breakdown"]
            lines.append(
                f"- **{item['name']}**: **${item['total_monthly_fee']:.2f}/mo** "
                f"(Maint: ${b['maintenance_fee']:.2f} [{b['maintenance_status']}], "
                f"ATM: ${b['atm_fee']:.2f}, Wire: ${b['wire_fee']:.2f}, Overdraft: ${b['overdraft_fee']:.2f})"
            )
            for cit in item["citations"]:
                lines.append(f"  - *Term*: {cit}")

        return {"response": "\n".join(lines), "state": state}