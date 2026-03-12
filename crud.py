from sqlalchemy.orm import Session
from uuid import UUID
import models, schemas

def get_tenant(db: Session, tenant_id: UUID):
    return db.query(models.Tenant).filter(models.Tenant.id == tenant_id).first()

def create_tenant(db: Session, tenant: schemas.TenantCreate):
    db_tenant = models.Tenant(
        name=tenant.name,
        k8s_namespace=tenant.k8s_namespace,
        helm_chart_repo=tenant.helm_chart_repo,
        default_values=tenant.default_values
    )
    db.add(db_tenant)
    db.commit()
    db.refresh(db_tenant)
    return db_tenant

def create_deployment(db: Session, tenant_id: UUID, deployment: schemas.DeploymentCreate):
    db_deploy = models.Deployment(
        tenant_id=tenant_id,
        chart_version=deployment.chart_version,
        canary_percentage=deployment.canary_percentage,
        helm_values=deployment.helm_values,
        status="QUEUED"
    )
    db.add(db_deploy)
    db.commit()
    db.refresh(db_deploy)
    return db_deploy

def get_deployment(db: Session, deployment_id: UUID):
    return db.query(models.Deployment).filter(models.Deployment.id == deployment_id).first()
