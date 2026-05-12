from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fraudshield.auth import create_token

router = APIRouter(prefix="/api/v1/auth", tags=["Auth"])


@router.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    email = form_data.username
    role = "analyst"
    if "admin" in email:
        role = "admin"
    elif "senior" in email:
        role = "senior"

    token = create_token({"sub": email, "email": email, "role": role})
    return {"access_token": token, "token_type": "bearer", "role": role}
