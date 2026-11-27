
from shared_context import log_update, validate_context


def coordinator(context):
    """
    Coordinator assigns tasks to Worker A and Worker B.
    All assignments are recorded in shared context.
    """
    validate_context(context)

    context["tasks"] = [
        {
            "id": "T1",
            "agent": "worker_a",
            "task": "Collect finding A",
            "status": "assigned"
        },
        {
            "id": "T2",
            "agent": "worker_b",
            "task": "Collect finding B",
            "status": "assigned"
        }
    ]

    context["status"] = "delegated"

    log_update(
        context,
        "coordinator",
        "Delegated tasks T1 and T2 to Worker A and Worker B"
    )

    return context


def worker_a(context):
    """
    Worker A reads its assigned task and adds Finding A
    to the shared context.
    """
    validate_context(context)

    task = next(
        (
            task for task in context["tasks"]
            if task["id"] == "T1"
            and task["agent"] == "worker_a"
        ),
        None
    )

    if task is None:
        raise ValueError("Worker A has no assigned task")

    if task["status"] != "assigned":
        raise ValueError("Worker A task is not available")

    finding = {
        "agent": "worker_a",
        "task_id": "T1",
        "claim": "Option A meets the requirement",
        "evidence": "Requirement checklist",
        "confidence": 0.80
    }

    context["findings"].append(finding)
    task["status"] = "completed"

    context["handoff"].append({
        "from": "worker_a",
        "to": "reviewer",
        "task_id": "T1",
        "status": "ready",
        "finding": finding
    })

    log_update(
        context,
        "worker_a",
        "Added Finding A and handed off the result to reviewer"
    )

    return context


def worker_b(context):
    """
    Worker B reads its assignment and inspects previous
    findings before adding its own result.
    """
    validate_context(context)

    task = next(
        (
            task for task in context["tasks"]
            if task["id"] == "T2"
            and task["agent"] == "worker_b"
        ),
        None
    )

    if task is None:
        raise ValueError("Worker B has no assigned task")

    if task["status"] != "assigned":
        raise ValueError("Worker B task is not available")

    # Demonstrate reading information produced by Worker A.
    previous_findings = list(context["findings"])

    finding = {
        "agent": "worker_b",
        "task_id": "T2",
        "claim": "Option B meets the requirement",
        "evidence": "Test observation",
        "confidence": 0.90,
        "observed_previous_findings": [
            item["agent"] for item in previous_findings
        ]
    }

    context["findings"].append(finding)
    task["status"] = "completed"

    context["handoff"].append({
        "from": "worker_b",
        "to": "reviewer",
        "task_id": "T2",
        "status": "ready",
        "finding": finding
    })

    log_update(
        context,
        "worker_b",
        "Read previous shared findings, added Finding B, and handed off the result"
    )

    return context


def reviewer(context):
    """
    Reviewer reads both workers' findings, detects disagreement,
    and records a resolution without deleting either finding.
    """
    validate_context(context)

    findings = context["findings"]

    if len(findings) < 2:
        raise ValueError("Reviewer requires at least two findings")

    # Read the findings already recorded by both workers.
    claims = {finding["claim"] for finding in findings}

    if len(claims) > 1:
        # Resolve conflict using the higher confidence score.
        selected = max(
            findings,
            key=lambda item: item.get("confidence", 0)
        )

        decision = {
            "type": "conflict",
            "description": "Worker findings disagree",
            "rule": "Prefer the finding with higher confidence",
            "selected_agent": selected["agent"],
            "selected_claim": selected["claim"],
            "selected_evidence": selected.get("evidence"),
            "rationale": (
                "The selected finding has the highest recorded "
                "confidence score."
            )
        }

    else:
        decision = {
            "type": "no_conflict",
            "description": "Worker findings are consistent",
            "rule": "Accept consistent findings",
            "selected_claim": findings[0]["claim"],
            "rationale": "All worker findings agree."
        }

    context["decisions"].append(decision)
    context["status"] = "completed"

    log_update(
        context,
        "reviewer",
        "Reviewed findings and recorded the decision"
    )

    return context
