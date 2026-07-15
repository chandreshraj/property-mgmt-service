from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.vendor import Vendor


class VendorService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_vendor_by_id(self, vendor_id: UUID) -> Optional[Vendor]:
        result = await self.session.execute(select(Vendor).where(Vendor.id == vendor_id))
        return result.scalars().first()

    async def assign_vendor(self, vendor: Vendor, ticket_id: UUID) -> None:
        vendor.availability_status = "BUSY"
        self.session.add(vendor)
        await self.session.commit()
