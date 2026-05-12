from fraudshield.engine.rules.base import BaseRule, make_rule_result, RuleResult


class PatternAnomalyRule(BaseRule):
    def evaluate(self, transaction, context: dict) -> RuleResult:
        profile = context.get("customer_profile", {})
        common_categories = profile.get("common_categories", [])
        common_channels = profile.get("common_channels", [])

        triggered = False
        reasons = []

        if common_categories and transaction.merchant_category not in common_categories:
            triggered = True
            reasons.append(f"Categoria '{transaction.merchant_category}' não faz parte do padrão de consumo habitual do cliente")

        if common_channels and transaction.channel not in common_channels:
            triggered = True
            reasons.append(f"Canal '{transaction.channel}' não utilizado habitualmente pelo cliente")

        if triggered:
            score = min(self.weight, 40)
            return make_rule_result(self.rule_id, self.name, score, True, "; ".join(reasons))

        return make_rule_result(self.rule_id, self.name, 0, False, "Padrão de consumo dentro do habitual")
