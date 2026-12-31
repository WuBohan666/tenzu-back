"""Usage: python coursework/validate_artifacts.py PATH_TO_WORKFLOW_SCHEMAS"""
import json
from pathlib import Path
import sys
from jsonschema import Draft202012Validator, RefResolver
import yaml

root = Path(__file__).resolve().parents[1]
schemas = Path(sys.argv[1])
docs = root / "docs/agent/api"
registry = {}
for path in schemas.glob("*.schema.json"):
    schema = json.loads(path.read_text(encoding="utf8"))
    registry[schema["$id"]] = schema

artifacts = {}
for path in sorted(docs.glob("*.yaml")):
    doc = yaml.safe_load(path.read_text(encoding="utf8"))
    schema = json.loads((schemas / (path.stem + ".schema.json")).read_text(encoding="utf8"))
    resolver = RefResolver.from_schema(schema, store=registry)
    Draft202012Validator(schema, resolver=resolver).validate(doc)
    for evidence in doc["evidence"]:
        source = (root / evidence["path"]).read_text(encoding="utf8")
        if evidence["symbol"] not in source:
            raise ValueError(f"Missing evidence: {evidence['id']}")
    artifacts[path.stem] = doc
    print(path.name, "schema and evidence OK")

ids = set()
for doc in artifacts.values():
    ids.add(doc["artifact_id"])
    for values in doc.values():
        if isinstance(values, list):
            ids.update(item["id"] for item in values if isinstance(item, dict) and "id" in item)
for risk in artifacts["risk-register"]["risks"]:
    for field in ("evidence_refs", "affected_refs", "mitigation_refs", "test_refs"):
        for link in risk.get(field, []):
            if link not in ids:
                raise ValueError(f"Unresolved risk reference: {link}")
print("Risk reference integrity OK")
