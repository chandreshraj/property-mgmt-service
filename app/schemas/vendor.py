from uuid import UUID

from pydantic import BaseModel, Field


class VendorCreate(BaseModel):
    name: str = Field(..., max_length=200)
    category: str = Field(..., max_length=100)
    service_area: str | None = Field(None, max_length=200)
    rating: float | None = None
    availability_status: str | None = Field(None, max_length=50)


class VendorRead(BaseModel):
    id: UUID
    name: str
    category: str
    service_area: str | None
    rating: float | None
    availability_status: str

    class Config:
        from_attributes = True
