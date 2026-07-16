from typing import Optional
from uuid import UUID

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.vendor import Vendor


class VendorService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_vendor_by_id(self, vendor_id: UUID) -> Optional[Vendor]:
        result = await self.session.execute(select(Vendor).where(Vendor.id == vendor_id))
        return result.scalars().first()

    async def get_vendor_by_email(self, email: str) -> Optional[Vendor]:
        result = await self.session.execute(select(Vendor).where(Vendor.email == email))
        return result.scalars().first()

    async def upsert_vendor(self, email: str, data: dict) -> Vendor:
        vendor = await self.get_vendor_by_email(email)
        if vendor is None:
            vendor = Vendor(email=email)
            self.session.add(vendor)
        for field, value in data.items():
            if value is not None:
                setattr(vendor, field, value)
        await self.session.commit()
        await self.session.refresh(vendor)
        return vendor

    async def find_available_vendor(self, category: str | None = None) -> Optional[Vendor]:
        statement = select(Vendor).where(Vendor.availability_status == "AVAILABLE")
        if category:
            statement = statement.where(Vendor.category == category)
        statement = statement.order_by(desc(Vendor.rating))
        result = await self.session.execute(statement)
        vendor = result.scalars().first()
        if vendor:
            return vendor

        if category:
            statement = select(Vendor).where(Vendor.availability_status == "AVAILABLE").order_by(desc(Vendor.rating))
            result = await self.session.execute(statement)
            return result.scalars().first()

        return None

    async def assign_vendor(self, vendor: Vendor) -> None:
        vendor.availability_status = "BUSY"
        self.session.add(vendor)
        await self.session.commit()

