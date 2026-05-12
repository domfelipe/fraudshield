from fraudshield.engine.rules.base import BaseRule, RuleEngine
from fraudshield.engine.explainer import generate_composite_explanation


async def evaluate_transaction(transaction, rules: list[BaseRule], context: dict) -> dict:
    engine = RuleEngine(rules)
    result = engine.evaluate_all(transaction, context)

    triggered = result["triggered_rules"]
    composite_score = result["composite_score"]
    explanation = generate_composite_explanation(triggered, composite_score)

    triggered_data = [
        {
            "rule_id": r.rule_id,
            "rule_name": r.rule_name,
            "score": r.score,
            "explanation": r.explanation,
        }
        for r in triggered
    ]

    return {"score": composite_score, "triggered_rules": triggered_data, "explanation": explanation}
