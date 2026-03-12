from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID

import schemas, crud
from database import get_db
from worker import execute_rollout

router = APIRouter(
    prefix="/tenants",
    tags=["tenants"]
)

@router.post("/", response_model=schemas.TenantResponse)
def create_tenant(tenant: schemas.TenantCreate, db: Session = Depends(get_db)):
    return crud.create_tenant(db=db, tenant=tenant)

@router.get("/{tenant_id}", response_model=schemas.TenantResponse)
def read_tenant(tenant_id: UUID, db: Session = Depends(get_db)):
    db_tenant = crud.get_tenant(db, tenant_id=tenant_id)
    if db_tenant is None:
        raise HTTPException(status_code=404, detail="Tenant not found")
    return db_tenant

@router.post("/{tenant_id}/deployments", response_model=schemas.DeploymentResponse)
def trigger_deployment(tenant_id: UUID, deployment: schemas.DeploymentCreate, db: Session = Depends(get_db)):
    db_tenant = crud.get_tenant(db, tenant_id=tenant_id)
    if db_tenant is None:
        raise HTTPException(status_code=404, detail="Tenant not found")
        
    db_deploy = crud.create_deployment(db=db, tenant_id=tenant_id, deployment=deployment)
    
    # Send to Celery queue!
    execute_rollout.delay(str(db_deploy.id))
    
    return db_deploy

@router.get("/{tenant_id}/deployments/{deployment_id}", response_model=schemas.DeploymentResponse)
def get_deployment_status(tenant_id: UUID, deployment_id: UUID, db: Session = Depends(get_db)):
    # Simple check for now. In reality, we'd check tenant_id matches the deployment.
    db_deploy = crud.get_deployment(db, deployment_id=deployment_id)
    if db_deploy is None or db_deploy.tenant_id != tenant_id:
        raise HTTPException(status_code=404, detail="Deployment not found")
    return db_deploy
