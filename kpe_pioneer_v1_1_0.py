"""
Korea Peace & Energy Hub (KPE-TKN) - v1.1.0 Pioneer
Open-Source Conceptual Ledger, Diaspora Participation & 50/50 Benefit-Sharing Model
License: MIT
"""

from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, timezone
from typing import Dict, List
import hashlib
import json


VERSION = "1.1.0-Pioneer"


@dataclass
class ParticipantContribution:
    contributor_id: str
    category: str  # "diaspora_retail", "citizen_reserve", "institutional", "state_infra"
    amount_usd: Decimal
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass
class EnergyHubSettlement:
    period: str
    gross_revenue_usd: Decimal
    operating_cost_usd: Decimal
    debt_service_usd: Decimal
    safety_reserve_rate: Decimal = Decimal("0.10")  # 10% environmental & maintenance reserve

    def calculate_distribution(self) -> Dict[str, Decimal]:
        net_before_reserve = self.gross_revenue_usd - self.operating_cost_usd - self.debt_service_usd
        if net_before_reserve <= Decimal("0"):
            return {
                "net_before_reserve": net_before_reserve,
                "safety_reserve": Decimal("0.00"),
                "distributable_profit": Decimal("0.00"),
                "north_korea_share_50pct": Decimal("0.00"),
                "south_korea_share_50pct": Decimal("0.00"),
            }

        safety_reserve = (net_before_reserve * self.safety_reserve_rate).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        distributable = net_before_reserve - safety_reserve
        half_share = (distributable * Decimal("0.50")).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

        return {
            "net_before_reserve": net_before_reserve.quantize(Decimal("0.01")),
            "safety_reserve": safety_reserve,
            "distributable_profit": distributable.quantize(Decimal("0.01")),
            "north_korea_share_50pct": half_share,
            "south_korea_share_50pct": distributable - half_share,
        }


class KPEPioneerLedger:
    """
    Conceptual ledger for KPE-TKN (v1.1.0 Pioneer):
    - Mobilizes global Korean diaspora micro-contributions & household savings reserves
    - Tracks transparent project funding milestones
    - Enforces 50/50 bilateral energy hub benefit sharing
    """

    def __init__(self, token_price_usd: Decimal = Decimal("1.00")):
        self.version = VERSION
        self.token_price_usd = token_price_usd
        self.contributions: List[ParticipantContribution] = []
        self.token_balances: Dict[str, Decimal] = {}
        self.settlements: List[Dict] = []

    def contribute(self, contributor_id: str, category: str, amount_usd: Decimal) -> Dict[str, str]:
        if amount_usd <= Decimal("0"):
            raise ValueError("Contribution amount must be positive.")

        entry = ParticipantContribution(
            contributor_id=contributor_id,
            category=category,
            amount_usd=amount_usd,
        )
        self.contributions.append(entry)

        minted_tokens = (amount_usd / self.token_price_usd).quantize(
            Decimal("0.0001"), rounding=ROUND_HALF_UP
        )
        self.token_balances[contributor_id] = (
            self.token_balances.get(contributor_id, Decimal("0")) + minted_tokens
        )

        return {
            "version": self.version,
            "contributor_id": contributor_id,
            "category": category,
            "amount_usd": str(amount_usd),
            "minted_kpe_tkn": str(minted_tokens),
            "timestamp": entry.timestamp,
        }

    def record_hub_settlement(self, settlement: EnergyHubSettlement) -> Dict:
        dist = settlement.calculate_distribution()
        record = {
            "version": self.version,
            "period": settlement.period,
            "gross_revenue_usd": str(settlement.gross_revenue_usd),
            "operating_cost_usd": str(settlement.operating_cost_usd),
            "debt_service_usd": str(settlement.debt_service_usd),
            "distribution": {k: str(v) for k, v in dist.items()},
        }
        record["audit_sha256"] = hashlib.sha256(
            json.dumps(record, sort_keys=True).encode("utf-8")
        ).hexdigest()
        self.settlements.append(record)
        return record

    def summary(self) -> Dict:
        by_category: Dict[str, Decimal] = {}
        total_raised = Decimal("0.00")
        for c in self.contributions:
            by_category[c.category] = by_category.get(c.category, Decimal("0.00")) + c.amount_usd
            total_raised += c.amount_usd

        return {
            "project": "Korea Peace & Energy Hub (KPE-TKN)",
            "release": self.version,
            "total_mobilized_usd": str(total_raised),
            "breakdown_by_source_usd": {k: str(v) for k, v in by_category.items()},
            "total_participants": len(self.token_balances),
            "settlement_periods_recorded": len(self.settlements),
        }


if __name__ == "__main__":
    ledger = KPEPioneerLedger(token_price_usd=Decimal("1.00"))

    # Example mobilization from global Korean diaspora & citizen household savings
    ledger.contribute("diaspora_seoul_la_001", "diaspora_retail", Decimal("250.00"))
    ledger.contribute("diaspora_tokyo_014", "diaspora_retail", Decimal("500.00"))
    ledger.contribute("citizen_savings_pool_01", "citizen_reserve", Decimal("1500.00"))
    ledger.contribute("civic_energy_fund_02", "institutional", Decimal("25000.00"))

    # Example Q1 bilateral 50/50 energy hub settlement
    q1_hub = EnergyHubSettlement(
        period="2031-Q1",
        gross_revenue_usd=Decimal("12000000.00"),
        operating_cost_usd=Decimal("4500000.00"),
        debt_service_usd=Decimal("1500000.00"),
    )
    settlement_receipt = ledger.record_hub_settlement(q1_hub)

    print("=== KPE-TKN v1.1.0 Pioneer Summary ===")
    print(json.dumps(ledger.summary(), indent=2))
    print("\n=== 50/50 Energy Hub Settlement Audit Receipt ===")
    print(json.dumps(settlement_receipt, indent=2))
