from app.schemas.auth import LoginBody
from app.services import auth as service
from fastapi import APIRouter, Request

router = APIRouter(tags=["auth"])


@router.post("/login")
async def login(request: Request, body: LoginBody):
    return await service.login(request, body.model_dump(exclude_unset=True))
