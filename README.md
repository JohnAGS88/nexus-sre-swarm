# 🛡️ NexusSRE — Autonomous Multi-Agent Self-Healing SRE Swarm

NexusSRE is an enterprise-grade autonomous Site Reliability Engineering (SRE) multi-agent system powered by **LangGraph State Machines**, **Model Context Protocol (MCP)**, and **FastAPI**.

When production incidents occur (p99 latency spikes, connection starvation, memory leaks), NexusSRE orchestrates a specialized swarm of 5 AI agents to ingest telemetry, isolate the root cause via AST syntax analysis, synthesize minimal hotfix diffs, verify zero-regression in isolated Docker sandboxes, and submit verified GitHub Pull Requests.

---

## 🏗️ Architecture & LangGraph State Machine

```mermaid
flowchart LR
    A["🚨 Alert Ingest<br/>(PagerDuty/Datadog)"] --> B["📊 TelemetryTriager<br/>(Prometheus/OTel)"]
    B --> C["🔍 RootCauseDiagnostician<br/>(AST & Git Blame)"]
    C --> D["🛠️ PatchSynthesizer<br/>(Minimal Hotfix Diff)"]
    D --> E{"🧪 SandboxVerifier<br/>(Docker Runner)"}
    
    E -- "Tests Passed ✅" --> F["🚀 ReleasePostMortemAgent<br/>(GitHub Hotfix PR #142)"]
    E -- "Tests Failed ❌ (Retry < 3)" --> D
    E -- "Max Retries Exceeded 🛑" --> G["👨‍💻 Human Escalation"]
```

---

## 🧠 The 5 Specialized Agents

1. **`TelemetryTriager`**: Correlates Prometheus time-series metrics, OpenTelemetry distributed traces, and log error streams to classify incident blast radius.
2. **`RootCauseDiagnostician`**: Performs Abstract Syntax Tree (AST) code analysis and `git blame` inspection to locate the exact culprit function, line, and commit.
3. **`PatchSynthesizer`**: Generates a targeted, backward-compatible code patch or configuration rollback.
4. **`SandboxVerifier`**: Spins up an ephemeral container sandbox to execute full unit/integration test suites to guarantee zero regressions.
5. **`ReleasePostMortemAgent`**: Synthesizes executive Post-Mortem reports (MTTR timeline, RCA, preventative action items) and submits the GitHub Hotfix PR.

---

## 🚀 Quick Start

```bash
# 1. Clone repository
git clone https://github.com/JohnAGS88/nexus-sre-swarm.git
cd nexus-sre-swarm

# 2. Setup Virtual Environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Start NexusSRE Platform
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 5555 --reload
```

Open your browser at **`http://localhost:5555`** to interact with the SRE Mission Control Dashboard.

---

## 🛠️ Tech Stack

- **Orchestration:** LangGraph (StateGraph), Python 3.10+, FastAPI
- **Protocol:** Model Context Protocol (MCP) Tools
- **Verification:** Docker Ephemeral Sandboxes & Pytest
- **Frontend Dashboard:** HTML5, TailwindCSS, Chart.js, Lucide Icons

---

**Developed by [John Goyo](https://github.com/JohnAGS88)**  
*Senior Full Stack Engineer & AI Agent Architect*
