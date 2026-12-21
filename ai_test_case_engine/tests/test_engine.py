
import json
from pathlib import Path
from ai_test_case_engine.pipeline import run_pipeline
from ai_test_case_engine.coverage import calculate_coverage
from ai_test_case_engine.quality import detect_duplicates

ROOT = Path(__file__).parents[1]

def test_pipeline_creates_workbook(tmp_path):
    data = run_pipeline(ROOT/"examples/course_enrollment_requirement.json",tmp_path,"automatic",
                        ROOT/"examples/historical_cases.jsonl")
    assert data["test_cases"]
    assert data["coverage"]["requirements"]["coverage_pct"] == 100
    assert (tmp_path/"AI_Test_Case_Generation.xlsx").exists()
    assert all(c["review_status"] in ("Pending Review","Needs Changes") for c in data["test_cases"])

def test_duplicate_detector_flags_similar():
    cases = [
      {"test_case_id":"TC-1","title":"Verify successful learner course enrollment","summary":"enroll available course","steps":[{"action":"Enroll course"}],"expected_results":["Enrollment succeeds"]},
      {"test_case_id":"TC-2","title":"Verify successful learner course enrollment","summary":"enroll available course","steps":[{"action":"Enroll course"}],"expected_results":["Enrollment succeeds"]}
    ]
    d = detect_duplicates(cases,0.7)
    assert d and cases[1]["duplicate_of"] == "TC-1"

def test_coverage_reports_uncovered():
    reqs=[{"requirement_id":"R1"},{"requirement_id":"R2","business_rules":[{"rule_id":"B2"}]}]
    scenarios=[{"scenario_id":"S1"}]
    cases=[{"requirement_ids":["R1"],"scenario_ids":["S1"],"business_rule_ids":[]}]
    c=calculate_coverage(reqs,scenarios,cases)
    assert c["requirements"]["uncovered"] == ["R2"]
