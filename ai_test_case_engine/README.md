
# AI Test Case Generation Engine

A domain-independent, engineering-grade test design pipeline for GitHub Copilot Agent Mode.
It combines requirement parsing, optional RAG retrieval, LLM-provider abstraction, deterministic
coverage/quality/deduplication checks, approval modes, and Excel export.

## Design decisions

- **Engineering detail:** positive, negative, boundary, edge, exception, integration, concurrency,
  resilience, security and relevant non-functional considerations.
- **Exhaustive strategy:** generate all *identified and applicable* combinations, with configurable
  combinatorial limits. "Exhaustive" is not a claim that every possible system behavior is covered.
  Pairwise/Cartesian expansion can grow exponentially; the engine records truncation.
- **RAG both:** retrieve historical cases as references, reuse relevant cases when valid, and generate
  missing coverage. Historical cases are never treated as requirements or unquestionable truth.
- **Approval both:** manual approval gate or validated automatic export with `Pending Review` status.
- **LLM abstraction:** default deterministic demo provider; plug in your approved model/API provider
  in `src/ai_test_case_engine/llm.py`. No API key or model vendor is assumed.
- **Excel is an output format**, not the internal source of truth. JSON artifacts are retained.

## Quick start

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt

python -m ai_test_case_engine.cli generate \
  --input examples/course_enrollment_requirement.json \
  --output output \
  --approval automatic
