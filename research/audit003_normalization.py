"""Exact-rational, ID-only normalization constraints for the Audit002 export.

This file is deliberately outside src/cooper_tie: Audit002's code is preserved.
No acquisition stage, chemical identity, or person is inferred here.
"""
from __future__ import annotations

import argparse
import datetime as dt
from decimal import Decimal, localcontext
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cooper_tie.pipeline import publish_noreplace, write_json
from cooper_tie.sources import AuditError, sha256_file

EXCLUDED = {"PART#", "PSEM_CLASS", "VERIFIED_CLASS", "O"}
S1_TOLERANCE = Fraction(1, 10**10)
LIMITATIONS = [
    "The comparison joins PART# identifiers only; physical specimen identity and processing stage are not established.",
    "S1 values are reported normalized percent k-ratios; oxygen is separate. S2 values retain their published numerical scale. No atomic or corrected mass percentages are assumed.",
    "The test excludes a restricted numerical explanation: retaining the positive shared-element values and applying one scalar per row, with the stated rounding intervals. It does not exclude refitting, remeasurement, element-specific corrections, or a different identifier mapping.",
    "Missing columns and null values are distinct from numeric zero.",
    "Narrative compositions may concern different measurements or units. Failure to map them to these tables is not a refutation of the physical findings.",
]


def number(value) -> Fraction:
    if isinstance(value, bool) or value is None or not isinstance(value, (int, float, Decimal, Fraction)):
        raise AuditError("Expected a finite numeric value")
    if isinstance(value, Fraction):
        return value
    d = value if isinstance(value, Decimal) else Decimal(str(value))
    if not d.is_finite():
        raise AuditError("Nonfinite number")
    return Fraction(d)


def exact(value: Fraction | None):
    if value is None:
        return None
    with localcontext() as context:
        context.prec = 50
        decimal = str(Decimal(value.numerator) / Decimal(value.denominator))
    return {"numerator": str(value.numerator), "denominator": str(value.denominator), "decimal": decimal}


def source_values(values: dict, names: list[str]) -> dict:
    return {name: None if values.get(name) is None else float(number(values[name])) for name in names}


def positive_shared(s1: dict, s2: dict) -> tuple[dict[str, Fraction], dict[str, Fraction], list[str]]:
    y, x, absent = {}, {}, []
    for name in sorted(set(s1) - EXCLUDED):
        if s1[name] is None:
            continue
        value = number(s1[name])
        if value < 0:
            raise AuditError("Negative S1 value")
        if value == 0:
            continue
        if name not in s2 or s2[name] is None:
            absent.append(name)
            continue
        raw = number(s2[name])
        if raw < 0:
            raise AuditError("Negative S2 value")
        y[name], x[name] = value, raw
    return y, x, absent


def scalar_feasibility(s1: dict, s2: dict, epsilon: Fraction,
                       s1_tolerance: Fraction = S1_TOLERANCE,
                       zero_policy: str = "clipped") -> dict:
    """Seek alpha>0 with y_i in its S1 interval and y_i=alpha*x_i.

    Each nonzero S2 value gets [max(0,x-epsilon),x+epsilon]. A zero
    remains exactly zero under 'strict', or gets [0,epsilon] under 'clipped'.
    """
    epsilon, s1_tolerance = number(epsilon), number(s1_tolerance)
    if epsilon < 0 or s1_tolerance < 0 or zero_policy not in {"strict", "clipped"}:
        raise AuditError("Invalid interval policy")
    y, x, absent = positive_shared(s1, s2)
    if len(y) < 2:
        return {"status": "untestable", "positive_shared_elements": list(y), "positive_s1_elements_missing_in_s2": absent,
                "reason": "Fewer than two positive shared S1 elements; ratio test is underdetermined."}
    lower, upper = Fraction(0), None
    lower_element, upper_element = None, None
    zero_conflicts = []
    for name in y:
        yl, yu = max(Fraction(0), y[name] - s1_tolerance), y[name] + s1_tolerance
        if x[name] == 0 and zero_policy == "strict":
            xl = xu = Fraction(0)
        else:
            xl, xu = max(Fraction(0), x[name] - epsilon), x[name] + epsilon
        if xu == 0:
            if yl > 0:
                zero_conflicts.append(name)
            continue
        lo = yl / xu
        hi = yu / xl if xl > 0 else None
        if lo > lower:
            lower, lower_element = lo, name
        if hi is not None and (upper is None or hi < upper):
            upper, upper_element = hi, name
    feasible = not zero_conflicts and (upper is None or (upper > 0 and lower <= upper))
    return {"status": "compatible" if feasible else "incompatible", "positive_shared_elements": list(y),
            "positive_s1_elements_missing_in_s2": absent, "zero_conflicts": zero_conflicts,
            "scalar_lower": exact(lower), "scalar_lower_witness": lower_element,
            "scalar_upper": exact(upper), "scalar_upper_witness": upper_element,
            "upper_is_unbounded": upper is None, "endpoint_equality_allowed": True}


