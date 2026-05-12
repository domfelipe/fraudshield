from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from fraudshield.db import get_db
from fraudshield.auth import get_current_user, RequireRole
from fraudshield.schemas.rule import DetectionRuleResponse, CreateRuleRequest, UpdateRuleRequest, TestRuleRequest, TestRuleResponse
from fraudshield.services.rules import list_rules, get_rule, create_rule, update_rule, activate_rule, deactivate_rule, test_rule

router = APIRouter(prefix="/api/v1/rules", tags=["Rules"])
require_admin = RequireRole("admin")


@router.get("/", response_model=list[DetectionRuleResponse])
async def list_rules_endpoint(
    is_active: bool | None = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    rules = await list_rules(db, is_active=is_active)
    return rules


@router.post("/", response_model=DetectionRuleResponse, status_code=201)
async def create_rule_endpoint(
    body: CreateRuleRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    return await create_rule(db, body.model_dump(), current_user)


@router.get("/{rule_id}", response_model=DetectionRuleResponse)
async def get_rule_endpoint(
    rule_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    rule = await get_rule(db, rule_id)
    if rule is None:
        raise HTTPException(status_code=404, detail="Rule not found")
    return rule


@router.put("/{rule_id}", response_model=DetectionRuleResponse)
async def update_rule_endpoint(
    rule_id: str,
    body: UpdateRuleRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    try:
        data = {k: v for k, v in body.model_dump().items() if v is not None}
        return await update_rule(db, rule_id, data, current_user)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/{rule_id}/activate")
async def activate_rule_endpoint(
    rule_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    try:
        await activate_rule(db, rule_id, current_user)
        return {"status": "activated"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{rule_id}/deactivate")
async def deactivate_rule_endpoint(
    rule_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    try:
        await deactivate_rule(db, rule_id, current_user)
        return {"status": "deactivated"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/{rule_id}/test", response_model=TestRuleResponse)
async def test_rule_endpoint(
    rule_id: str,
    body: TestRuleRequest = TestRuleRequest(),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    try:
        result = await test_rule(db, rule_id, body.days_back)
        return TestRuleResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
