from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import client_ip, get_current_user
from app.db.session import get_db
from app.models.user import User
from app.repositories.misc_repository import AuditLogRepository
from app.schemas.auth import (
    ChangePasswordRequest,
    RefreshRequest,
    TokenPair,
    UserCreate,
    UserLogin,
    UserRead,
)
from app.core.security import verify_password, hash_password
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserRead, status_code=201)
async def register(request: Request, payload: UserCreate, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    user = await service.register(payload)
    await AuditLogRepository(db).log("auth.register", user_id=user.id, ip_address=client_ip(request))
    await db.commit()
    return user


@router.post("/login", response_model=TokenPair)
async def login(request: Request, payload: UserLogin, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    user = await service.authenticate(payload.email, payload.password)
    tokens = await service.issue_tokens(user, request.headers.get("user-agent"), client_ip(request))
    await AuditLogRepository(db).log("auth.login", user_id=user.id, ip_address=client_ip(request))
    await db.commit()
    return tokens


@router.post("/refresh", response_model=TokenPair)
async def refresh(payload: RefreshRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    tokens = await service.refresh(payload.refresh_token)
    await db.commit()
    return tokens


@router.post("/logout", status_code=204)
async def logout(payload: RefreshRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    await service.logout(payload.refresh_token)
    await db.commit()


@router.post("/logout-all", status_code=204)
async def logout_all(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    await service.logout_all(user.id)
    await db.commit()


@router.get("/me", response_model=UserRead)
async def me(user: User = Depends(get_current_user)):
    return user


@router.post("/change-password", status_code=204)
async def change_password(
    payload: ChangePasswordRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from app.core.exceptions import UnauthorizedError

    if not verify_password(payload.current_password, user.hashed_password):
        raise UnauthorizedError("Current password is incorrect.")
    user.hashed_password = hash_password(payload.new_password)
    await db.commit()