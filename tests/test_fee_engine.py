import json
from pathlib import Path
from src.fee_engine import FeeEngine


def load_accounts():
    data_path = Path(__file__).resolve().parent.parent / "data" / "mock_accounts.json"
    return json.loads(data_path.read_text(encoding="utf-8"))


def test_waiver_at_exact_threshold():
    engine = FeeEngine()
    accounts = load_accounts()
    state = {"balance": 1500.0, "atm_withdrawals": 0, "wire_transfers": 0, "overdrafts": 0}
    ranked = engine.compare_all(accounts, state)
    basic = next(item for item in ranked if item["account_id"] == "ACC_BASIC")
    assert basic["breakdown"]["maintenance_fee"] == 0.0
    assert basic["total_monthly_fee"] == 0.0


def test_ranking_with_atm_and_waiver():
    engine = FeeEngine()
    accounts = load_accounts()
    state = {"balance": 2000.0, "atm_withdrawals": 3, "wire_transfers": 1, "overdrafts": 0}
    ranked = engine.compare_all(accounts, state)
    assert [r["account_id"] for r in ranked] == ["ACC_DIGITAL", "ACC_BASIC", "ACC_PLUS"]
    assert ranked[0]["total_monthly_fee"] == 33.5
    assert len(ranked[0]["citations"]) == 4