def minimum_uniform_perturbation(s1: dict, s2: dict) -> dict:
    """min_beta>=0 max_i |x_i-beta*y_i| for exact S1 decimal values.

    Intersecting [(x_i-delta)/y_i,(x_i+delta)/y_i] gives
    delta*=max_(i<j) abs(x_i*y_j-x_j*y_i)/(y_i+y_j).
    Nonnegative source x and positive y ensure a nonnegative feasible beta.
    """
    y, x, absent = positive_shared(s1, s2)
    names = list(y)
    if len(names) < 2:
        return {"status": "untestable", "positive_shared_elements": names}
    candidates = []
    for i, left in enumerate(names):
        for right in names[i + 1:]:
            delta = abs(x[left] * y[right] - x[right] * y[left]) / (y[left] + y[right])
            candidates.append((delta, left, right))
    delta, left, right = max(candidates)
    lo = max(Fraction(0), max((x[name] - delta) / y[name] for name in names))
    hi = min((x[name] + delta) / y[name] for name in names)
    if lo > hi:
        raise AuditError("Exact minimum-perturbation certificate failed its interval check")
    return {"status": "computed", "delta_source_units": float(delta), "delta_exact": exact(delta),
            "witness_pair": [left, right], "witness_s1_values": {name: exact(y[name]) for name in [left, right]},
            "witness_s2_values": {name: exact(x[name]) for name in [left, right]},
            "feasible_beta_lower": exact(lo), "feasible_beta_upper": exact(hi),
            "optimum_allows_positive_beta": hi > 0,
            "positive_scale_note": "If the optimum interval is only beta=0, delta is an infimum for strictly positive beta; all actual tested rows have a positive feasible beta.",
            "interpretation": "Minimum uniform absolute perturbation to retained S2 values for one scalar, taking S1 decimals as exact. It is not measurement uncertainty."}


def column_summary(records: list[dict], name: str) -> dict:
    missing, zeros, positives = [], [], []
    for row in records:
        values = row["s1"]["values"]
        pid = int(number(row["particle_id"]))
        if name not in values or values[name] is None:
            missing.append(pid)
        elif number(values[name]) == 0:
            zeros.append(pid)
        elif number(values[name]) > 0:
            positives.append(pid)
        else:
            raise AuditError("Negative selected value")
    return {"column": name, "records_checked": len(records), "missing_or_null_ids": missing,
            "zero_ids": zeros, "positive_ids": positives,
            "all_records_present_and_numeric_zero": len(zeros) == len(records)}


