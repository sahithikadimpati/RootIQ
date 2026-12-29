
VALID_DECISIONS = {
    "Approved",
    "Rejected",
    "Needs More Information"
}


def create_approval_record(record, recommendations):
    """Create a pending human-review record."""

    return {
        "record": record,
        "decision": "Pending",
        "reviewer": None,
        "review_comment": "",
        "recommendations": recommendations,
        "execution_allowed": False,
        "execution_status": "Not executed",
        "approval_message": (
            "Human approval is required. "
            "This system never executes remediation."
        )
    }


def submit_approval_decision(
    approval_record,
    decision,
    reviewer,
    comment=""
):
    """Record a human decision without executing any action."""

    if decision not in VALID_DECISIONS:
        raise ValueError("Invalid approval decision.")

    if not isinstance(reviewer, str) or not reviewer.strip():
        raise ValueError("Reviewer name is required.")

    approval_record["decision"] = decision
    approval_record["reviewer"] = reviewer.strip()
    approval_record["review_comment"] = comment.strip()

    # Approval is a review outcome, not permission for automatic execution.
    approval_record["execution_allowed"] = False
    approval_record["execution_status"] = "Not executed"

    return approval_record


def is_approval_pending(approval_record):
    """Check whether a human decision is still pending."""

    return approval_record.get("decision") == "Pending"


def can_execute_remediation(approval_record):
    """Safety invariant: RootIQ never executes remediation."""

    return False
