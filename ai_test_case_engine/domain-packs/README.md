
# Domain packs

The generation core is domain-independent. Add a domain pack to provide vocabulary,
risk prompts, test design patterns, output metadata and execution adapters.

Included domain coverage catalogue:
- Web UI: navigation, forms, session, browser compatibility, visual and accessibility.
- Mobile: permissions, lifecycle, offline mode, device/orientation, interruptions.
- API: methods, status codes, schema, auth, idempotency, pagination, rate limits, contracts.
- Performance: workload model, throughput, latency percentiles, saturation, soak, spike.
- Database: CRUD, constraints, transactions, isolation, migration, integrity, backup/restore.
- Security: authorization, input validation, session, secrets, safe negative testing.
- Integration: contracts, retries, timeouts, duplicate messages, ordering, eventual consistency.
- Reliability: failover, recovery, retry storms, degraded dependencies, graceful shutdown.

These are test-design prompts, not automatic authorization to run security scans, load tests,
fault injection or destructive operations. Require an approved environment and explicit limits.
