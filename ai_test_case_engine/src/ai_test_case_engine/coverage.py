
def calculate_coverage(requirements, scenarios, cases):
    req_ids = {r["requirement_id"] for r in requirements}
    covered_req = {rid for c in cases for rid in c.get("requirement_ids", [])}
    scenario_ids = {s["scenario_id"] for s in scenarios}
    covered_scenarios = {sid for c in cases for sid in c.get("scenario_ids", [])}
    rules = {b["rule_id"] for r in requirements for b in r.get("business_rules", [])}
    covered_rules = {bid for c in cases for bid in c.get("business_rule_ids", [])}
    def pct(a,b): return round(100*len(a & b)/len(b), 2) if b else 100.0
    return {
      "requirements": {"total":len(req_ids),"covered":len(req_ids & covered_req),"uncovered":sorted(req_ids-covered_req),"coverage_pct":pct(covered_req,req_ids)},
      "scenarios": {"total":len(scenario_ids),"covered":len(scenario_ids & covered_scenarios),"uncovered":sorted(scenario_ids-covered_scenarios),"coverage_pct":pct(covered_scenarios,scenario_ids)},
      "business_rules": {"total":len(rules),"covered":len(rules & covered_rules),"uncovered":sorted(rules-covered_rules),"coverage_pct":pct(covered_rules,rules)}
    }
