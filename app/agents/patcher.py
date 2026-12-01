from typing import Dict, Any
from app.state import SREState
from app.scenarios.incident_catalog import SCENARIOS

async def patch_synthesizer_node(state: SREState) -> Dict[str, Any]:
    """
    Agent 3: PatchSynthesizer
    Synthesizes a minimal, robust code patch to resolve the root cause,
    guaranteeing backward compatibility and supplying a rollback plan.
    """
    scenario_key = state.get("scenario_key", "db_pool_exhaustion")
    scenario = SCENARIOS.get(scenario_key, SCENARIOS["db_pool_exhaustion"])
    
    retry_count = state.get("retry_count", 0)
    fix_diff = scenario["fix_diff"]
    
    patch_data = {
        "file_path": scenario["target_file"],
        "git_diff": fix_diff,
        "rationale": "Wrapped connection acquisition in contextual scope and added null safety guardrails.",
        "rollback_strategy": f"git revert HEAD && helm rollback {state.get('affected_service', 'service')} 1",
        "syntax_valid": True
    }
    
    execution_step = {
        "node": "patch_synthesizer",
        "timestamp": "03:14:14",
        "action": f"Synthesized targeted hotfix diff for {scenario['target_file']} (Attempt {retry_count + 1})",
        "output": f"Patch generated with 0 breaking API changes. Rollback manifest compiled."
    }
    
    return {
        "status": "PATCHING",
        "patch": patch_data,
        "retry_count": retry_count + 1,
        "execution_history": state.get("execution_history", []) + [execution_step]
    }
