from typing import Dict, Any

SCENARIOS: Dict[str, Dict[str, Any]] = {
    "db_pool_exhaustion": {
        "scenario_key": "db_pool_exhaustion",
        "title": "PostgreSQL Connection Pool Starvation & 504 Gateway Timeouts",
        "severity": "P0_CRITICAL",
        "affected_service": "payments-checkout-service",
        "environment": "production-us-east-1",
        "telemetry_logs": [
            "[2026-12-01 03:14:02.102] ERROR [payments.db] sqlalchemy.exc.TimeoutError: QueuePool limit of size 20 overflow 10 reached, connection timed out, timeout 30.00",
            "[2026-12-01 03:14:02.450] ERROR [gunicorn.error] Worker timeout (pid:4981) handling GET /api/v1/checkout/session",
            "[2026-12-01 03:14:03.110] WARN  [ingress.nginx] 504 Gateway Timeout upstream server response delayed > 60000ms",
            "[2026-12-01 03:14:04.890] ALERT [datadog.monitor] P99 Latency spiked from 120ms to 32,400ms (Threshold: 500ms)",
            "[2026-12-01 03:14:05.120] CRIT  [pagerduty] Triggered P0 Alert: Checkout API Error Rate > 48.5%"
        ],
        "metrics_snapshot": {
            "p99_latency_ms": 32400,
            "error_rate_percent": 48.5,
            "active_db_connections": 30,
            "max_db_connections": 30,
            "cpu_utilization": 89.2,
            "memory_usage_mb": 1420
        },
        "target_file": "services/checkout_manager.py",
        "culprit_code": """# services/checkout_manager.py
async def process_checkout(session_id: str, db: Session):
    # BUG: Connection is acquired from pool without context manager or finally block
    conn = db.get_engine().connect()
    result = conn.execute(f"SELECT * FROM orders WHERE session_id = '{session_id}'")
    order = result.fetchone()
    
    if not order:
        return {"error": "Order not found"} # LEAK: conn is never closed!
        
    # Process payment...
    return {"status": "success", "order_id": order.id}""",
        "fix_diff": """--- services/checkout_manager.py
+++ services/checkout_manager.py
@@ -1,10 +1,10 @@
 async def process_checkout(session_id: str, db: Session):
-    conn = db.get_engine().connect()
-    result = conn.execute(f"SELECT * FROM orders WHERE session_id = '{session_id}'")
-    order = result.fetchone()
-    
-    if not order:
-        return {"error": "Order not found"}
-        
-    return {"status": "success", "order_id": order.id}
+    with db.get_engine().connect() as conn:
+        stmt = select(Order).where(Order.session_id == session_id)
+        order = conn.execute(stmt).scalar_one_or_none()
+        
+        if not order:
+            return {"error": "Order not found"}
+            
+        return {"status": "success", "order_id": order.id}""",
        "root_cause": {
            "file_path": "services/checkout_manager.py",
            "function_name": "process_checkout",
            "line_number": 8,
            "culprit_commit": "e81f9b2 (feat: optimize checkout query performance)",
            "culprit_author": "dev-intern@fintech.io",
            "failure_category": "Resource Leak (DB Connection Starvation)",
            "technical_explanation": "Raw database connection acquired via `get_engine().connect()` was not wrapped in an async context manager. Early return on order 404 bypassed `conn.close()`, starving the 20-connection pool in under 90 seconds under high traffic."
        }
    },

    "redis_oom_cache": {
        "scenario_key": "redis_oom_cache",
        "title": "Redis Out-Of-Memory (OOM) Crash & Auth Token Invalidation Wave",
        "severity": "P1_HIGH",
        "affected_service": "auth-gateway-service",
        "environment": "production-eu-west-1",
        "telemetry_logs": [
            "[2026-12-01 02:40:11.201] ERROR [redis.client] redis.exceptions.ResponseError: OOM command not allowed when used memory > 'maxmemory'",
            "[2026-12-01 02:40:11.590] ERROR [auth.jwt] Failed to write token blacklist into Redis cluster, rejecting session validation",
            "[2026-12-01 02:40:12.110] WARN  [api.gateway] 401 Unauthorized wave: 8,200 active users logged out",
            "[2026-12-01 02:40:13.400] ALERT [datadog] Redis Memory Usage: 100.0% (4096MB / 4096MB)"
        ],
        "metrics_snapshot": {
            "p99_latency_ms": 1850,
            "error_rate_percent": 34.2,
            "active_db_connections": 12,
            "max_db_connections": 50,
            "cpu_utilization": 94.1,
            "memory_usage_mb": 4096
        },
        "target_file": "core/cache_manager.py",
        "culprit_code": """# core/cache_manager.py
async def cache_revoked_token(jti: str, user_id: str):
    # BUG: Missing TTL/EXPIRE timestamp on revoked token entries
    await redis_client.set(f"blacklist:{jti}", user_id)
    # Memory fills up infinitely without eviction policy""",
        "fix_diff": """--- core/cache_manager.py
+++ core/cache_manager.py
@@ -1,3 +1,3 @@
 async def cache_revoked_token(jti: str, user_id: str):
-    await redis_client.set(f"blacklist:{jti}", user_id)
+    # Enforce strict 24-hour expiration matching max JWT lifetime
+    await redis_client.set(f"blacklist:{jti}", user_id, ex=86400)""",
        "root_cause": {
            "file_path": "core/cache_manager.py",
            "function_name": "cache_revoked_token",
            "line_number": 3,
            "culprit_commit": "a34b81c (fix: blacklist JWT tokens on password change)",
            "culprit_author": "senior-eng@auth.corp",
            "failure_category": "Memory Exhaustion (Unbounded Cache Key Growth)",
            "technical_explanation": "`redis.set()` called without `ex` TTL parameter caused 1.4 million expired JWT hashes to remain in RAM indefinitely, exhausting Redis 4GB maxmemory allocation and failing all subsequent auth requests."
        }
    },

    "null_pointer_webhook": {
        "scenario_key": "null_pointer_webhook",
        "title": "Unhandled Null Customer in Stripe Webhook Worker (500 Error Storm)",
        "severity": "P0_CRITICAL",
        "affected_service": "billing-webhook-consumer",
        "environment": "production-us-east-1",
        "telemetry_logs": [
            "[2026-12-01 04:12:00.010] ERROR [stripe.consumer] AttributeError: 'NoneType' object has no attribute 'stripe_customer_id'",
            "[2026-12-01 04:12:00.120] ERROR [celery.worker] Task billing.process_invoice_paid[7b9a-412] failed with uncaught exception",
            "[2026-12-01 04:12:01.300] WARN  [stripe.api] Webhook retry backoff escalating (Attempt 4/10 failed)",
            "[2026-12-01 04:12:02.800] CRIT  [pagerduty] Stripe Webhook DLQ (Dead Letter Queue) exceeded 500 unprocessed events"
        ],
        "metrics_snapshot": {
            "p99_latency_ms": 450,
            "error_rate_percent": 100.0,
            "active_db_connections": 8,
            "max_db_connections": 30,
            "cpu_utilization": 45.0,
            "memory_usage_mb": 820
        },
        "target_file": "webhooks/stripe_handler.py",
        "culprit_code": """# webhooks/stripe_handler.py
def handle_invoice_paid(event_payload: dict):
    customer_id = event_payload["data"]["object"]["customer"]
    user = User.get_by_stripe_id(customer_id)
    
    # BUG: If user deleted account or test customer, user is None -> Crash!
    user.membership_status = "ACTIVE"
    user.last_payment_at = datetime.utcnow()
    user.save()""",
        "fix_diff": """--- webhooks/stripe_handler.py
+++ webhooks/stripe_handler.py
@@ -1,7 +1,11 @@
 def handle_invoice_paid(event_payload: dict):
     customer_id = event_payload["data"]["object"]["customer"]
     user = User.get_by_stripe_id(customer_id)
     
+    if not user:
+        logger.warning(f"Orphan invoice webhook received for unknown customer: {customer_id}")
+        return {"status": "ignored", "reason": "user_not_found"}
+        
     user.membership_status = "ACTIVE"
     user.last_payment_at = datetime.utcnow()
     user.save()""",
        "root_cause": {
            "file_path": "webhooks/stripe_handler.py",
            "function_name": "handle_invoice_paid",
            "line_number": 5,
            "culprit_commit": "77c901a (refactor: streamline invoice processing pipeline)",
            "culprit_author": "backend-lead@fintech.io",
            "failure_category": "Unhandled Null Pointer (Type Invariant Violation)",
            "technical_explanation": "Guest checkout and deleted accounts generated Stripe invoices referencing customers non-existent in the local User DB. Attempting to access attributes on `None` triggered unhandled `AttributeError`, causing Celery workers to crash and clog the Dead Letter Queue."
        }
    }
}
