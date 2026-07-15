from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_session
from app.models.tenant import Tenant
from app.repositories.tenant_repository import TenantRepository
from app.schemas.tenant import TenantCreate, TenantRead

router = APIRouter()


@router.post("/", response_model=TenantRead, status_code=status.HTTP_201_CREATED)
async def create_tenant(
    payload: TenantCreate, session: AsyncSession = Depends(get_session)
) -> TenantRead:
    repository = TenantRepository(session)
    tenant = Tenant(**payload.model_dump())
    created = await repository.create(tenant)
    return created


@router.get("/", response_model=List[TenantRead])
async def list_tenants(
    session: AsyncSession = Depends(get_session),
) -> List[TenantRead]:
    repository = TenantRepository(session)
    tenants = await repository.list()
    return tenants


@router.get("/{tenant_id}", response_model=TenantRead)
async def get_tenant(
    tenant_id: str, session: AsyncSession = Depends(get_session)
) -> TenantRead:
    repository = TenantRepository(session)
    tenant = await repository.get_by_id(tenant_id)
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found"
        )
    return tenant
