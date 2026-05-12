from fraudshield.engine.rules.base import BaseRule, make_rule_result, RuleResult


class AmountAnomalyRule(BaseRule):
    def evaluate(self, transaction, context: dict) -> RuleResult:
        profile = context.get("customer_profile", {})
        avg = profile.get("avg_amount_30d")

        if avg is None or float(avg) <= 0:
            return make_rule_result(self.rule_id, self.name, 0, False, "Sem histórico do cliente para comparação")

        tx_amount = float(transaction.amount)
        ratio = tx_amount / float(avg)

        if ratio > 3:
            score = min(int(ratio * self.weight / 10), self.weight)
            return make_rule_result(
                self.rule_id,
                self.name,
                score,
                True,
                f"Valor de R$ {tx_amount:,.2f} é {ratio:.1f}x acima da média de R$ {float(avg):,.2f} do cliente nos últimos 30 dias",
            )

        return make_rule_result(self.rule_id, self.name, 0, False, "Valor dentro do padrão do cliente")
