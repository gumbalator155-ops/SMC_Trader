"""Risk settings for strategy and execution."""

from __future__ import annotations

from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class RiskSettings:
    """Risk settings reserved for future strategy and execution stages."""

    risk_per_trade: float = 0.01
    magic_number: int = 155_001
