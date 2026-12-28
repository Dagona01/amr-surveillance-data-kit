"""Validate isolate and AST result CSV files against data_dictionary.csv.

python validator/validate.py --dictionary data_dictionary.csv \
    --isolates templates/isolates_example.csv --ast templates/ast_results_example.csv
Exit code 0 means no errors were found; 1 means problems were found.
"""
import argparse
import csv
import datetime as dt
import sys
from typing import Dict, List, Optional

RANGES = {"host_age_years": (0, 120), "zone_diameter_mm": (0, 60)}


def load_dictionary(path: str) -> Dict[str, List[dict]]:
    spec: Dict[str, List[dict]] = {}
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            spec.setdefault(row["table"], []).append(row)
    return spec


def read_csv(path: str) -> List[dict]:
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def check_table(name: str, rows: List[dict], fields: List[dict], today: Optional[dt.date] = None) -> List[str]:
    today = today or dt.date.today()
    errors: List[str] = []
    if rows:
        missing_cols = [f["field"] for f in fields if f["field"] not in rows[0]]
        for c in missing_cols:
            errors.append(f"{name}: column '{c}' is missing")
        if missing_cols:
            return errors
    for i, row in enumerate(rows, start=2):  # row 1 is the header
        for f in fields:
            col, typ, req = f["field"], f["type"], f["required"] == "yes"
            val = (row.get(col) or "").strip()
            where = f"{name} row {i} column '{col}'"
            if val == "":
                if req:
                    errors.append(f"{where}: required value is empty")
                continue
            if typ == "date":
                try:
                    d = dt.date.fromisoformat(val)
                    if d > today:
                        errors.append(f"{where}: date {val} is in the future")
                except ValueError:
                    errors.append(f"{where}: '{val}' is not a valid YYYY-MM-DD date")
            elif typ in ("float", "int"):
                try:
                    x = float(val)
                except ValueError:
                    errors.append(f"{where}: '{val}' is not a number")
                    continue
                if typ == "int" and x != int(x):
                    errors.append(f"{where}: '{val}' should be a whole number")
                lo, hi = RANGES.get(col, (None, None))
                if lo is not None and not (lo <= x <= hi):
                    errors.append(f"{where}: {val} is outside {lo} to {hi}")
                if col == "mic_mg_per_l" and x <= 0:
                    errors.append(f"{where}: MIC must be above 0")
            elif typ == "category" and f["allowed_values"]:
                if val not in f["allowed_values"].split("|"):
                    errors.append(f"{where}: '{val}' is not one of {f['allowed_values']}")
    return errors


def check_all(spec, isolates: List[dict], ast: List[dict], today: Optional[dt.date] = None) -> List[str]:
    errors = check_table("isolates", isolates, spec["isolates"], today)
    errors += check_table("ast_results", ast, spec["ast_results"], today)
    ids = [r.get("isolate_id", "").strip() for r in isolates]
    seen = set()
    for i, x in enumerate(ids, start=2):
        if x and x in seen:
            errors.append(f"isolates row {i}: duplicate isolate_id '{x}'")
        seen.add(x)
    for i, r in enumerate(ast, start=2):
        iid = (r.get("isolate_id") or "").strip()
        if iid and iid not in seen:
            errors.append(f"ast_results row {i}: isolate_id '{iid}' not found in isolates")
        method = (r.get("ast_method") or "").strip()
        if method == "disc_diffusion" and not (r.get("zone_diameter_mm") or "").strip():
            errors.append(f"ast_results row {i}: disc_diffusion needs zone_diameter_mm")
        if method in ("broth_microdilution", "etest") and not (r.get("mic_mg_per_l") or "").strip():
            errors.append(f"ast_results row {i}: {method} needs mic_mg_per_l")
    return errors


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dictionary", required=True)
    p.add_argument("--isolates", required=True)
    p.add_argument("--ast", required=True)
    a = p.parse_args(argv)
    errors = check_all(load_dictionary(a.dictionary), read_csv(a.isolates), read_csv(a.ast))
    for e in errors:
        print("ERROR:", e)
    print(f"{len(errors)} problem(s) found." if errors else "No problems found.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
