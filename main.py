
import json
from pathlib import Path
from copy import deepcopy

from shared_context import create_context, validate_context
from agents import coordinator, worker_a, worker_b, reviewer


def show_context(context, label):
    """Display a readable snapshot of the shared context."""
    print("\n" + "=" * 65)
    print(f"{label:^65}")
    print("=" * 65)

    print(json.dumps(context, indent=4, ensure_ascii=False))


def main():
    print("\nTOPIC 8 - SHARED CONTEXT ASSESSMENT")
    print("=" * 65)

    # Step 1: Initialize shared context before agent execution.
    context = create_context()
    validate_context(context)

    show_context(context, "INITIAL SHARED CONTEXT")

    # Step 2: Coordinator delegates work.
    context = coordinator(context)

    show_context(context, "AFTER COORDINATOR DELEGATION")

    # Step 3: Workers read and update the shared context.
    context = worker_a(context)
    context = worker_b(context)

    show_context(context, "AFTER WORKER UPDATES AND HANDOFFS")

    # Step 4: Reviewer reads both findings and resolves conflict.
    context = reviewer(context)

    # Step 5: Validate final context.
    validate_context(context)

    show_context(context, "FINAL SHARED CONTEXT")

    # Step 6: Save final context as JSON evidence.
    output_dir = Path("outputs")
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "final_context.json"

    output_file.write_text(
        json.dumps(context, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\n" + "=" * 65)
    print("WORKFLOW SUMMARY")
    print("=" * 65)

    print("Goal:", context["goal"])
    print("Final Status:", context["status"])
    print("Context Version:", context["context_version"])
    print("Delegated Tasks:", len(context["tasks"]))
    print("Worker Findings:", len(context["findings"]))
    print("Handoffs:", len(context["handoff"]))
    print("Decisions:", len(context["decisions"]))
    print("Audit Entries:", len(context["audit_log"]))

    print("\nFinal Decision:")
    print(json.dumps(context["decisions"][-1], indent=4))

    print(f"\nEvidence saved successfully: {output_file}")
    print("\nTOPIC 8 WORKFLOW COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
