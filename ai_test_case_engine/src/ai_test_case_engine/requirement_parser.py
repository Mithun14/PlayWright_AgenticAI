
from jsonschema import validate
from pathlib import Path
import json

def load_requirements(path, schema_path=None):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if schema_path:
        schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))
        validate(instance=data, schema=schema)
    normalized = []
    for item in data["requirements"]:
        rules = item.get("business_rules", [])
        normalized.append({
            "requirement_id": item["requirement_id"].strip(),
            "text": item["text"].strip(),
            "priority": item.get("priority", "Medium"),
            "acceptance_criteria": item.get("acceptance_criteria", []),
            "business_rules": rules,
            "constraints": item.get("constraints", []),
            "source": item.get("source", "User supplied")
        })
    return {"project": data["project"], "suite_name": data.get("suite_name","Generated Suite"),
            "sub_suite_name": data.get("sub_suite_name","Generated Tests"),
            "requirements": normalized}
