---
name: centralized-verification-reporting
description: Consolidate generation, execution, coverage, quality, defect, automation, API and performance evidence into auditable verification reports.
---
# Centralized Verification Reporting

## Responsibilities
- Treat `generation.json` and normalized runner evidence as inputs; never invent execution outcomes.
- Ingest JUnit XML, Playwright JSON and JMeter CSV/JTL using the reporting CLI. For other tools, normalize results to JSON records with `test_case_id` or `test_name`, `status`, `duration_seconds`, `actual_result`, `evidence_path`, `executed_at`, and `source`.
- Keep Passed, Failed, Skipped, Blocked and Not Executed distinct. Missing evidence is Not Executed, never Passed.
- Link outcomes to test case IDs and requirements where identifiers are available. Flag unmatched runner tests for mapping instead of silently discarding them.
- Report requirement, scenario and business-rule coverage separately. Coverage of generated cases is not proof of successful execution.
- Include defect severity/priority/status and links to failing test cases when supplied.
- Separate automation coverage from execution pass rate. Do not label a generated test as automated unless runner evidence or an explicit automation inventory says so.
- For performance, retain throughput, error rate, latency percentiles and workload profile when present; do not infer thresholds.
- For security, report finding source, severity, affected asset, evidence and remediation status; do not claim a clean security posture from an empty findings file.
- Include generation approval state, model/provider version, prompt/skill version, retrieval provenance and report timestamp when supplied.
- Export JSON as machine-readable source, HTML for interactive review, Excel for analysis and PDF for distribution.

## Guardrails
- Distinguish test generation, test design coverage and test execution reporting.
- Do not call `Pending Review` approved. Automatic export is not human approval.
- Do not convert unknown statuses to Passed. Preserve raw messages and evidence paths.
- State imported result formats and missing integrations in the report.
- Never fabricate trends: historical comparisons require at least two dated report snapshots.