def read_verified(input_run: Path) -> tuple[list[dict], dict]:
    manifest_path, selected_path = input_run / "manifest.json", input_run / "selected61.json"
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    if manifest.get("status") != "complete":
        raise AuditError("Audit002 manifest is not complete")
    expected = manifest["outputs"]["selected61.json"]
    if selected_path.stat().st_size != expected["bytes"]:
        raise AuditError("Selected-table byte count differs from Audit002 manifest")
    selected_bytes = selected_path.read_bytes()
    digest = hashlib.sha256(selected_bytes).hexdigest()
    if digest != expected["sha256"]:
        raise AuditError("Selected-table SHA-256 differs from Audit002 manifest")
    # Parse only the bytes that have just passed the manifest comparison.
    selected = json.loads(selected_bytes, parse_float=Decimal)
    records = selected.get("records", [])
    if len(records) != 61:
        raise AuditError("Expected all 61 selected records")
    ids = []
    for row in records:
        pid = number(row["particle_id"])
        if pid.denominator != 1 or pid <= 0 or pid > 2**53 - 1:
            raise AuditError("Selected particle ID is not a positive safe integer")
        ids.append(int(pid))
        for name in ["s1", "s2"]:
            if number(row[name]["values"]["PART#"]) != pid:
                raise AuditError("Inconsistent nested particle identifier")
            source_row = number(row[name]["source_row"])
            if source_row.denominator != 1 or source_row < 1:
                raise AuditError("Invalid source row")
    if len(set(ids)) != 61:
        raise AuditError("Duplicate selected particle ID")
    provenance = {"audit002_manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
                  "selected61_sha256": digest, "selected61_bytes": len(selected_bytes),
                  "input_run": str(input_run), "audit002_source_lock_sha256": manifest.get("source_lock_sha256")}
    return records, provenance


def calculate(records: list[dict]) -> dict:
    probes, counts = [], {}
    for epsilon in [Fraction(1, 2000), Fraction(1, 200)]:
        for zero_policy in ["strict", "clipped"]:
            counts[f"{float(epsilon):g}_{zero_policy}"] = {"compatible": 0, "incompatible": 0, "untestable": 0}
    for row in records:
        s1, s2 = row["s1"]["values"], row["s2"]["values"]
        policies = {}
        for epsilon in [Fraction(1, 2000), Fraction(1, 200)]:
            for policy in ["strict", "clipped"]:
                key = f"{float(epsilon):g}_{policy}"
                policies[key] = scalar_feasibility(s1, s2, epsilon, S1_TOLERANCE, policy)
                counts[key][policies[key]["status"]] += 1
        probes.append({"particle_id": int(number(row["particle_id"])), "s1_row": int(number(row["s1"]["source_row"])),
                       "s2_row": int(number(row["s2"]["source_row"])), "interval_tests": policies,
                       "minimum_uniform_perturbation_exact_s1": minimum_uniform_perturbation(s1, s2)})
    computed = [p for p in probes if p["minimum_uniform_perturbation_exact_s1"]["status"] == "computed"]
    def dvalue(p):
        d = p["minimum_uniform_perturbation_exact_s1"]["delta_exact"]
        return Fraction(int(d["numerator"]), int(d["denominator"]))
    def witness(p):
        return {"particle_id": p["particle_id"], "s1_row": p["s1_row"], "s2_row": p["s2_row"],
                **p["minimum_uniform_perturbation_exact_s1"]}
    def ids_for(names):
        return [int(number(row["particle_id"])) for row in records
                if all(row["s1"]["values"].get(name) is not None and number(row["s1"]["values"][name]) > 0 for name in names)]
    narrative = {"note": LIMITATIONS[-1], "paper_doi": "10.1111/1556-4029.70372",
                 "Hg_Ag_Sn_Cu_positive_ids": ids_for(["Hg", "Ag", "Sn", "Cu"]),
                 "Hg_Ag_Sn_positive_ids": ids_for(["Hg", "Ag", "Sn"]),
                 "U_Si_Al_Pb_positive_ids": ids_for(["U", "Si", "Al", "Pb"]),
                 "U_positive_ids": ids_for(["U"]), "W_Co_positive_ids": ids_for(["W", "Co"]),
                 "reported_uranium_example": {"U": 70, "Si": 15, "Al": 12, "Pb": 2},
                 "reported_tungsten_cobalt_example": {"W": 95, "Co": 4}, "candidate_rows": []}
    for row in records:
        pid = int(number(row["particle_id"]))
        if pid not in {2112, 36642, 87508, 147490}:
            continue
        keys = ["O", "Hg", "Ag", "Sn", "Cu", "Ni", "U", "Si", "Al", "Pb", "W", "Co"]
        entry = {"particle_id": pid, "s1_row": int(number(row["s1"]["source_row"])), "s2_row": int(number(row["s2"]["source_row"])),
                 "s1_values": source_values(row["s1"]["values"], keys), "s2_values": source_values(row["s2"]["values"], keys),
                 "mapping_status": "Selected for numerical inspection; not established as the paper's confirmed specimen."}
        if pid == 147490:
            entry["W_Co_ratios"] = {"reported_95_over_4": exact(Fraction(95, 4)),
                                    "s1": exact(number(row["s1"]["values"]["W"]) / number(row["s1"]["values"]["Co"])),
                                    "s2": exact(number(row["s2"]["values"]["W"]) / number(row["s2"]["values"]["Co"]))}
        narrative["candidate_rows"].append(entry)
    return {"audit": "003-normalization", "limitations": LIMITATIONS,
            "selection_definition": "For each ID-only pair, use every S1 element except oxygen with S1 value>0 and an explicitly present, nonnull S2 column. All other columns may be omitted; they impose no ratio constraint. Fewer than two retained elements is untestable.",
            "arithmetic": "Exact rational arithmetic from the verified JSON decimal tokens; displayed decimals are informational. Decisions do not use floating-point thresholds.",
            "s1_interval_half_width": exact(S1_TOLERANCE), "s2_interval_half_widths": [exact(Fraction(1, 2000)), exact(Fraction(1, 200))],
            "scalar_model": "For retained elements only, seek alpha>0 with y_i=alpha*x_i and x_i,y_i lying in their stated independent intervals. Endpoint equality is allowed.",
            "minimum_perturbation_formula": "delta*=max_(i<j) abs(x_i*y_j-x_j*y_i)/(y_i+y_j), taking S1 y exactly and permitting a common beta in x_i≈beta*y_i.",
            "minimum_perturbation_proof": "Intervals [(x_i-delta)/y_i,(x_i+delta)/y_i] have a common point exactly when every lower endpoint is no greater than every upper endpoint. Rearranging each pair gives the displayed bound. Nonnegative x and positive y permit a nonnegative beta; each reported optimum is checked for a nonempty interval.",
            "policy_counts": counts, "minimum_observed_required_perturbation": witness(min(computed, key=dvalue)),
            "maximum_observed_required_perturbation": witness(max(computed, key=dvalue)),
            "columns_all61": {name: column_summary(records, name) for name in ["Cu", "Pb"]},
            "narrative_mapping_checks": narrative, "records": probes}


