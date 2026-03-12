import random
from typing import Dict

def simulate_health_check(deployment_id: str) -> Dict[str, any]:
    """
    Simulates querying Prometheus/K8s for deployment health.
    Returns a dict with success status and metrics.
    """
    # 85% chance of success to make it interesting
    is_healthy = random.random() < 0.85
    
    return {
        "healthy": is_healthy,
        "metrics": {
            "error_rate": random.uniform(0, 0.05) if is_healthy else random.uniform(0.1, 0.5),
            "p99_latency_ms": random.randint(100, 400) if is_healthy else random.randint(1000, 5000),
            "cpu_usage": "45%",
            "memory_usage": "256Mi"
        }
    }
