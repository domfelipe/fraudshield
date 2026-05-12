import math
from fraudshield.engine.rules.base import BaseRule, make_rule_result, RuleResult


def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


class LocationAnomalyRule(BaseRule):
    def evaluate(self, transaction, context: dict) -> RuleResult:
        if transaction.latitude is None or transaction.longitude is None:
            return make_rule_result(self.rule_id, self.name, 0, False, "Dados de localização indisponíveis")

        profile = context.get("customer_profile", {})
        home_lat = profile.get("home_latitude")
        home_lon = profile.get("home_longitude")

        if home_lat is None or home_lon is None:
            return make_rule_result(self.rule_id, self.name, 0, False, "Sem localização de referência do cliente")

        distance = haversine(float(transaction.latitude), float(transaction.longitude), float(home_lat), float(home_lon))

        if distance > 100:
            return make_rule_result(
                self.rule_id,
                self.name,
                self.weight,
                True,
                f"Transação realizada a {distance:.0f} km da região habitual do cliente",
            )

        return make_rule_result(self.rule_id, self.name, 0, False, "Localização dentro do padrão do cliente")
