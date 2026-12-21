---
name: automatic-workflow-orchestration
description: Runs the domain-independent test design workflow and automatically produces uniquely named verification reports.
---

# Automatic Workflow Orchestration

1. Read the user-provided requirement and available project metadata.
2. Do not assume or hardcode a business domain; derive domain concepts from the current requirement.
3. Run the Python workflow orchestrator using `python -m ai_test_case_engine.cli run`.
4. Include project, module, test type, environment and build ID when known; use explicit neutral defaults when unavailable.
5. Let the orchestrator generate a unique execution ID, event journal and JSON/Excel/HTML/PDF reports.
6. If execution evidence exists, import it through a supported adapter. Never infer a test passed because no result exists.
7. Distinguish generated, approved, automated, executed and passed states.
8. Report the exact output directory and filenames to the user.
