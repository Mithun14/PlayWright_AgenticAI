
import itertools
from .models import Scenario

TECHNIQUES = {
 "boundary": ["Boundary Value Analysis"],
 "limit": ["Boundary Value Analysis", "Equivalence Partitioning"],
 "maximum": ["Boundary Value Analysis"], "minimum": ["Boundary Value Analysis"],
 "duplicate": ["Negative Testing", "Equivalence Partitioning"],
 "status": ["State Transition Testing"],
 "state": ["State Transition Testing"],
 "multiple": ["Decision Table Testing"], "combination": ["Decision Table Testing"],
 "concurrent": ["Concurrency Testing"],
 "simultaneous": ["Concurrency Testing"],
 "timeout": ["Resilience Testing"],
 "retry": ["Resilience Testing"],
 "permission": ["Security Testing", "Negative Testing"],
 "unauthorized": ["Security Testing", "Negative Testing"],
 "integration": ["Integration Testing"],
 "available": ["Equivalence Partitioning", "Positive Testing"],
}

def select_techniques(text):
    low = text.lower()
    selected = set(["Positive Testing", "Negative Testing"])
    for key, techniques in TECHNIQUES.items():
        if key in low: selected.update(techniques)
    if any(x in low for x in ["must not", "cannot", "not allowed", "prohibited"]):
        selected.add("Negative Testing")
    if any(x in low for x in ["and", "if", "when", "unless"]):
        selected.add("Decision Table Testing")
    return sorted(selected)

def generate_scenarios(requirements):
    scenarios = []
    idx = 1
    for req in requirements:
        rules = req.get("business_rules", [])
        combined = req["text"] + " " + " ".join(x.get("text","") for x in rules)
        techs = select_techniques(combined)
        base = [
          ("Positive", "Verify the permitted business flow", ["Positive Testing"]),
          ("Negative", "Verify prohibited or invalid conditions", ["Negative Testing"]),
          ("Boundary", "Verify relevant minimum, maximum and limit conditions", ["Boundary Value Analysis"]),
          ("Exception", "Verify error and exceptional conditions", ["Error Guessing"]),
          ("Integration", "Verify relevant interactions with dependent components", ["Integration Testing"]),
          ("Concurrency", "Verify simultaneous operations where shared state or capacity is involved", ["Concurrency Testing"]),
          ("Security", "Verify authentication, authorization and data access controls where applicable", ["Security Testing"]),
          ("Resilience", "Verify timeout, retry and recovery behavior where applicable", ["Resilience Testing"])
        ]
        for category, title, technique in base:
            # Applicability is recorded as an assumption for review; avoid claiming all are mandatory.
            relevant = category in ("Positive","Negative")
            if category == "Boundary": relevant = any(k in combined.lower() for k in ["limit","maximum","minimum","capacity","range","length","size","age","date"])
            if category == "Concurrency": relevant = any(k in combined.lower() for k in ["capacity","concurrent","simultaneous","last seat","inventory","balance","duplicate"])
            if category == "Security": relevant = any(k in combined.lower() for k in ["auth","permission","role","access","secure","credential","learner"])
            if category == "Resilience": relevant = any(k in combined.lower() for k in ["timeout","retry","network","failure","recovery","service"])
            if category == "Integration": relevant = True
            if category == "Exception": relevant = True
            if relevant:
                scenarios.append(Scenario(
                    scenario_id=f"TS-{idx:04d}", requirement_ids=[req["requirement_id"]],
                    business_rule_ids=[x["rule_id"] for x in rules],
                    title=f"{title}: {req['requirement_id']}",
                    description=f"{title}. Source: {req['text']}",
                    category=category,
                    techniques=sorted(set(technique + [t for t in techs if t != "Positive Testing"])),
                    risk=req.get("priority","Medium"),
                    assumptions=["Applicability must be confirmed against detailed acceptance criteria."]
                ))
                idx += 1
    return [s.to_dict() for s in scenarios]
