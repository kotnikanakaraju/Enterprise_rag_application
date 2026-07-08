from fastapi import FastAPI, Depends, Header
from common.config import get_settings
from common.logger import get_logger
from common.exceptions import register_exception_handlers, UnauthorizedError
from app.models import LoginRequest, TokenResponse
from app.auth import authenticate_user, create_access_token, decode_access_token

settings = get_settings()
logger = get_logger("auth-service", settings.LOG_LEVEL)

app = FastAPI(title="Auth Service", version="1.0.0")
register_exception_handlers(app)


@app.get("/health")
def health():
    return {"status": "ok", "service": "auth-service"}


@app.post("/api/v1/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest):
    user = authenticate_user(payload.username, payload.password)
    token, expires_in = create_access_token(user["username"], user["tenant_id"], user["roles"])
    logger.info(f"User '{payload.username}' logged in")
    return TokenResponse(access_token=token, expires_in=expires_in)


@app.get("/api/v1/auth/verify")
def verify(authorization: str = Header(...)):
    token = authorization.replace("Bearer ", "")
    claims = decode_access_token(token)
    return {"valid": True, "claims": claims}
