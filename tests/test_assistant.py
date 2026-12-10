import pytest

from src.knowledge_base import KnowledgeBase
from src.nlu import NLUParser
from src.fee_engine import FeeEngine
from src.dialogue_manager import DialogueManager


@pytest.fixture
def dm():
    return DialogueManager(
        KnowledgeBase("data/mock_accounts.json"),
        NLUParser(),
        FeeEngine(),
    )


# 5 core scenarios

def test_uc1_full_single_turn_comparison(dm):
    res = dm.handle_message("s1", "Compare accounts for $2,000 balance and 3 ATM withdrawals")
    assert "ZeroFee Digital Checking" in res["response"]
    assert "$3.50/mo" in res["response"]
    assert "Clause 3.2" in res["response"]


def test_uc2_multi_turn_missing_slot_clarification(dm):
    r1 = dm.handle_message("s2", "I keep a balance of $1,000")
    assert "ATM withdrawals" in r1["response"]

    r2 = dm.handle_message("s2", "I make 2 ATM withdrawals per month")
    assert "ZeroFee Digital Checking" in r2["response"]
    assert "$0.00/mo" in r2["response"]


def test_uc3_user_correction_updates_recommendation(dm):
    dm.handle_message("s3", "Compare accounts for $1,000 balance and 4 ATM withdrawals")
    r2 = dm.handle_message("s3", "Actually, change my balance to $5,500")
    assert "Everyday Plus Checking" in r2["response"]
    assert "$0.00/mo" in r2["response"]
    assert "Clause 2.1" in r2["response"]


def test_uc4_policy_term_lookup(dm):
    res = dm.handle_message("s4", "What is the overdraft policy and clause?")
    assert "Clause 3.4" in res["response"] or "Clause 1.4" in res["response"]


def test_uc5_session_reset(dm):
    dm.handle_message("s5", "Compare $3,000 balance and 1 ATM")
    r_reset = dm.handle_message("s5", "reset")
    assert "Session cleared" in r_reset["response"]
    assert r_reset["state"]["balance"] is None


# 3 negative / edge-case tests

def test_edge1_negative_balance_rejected(dm):
    res = dm.handle_message("e1", "My balance is -$500")
    assert "cannot be negative" in res["response"]


def test_edge2_empty_input_handled(dm):
    res = dm.handle_message("e2", "   ")
    assert "Please enter a question" in res["response"]


def test_edge3_out_of_domain_query(dm):
    res = dm.handle_message("e3", "Book me a flight to Mumbai tomorrow")
    assert "didn't quite catch that" in res["response"]
