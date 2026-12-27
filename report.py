"""Recalculate field scores and run one offline supplier-number rule."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from supplier import scoped

DATA = Path(__file__).resolve().parent / "data"
FIELDS = {"company_number", "legal_name", "registered_address", "insurance_expiry"}
BINARY = {"supported", "conflicting"}


def read_rows(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def index(rows):
    result = {}
    for row in rows:
        key = row["pdf_id"], row["field"]
        if not key[0] or key[1] not in FIELDS or key in result:
            raise ValueError(f"Bad or repeated field: {key}")
        result[key] = row
    return result


def load_fields():
    rows = index(read_rows("casetrail-results.csv"))
    audit = index(read_rows("reachability.csv"))
    if len(rows) != 72 or len({doc for doc, _ in rows}) != 18:
        raise ValueError("Expected 18 documents with four fields each")
    present = {k for k, r in rows.items() if r["reference_decision"] in BINARY}
    if len(present) != 40 or present != audit.keys():
        raise ValueError("The audit must cover exactly the present fields")
    for key, row in rows.items():
        ref = row["reference_decision"]
        if ref not in BINARY | {"missing"}:
            raise ValueError(f"Bad reference: {key}")
        for method in ("roberta", "roberta_verified", "luna_verified"):
            if method != "luna_verified" and row[method + "_decision"] not in BINARY | {"missing", "insufficient"}:
                raise ValueError(f"Bad decision: {key}")
            valid = {"1", "0"} if key in present else {""}
            if row[method + "_value_match_if_present"] not in valid:
                raise ValueError(f"Bad value score: {key}")
        for method in ("rules", "reader"):
            valid = {"match", "mismatch"} if key in present else {"correctly_blank"}
            if row[f"exploratory_{method}_before_verification"] not in valid:
                raise ValueError(f"Bad candidate score: {key}")
    for key, row in audit.items():
        flags = [row[n] for n in ("in_text", "in_line", "allowed_form", "reachable")]
        if not set(flags) <= {"0", "1"} or flags != sorted(flags, reverse=True):
            raise ValueError(f"Invalid audit stages: {key}")
    return rows, audit


def metrics(rows, method):
    counts = Counter()
    for row in rows.values():
        decision = row[method + "_decision"]
        alert = decision == "conflicting"
        true = alert and row["reference_decision"] == "conflicting"
        exact = row[method + "_value_match_if_present"] == "1"
        counts["definite"] += decision in BINARY
        counts["false"] += alert and not true
        counts["true"] += true
        counts["repair"] += true and exact
        counts["exact"] += exact
    return counts


def suppliers():
    cases = json.loads((DATA / "suppliers.json").read_text(encoding="utf-8"))
    if len(cases) != 20 or {r["id"] for r in cases} != set(range(1, 21)):
        raise ValueError("Expected distinct cases 1 to 20")
    for row in cases:
        row["rule"] = scoped(row["example"])
        for key in ("expected", "recorded", "rule"):
            if row[key] is not None and row[key] not in row["example"]:
                raise ValueError(f"Unquoted number in case {row['id']}")
        row["fallback"] = row["rule"] or row["recorded"]
    return cases


def outcomes(cases, method):
    result = Counter()
    for row in cases:
        answer, gold = row[method], row["expected"]
        if gold is None:
            label = "blank" if answer is None else "spurious"
        elif answer is None:
            label = "miss"
        else:
            label = "hit" if answer == gold else "wrong"
        result[label] += 1
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=int, choices=range(1, 21), metavar="1..20")
    args = parser.parse_args()
    cases = suppliers()
    if args.case:
        row = next(r for r in cases if r["id"] == args.case)
        print(row["example"])
        for key in ("rule", "fallback", "recorded", "expected"):
            print(f"{key:12} {row[key] or '(no number)'}")
        return

    rows, audit = load_fields()
    before, after = [metrics(rows, m) for m in ("roberta", "roberta_verified")]
    conflicts = {k for k, r in rows.items() if r["reference_decision"] == "conflicting"}
    print(f"18 PDF inputs | {len(rows)} claims | {len(conflicts)} conflicts")
    print(f"{'Recorded RoBERTa results':36} Before   After")
    for key, name in [("definite", "Definite decisions"), ("false", "False alerts"),
                      ("true", "True alerts"), ("repair", "True alerts with exact correction"),
                      ("exact", "Exact present values")]:
        print(f"{name:36} {before[key]:6} {after[key]:7}")
    print("\nRecorded audit flags")
    for stage in ("in_text", "in_line", "allowed_form", "reachable"):
        print(stage, sum(int(r[stage]) for r in audit.values()), "/", len(audit))
    print("Reachable conflict corrections:", sum(int(audit[k]["reachable"]) for k in conflicts), "/", len(conflicts))
    print("Luna after verification:", sum(r["luna_verified_value_match_if_present"] == "1" for r in rows.values()), "/", len(audit))
    for method in ("rules", "reader"):
        scores = Counter(r[f"exploratory_{method}_before_verification"] for r in rows.values())
        print("Exploratory", method, "before verification:", dict(scores))
    print("\n20 fictional supplier cases | live rule, recorded reader")
    for method in ("rule", "fallback", "recorded"):
        print(method, dict(outcomes(cases, method)))
    print("Fallbacks:", sum(r["rule"] is None for r in cases))


if __name__ == "__main__":
    main()
