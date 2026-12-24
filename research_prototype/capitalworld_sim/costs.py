"""FIN-03: itemised trading costs from dated rules. Amounts are Decimal ringgit."""

from dataclasses import dataclass
from datetime import date
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

SEN = Decimal("0.01")


def to_sen(amount):
    return amount.quantize(SEN, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class FeeRule:
    valid_from: date
    valid_to: date
    brokerage_rate: Decimal
    brokerage_min: Decimal
    clearing_rate: Decimal
    clearing_cap: Decimal
    stamp_rate: Decimal
    stamp_cap: Decimal
    stamp_step: Decimal = Decimal("1000")  # duty is charged per RM1,000 or part of it
    half_spread: Decimal = Decimal("0")


def rule_on(rules, day):
    matches = [r for r in rules if r.valid_from <= day <= r.valid_to]
    if len(matches) != 1:
        raise LookupError(f"{len(matches)} fee rules apply on {day}; exactly one is required")
    return matches[0]


def trading_cost(rules, day, value, daily_value=None):
    if value <= 0:
        raise ValueError("trade value must be positive")
    if daily_value is not None and value > daily_value / 10:
        raise ValueError("trade exceeds 10% of average daily value")
    rule = rule_on(rules, day)
    steps = (value / rule.stamp_step).to_integral_value(rounding=ROUND_CEILING)
    items = {
        "brokerage": to_sen(max(rule.brokerage_min, rule.brokerage_rate * value)),
        "clearing": to_sen(min(rule.clearing_cap, rule.clearing_rate * value)),
        "stamp": to_sen(min(rule.stamp_cap, rule.stamp_rate * steps * rule.stamp_step)),
        "spread": to_sen(rule.half_spread * value),
    }
    items["total"] = sum(items.values())
    return items
