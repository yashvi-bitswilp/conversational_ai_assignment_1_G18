import re
from typing import Dict, Optional, Tuple


class NLUParser:
    """Rule- and regex-based Intent Classifier and Entity/Slot Extractor."""

    INTENT_PATTERNS = {
        "reset": [r"\b(reset|start over|clear|new comparison)\b"],
        "policy_query": [r"\b(clause|term|terms|policy|waive|waiver|explain|rule|how much is)\b"],
        "update_slot": [r"\b(change|actually|instead|update|make it|revise|what if)\b"],
        "compare_accounts": [r"\b(compare|cheapest|best|recommend|fee|fees|cost|balance|atm|wire|overdraft)\b"],
        "greeting": [r"^(hi|hello|hey|good morning|good evening)\b"],
        "help": [r"\b(help|what can you do|options)\b"],
    }

    def parse(self, text: str) -> Tuple[str, Dict[str, Optional[float]]]:
        cleaned = text.strip().lower()
        slots = self._extract_slots(cleaned)
        intent = self._classify_intent(cleaned, slots)
        return intent, slots

    def _classify_intent(self, text: str, slots: Dict[str, Optional[float]]) -> str:
        for intent, patterns in self.INTENT_PATTERNS.items():
            for pat in patterns:
                if re.search(pat, text):
                    # If user says "actually" with slots, prioritize update_slot
                    if intent == "policy_query" and slots:
                        return "compare_accounts"
                    return intent
        if slots:
            return "compare_accounts"
        return "unknown"

    def _extract_slots(self, text: str) -> Dict[str, Optional[float]]:
        slots: Dict[str, Optional[float]] = {}

        # Detect negative numbers explicitly so dialogue manager can reject them
        neg_match = re.search(r"-\s*\$?\d+(?:\.\d+)?", text)
        if neg_match:
            slots["invalid_negative"] = float(neg_match.group(0).replace("$", "").replace(" ", ""))
            return slots

        # Balance extraction (e.g., "balance of $2,000", "$3000 balance", "keep 1500")
        bal_match = re.search(
            r"(?:balance(?:\s+of|\s+is|\s+to)?\s*\$?|keep\s*\$?|have\s*\$?)(\d[\d,]*(?:\.\d+)?)",
            text,
        )
        if not bal_match:
            bal_match = re.search(r"\$(\d[\d,]*(?:\.\d+)?)", text)
        if bal_match:
            slots["balance"] = float(bal_match.group(1).replace(",", ""))

        # Out-of-network ATM withdrawals
        atm_match = re.search(r"(\d+)\s*(?:out[- ]of[- ]network\s+)?atm", text)
        if atm_match:
            slots["atm_withdrawals"] = int(atm_match.group(1))

        # Domestic wire transfers
        wire_match = re.search(r"(\d+)\s*(?:domestic\s+)?wire", text)
        if wire_match:
            slots["wire_transfers"] = int(wire_match.group(1))

        # Overdrafts
        od_match = re.search(r"(\d+)\s*overdraft", text)
        if od_match:
            slots["overdrafts"] = int(od_match.group(1))

        return slots