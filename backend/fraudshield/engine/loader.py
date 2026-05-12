from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fraudshield.models.rule import DetectionRule, RuleSnapshot
from fraudshield.engine.rules.amount import AmountAnomalyRule
from fraudshield.engine.rules.location import LocationAnomalyRule
from fraudshield.engine.rules.time import TimeBasedRule
from fraudshield.engine.rules.pattern import PatternAnomalyRule
from fraudshield.engine.rules.base import BaseRule, RuleEngine
import json

RULE_CLASS_MAP = {
    "amount": AmountAnomalyRule,
    "location": LocationAnomalyRule,
    "time": TimeBasedRule,
    "pattern": PatternAnomalyRule,
}

_active_rules_cache: list[BaseRule] | None = None
_ruleset_version: str | None = None


async def load_active_rules(db: AsyncSession) -> list[BaseRule]:
    global _active_rules_cache, _ruleset_version

    result = await db.execute(select(DetectionRule).where(DetectionRule.is_active == True))
    db_rules = result.scalars().all()

    rules = []
    for db_rule in db_rules:
        rule_type = db_rule.condition.split("_")[0] if "_" in db_rule.condition else "amount"
        rule_cls = RULE_CLASS_MAP.get(rule_type, AmountAnomalyRule)
        rule = rule_cls(rule_id=str(db_rule.id), name=db_rule.name, weight=db_rule.weight)
        rules.append(rule)

    _active_rules_cache = rules
    _ruleset_version = f"v{len(db_rules)}"
    return rules


def get_cached_rules() -> list[BaseRule]:
    return _active_rules_cache or []


def get_ruleset_version() -> str:
    return _ruleset_version or "default"


async def reload_rules(db: AsyncSession):
    global _active_rules_cache, _ruleset_version
    await load_active_rules(db)

    rules_data = [
        {"id": r.rule_id, "name": r.name, "weight": r.weight} for r in (_active_rules_cache or [])
    ]
    snapshot = RuleSnapshot(version=_ruleset_version or "v1", rules_json=json.dumps(rules_data))
    db.add(snapshot)
    await db.commit()
