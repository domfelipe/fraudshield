from datetime import timezone
from fraudshield.engine.rules.base import BaseRule, make_rule_result, RuleResult


class TimeBasedRule(BaseRule):
    def evaluate(self, transaction, context: dict) -> RuleResult:
        if transaction.transaction_at is None:
            return make_rule_result(self.rule_id, self.name, 0, False, "Timestamp da transação indisponível")

        if transaction.transaction_at.tzinfo is None:
            tx_hour = transaction.transaction_at.hour
        else:
            tx_hour = transaction.transaction_at.astimezone(timezone.utc).hour

        local_hour = (tx_hour - 3) % 24

        is_night = 0 <= local_hour <= 5
        is_high_amount = float(transaction.amount) > 500

        profile = context.get("customer_profile", {})
        night_pct = profile.get("night_transactions_pct", 50)

        triggered = False
        reasons = []

        if is_night and is_high_amount:
            triggered = True
            reasons.append(f"Transação de alto valor (R$ {float(transaction.amount):,.2f}) em horário noturno ({local_hour}h)")

        if is_night and float(night_pct) < 10:
            triggered = True
            reasons.append(f"Transação noturna ({local_hour}h) atípica para este cliente (apenas {float(night_pct):.0f}% das transações são noturnas)")

        if triggered:
            score = min(self.weight, 50)
            return make_rule_result(self.rule_id, self.name, score, True, "; ".join(reasons))

        return make_rule_result(self.rule_id, self.name, 0, False, "Horário da transação dentro do padrão")
