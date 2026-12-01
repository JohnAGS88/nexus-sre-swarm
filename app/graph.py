from typing import Dict, Any, Callable, Awaitable, List, Optional
from app.state import SREState
from app.agents.triager import telemetry_triager_node
from app.agents.diagnostician import root_cause_diagnostician_node
from app.agents.patcher import patch_synthesizer_node
from app.agents.verifier import sandbox_verifier_node
from app.agents.postmortem import release_postmortem_node
import asyncio

class SREStateGraph:
    """
    Autonomous Multi-Agent LangGraph-Style State Machine.
    Features:
    - Directed acyclic and cyclic state transitions
    - Conditional self-healing retry loops on sandbox test failure
    - Real-time event streaming for UI visualizers
    """
    
    def __init__(self):
        self.nodes = {
            "telemetry_triager": telemetry_triager_node,
            "root_cause_diagnostician": root_cause_diagnostician_node,
            "patch_synthesizer": patch_synthesizer_node,
            "sandbox_verifier": sandbox_verifier_node,
            "release_postmortem": release_postmortem_node,
        }

    async def execute_graph(self, initial_state: SREState, event_callback: Optional[Callable[[Dict[str, Any]], Awaitable[None]]] = None) -> SREState:
        current_state = SREState(**initial_state)
        
        # Step 1: Telemetry Triager
        if event_callback:
            await event_callback({"event": "node_start", "node": "telemetry_triager", "state": current_state})
        await asyncio.sleep(0.4)
        updates = await self.nodes["telemetry_triager"](current_state)
        current_state.update(updates)
        if event_callback:
            await event_callback({"event": "node_complete", "node": "telemetry_triager", "state": current_state})
            
        # Step 2: Root Cause Diagnostician
        if event_callback:
            await event_callback({"event": "node_start", "node": "root_cause_diagnostician", "state": current_state})
        await asyncio.sleep(0.5)
        updates = await self.nodes["root_cause_diagnostician"](current_state)
        current_state.update(updates)
        if event_callback:
            await event_callback({"event": "node_complete", "node": "root_cause_diagnostician", "state": current_state})

        # Step 3 & 4: Patch Synthesizer & Sandbox Verifier (With Conditional Self-Healing Loop)
        while True:
            if event_callback:
                await event_callback({"event": "node_start", "node": "patch_synthesizer", "state": current_state})
            await asyncio.sleep(0.5)
            updates = await self.nodes["patch_synthesizer"](current_state)
            current_state.update(updates)
            if event_callback:
                await event_callback({"event": "node_complete", "node": "patch_synthesizer", "state": current_state})

            # Verification
            if event_callback:
                await event_callback({"event": "node_start", "node": "sandbox_verifier", "state": current_state})
            await asyncio.sleep(0.5)
            updates = await self.nodes["sandbox_verifier"](current_state)
            current_state.update(updates)
            if event_callback:
                await event_callback({"event": "node_complete", "node": "sandbox_verifier", "state": current_state})

            # Conditional Edge: Check if tests passed
            verif = current_state.get("verification", {})
            if verif.get("tests_passed", False):
                break
            elif current_state.get("retry_count", 0) >= current_state.get("max_retries", 3):
                current_state["status"] = "ESCALATED"
                if event_callback:
                    await event_callback({"event": "escalated", "state": current_state})
                return current_state
            else:
                # Loop back to patch_synthesizer (Self-Healing)
                if event_callback:
                    await event_callback({"event": "self_healing_retry", "state": current_state})
                await asyncio.sleep(0.3)

        # Step 5: Release Post-Mortem & PR
        if event_callback:
            await event_callback({"event": "node_start", "node": "release_postmortem", "state": current_state})
        await asyncio.sleep(0.4)
        updates = await self.nodes["release_postmortem"](current_state)
        current_state.update(updates)
        if event_callback:
            await event_callback({"event": "node_complete", "node": "release_postmortem", "state": current_state})

        return current_state
