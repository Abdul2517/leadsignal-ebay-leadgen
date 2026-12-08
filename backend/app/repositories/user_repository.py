from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import Session as SessionModel
from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    model = User

    async def get_by_email(self, email: str) -> User | None:
        result = await self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()


class SessionRepository(BaseRepository[SessionModel]):
    model = SessionModel

    async def get_by_jti(self, jti: str) -> SessionModel | None:
        result = await self.db.execute(
            select(SessionModel).where(SessionModel.refresh_token_jti == jti)
        )
        return result.scalar_one_or_none()

    async def revoke_all_for_user(self, user_id: str) -> None:
        result = await self.db.execute(
            select(SessionModel).where(
                SessionModel.user_id == user_id, SessionModel.revoked.is_(False)
            )
        )
        for session in result.scalars().all():
            session.revoked = True
        await self.db.flush()
