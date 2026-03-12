from pydantic import BaseModel, ConfigDict
from typing import Dict, Any, Optional
from datetime import datetime
from uuid import UUID

class TenantBase(BaseModel):
    name: str
    k8s_namespace: str
    helm_chart_repo: str
    default_values: Dict[str, Any] = {}

class TenantCreate(TenantBase):
    pass

class TenantResponse(TenantBase):
    id: UUID
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class DeploymentBase(BaseModel):
    chart_version: str
    canary_percentage: int = 0
    rollback_to: Optional[UUID] = None
    helm_values: Dict[str, Any] = {}

class DeploymentCreate(DeploymentBase):
    pass

class DeploymentResponse(DeploymentBase):
    id: UUID
    tenant_id: UUID
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)
