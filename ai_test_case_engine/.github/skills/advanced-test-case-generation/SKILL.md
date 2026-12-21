---
name: advanced-test-case-generation
description: Generate engineering-grade test cases from approved requirements and scenarios using test design techniques, historical RAG references and explicit traceability.
---
# Procedure
1. Read normalized requirements, acceptance criteria and business rules.
2. Retrieve historical approved cases; use them as examples and gap indicators only.
3. Select applicable test design techniques: equivalence partitioning, boundary values,
   decision tables, state transitions, pairwise, use cases, error guessing, risk-based,
   concurrency, resilience, security and integration.
4. Generate positive, negative, boundary, edge, exception and applicable non-functional cases.
5. For exhaustive mode, enumerate identified valid combinations within configured limits.
6. Mark assumptions and unresolved expected behavior; never invent requirements.
7. Emit data matching `schemas/test-case.schema.json`.
8. Link every case to requirement and scenario IDs.
9. Pass cases to coverage, deduplication and quality validators.
10. Export only according to approval policy.
