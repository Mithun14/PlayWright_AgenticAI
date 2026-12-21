
def apply_approval_policy(cases, mode="automatic", approved_ids=None):
    approved_ids = set(approved_ids or [])
    if mode not in ("manual","automatic"): raise ValueError("approval mode must be manual or automatic")
    for case in cases:
        has_blocker = case.get("review_status") == "Needs Changes"
        if has_blocker:
            case["review_status"] = "Needs Changes"
        elif mode == "manual":
            case["review_status"] = "Approved" if case["test_case_id"] in approved_ids else "Pending Review"
        else:
            # Automatic means export after deterministic checks, not human sign-off.
            case["review_status"] = "Pending Review"
    return cases
