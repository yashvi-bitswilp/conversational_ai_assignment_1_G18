from typing import Dict, List


class FeeEngine:
    """Deterministic monthly/annual fee calculator and account ranker."""

    def calculate_account_fees(self, account: Dict, usage: Dict) -> Dict:
        balance = float(usage.get("balance", 0.0))
        atm_count = int(usage.get("atm_withdrawals", 0))
        wire_count = int(usage.get("wire_transfers", 0))
        overdraft_count = int(usage.get("overdrafts", 0))

        if account["monthly_maintenance_fee"] == 0 or balance >= account["min_balance_waiver"]:
            maint_fee = 0.0
            maint_note = "Waived" if account["monthly_maintenance_fee"] > 0 else "No fee"
        else:
            maint_fee = account["monthly_maintenance_fee"]
            maint_note = f"Charged (balance < ${account['min_balance_waiver']:,.2f})"

        billable_atms = max(0, atm_count - account["free_out_of_network_atm"])
        atm_fee = billable_atms * account["out_of_network_atm_fee"]
        wire_fee = wire_count * account["domestic_wire_fee"]
        overdraft_fee = overdraft_count * account["overdraft_fee"]

        total_monthly = round(maint_fee + atm_fee + wire_fee + overdraft_fee, 2)
        total_annual = round(total_monthly * 12, 2)

        citations = [account["terms"]["maintenance"]]
        if atm_count > 0:
            citations.append(account["terms"]["atm"])
        if wire_count > 0:
            citations.append(account["terms"]["wire"])
        if overdraft_count > 0:
            citations.append(account["terms"]["overdraft"])

        return {
            "account_id": account["account_id"],
            "name": account["name"],
            "breakdown": {
                "maintenance_fee": maint_fee,
                "maintenance_status": maint_note,
                "atm_fee": atm_fee,
                "wire_fee": wire_fee,
                "overdraft_fee": overdraft_fee,
            },
            "total_monthly_fee": total_monthly,
            "total_annual_fee": total_annual,
            "citations": citations,
        }

    def compare_all(self, accounts: List[Dict], usage: Dict) -> List[Dict]:
        results = [self.calculate_account_fees(account, usage) for account in accounts]
        return sorted(results, key=lambda item: item["total_monthly_fee"])