def execute(input_run: Path, output: Path) -> dict:
    if output.exists() or output.is_symlink():
        raise AuditError("Output exists; choose a new immutable run directory")
    records, source = read_verified(input_run)
    code_paths = [Path(__file__).resolve(), ROOT / "tests" / "test_normalization003.py",
                  ROOT / "src" / "cooper_tie" / "pipeline.py", ROOT / "src" / "cooper_tie" / "sources.py"]
    code = {str(path.relative_to(ROOT)): sha256_file(path) for path in code_paths}
    result = calculate(records)
    _, source_again = read_verified(input_run)
    if source_again != source or any(sha256_file(ROOT / name) != digest for name, digest in code.items()):
        raise AuditError("Input or calculation code changed during execution")
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".normalization-", dir=output.parent))
    try:
        write_json(staging / "normalization.json", result)
        artifact = staging / "normalization.json"
        manifest = {"status": "complete", "audit": "003-normalization", "completed_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                    "sources": source, "code_sha256": code,
                    "outputs": {artifact.name: {"bytes": artifact.stat().st_size, "sha256": sha256_file(artifact)}},
                    "python": sys.version, "command": sys.argv, "manifest_written_last": True}
        write_json(staging / "manifest.json", manifest)
        publish_noreplace(staging, output)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    return {"output": str(output), "policy_counts": result["policy_counts"],
            "minimum_required_perturbation": result["minimum_observed_required_perturbation"]["delta_source_units"]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-run", type=Path, default=ROOT / "results" / "audit-002" / "run")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        print(json.dumps(execute(args.input_run, args.output), indent=2, allow_nan=False))
    except (AuditError, OSError, ValueError, KeyError) as exc:
        print(f"Normalization audit failed: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
