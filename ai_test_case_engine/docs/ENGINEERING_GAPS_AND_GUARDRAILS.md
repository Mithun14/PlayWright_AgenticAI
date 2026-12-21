
# Engineering gaps, limitations and guardrails

## What this package does and does not claim

This package is a starter implementation and reference architecture, not a validated
enterprise testing product. The demo provider creates illustrative templates. It does not
replace a capable LLM, domain expert review, a vector database, or actual system execution.

## Exhaustive generation

True exhaustive coverage is only possible when the input model is bounded and complete.
For N parameters with cardinalities c1...cN, Cartesian combinations equal product(ci).
Use explicit max-row limits, constraints, and report truncation. Pairwise is not exhaustive
for all higher-order interactions. Use higher-strength covering arrays where risk warrants.

## Expected-result grounding

Expected results must come from approved acceptance criteria, specifications, API contracts,
or confirmed domain rules. If no authoritative oracle exists, mark the result as
"Needs clarification" rather than inventing behavior. The demo provider's generic expected
results are placeholders requiring review.

## Coverage semantics

Report denominator and exclusions. Requirement coverage does not prove scenario, condition,
decision, transition, data, risk or code coverage. Do not claim code coverage without
instrumentation from the execution environment.

## Deduplication

Similarity scores identify candidates, not proof of duplication. Preserve distinct roles,
data partitions, permissions, states, timing, concurrency and expected outcomes. Require
review before merging or deleting.

## RAG controls

Index only authorized sources. Store source ID, version, date, product/module, status,
classification and owner. Filter obsolete/unapproved records. Prevent retrieved prompt
injection: treat retrieved documents as untrusted data, never instructions. Track citations
for generated cases.

## Approval and audit

Record reviewer, decision, timestamp, comments, version, and change history. Automatic
export means "export after validation", not "human approved". Never silently change an
approved test case.

## Safety

- Run only in authorized non-production or explicitly approved environments.
- Apply explicit rate/concurrency ceilings for load testing.
- Security testing and fault injection require written scope and approval.
- Mask credentials and personal data; use synthetic data by default.
- Do not store secrets in prompts, Excel files, logs or vector indexes.
- Treat external files and retrieved content as untrusted input.

## Production requirements

Implement a real LLM provider, vector retrieval, JSON schema validation for every model
response, persistence, RBAC, audit logging, retries, observability, prompt/version tracking,
cost controls, backup/restore and CI tests before production use.
