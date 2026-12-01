from typing import TypedDict, Optional, List, Dict, Any

class RootCauseInfo(TypedDict, total=False):
    file_path: str
    function_name: str
    line_number: int
    culprit_commit: str
    culprit_author: str
    failure_category: str
    technical_explanation: str

class PatchInfo(TypedDict, total=False):
    file_path: str
    git_diff: str
    rationale: str
    rollback_strategy: str
    syntax_valid: bool

class VerificationInfo(TypedDict, total=False):
    tests_run: int
    tests_passed: bool
    execution_time_ms: int
    container_id: str
    test_stdout: str
    regressions_detected: List[str]

class SREState(TypedDict):
    incident_id: str
    scenario_key: str
    title: str
    severity: str # P0_CRITICAL, P1_HIGH, P2_MEDIUM
    affected_service: str
    environment: str # production, staging
    telemetry_logs: List[str]
    metrics_snapshot: Dict[str, Any]
    triage_notes: Optional[str]
    root_cause: Optional[RootCauseInfo]
    patch: Optional[PatchInfo]
    verification: Optional[VerificationInfo]
    retry_count: int
    max_retries: int
    status: str # ALERT, TRIAGING, DIAGNOSING, PATCHING, VERIFYING, RESOLVED, ESCALATED
    execution_history: List[Dict[str, Any]]
    post_mortem_markdown: Optional[str]
    pull_request_url: Optional[str]
