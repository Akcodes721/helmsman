import os
from celery import Celery
import time
from database import SessionLocal
import models

REDIS_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "helmsman_worker",
    broker=REDIS_URL,
    backend=REDIS_URL
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

@celery_app.task(name="deployments.execute_rollout", bind=True, max_retries=3)
def execute_rollout(self, deployment_id: str):
    """
    Simulates the actual Helm deployment process.
    In Phase 2, this will call out to K8s/Helm APIs.
    """
    print(f"[{self.request.id}] Starting deployment {deployment_id}")
    
    db = SessionLocal()
    try:
        deploy = db.query(models.Deployment).filter(models.Deployment.id == deployment_id).first()
        if not deploy:
            print(f"Deployment {deployment_id} not found!")
            return
            
        # Update status to deploying
        deploy.status = "CANARY_DEPLOYING" if deploy.canary_percentage > 0 else "DEPLOYING"
        db.commit()
        
        # Simulate work (helm upgrade --install)
        time.sleep(5)
        
        # In a real scenario, we'd start health checks here. For Phase 1, we just complete it.
        deploy.status = "LIVE"
        db.commit()
        
        print(f"[{self.request.id}] Deployment {deployment_id} completed successfully.")
        return {"status": "success", "deployment_id": deployment_id}
        
    except Exception as exc:
        print(f"Deployment failed: {exc}")
        db.rollback()
        # Retry with exponential backoff if failed
        raise self.retry(exc=exc, countdown=2 ** self.request.retries * 30)
    finally:
        db.close()
