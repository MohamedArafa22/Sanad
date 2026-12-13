
import sys
from pathlib import Path

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.agents.nodes import (
    load_ticket,
    generate_recommendation
)


def main():
    state = {
        "ticket_id": 4
    }

    # -------------------------------
    # Test 1: Load Ticket Node
    # -------------------------------

    print("\n========== Testing Load Ticket ==========")

    result = load_ticket(state)
    state.update(result)

    print("Workflow status:", state["workflow_status"])
    print("Ticket ID:", state["ticket"]["id"])
    print("Ticket Subject:", state["ticket"]["subject"])
    print("Ticket Category:", state["ticket"]["category"])
    print("Ticket Priority:", state["ticket"]["priority"])

    # -------------------------------
    # Test 2: Generate Recommendation Node
    # -------------------------------

    print("\n========== Testing Generate Recommendation ==========")

    result = generate_recommendation(state)
    state.update(result)

    print("Workflow status:", state["workflow_status"])
    print("Recommendation ID:", state["recommendation_id"])
    print("Recommendation Status: pending")

    print("\nDraft Response:")
    print(state["draft_response"])

    print("\nCitations:")

    for citation in state["citations"]:
        print(
            f"- {citation.get('source')} "
            f"(Page {citation.get('page_number')})"
        )

    print("\n========== Tests Completed Successfully ==========")


if __name__ == "__main__":
    main()
