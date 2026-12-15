from fastapi import Depends, HTTPException, Request, Security
from fastapi.security import APIKeyHeader

from app.repositories.users import find_user

authorization = APIKeyHeader(name="Authorization", auto_error=False)
ROLES = {"Developer", "SuperAdmin", "Admin", "User"}


async def require_token(request: Request, value: str = Security(authorization)):
    parts = (value or "").split()
    if len(parts) != 2:
        raise HTTPException(401, "Expected Authorization header with scheme and token")
    user = await find_user(request.app.state.mongo, parts[1])
    if not user:
        raise HTTPException(401, "Invalid or expired token")
    request.state.user = user
    return user


async def require_role(user: dict = Depends(require_token)):
    if user.get("role") not in ROLES:
        raise HTTPException(403, "Insufficient permissions")
    return user
