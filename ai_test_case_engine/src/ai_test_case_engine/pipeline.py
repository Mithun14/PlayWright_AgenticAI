
from pathlib import Path
from .requirement_parser import load_requirements
from .retrieval import JsonlRetriever
from .test_design import generate_scenarios
from .llm import DemoProvider
from .coverage import calculate_coverage
from .quality import quality_review
from .approval import apply_approval_policy
from .excel_export import export_workbook
from .io_utils import write_json

def run_pipeline(input_path, output_dir, approval="automatic", history_path=None, provider=None):
    output = Path(output_dir); output.mkdir(parents=True,exist_ok=True)
    parsed = load_requirements(input_path, Path(__file__).parents[2] / "schemas" / "requirements.schema.json")
    retriever = JsonlRetriever(history_path)
    provider = provider or DemoProvider()
    all_scenarios, all_cases, retrieval_log = [], [], []
    for req in parsed["requirements"]:
        retrieved = retriever.retrieve(req["text"], top_k=5)
        retrieval_log.append({"requirement_id":req["requirement_id"],"matches":retrieved})
        scenarios = [s for s in generate_scenarios([req])]
        all_scenarios.extend(scenarios)
        cases = provider.generate_test_cases(req, scenarios, retrieved)
        all_cases.extend(cases)
    coverage = calculate_coverage(parsed["requirements"],all_scenarios,all_cases)
    reviews, duplicates = quality_review(all_cases,parsed["requirements"],all_scenarios)
    apply_approval_policy(all_cases,approval)
    data = {
      **parsed, "scenarios":all_scenarios, "test_cases":all_cases,
      "coverage":coverage, "quality_reviews":reviews, "duplicates":duplicates,
      "retrieval_log":retrieval_log, "approval_mode":approval
    }
    write_json(output/"generation.json",data)
    export_workbook(output/"AI_Test_Case_Generation.xlsx",data)
    return data
