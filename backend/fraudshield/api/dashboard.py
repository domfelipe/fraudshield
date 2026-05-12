from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from fraudshield.db import get_db
from fraudshield.auth import get_current_user
from fraudshield.schemas.dashboard import DashboardMetrics
from fraudshield.services.dashboard import get_metrics
import io
import csv

router = APIRouter(prefix="/api/v1/dashboard", tags=["Dashboard"])


@router.get("/metrics", response_model=DashboardMetrics)
async def get_dashboard_metrics(
    period: str = Query("24h"),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return await get_metrics(db, period)


@router.get("/report")
async def export_report(
    from_date: str = Query(...),
    to_date: str = Query(...),
    fmt: str = Query("csv", alias="format"),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    metrics = await get_metrics(db, "30d")

    if fmt == "csv":
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Metric", "Value"])
        writer.writerow(["Total Transactions", metrics["total_transactions"]])
        writer.writerow(["Total Alerts", metrics["total_alerts"]])
        writer.writerow(["Fraud Rate %", metrics["fraud_rate_pct"]])
        writer.writerow(["False Positive Rate %", metrics["false_positive_rate_pct"]])
        writer.writerow([])
        writer.writerow(["Status", "Count"])
        for status, count in metrics["alerts_by_status"].items():
            writer.writerow([status, count])
        writer.writerow([])
        writer.writerow(["Top Rules", "Alert Count"])
        for rule in metrics["top_triggering_rules"]:
            writer.writerow([rule["rule_name"], rule["alert_count"]])

        return StreamingResponse(
            io.BytesIO(output.getvalue().encode("utf-8")),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=fraudshield_report_{from_date}_{to_date}.csv"},
        )

    return {"status": "pdf_export_not_implemented_yet"}
