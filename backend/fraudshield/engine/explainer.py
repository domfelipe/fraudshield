from fraudshield.engine.rules.base import RuleResult


def generate_composite_explanation(triggered_rules: list[RuleResult], composite_score: int) -> str:
    if not triggered_rules:
        return "Nenhuma regra de fraude foi acionada para esta transação."

    n = len(triggered_rules)
    parts = [f"Transação sinalizada por {n} regra(s):"]
    for r in triggered_rules:
        parts.append(f"• {r.rule_name} (+{r.score}): {r.explanation}")
    parts.append(f"Score composto: {composite_score}/100.")
    return "\n".join(parts)
