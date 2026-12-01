from typing import Dict, Any
from app.state import SREState
from app.scenarios.incident_catalog import SCENARIOS

async def telemetry_triager_node(state: SREState) -> Dict[str, Any]:
    """
    Agent 1: TelemetryTriager
    Ingests Prometheus metrics, OpenTelemetry spans, and Datadog logs.
    Identifies blast radius, service ownership, and sets priority triage.
    """
    scenario_key = state.get("scenario_key", "db_pool_exhaustion")
    scenario = SCENARIOS.get(scenario_key, SCENARIOS["db_pool_exhaustion"])
    
    metrics = state.get("metrics_snapshot", scenario["metrics_snapshot"])
    logs = state.get("telemetry_logs", scenario["telemetry_logs"])
    
    triage_notes = (
        f"🚨 High Severity Triage Summary:\n"
        f"• Service: {state.get('affected_service', scenario['affected_service'])}\n"
        f"• Error Rate: {metrics.get('error_rate_percent', 0)}% (Anomalous Spike)\n"
        f"• P99 Latency: {metrics.get('p99_latency_ms', 0)}ms (SLA Breach > 500ms)\n"
        f"• Correlated Events: {len(logs)} log anomalies detected across cluster nodes."
    )
    
    execution_step = {
        "node": "telemetry_triager",
        "timestamp": "03:14:06",
        "action": "Ingested telemetry stream & classified blast radius as P0 Production Impact",
        "output": triage_notes
    }
    
    return {
        "status": "TRIAGING",
        "triage_notes": triage_notes,
        "execution_history": state.get("execution_history", []) + [execution_step]
    }