```

If installing from the repository root, use:

```bash
pip install -e .
```

Run tests:

```bash
pytest -q
```

## Pipeline

1. Parse and normalize requirements and business rules.
2. Retrieve historical cases (optional; local JSONL baseline adapter included).
3. Create scenarios and technique selections.
4. Generate detailed test cases (demo provider included).
5. Calculate requirement/rule/scenario coverage.
6. Detect exact and semantic-like duplicates (token similarity baseline; replace with embeddings for production).
7. Validate quality and traceability.
8. Apply approval policy.
9. Export workbook and JSON artifacts.

## Input contract

See `schemas/requirements.schema.json` and `examples/course_enrollment_requirement.json`.

## Output workbook

- `Dashboard`
- `Requirements`
- `Business Rules`
- `Scenarios`
- `Test Cases`
- `Traceability`
- `Coverage`
- `Quality & Duplicates`
- `Execution Results` (ready for later execution integration)

## RAG integration

`retrieval.py` contains a simple JSONL retrieval adapter for a working local prototype.
Replace `JsonlRetriever` with your vector-store adapter (Chroma, FAISS, Azure AI Search, etc.).
Use embeddings and metadata filters in production. Store source, version, product, module,
test type and approval status. Retrieve only approved/relevant records where possible.

## LLM integration

`llm.py` defines `GenerationProvider`. Implement `generate_scenarios()` and
`generate_test_cases()` using your chosen model. The prompt context should include:
- normalized requirement and business rules,
- retrieved historical cases as examples only,
- applicable test design techniques,
- output JSON schema,
- instruction to flag ambiguity instead of inventing expected behavior.

Never let retrieved historical content override the current approved requirement.

## Copilot setup

Copy `.github/agents/master-testing-agent.agent.md` and `.github/skills/*` into your project.
The agent coordinates the pipeline. Skills describe task-specific procedures. Python modules
perform deterministic calculations and file generation.

Use VS Code's Agent mode and verify the agent, skill and MCP tool discovery in your installed
Copilot version. MCP is optional for test design; use Playwright MCP later for browser execution.

## Production hardening checklist

- Implement your model provider and secrets management.
- Replace lexical retrieval with a vector database and access controls.
- Add schema validation for every model response.
- Add persistent workflow state and run IDs.
- Add human review UI or signed approval records.
- Add domain-specific adapters (API, JMeter, SQL, mobile, security).
- Enforce safe test environments, rate limits and data masking.
- Add audit logs, telemetry, retries and cost/token limits.
- Integrate test execution separately; generated cases are not executed tests.


## Expanded engineering capabilities

Additional modules provide bounded Cartesian and pairwise combinatorial generation, synthetic test-data helpers, requirement change-impact analysis, append-only audit events, and domain-pack catalogues. See `docs/ENGINEERING_GAPS_AND_GUARDRAILS.md` before production use. Additional Copilot skills cover combinatorial design, test data, change impact and RAG governance.

## Version 0.3 — Centralized verification reporting

The reporting layer is now separate from generation and can consolidate actual runner evidence. It produces:
- `verification_report.json` — machine-readable report/source for downstream dashboards.
- `verification_report.html` — shareable executive and execution summary.
- `verification_report.xlsx` — generation workbook enriched with imported execution outcomes, execution summary and defects.
- `verification_report.pdf` — printable summary (requires `reportlab`, included in requirements).

### Generate reports

```bash
# First generate test design and cases
python -m ai_test_case_engine.cli generate --input examples/course_enrollment_requirement.json --output output --approval automatic

# Then import normalized results, defects, and produce all reports
python -m ai_test_case_engine.cli report \
  --generation output/generation.json \
  --normalized-results examples/normalized_execution_results.json \
  --defects examples/defects.json \
  --output reports
```

### Supported execution evidence

- JUnit-compatible XML (common Java/TestNG/JUnit CI output)
- Playwright JSON reporter output
- JMeter CSV/JTL (CSV or XML)
- Normalized JSON for other runners and systems

Normalized JSON shape:
```json
{"results":[{"test_case_id":"TC-001","test_name":"Login","status":"Passed","duration_seconds":1.2,"actual_result":"Home page displayed","evidence_path":"artifacts/login.png","executed_at":"2026-12-19T10:00:00Z","source":"Playwright"}]}
```

Statuses are normalized to Passed, Failed, Skipped, Blocked or Not Executed. Unmapped runner names are retained; accurate test-case traceability requires stable IDs or an explicit mapping. Missing results are never treated as passing.

### Reporting scope and honest limitations

This version provides consolidated reporting infrastructure and initial adapters, not a full integration with every vendor. Defect, API and security records can be supplied through normalized JSON; richer vendor-specific ingestion adapters still need to be added. Performance summaries currently calculate sample duration statistics from imported JMeter samples; throughput, percentile distributions, SLA thresholds and workload metadata should be included in normalized performance evidence before drawing conclusions. Historical trend charts require dated report snapshots and are not fabricated from a single run. HTML is a static report, not yet a live multi-user dashboard. Role-based access, signed approvals, centralized database storage and evidence retention policies remain deployment-level work.


## Version 0.4 — Domain-independent automatic workflow and reporting

The `run` command is the recommended entry point. It runs test generation and automatically
creates uniquely named JSON, Excel, HTML and PDF reports. It also writes an append-only
`workflow_events.jsonl` journal. You do not need to run a separate report command for the
generation workflow.

```bash
python -m ai_test_case_engine.cli run \\
  --input examples/course_enrollment_requirement.json \\
  --output output \\
  --project ProjectA \\
  --module FeatureB \\
  --test-type Regression \\
  --environment QA \\
  --build-id BUILD102
```

The output is organized under `output/reports/<EXECUTION_ID>/`. Filenames follow:

`<Project>_<Module>_<TestType>_<Environment>_<BuildID>_<ExecutionID>_<Timestamp>_<ReportType>.<ext>`

Project/module/domain names are runtime metadata, not hardcoded into the engine. If runner
evidence is supplied with `--results`, `--normalized-results`, or `--defects`, it is incorporated
in the same automatic report. Without runner evidence, generated cases are explicitly reported
as **Not Executed**; they are never marked as passed.

### Workflow events and integration boundary

`events.py` provides an append-only JSONL event journal and `orchestrator.py` coordinates the
generation-to-reporting workflow. Runner integrations should publish normalized execution
evidence to the orchestrator after a real Playwright/API/JMeter/other runner completes. The
current package includes initial Playwright JSON, JUnit XML and JMeter CSV/JTL importers; it
does not silently launch arbitrary local commands or claim that tests ran when no runner is
configured. Add approved execution adapters behind the workflow interface for your environment.

### v0.4 production boundary

This is a runnable local reference implementation. A production deployment still needs a
persistent database/queue, authenticated users and RBAC, secure secrets, signed approvals,
real LLM provider, vector RAG, deployment-specific runner adapters, centralized artifact
storage, retention policies, observability and recovery testing.
