
import pytest

from shared_context import (
    create_context,
    validate_context,
    log_update
)

from agents import (
    coordinator,
    worker_a,
    worker_b,
    reviewer
)


# TC-01: Initialize shared context
def test_initialize_shared_context():
    context = create_context()

    assert context["status"] == "started"
    assert context["goal"]
    assert context["tasks"] == []
    assert context["findings"] == []
    assert context["decisions"] == []
    assert context["handoff"] == []
    assert context["audit_log"] == []
    assert validate_context(context) is True


# TC-02: Delegate tasks
def test_delegate_task():
    context = create_context()

    coordinator(context)

    assert len(context["tasks"]) == 2
    assert context["status"] == "delegated"

    assert context["tasks"][0]["agent"] == "worker_a"
    assert context["tasks"][1]["agent"] == "worker_b"

    assert all(
        task["status"] == "assigned"
        for task in context["tasks"]
    )


# TC-03: Worker updates result
def test_worker_updates_result_and_handoff():
    context = create_context()
    coordinator(context)

    worker_a(context)

    assert len(context["findings"]) == 1
    assert context["findings"][0]["agent"] == "worker_a"

    assert len(context["handoff"]) == 1
    assert context["handoff"][0]["status"] == "ready"

    assert context["tasks"][0]["status"] == "completed"


# TC-04: Second agent reads existing context
def test_second_agent_reads_previous_context():
    context = create_context()
    coordinator(context)

    worker_a(context)
    worker_b(context)

    worker_b_finding = next(
        finding for finding in context["findings"]
        if finding["agent"] == "worker_b"
    )

    assert worker_b_finding["observed_previous_findings"] == [
        "worker_a"
    ]

    assert len(context["findings"]) == 2


# TC-05: Reviewer detects conflicting findings
def test_reviewer_detects_conflict():
    context = create_context()
    coordinator(context)

    worker_a(context)
    worker_b(context)
    reviewer(context)

    assert len(context["decisions"]) == 1
    assert context["decisions"][0]["type"] == "conflict"


# TC-06: Resolve conflict and preserve rationale
def test_resolve_conflict_and_record_rationale():
    context = create_context()
    coordinator(context)

    worker_a(context)
    worker_b(context)

    original_findings = list(context["findings"])

    reviewer(context)

    decision = context["decisions"][0]

    assert decision["selected_agent"] == "worker_b"
    assert decision["rule"] == (
        "Prefer the finding with higher confidence"
    )
    assert decision["rationale"]
    assert context["findings"] == original_findings


# TC-07: Complete the entire workflow
def test_complete_workflow():
    context = create_context()

    coordinator(context)
    worker_a(context)
    worker_b(context)
    reviewer(context)

    assert context["status"] == "completed"
    assert len(context["tasks"]) == 2
    assert len(context["findings"]) == 2
    assert len(context["handoff"]) == 2
    assert len(context["decisions"]) == 1
    assert len(context["audit_log"]) == 4

    assert validate_context(context) is True


# TC-08: Handle a missing optional field
def test_missing_optional_field():
    context = create_context()

    # Metadata is optional and can be initialized safely.
    context.pop("metadata")

    assert validate_context(context) is True
    assert context["metadata"] == {}


# Additional reliability tests

def test_context_version_increments():
    context = create_context()

    initial_version = context["context_version"]

    log_update(
        context,
        "coordinator",
        "Test version tracking"
    )

    assert context["context_version"] == initial_version + 1


def test_invalid_workflow_status_is_rejected():
    context = create_context()
    context["status"] = "unknown"

    with pytest.raises(ValueError):
        validate_context(context)


def test_missing_required_field_is_rejected():
    context = create_context()
    context.pop("findings")

    with pytest.raises(ValueError):
        validate_context(context)


def test_worker_cannot_repeat_completed_task():
    context = create_context()
    coordinator(context)

    worker_a(context)

    with pytest.raises(ValueError):
        worker_a(context)
