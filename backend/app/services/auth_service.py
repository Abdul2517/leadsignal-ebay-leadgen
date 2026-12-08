from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import (
    TokenError,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.repositories.user_repository import SessionRepository, UserRepository
from app.schemas.auth import TokenPair, UserCreate


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.users = UserRepository(db)
        self.sessions = SessionRepository(db)

    async def register(self, payload: UserCreate) -> User:
        existing = await self.users.get_by_email(payload.email)
        if existing:
            raise ConflictError("An account with this email already exists.")
        user = await self.users.create(
            email=payload.email,
            hashed_password=hash_password(payload.password),
            full_name=payload.full_name,
        )
        return user

    async def authenticate(self, email: str, password: str) -> User:
        user = await self.users.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedError("Invalid email or password.")
        if not user.is_active:
            raise UnauthorizedError("This account has been deactivated.")
        user.last_login_at = datetime.now(timezone.utc)
        await self.db.flush()
        return user

    async def issue_tokens(self, user: User, user_agent: str | None, ip_address: str | None) -> TokenPair:
        access_token = create_access_token(user.id, extra_claims={"role": user.role.value})
        refresh_token = create_refresh_token(user.id)
        claims = decode_token(refresh_token)
        await self.sessions.create(
            user_id=user.id,
            refresh_token_jti=claims["jti"],
            user_agent=user_agent,
            ip_address=ip_address,
            expires_at=datetime.fromtimestamp(claims["exp"], tz=timezone.utc),
        )
        return TokenPair(access_token=access_token, refresh_token=refresh_token)

    async def refresh(self, refresh_token: str) -> TokenPair:
        try:
            claims = decode_token(refresh_token)
        except TokenError as exc:
            raise UnauthorizedError("Invalid or expired refresh token.") from exc

        if claims.get("type") != "refresh":
            raise UnauthorizedError("Invalid token type.")

        session = await self.sessions.get_by_jti(claims["jti"])
        if not session or session.revoked:
            raise UnauthorizedError("This session has been revoked. Please log in again.")
        if session.expires_at < datetime.now(timezone.utc):
            raise UnauthorizedError("Refresh token has expired.")

        user = await self.users.get(claims["sub"])
        if not user or not user.is_active:
            raise UnauthorizedError("User account is unavailable.")

        # rotate: revoke old session, issue new pair
        session.revoked = True
        await self.db.flush()
        return await self.issue_tokens(user, session.user_agent, session.ip_address)

    async def logout(self, refresh_token: str) -> None:
        try:
            claims = decode_token(refresh_token)
        except TokenError:
            return
        session = await self.sessions.get_by_jti(claims.get("jti", ""))
        if session:
            session.revoked = True
            await self.db.flush()

    async def logout_all(self, user_id: str) -> None:
        await self.sessions.revoke_all_for_user(user_id)
