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

@celery_app.task(name="deployments.execute_rollout", bind=True)
def execute_rollout(self, deployment_id: str):
    """
    Initiates the deployment process. 
    If canary_percentage > 0, starts a canary rollout.
    """
    db = SessionLocal()
    try:
        deploy = db.query(models.Deployment).filter(models.Deployment.id == deployment_id).first()
        if not deploy:
            return
            
        print(f"[{deployment_id}] Starting rollout sequence...")
        
        if deploy.canary_percentage > 0:
            deploy.status = "CANARY_DEPLOYING"
            db.commit()
            
            # Simulate Helm canary deploy
            time.sleep(3)
            
            deploy.status = "CANARY_LIVE"
            db.commit()
            
            # Schedule first health check in 10 seconds
            check_canary_health.apply_async(args=[deployment_id, 1], countdown=10)
            print(f"[{deployment_id}] Canary live at {deploy.canary_percentage}%. Health monitoring started.")
        else:
            deploy.status = "DEPLOYING"
            db.commit()
            time.sleep(5)
            deploy.status = "LIVE"
            deploy.completed_at = datetime.utcnow()
            db.commit()
            print(f"[{deployment_id}] Full rollout completed.")
            
    except Exception as exc:
        print(f"Rollout failed: {exc}")
        db.rollback()
    finally:
        db.close()

@celery_app.task(name="deployments.check_canary_health")
def check_canary_health(deployment_id: str, attempt: int):
    """
    Polls health signals. If healthy for N attempts, promotes to LIVE.
    If unhealthy, triggers auto-rollback.
    """
    from health import simulate_health_check
    MAX_ATTEMPTS = 3
    
    db = SessionLocal()
    try:
        deploy = db.query(models.Deployment).filter(models.Deployment.id == deployment_id).first()
        if not deploy or deploy.status != "CANARY_LIVE":
            return

        result = simulate_health_check(deployment_id)
        metrics = result["metrics"]
        
        if result["healthy"]:
            print(f"[{deployment_id}] Health Check #{attempt} PASSED. (Error Rate: {metrics['error_rate']:.2%}, P99: {metrics['p99_latency_ms']}ms)")
            
            if attempt < MAX_ATTEMPTS:
                # Schedule next check
                check_canary_health.apply_async(args=[deployment_id, attempt + 1], countdown=15)
            else:
                # Promote to 100%
                print(f"[{deployment_id}] All health gates passed. Promoting to 100% LIVE...")
                deploy.status = "PROMOTING"
                db.commit()
                time.sleep(3) # Simulate full shift
                deploy.status = "LIVE"
                deploy.completed_at = datetime.utcnow()
                db.commit()
        else:
            print(f"[{deployment_id}] Health Check #{attempt} FAILED! (Error Rate: {metrics['error_rate']:.2%}, P99: {metrics['p99_latency_ms']}ms)")
            trigger_rollback.apply_async(args=[deployment_id, "Health check failure"])
            
    finally:
        db.close()

@celery_app.task(name="deployments.trigger_rollback")
def trigger_rollback(deployment_id: str, reason: str):
    """
    Reverts to the previous stable version.
    """
    db = SessionLocal()
    try:
        deploy = db.query(models.Deployment).filter(models.Deployment.id == deployment_id).first()
        if not deploy:
            return

        print(f"[{deployment_id}] !!! AUTO-ROLLBACK TRIGGERED !!! Reason: {reason}")
        deploy.status = "ROLLING_BACK"
        db.commit()
        
        # Simulate Helm rollback command
        time.sleep(5)
        
        deploy.status = "ROLLED_BACK"
        deploy.completed_at = datetime.utcnow()
        db.commit()
        print(f"[{deployment_id}] Rollback successful. Service restored to previous state.")
        
    finally:
        db.close()
