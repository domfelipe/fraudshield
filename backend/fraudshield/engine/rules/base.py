from collections import namedtuple
from abc import ABC, abstractmethod

RuleResult = namedtuple("RuleResult", ["rule_id", "rule_name", "score", "triggered", "explanation"])


class BaseRule(ABC):
    def __init__(self, rule_id: str, name: str, weight: int):
        self.rule_id = rule_id
        self.name = name
        self.weight = weight

    @abstractmethod
    def evaluate(self, transaction, context: dict) -> RuleResult:
        ...


def make_rule_result(rule_id: str, rule_name: str, score: int, triggered: bool, explanation: str) -> RuleResult:
    return RuleResult(rule_id=rule_id, rule_name=rule_name, score=score, triggered=triggered, explanation=explanation)


class RuleEngine:
    def __init__(self, rules: list[BaseRule]):
        self.rules = rules

    def evaluate_all(self, transaction, context: dict) -> dict:
        triggered = []
        for rule in self.rules:
            result = rule.evaluate(transaction, context)
            if result.triggered:
                triggered.append(result)

        composite_score = min(sum(r.score for r in triggered), 100)
        return {"triggered_rules": triggered, "composite_score": composite_score}
