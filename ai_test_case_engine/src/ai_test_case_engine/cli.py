import argparse
from .pipeline import run_pipeline
from .reporting import generate_all_reports
from .orchestrator import run_workflow

def main():
    p = argparse.ArgumentParser(description="AI Test Case Generation and Verification Reporting Engine")
    sub = p.add_subparsers(dest="command",required=True)
    g = sub.add_parser("generate"); g.add_argument("--input",required=True); g.add_argument("--output",default="output")
    g.add_argument("--approval",choices=["manual","automatic"],default="automatic"); g.add_argument("--history")
    w = sub.add_parser("run", help="Run the domain-neutral workflow and generate reports automatically")
    w.add_argument("--input", required=True)
    w.add_argument("--output", default="output")
    w.add_argument("--approval", choices=["manual", "automatic"], default="automatic")
    w.add_argument("--history")
    w.add_argument("--project", default=None)
    w.add_argument("--module", default="General")
    w.add_argument("--test-type", default="Functional")
    w.add_argument("--environment", default="Unspecified")
    w.add_argument("--build-id", default="Local")
    w.add_argument("--results", nargs="*", default=[])
    w.add_argument("--normalized-results")
    w.add_argument("--defects")
    r = sub.add_parser("report",help="Generate consolidated reports from generation and runner results")
    r.add_argument("--generation",required=True,help="generation.json produced by generate")
    r.add_argument("--output",default="reports"); r.add_argument("--results",nargs="*",default=[],help="JUnit XML, Playwright JSON, or JMeter CSV/JTL files")
    r.add_argument("--normalized-results",help="JSON: list of normalized execution result records")
    r.add_argument("--defects",help="JSON file containing a defect list or {defects:[...]}")
    args=p.parse_args()
    if args.command=="run":
        metadata = {
            "project": args.project or None, "module": args.module,
            "test_type": args.test_type, "environment": args.environment,
            "build_id": args.build_id
        }
        result = run_workflow(
            args.input, args.output, args.approval, args.history, metadata,
            args.results, args.normalized_results, args.defects
        )
        print(f"Workflow completed: {result['metadata']['execution_id']}")
        print(f"Reports: {result['report_directory']}")
        for name in result["report_files"]:
            print(f"  - {name}")
    elif args.command=="generate":
        data=run_pipeline(args.input,args.output,args.approval,args.history)
        print(f"Generated {len(data['test_cases'])} cases; requirement coverage: {data['coverage']['requirements']['coverage_pct']}%")
        print(f"Workbook: {args.output}/AI_Test_Case_Generation.xlsx")
    elif args.command=="report":
        report=generate_all_reports(args.generation,args.output,args.results,args.normalized_results,args.defects)
        print(f"Reporting complete: {report['summary']['executed']} results imported; pass rate {report['summary']['pass_rate_pct']}%")
        print(f"HTML: {args.output}/verification_report.html")
        print(f"Excel: {args.output}/verification_report.xlsx")
        print(f"PDF: {args.output}/verification_report.pdf (if reportlab is installed)")
if __name__=="__main__": main()
