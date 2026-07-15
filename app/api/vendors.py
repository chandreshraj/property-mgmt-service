from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import require_role
from app.database.session import get_session
from app.services.vendor_service import VendorService

router = APIRouter()


@router.get("/{vendor_id}")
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
