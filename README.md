# Topic 8 – Implement Shared Context in Code

## Project Overview

This project demonstrates how multiple agents can coordinate their work through a shared context. Instead of maintaining isolated information, each agent reads from and updates a common state, allowing information to flow between agents throughout the workflow.

The implementation includes a Coordinator, Worker A, Worker B, and a Reviewer. The Coordinator delegates tasks, workers contribute findings, and the Reviewer evaluates the results and resolves conflicting recommendations.

## Objectives

- Build a centralized shared context for multiple agents.
- Store tasks, findings, decisions, handoffs, and audit logs.
- Implement agent roles and task delegation.
- Enable agents to read information contributed by other agents.
- Detect and resolve conflicting findings.
- Maintain context versioning and validate context structure.
- Test the complete workflow and handle invalid states.

## Project Structure

```text
Shared_Context_Assessment/
│
├── agents.py
├── main.py
├── shared_context.py
├── test_shared_context.py
├── requirements.txt
├── .gitignore
│
└── outputs/
    └── final_context.json
```

## Technologies Used

- Python 3.13
- Pytest
- JSON
- Python standard library

## Implementation Details

### 1. Shared Context

The `shared_context.py` module initializes and manages the common state used by all agents.

The context contains:

- `goal`: Overall workflow objective.
- `status`: Current workflow status.
- `tasks`: Delegated tasks and their statuses.
- `findings`: Results contributed by agents.
- `decisions`: Decisions made during review.
- `handoff`: Information transferred between agents.
- `audit_log`: Records of agent actions.
- `context_version`: Version number incremented after updates.
- `metadata`: Optional additional information.

### 2. Agent Roles and Delegation

The `agents.py` module implements four roles:

- **Coordinator:** Validates the context and assigns tasks to Worker A and Worker B.
- **Worker A:** Completes its assigned task, records a finding, and creates a handoff.
- **Worker B:** Reads previously recorded findings, contributes its own finding, and creates a handoff.
- **Reviewer:** Examines the findings, identifies conflicts, and records a decision with its rationale.

### 3. Coordination and Handoff

All agents operate on the same context dictionary. Worker B reads Worker A's finding before adding its own result. This demonstrates information sharing between agents without requiring separate context stores.

### 4. Conflict Resolution

The two workers produce different claims:

- Worker A: Option A meets the requirement — confidence 0.80.
- Worker B: Option B meets the requirement — confidence 0.90.

The Reviewer applies the rule of preferring the finding with higher confidence. Worker B's finding is selected, while both original findings remain preserved in the shared context.

### 5. Audit Logging and Validation

Each agent update is recorded in the audit log with the agent name, action, context version, and timestamp.

Context validation checks required fields, workflow status, and collection types. Additional tests cover missing fields, invalid status values, version increments, and repeated task execution.

## Setup and Execution

### Prerequisites

- Python 3.13 or compatible Python installation.
- pip package manager.

### Step 1: Create and activate a virtual environment

```cmd
python -m venv .venv
.venv\Scripts\activate
```

### Step 2: Install dependencies

```cmd
pip install -r requirements.txt
```

### Step 3: Run the project

```cmd
python main.py
```

### Step 4: Run the test suite

```cmd
python -m pytest -v
```

## Test Results

The project includes 12 automated tests covering the required workflow and additional reliability checks.

**Latest verification:**

```text
12 passed in 0.09s
```

The tests verify context initialization, task delegation, worker updates, information sharing, conflict detection, decision recording, complete workflow execution, optional fields, context versioning, invalid states, missing required fields, and repeated task prevention.

## Output and Evidence

The completed workflow generates:

```text
outputs/final_context.json
```

The JSON file contains the final shared context, including completed tasks, both worker findings, handoffs, the review decision, and audit history.

Verified final values:

- Workflow status: `completed`
- Context version: `5`
- Delegated tasks: `2`
- Worker findings: `2`
- Handoffs: `2`
- Decisions: `1`
- Audit entries: `4`

## Learning Reflection

This assessment helped me understand how shared context enables multiple agents to work together while maintaining a common source of information. Before implementing this project, I understood agent coordination mainly as assigning separate tasks to different agents. Through this implementation, I learned that effective coordination also requires a reliable mechanism for sharing findings, tracking progress, and maintaining consistency across the workflow.

I implemented a centralized context containing tasks, findings, decisions, handoffs, and audit logs. The Coordinator assigns work to Worker A and Worker B, while both workers update the same context. An important part of this exercise was making Worker B read the information already contributed by Worker A. This demonstrated how one agent can use another agent's output instead of operating independently.

I also learned how to handle conflicting recommendations. The Reviewer compares the findings and applies a confidence-based selection rule. Rather than deleting the rejected finding, the system preserves both findings and records the selected result along with its rationale. This makes the workflow more transparent and easier to inspect.

Another important learning was context validation and version tracking. Validating required fields, checking workflow states, and recording updates in an audit log make the system more reliable and traceable. Writing automated tests also helped me identify and fix an issue involving an optional metadata field.

Overall, this project strengthened my understanding of shared state management, multi-agent coordination, task delegation, handoffs, conflict resolution, and testing. These concepts are important when developing reliable multi-agent applications where several specialized agents must collaborate toward a common goal.

## Conclusion

The Shared Context Assessment successfully demonstrates a coordinated multi-agent workflow using a centralized context. All 12 automated tests passed, and the completed execution generated a validated JSON evidence file.
