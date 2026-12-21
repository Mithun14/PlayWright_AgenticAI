
from abc import ABC, abstractmethod
from .models import TestCase

class GenerationProvider(ABC):
    @abstractmethod
    def generate_test_cases(self, requirement, scenarios, retrieved_examples):
        """Return a list of TestCase-compatible dictionaries."""
        raise NotImplementedError

class DemoProvider(GenerationProvider):
    """Deterministic demo provider; replace with an LLM-backed implementation."""
    def generate_test_cases(self, requirement, scenarios, retrieved_examples):
        out, idx = [], 1
        text = requirement["text"]
        rid = requirement["requirement_id"]
        rules = requirement.get("business_rules", [])
        for scenario in scenarios:
            cat = scenario["category"]
            title = scenario["title"]
            if cat == "Positive":
                cases = [("Valid learner performs permitted action", ["Learner is authenticated", "Target item is available"],
                          ["Open the application", "Navigate to the item", "Perform the permitted action"],
                          ["Operation succeeds", "The resulting state is persisted"])]
            elif cat == "Negative":
                cases = [("Attempt prohibited or invalid action", ["Relevant invalid or prohibited condition is established"],
                          ["Open the application", "Attempt the prohibited action"],
                          ["Operation is rejected", "No invalid state change is persisted"])]
            elif cat == "Boundary":
                cases = [("Verify values immediately below, at and above the defined limit", ["The applicable limit is known from an approved requirement"],
                          ["Prepare below-limit, at-limit and above-limit data", "Attempt the operation for each data point"],
                          ["Below-limit behavior matches the requirement", "At-limit behavior matches the requirement", "Above-limit behavior matches the requirement"])]
            elif cat == "Concurrency":
                cases = [("Verify concurrent requests preserve shared-state constraints", ["A controlled test environment and synchronized clients are available"],
                          ["Prepare the shared resource at its critical boundary", "Submit concurrent requests", "Inspect final persisted state"],
                          ["System preserves the stated capacity or consistency invariant", "No duplicate or over-allocation occurs"])]
            elif cat == "Security":
                cases = [("Verify access control for the operation", ["Test identities with distinct authorization levels are available"],
                          ["Authenticate using each test identity", "Attempt the operation", "Inspect response and persisted state"],
                          ["Only authorized identities can perform the operation", "Unauthorized attempts do not change protected state"])]
            elif cat == "Resilience":
                cases = [("Verify safe behavior during dependency or network failure", ["A controlled fault-injection environment is available and approved"],
                          ["Simulate the approved failure condition", "Attempt the operation", "Restore the dependency and inspect recovery"],
                          ["System fails safely without corrupting state", "Recovery behavior matches documented requirements"])]
            elif cat == "Integration":
                cases = [("Verify end-to-end interaction with dependent components", ["Required dependent components are available in a test environment"],
                          ["Initiate the business operation", "Inspect relevant downstream interactions", "Verify persisted result"],
                          ["Components exchange the expected data", "End-to-end result is consistent"])]
            else:
                cases = [("Verify exceptional condition handling", ["The exceptional condition can be safely established"],
                          ["Establish the exceptional condition", "Perform the operation", "Inspect user feedback and system state"],
                          ["A meaningful error or recovery response is provided", "No unintended state change occurs"])]
            for name, pre, steps, expected in cases:
                out.append({
                    "test_case_id": f"TC-{idx:05d}", "title": f"{rid} - {name}",
                    "requirement_ids": [rid], "scenario_ids": [scenario["scenario_id"]],
                    "business_rule_ids": [r["rule_id"] for r in rules],
                    "summary": f"Verify that the system behaves correctly for: {scenario['description']}",
                    "preconditions": pre,
                    "steps": [{"step": n+1, "action": s, "expected_result": expected[min(n, len(expected)-1)]} for n,s in enumerate(steps)],
                    "expected_results": expected, "priority": requirement.get("priority","Medium"),
                    "test_type": "Functional", "techniques": scenario["techniques"],
                    "risk": scenario.get("risk","Medium"), "source": "Generated",
                    "reused_from": [], "review_status": "Pending Review", "tags": [cat]
                })
                idx += 1
        return out
