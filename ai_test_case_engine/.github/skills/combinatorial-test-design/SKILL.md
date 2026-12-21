---
name: combinatorial-test-design
description: Design exhaustive or pairwise test combinations for bounded parameter spaces with explicit constraints and truncation reporting.
---
1. Extract parameters, allowed values, constraints and dependencies from approved requirements.
2. Calculate the Cartesian product size before generating cases.
3. Use exhaustive Cartesian generation only when within configured limits.
4. Otherwise ask whether to use pairwise or a higher-strength covering array; do not silently downgrade.
5. Record excluded combinations, constraints, truncation and uncovered pairs.
6. Never claim pairwise coverage is exhaustive higher-order coverage.
