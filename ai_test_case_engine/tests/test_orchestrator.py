import json
from pathlib import Path
from ai_test_case_engine.orchestrator import report_stem, run_workflow

def test_report_stem_is_dynamic_and_unique():
    meta = {"project":"Any Project","module":"Feature A","test_type":"Regression",
            "environment":"QA","build_id":"B12","execution_id":"RUN-ABC123",
            "timestamp":"20261219_153045"}
    name = report_stem(meta)
    assert name.startswith("Any-Project_Feature-A_Regression_QA_B12_RUN-ABC123_")
    assert name.endswith("_ConsolidatedVerificationReport")

def test_run_workflow_generates_reports_automatically(tmp_path):
    project_root = Path(__file__).parents[1]
    source = project_root / "examples" / "course_enrollment_requirement.json"
    result = run_workflow(str(source), str(tmp_path / "out"),
                          metadata={"project":"GenericProject","module":"Feature",
                                    "test_type":"Functional","environment":"QA",
                                    "build_id":"BUILD1"})
    assert result["report"]["summary"]["test_cases"] > 0
    assert result["report"]["summary"]["executed"] == 0
    assert any(x.endswith(".xlsx") for x in result["report_files"])
    assert any(x.endswith(".html") for x in result["report_files"])
    assert any(x.endswith(".pdf") for x in result["report_files"])
    assert any(x.endswith(".json") for x in result["report_files"])
    events = (Path(tmp_path / "out") / "workflow_events.jsonl").read_text()
    assert "test_generation.completed" in events
    assert "reporting.completed" in events
