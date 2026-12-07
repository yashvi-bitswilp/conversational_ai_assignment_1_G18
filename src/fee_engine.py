from typing import Any, Dict, List


class FeeEngine:
    """Deterministic fee calculator, waiver evaluator, and clause citation builder."""

    def _non_negative_float(self, state: Dict[str, Any], key: str, default: float = 0.0) -> float:
        val = state.get(key)
        if val is None:
            return default
        return max(0.0, float(val))

    def _non_negative_int(self, state: Dict[str, Any], key: str, default: int = 0) -> int:
        val = state.get(key)
        if val is None:
            return default
        return max(0, int(val))

    def calculate_breakdown(self, account: Dict[str, Any], state: Dict[str, Any]) -> Dict[str, Any]:
        balance = self._non_negative_float(state, "balance", 0.0)
        atm_count = self._non_negative_int(state, "atm_withdrawals", 0)
        wire_count = self._non_negative_int(state, "wire_transfers", 0)
        overdraft_count = self._non_negative_int(state, "overdrafts", 0)

        terms = account.get("terms", {})
        citations: List[str] = []

        # 1. Monthly maintenance fee & minimum-balance waiver
        base_maint = float(account.get("monthly_maintenance_fee", 0.0))
        min_bal_waiver = float(account.get("min_balance_waiver", 0.0))

        if base_maint <= 0.0:
            maintenance_fee = 0.0
            maintenance_status = "no maintenance fee"
        elif min_bal_waiver > 0.0 and balance >= min_bal_waiver:
            maintenance_fee = 0.0
            maintenance_status = f"waived >= ${min_bal_waiver:,.2f}"
        else:
            maintenance_fee = round(base_maint, 2)
            maintenance_status = "charged"

        if "maintenance" in terms:
            citations.append(terms["maintenance"])

        # 2. Out-of-network ATM fee (with monthly free allowance)
        free_atm = int(account.get("free_out_of_network_atm", 0))
        atm_rate = float(account.get("out_of_network_atm_fee", 0.0))
        billable_atm = max(0, atm_count - free_atm)
        atm_fee = round(billable_atm * atm_rate, 2)
        if "atm" in terms:
            citations.append(terms["atm"])

        # 3. Domestic wire transfer fee
        wire_rate = float(account.get("domestic_wire_fee", 0.0))
        wire_fee = round(wire_count * wire_rate, 2)
        if "wire" in terms:
            citations.append(terms["wire"])

        # 4. Overdraft fee
        overdraft_rate = float(account.get("overdraft_fee", 0.0))
        overdraft_fee = round(overdraft_count * overdraft_rate, 2)
        if "overdraft" in terms:
            citations.append(terms["overdraft"])

        total_monthly_fee = round(maintenance_fee + atm_fee + wire_fee + overdraft_fee, 2)
        total_annual_fee = round(total_monthly_fee * 12, 2)

        return {
            "account_id": account["account_id"],
            "name": account["name"],
            "total_monthly_fee": total_monthly_fee,
            "total_annual_fee": total_annual_fee,
            "breakdown": {
                "maintenance_fee": maintenance_fee,
                "maintenance_status": maintenance_status,
                "atm_fee": atm_fee,
                "billable_atm": billable_atm,
                "wire_fee": wire_fee,
                "overdraft_fee": overdraft_fee,
            },
            "citations": citations,
        }

    def compare_all(self, accounts: List[Dict[str, Any]], state: Dict[str, Any]) -> List[Dict[str, Any]]:
        results = [self.calculate_breakdown(acc, state) for acc in accounts]
        return sorted(
            results,
            key=lambda item: (item["total_monthly_fee"], item["account_id"]),
        )