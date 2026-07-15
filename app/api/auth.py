from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_user
from app.database.session import get_session
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.services.auth_service import AuthService

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: LoginRequest, session: AsyncSession = Depends(get_session)
) -> TokenResponse:
    repository = UserRepository(session)
    auth_service = AuthService(repository)
    user = await auth_service.authenticate(payload.email, payload.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
        )
    token = auth_service.create_token(user)
    return TokenResponse(access_token=token)


@router.post(
    "/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED
)
async def register(
    payload: RegisterRequest, session: AsyncSession = Depends(get_session)
) -> TokenResponse:
    repository = UserRepository(session)
    auth_service = AuthService(repository)
    user = await auth_service.register_user(
        payload.email, payload.password, payload.role
    )
    return TokenResponse(access_token=auth_service.create_token(user))


@router.get("/me")
async def me(current_user: dict = Depends(get_current_user)) -> dict:
    return current_user
