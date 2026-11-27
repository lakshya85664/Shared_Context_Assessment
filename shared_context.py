
from datetime import datetime, timezone


def create_context():
    """
    Initialize the shared context before any agent executes.
    All participating agents use this dictionary as common state.
    """
    return {
    "context_version": 1,
    "goal": "Prepare a validated recommendation",
    "status": "started",
    "tasks": [],
    "findings": [],
    "decisions": [],
    "handoff": [],
    "audit_log": [],
    "metadata": {}
}


def log_update(context, agent, action):
    """
    Record an agent's update in the audit log.
    Increment the context version for traceability.
    """
    if not isinstance(context, dict):
        raise TypeError("Context must be a dictionary")

    if not isinstance(agent, str) or not agent.strip():
        raise ValueError("Agent name cannot be empty")

    if not isinstance(action, str) or not action.strip():
        raise ValueError("Action cannot be empty")

    context["context_version"] += 1

    context["audit_log"].append({
        "agent": agent,
        "action": action,
        "version": context["context_version"],
        "timestamp": datetime.now(timezone.utc).isoformat()
    })

    return context


def validate_context(context):
    """
    Validate the required shared context fields and workflow status.
    Optional fields receive safe defaults when absent.
    """
    if not isinstance(context, dict):
        raise TypeError("Context must be a dictionary")

    required = {
        "goal",
        "status",
        "tasks",
        "findings",
        "decisions",
        "handoff",
        "audit_log"
    }

    missing = required - context.keys()

    if missing:
        raise ValueError(f"Missing required fields: {sorted(missing)}")

    allowed_statuses = {
        "started",
        "delegated",
        "completed"
    }

    if context["status"] not in allowed_statuses:
        raise ValueError("Invalid workflow status")

    # Context version is optional for compatibility with older contexts.
    context.setdefault("context_version", 1)

    # Optional metadata can be safely initialized.
    context.setdefault("metadata", {})

    if not isinstance(context["tasks"], list):
        raise TypeError("Tasks must be a list")

    if not isinstance(context["findings"], list):
        raise TypeError("Findings must be a list")

    if not isinstance(context["decisions"], list):
        raise TypeError("Decisions must be a list")

    if not isinstance(context["handoff"], list):
        raise TypeError("Handoff must be a list")

    if not isinstance(context["audit_log"], list):
        raise TypeError("Audit log must be a list")

    return True
