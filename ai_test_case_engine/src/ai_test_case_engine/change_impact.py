
"""Requirement-change impact analysis using explicit traceability links."""
def analyze_change(old_requirement, new_requirement, scenarios, cases):
    rid=old_requirement["requirement_id"]
    changed=old_requirement.get("text") != new_requirement.get("text") or \
            old_requirement.get("acceptance_criteria",[]) != new_requirement.get("acceptance_criteria",[]) or \
            old_requirement.get("business_rules",[]) != new_requirement.get("business_rules",[])
    linked_scenarios=[s for s in scenarios if rid in s.get("requirement_ids",[])]
    linked_cases=[c for c in cases if rid in c.get("requirement_ids",[])]
    return {"requirement_id":rid,"changed":changed,
            "affected_scenario_ids":[s["scenario_id"] for s in linked_scenarios],
            "affected_test_case_ids":[c["test_case_id"] for c in linked_cases],
            "recommendation":"Review and regenerate affected scenarios and cases" if changed else "No linked content change detected"}
