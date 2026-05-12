import asyncio
import uuid
from datetime import datetime, timezone, timedelta
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from fraudshield.config import settings
from fraudshield.models.base import Base
from fraudshield.models.transaction import Transaction
from fraudshield.models.rule import DetectionRule
from fraudshield.models.alert import FraudAlert
from fraudshield.models.audit import AuditLog
from fraudshield.engine.loader import load_active_rules
from fraudshield.engine.evaluator import evaluate_transaction
from fraudshield.services.detection import get_customer_context

TEST_DATABASE_URL = settings.DATABASE_URL.replace("fraudshield", "fraudshield_test")

DEFAULT_RULES = [
    {"name": "Valor atípico", "description": "Detecta transações com valor muito acima da média do cliente", "condition": "amount_rule", "weight": 30, "threshold": 0},
    {"name": "Local incomum", "description": "Detecta transações em locais distantes do padrão do cliente", "condition": "location_rule", "weight": 25, "threshold": 0},
    {"name": "Horário suspeito", "description": "Detecta transações noturnas de alto valor", "condition": "time_rule", "weight": 20, "threshold": 0},
    {"name": "Categoria rara", "description": "Detecta transações em categorias não usuais do cliente", "condition": "pattern_rule", "weight": 15, "threshold": 0},
    {"name": "Canal novo", "description": "Detecta transações em canais não habituais", "condition": "pattern_rule", "weight": 10, "threshold": 0},
]

SAMPLE_MERCHANTS = [
    ("Supermercado Bom Preço", "alimentação", -23.55, -46.63),
    ("Posto Shell", "transporte", -23.56, -46.64),
    ("Farmácia Saúde", "saúde", -23.54, -46.62),
    ("Livraria Cultura", "educação", -23.55, -46.63),
    ("Joalheria Luxo", "joalheria", -22.90, -43.20),
    ("Loja Importados", "eletrônicos", -22.91, -43.21),
    ("Hotel Premium SP", "hotelaria", -23.58, -46.68),
    ("Casa de Câmbio Rápido", "serviços financeiros", -23.57, -46.66),
]


async def seed():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as db:
        rules = []
        for rdata in DEFAULT_RULES:
            rule = DetectionRule(
                id=uuid.uuid4(), name=rdata["name"], description=rdata["description"],
                condition=rdata["condition"], weight=rdata["weight"],
                threshold=rdata["threshold"], is_active=True,
            )
            db.add(rule)
            rules.append(rule)
        await db.commit()

        loaded_rules = await load_active_rules(db)
        print(f"Seeded {len(loaded_rules)} active rules")

        base_time = datetime.now(timezone.utc) - timedelta(days=7)
        alert_count = 0

        for i in range(50):
            merchant_idx = i % len(SAMPLE_MERCHANTS)
            name, cat, lat, lon = SAMPLE_MERCHANTS[merchant_idx]

            is_suspicious = i < 20
            amount = 15000.0 if is_suspicious and i < 10 else (5000.0 if is_suspicious else 150.0)
            tx_lat = -22.90 if is_suspicious and i < 5 else lat
            tx_lon = -43.20 if is_suspicious and i < 5 else lon
            tx_hour = 3 if is_suspicious and i >= 5 and i < 10 else 14

            tx_time = base_time + timedelta(hours=i * 3)
            tx_time = tx_time.replace(hour=tx_hour)

            tx = Transaction(
                id=uuid.uuid4(), external_id=f"seed_tx_{i:04d}", amount=amount,
                merchant_name=name, merchant_category=cat,
                latitude=tx_lat, longitude=tx_lon,
                customer_id="tok_cust_001",
                channel="web" if i % 2 == 0 else "mobile",
                transaction_at=tx_time, ingested_at=tx_time,
                ruleset_version="default",
                raw_payload={"external_id": f"seed_tx_{i:04d}", "amount": amount},
            )
            db.add(tx)
            await db.flush()

            context = get_customer_context("tok_cust_001")
            result = await evaluate_transaction(tx, loaded_rules, context)
            score = result["score"]

            audit = AuditLog(
                trace_id=uuid.uuid4(), event_type="transaction_evaluated",
                actor="system",
                payload={"transaction_id": str(tx.id), "score": score, "triggered_rules": result["triggered_rules"]},
                ruleset_version="default",
            )
            db.add(audit)

            if score >= settings.ALERT_THRESHOLD:
                alert = FraudAlert(
                    transaction_id=tx.id, score=score,
                    triggered_rules=result["triggered_rules"],
                    explanation=result["explanation"],
                    status="pending" if i % 3 != 0 else ("confirmed" if i % 3 == 0 else "pending"),
                    created_at=tx_time,
                    ruleset_version="default",
                )
                db.add(alert)
                alert_count += 1

        await db.commit()
        print(f"Seeded 50 transactions, {alert_count} alerts generated")

    await engine.dispose()
    print("Seed complete!")


if __name__ == "__main__":
    asyncio.run(seed())
