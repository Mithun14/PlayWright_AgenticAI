
from dataclasses import dataclass, asdict, field
from typing import Any

@dataclass
class Scenario:
    scenario_id: str
    requirement_ids: list[str]
    business_rule_ids: list[str]
    title: str
    description: str
    category: str
    techniques: list[str]
    risk: str = "Medium"
    assumptions: list[str] = field(default_factory=list)
    def to_dict(self): return asdict(self)

@dataclass
class TestCase:
    test_case_id: str
    title: str
    requirement_ids: list[str]
    scenario_ids: list[str]
    summary: str
    preconditions: list[str]
    steps: list[dict[str, Any]]
    expected_results: list[str]
    priority: str = "Medium"
    test_type: str = "Functional"
    techniques: list[str] = field(default_factory=list)
    business_rule_ids: list[str] = field(default_factory=list)
    test_data: list[dict[str, Any]] = field(default_factory=list)
    risk: str = "Medium"
    source: str = "Generated"
    reused_from: list[str] = field(default_factory=list)
    quality_score: float = 0
    review_status: str = "Pending Review"
    duplicate_of: str | None = None
    tags: list[str] = field(default_factory=list)
    def to_dict(self): return asdict(self)
