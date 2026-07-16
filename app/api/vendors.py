from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import require_role
from app.database.session import get_session
from app.repositories.user_repository import UserRepository
from app.schemas.vendor import VendorRead, VendorUpdate
from app.services.vendor_service import VendorService

router = APIRouter()


@router.get("/me", response_model=VendorRead | None)
async def get_my_vendor_profile(
    session: AsyncSession = Depends(get_session),
    current_user: dict = Depends(require_role("VENDOR")),
):
    """Fetch the vendor service profile for the currently authenticated vendor user."""
    user_repo = UserRepository(session)
    user = await user_repo.get_by_id(current_user["id"])
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    service = VendorService(session)
    return await service.get_vendor_by_email(user.email)


@router.put("/me", response_model=VendorRead)
async def upsert_my_vendor_profile(
    payload: VendorUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: dict = Depends(require_role("VENDOR")),
):
    """Create or update the vendor service profile for the currently authenticated vendor user."""
    user_repo = UserRepository(session)
    user = await user_repo.get_by_id(current_user["id"])
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    service = VendorService(session)
    data = payload.model_dump(exclude_none=True)
    vendor = await service.upsert_vendor(user.email, data)
    return VendorRead.model_validate(vendor)


@router.get("/{vendor_id}", response_model=VendorRead)
async def get_vendor(
    vendor_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: dict = Depends(require_role("VENDOR", "ADMIN")),
):
    service = VendorService(session)
    vendor = await service.get_vendor_by_id(vendor_id)
    if not vendor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Vendor not found"
        )
    return vendor

