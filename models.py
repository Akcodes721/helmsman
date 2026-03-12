from sqlalchemy import Column, String, JSON, DateTime, Integer, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime
from database import Base

class Tenant(Base):
    __tablename__ = "tenants"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, unique=True, index=True, nullable=False)
    k8s_namespace = Column(String, unique=True, nullable=False)
    helm_chart_repo = Column(String, nullable=False)
    default_values = Column(JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)

class Deployment(Base):
    __tablename__ = "deployments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    chart_version = Column(String, nullable=False)
    status = Column(String, default="QUEUED", index=True) # QUEUED, COMPLETED, FAILED, ROLLING_BACK, ROLLED_BACK
    canary_percentage = Column(Integer, default=0)
    rollback_to = Column(UUID(as_uuid=True), ForeignKey("deployments.id"), nullable=True)
    helm_values = Column(JSON, default={})
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
