
import re
from .retrieval import similarity

def validate_case(case, valid_requirements, valid_scenarios):
    issues = []
    if not case.get("title") or len(case["title"].strip()) < 5: issues.append("Title is missing or too short")
    if not case.get("requirement_ids"): issues.append("No requirement traceability")
    if not set(case.get("requirement_ids",[])) <= valid_requirements: issues.append("Unknown requirement ID")
    if not case.get("scenario_ids"): issues.append("No scenario traceability")
    if not set(case.get("scenario_ids",[])) <= valid_scenarios: issues.append("Unknown scenario ID")
    if not case.get("preconditions"): issues.append("Preconditions are missing")
    if not case.get("steps"): issues.append("Test steps are missing")
    if any(not s.get("action") or not s.get("expected_result") for s in case.get("steps",[])):
        issues.append("Every step needs an action and expected result")
    if not case.get("expected_results"): issues.append("Expected results are missing")
    if not case.get("priority"): issues.append("Priority is missing")
    # Transparent heuristic score, not a correctness probability.
    checks = [bool(case.get("title")), bool(case.get("requirement_ids")), bool(case.get("scenario_ids")),
              bool(case.get("preconditions")), bool(case.get("steps")),
              all(bool(s.get("action") and s.get("expected_result")) for s in case.get("steps",[])),
              bool(case.get("expected_results")), bool(case.get("techniques")),
              bool(case.get("priority")), not any("Unknown" in x for x in issues)]
    score = round(100*sum(checks)/len(checks), 1)
    return {"test_case_id":case.get("test_case_id"),"quality_score":score,
            "status":"Pass" if not issues else "Needs Changes","issues":issues}

def detect_duplicates(cases, threshold=0.82):
    results, seen = [], []
    for case in cases:
        text = " ".join([case.get("title",""),case.get("summary",""),
                         " ".join(x.get("action","") for x in case.get("steps",[])),
                         " ".join(case.get("expected_results",[]))])
        duplicate_of = None
        for prev_id, prev_text in seen:
            if similarity(text, prev_text) >= threshold:
                duplicate_of = prev_id
                break
        case["duplicate_of"] = duplicate_of
        if duplicate_of: results.append({"test_case_id":case["test_case_id"],"duplicate_of":duplicate_of,"type":"Potential semantic duplicate"})
        else: seen.append((case["test_case_id"], text))
    return results

def quality_review(cases, requirements, scenarios):
    req_ids = {r["requirement_id"] for r in requirements}
    scenario_ids = {s["scenario_id"] for s in scenarios}
    reviews = []
    for c in cases:
        r = validate_case(c, req_ids, scenario_ids)
        c["quality_score"] = r["quality_score"]
        if r["status"] != "Pass": c["review_status"] = "Needs Changes"
        reviews.append(r)
    duplicates = detect_duplicates(cases)
    for d in duplicates:
        for c in cases:
            if c["test_case_id"] == d["test_case_id"]:
                c["review_status"] = "Needs Changes"
    return reviews, duplicates
