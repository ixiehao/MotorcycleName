#!/usr/bin/env python3
"""Merge individually researched nickname batches without losing prior evidence."""
import argparse
import json
from pathlib import Path

from build import apply_nicknames

OUTCOMES = {"sourced_alias", "searched_no_confirmed_alias", "needs_source_review"}


def merge_batches(root, batches, audit_path=None):
    nickname_path = root / "data/model_nicknames.json"
    audit_path = Path(audit_path) if audit_path else Path(".research/nickname-research-2026-12-12.json")
    if not audit_path.is_absolute():
        audit_path = root / audit_path
    nicknames = json.loads(nickname_path.read_text())
    audit = json.loads(audit_path.read_text()) if audit_path.exists() else {"models": []}
    inventory = {entry["id"]: entry for entry in audit["models"]}
    model_dir = root / "data/models"
    for path in sorted(model_dir.glob("*.json")):
        if path.name == "cross_market.json":
            continue
        content = json.loads(path.read_text())
        for model in content["models"] if isinstance(content, dict) else content:
            if model["id"] not in inventory:
                inventory[model["id"]] = {"id": model["id"], "brand": model["brand"], "status": "pending_individual_review"}
                audit["models"].append(inventory[model["id"]])
            else:
                inventory[model["id"]]["brand"] = model["brand"]
    aliases = {entry["id"]: entry for entry in nicknames["models"]}
    for mid in aliases:
        if mid in inventory and "individual_review" not in inventory[mid]:
            inventory[mid]["status"] = "sourced_alias"
    updates = 0
    for batch in batches:
        reviews = batch.get("reviews", [])
        reviewed = set()
        for review in reviews:
            mid = review["id"]
            if mid not in inventory or mid in reviewed:
                raise ValueError(f"Unknown or repeated review: {mid}")
            if review.get("outcome") not in OUTCOMES:
                raise ValueError(f"Invalid review outcome: {mid}")
            if not review.get("queries") or any(not isinstance(q, str) or not q.strip() for q in review["queries"]):
                raise ValueError(f"Missing individual queries: {mid}")
            reviewed.add(mid)
            inventory[mid]["individual_review"] = review
            inventory[mid]["status"] = review["outcome"]
            updates += 1
        for entry in batch.get("models", []):
            mid = entry["id"]
            if mid not in reviewed:
                raise ValueError(f"Nickname without individual review: {mid}")
            target = aliases.setdefault(mid, {"id": mid, "aliases": []})
            for alias in entry["aliases"]:
                key = tuple(alias.get(k) for k in ("name", "language", "region", "scope"))
                if not any(tuple(a.get(k) for k in ("name", "language", "region", "scope")) == key for a in target["aliases"]):
                    target["aliases"].append(alias)
            inventory[mid]["status"] = "sourced_alias"
    nicknames["models"] = sorted(aliases.values(), key=lambda entry: entry["id"])
    apply_nicknames([{"id": mid} for mid in inventory], nicknames["models"])
    audit["method"] = "Initial brand/family discovery followed by exact-model queries. Individual queries and outcomes are stored under each model's individual_review. No confirmed alias is not a claim that no nickname exists."
    audit["progress"] = {
        "inventory_models": len(inventory),
        "individually_searched_models": sum("individual_review" in entry for entry in inventory.values()),
        "pending_individual_review": sum(entry["status"] == "pending_individual_review" for entry in inventory.values()),
        "models_with_sourced_aliases": len(aliases),
        "alias_count": sum(len(entry["aliases"]) for entry in aliases.values()),
    }
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    for path, data in ((nickname_path, nicknames), (audit_path, audit)):
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print(f"Merged {updates} individual reviews; {len(aliases)} models with sourced aliases")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batches", nargs="+", type=Path)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--audit-path", type=Path, help="Controlled local ledger path; defaults to ignored .research/")
    args = parser.parse_args()
    merge_batches(args.root, [json.loads(path.read_text()) for path in args.batches], args.audit_path)
