from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
import os
import uuid

from app.scenarios.incident_catalog import SCENARIOS
from app.graph import SREStateGraph
from app.state import SREState

app = FastAPI(
    title="NexusSRE Autonomous Incident Response Swarm",
    description="Multi-Agent Self-Healing SRE Orchestration Engine powered by LangGraph & MCP",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Dashboard Static Directory
dashboard_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "dashboard")
if os.path.exists(dashboard_dir):
    app.mount("/static", StaticFiles(directory=dashboard_dir), name="static")

class TriggerIncidentRequest(BaseModel):
    scenario_key: str

@app.get("/")
async def root():
    index_file = os.path.join(dashboard_dir, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"status": "NexusSRE Engine Online", "version": "1.0.0"}

@app.get("/api/scenarios")
async def get_scenarios():
    return {
        "scenarios": [
            {
                "key": k,
                "title": v["title"],
                "severity": v["severity"],
                "service": v["affected_service"],
                "p99_latency": v["metrics_snapshot"]["p99_latency_ms"],
                "error_rate": v["metrics_snapshot"]["error_rate_percent"]
            }
            for k, v in SCENARIOS.items()
        ]
    }

@app.post("/api/incident/trigger")
async def trigger_incident(req: TriggerIncidentRequest):
    scenario = SCENARIOS.get(req.scenario_key)
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
        
    initial_state = SREState(
        incident_id=f"INC-{uuid.uuid4().hex[:6].upper()}",
        scenario_key=req.scenario_key,
        title=scenario["title"],
        severity=scenario["severity"],
        affected_service=scenario["affected_service"],
        environment=scenario["environment"],
        telemetry_logs=scenario["telemetry_logs"],
        metrics_snapshot=scenario["metrics_snapshot"],
        triage_notes=None,
        root_cause=None,
        patch=None,
        verification=None,
        retry_count=0,
        max_retries=3,
        status="ALERT",
        execution_history=[],
        post_mortem_markdown=None,
        pull_request_url=None
    )
    
    orchestrator = SREStateGraph()
    final_state = await orchestrator.execute_graph(initial_state)
    return final_state

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=5555, reload=True)
