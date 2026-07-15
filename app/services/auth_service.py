import hashlib
from typing import Optional
from uuid import UUID

from app.core.security import create_access_token
from app.models.user import User
from app.repositories.user_repository import UserRepository


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def verify_password(password: str, hashed_password: str) -> bool:
    return hash_password(password) == hashed_password


class AuthService:
    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repository = user_repository

    async def authenticate(self, email: str, password: str) -> Optional[User]:
        user = await self.user_repository.get_by_email(email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    async def register_user(self, email: str, password: str, role: str) -> User:
        hashed_password = hash_password(password)
        user = User(email=email, hashed_password=hashed_password, role=role)
        return await self.user_repository.create(user)

    def create_token(self, user: User) -> str:
        return create_access_token(subject=str(user.id), role=user.role)
