"""Domain-neutral workflow orchestration with automatic report generation."""
from __future__ import annotations
import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .pipeline import run_pipeline
from .reporting import generate_all_reports
from .events import EventJournal

def _slug(value, default="NA"):
    value = str(value or default).strip()
    value = re.sub(r"[^A-Za-z0-9.-]+", "-", value).strip("-")
    return value or default

def build_run_metadata(project, module="General", test_type="Functional",
                       environment="Unspecified", build_id="Local"):
    now = datetime.now(timezone.utc)
    return {
        "project": project or "UntitledProject",
        "module": module or "General",
        "test_type": test_type or "Functional",
        "environment": environment or "Unspecified",
        "build_id": build_id or "Local",
        "execution_id": "RUN-" + uuid.uuid4().hex[:12].upper(),
        "timestamp": now.strftime("%Y%m%d_%H%M%S"),
        "started_at": now.isoformat(),
    }

def report_stem(metadata, report_type="ConsolidatedVerificationReport"):
    parts = [
        _slug(metadata.get("project")), _slug(metadata.get("module")),
        _slug(metadata.get("test_type")), _slug(metadata.get("environment")),
        _slug(metadata.get("build_id")), _slug(metadata.get("execution_id")),
        _slug(metadata.get("timestamp")), _slug(report_type),
    ]
    return "_".join(parts)

def run_workflow(input_path, output_dir, approval="automatic", history_path=None,
                 metadata=None, result_paths=(), normalized_results=None, defects_path=None):
    """Run generation and always create a uniquely named initial verification report.

    Execution evidence is optional. Without runner evidence, cases remain Not Executed;
    the report never infers a pass from missing results.
    """
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    data = run_pipeline(input_path, out, approval, history_path)
    inferred_project = data.get("project") or Path(input_path).stem
    supplied = dict(metadata or {})
    project_name = supplied.pop("project", None) or inferred_project
    meta = build_run_metadata(project_name, **supplied)
    data["project"] = meta["project"]
    data["run_metadata"] = meta
    generation_path = out / "generation.json"
    generation_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    journal = EventJournal(out / "workflow_events.jsonl")
    journal.publish("test_generation.completed", meta["execution_id"], {
        "test_cases": len(data.get("test_cases", [])),
        "scenarios": len(data.get("scenarios", [])),
    })

    report_dir = out / "reports" / meta["execution_id"]
    report_dir.mkdir(parents=True, exist_ok=True)
    report = generate_all_reports(
        str(generation_path), str(report_dir), result_paths,
        normalized_results, defects_path
    )
    report["metadata"] = meta
    report["workflow_status"] = "GenerationCompleted"
    report["execution_evidence_status"] = "Imported" if report["summary"]["executed"] else "NotProvided"
    report["report_naming_convention"] = report_stem(meta)
    report_path = report_dir / (report_stem(meta) + ".json")
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    default_json = report_dir / "verification_report.json"
    if default_json.exists():
        default_json.unlink()

    # Rename all generated artifacts consistently, preserving the unique execution directory.
    mapping = {
        "verification_report.xlsx": report_stem(meta, "VerificationReport") + ".xlsx",
        "verification_report.html": report_stem(meta, "VerificationReport") + ".html",
        "verification_report.pdf": report_stem(meta, "VerificationReport") + ".pdf",
    }
    for old, new in mapping.items():
        old_path = report_dir / old
        if old_path.exists():
            old_path.rename(report_dir / new)
    journal.publish("reporting.completed", meta["execution_id"], {
        "report_directory": str(report_dir),
        "report_files": [p.name for p in report_dir.iterdir() if p.is_file()],
        "executed_tests": report["summary"]["executed"],
    })
    return {"metadata": meta, "generation": data, "report": report,
            "report_directory": str(report_dir), "report_files":
            sorted(p.name for p in report_dir.iterdir() if p.is_file())}
