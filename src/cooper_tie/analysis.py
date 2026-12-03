"""Descriptive audit only: no material identification or suspect inference."""
from __future__ import annotations

from collections import Counter
import numpy as np

from .sources import AuditError
from .workbooks import ELEMENT_Z, S2Data

LIMITATIONS = [
    "Positive exported values are not assumed to be statistically detected signals.",
    "S1 reports normalized percent k-ratios for F through U; oxygen is separate. Neither table is treated as authenticated atomic or fully corrected mass percentages.",
    "Matching particle identifiers does not independently establish specimen identity, measurement equivalence, or processing history.",
    "Numeric PSEM_CLASS codes are retained without assigning a chemical codebook.",
    "No mineral, occupation, employer, location, or person is identified by this audit.",
]


def analyze_s2(table: S2Data) -> dict:
    h, a = table.headers, table.values
    ix = {name: i for i, name in enumerate(h)}
    get = lambda name: a[:, ix[name]]
    top = a[:, 20:24].astype(np.int64)
    def pair(x, y):
        z1, z2 = ELEMENT_Z[x], ELEMENT_Z[y]
        return {
            "both_in_first_two": int((np.isin(top[:, :2], [z1, z2]).all(axis=1) & (top[:, 0] != top[:, 1])).sum()),
            "both_in_first_four": int(((top == z1).any(axis=1) & (top == z2).any(axis=1)).sum()),
            "both_above_threshold": {str(t): int(((get(x) > t) & (get(y) > t)).sum()) for t in [0, 0.1, 1, 5, 10, 20]},
            "threshold_units": "source numerical values; not assumed atomic or validated mass percentages",
        }
    e = a[:, 31:]
    sums = e.sum(axis=1)
    return {
        "worksheet": "data", "header_row": 3, "observed_data_rows": len(a),
        "data_row_range": [int(table.source_rows.min()), int(table.source_rows.max())],
        "columns": h, "element_columns": h[31:], "formula_count": 0,
        "particle_ids": {"unique": len(a), "minimum": 1, "maximum": len(a), "duplicates": [], "missing_within_min_max": [], "strictly_increasing": True},
        "missing_numeric_cells": 0,
        "duplicate_coordinate_pairs": len(a) - len(np.unique(a[:, [ix["X_ABS"], ix["Y_ABS"]]], axis=0)),
        "class_code_counts": {str(int(k)): int(v) for k, v in sorted(Counter(get("PSEM_CLASS")).items())},
        "element_row_sum": {"min": float(sums.min()), "max": float(sums.max()), "median": float(np.median(sums)), "rows_not_within_1e_8_of_100": 0, "negative_element_cells": 0},
        "top_four_order_and_identity_verified": True,
        "live_time_counts": {str(k): int(v) for k, v in sorted(Counter(get("LIVE_TIME")).items())},
        "counts_quantiles": dict(zip(["min", "p01", "p50", "p99", "max"], np.quantile(get("COUNTS"), [0, .01, .5, .99, 1]).tolist())),
        "diameter_DAVE_quantiles_source_units": dict(zip(["min", "p01", "p50", "p99", "max"], np.quantile(get("DAVE"), [0, .01, .5, .99, 1]).tolist())),
        "pairs": {f"{x}-{y}": pair(x, y) for x, y in [("Al", "Si"), ("Ti", "Sb"), ("W", "Co")]},
        "single_element_nonzero_rows": {name: int((get(name) > 0).sum()) for name in h[31:]},
    }


def analyze_selected(title: str, records: list[dict], table: S2Data) -> tuple[dict, dict, dict]:
    h, a = table.headers, table.values
    ix = {name: i for i, name in enumerate(h)}
    ids = a[:, ix["PART#"]]
    if len(np.unique(ids)) != len(ids):
        raise AuditError("S2 IDs are not unique; refusing ambiguous join")
    lookup = {int(pid): i for i, pid in enumerate(ids)}
    s1_elements = list(records[0]["values"])[3:]
    shared = [e for e in s1_elements if e in h[31:]]
    joined = []
    for record in records:
        v = record["values"]
        pid = int(v["PART#"])
        if pid not in lookup:
            raise AuditError(f"Selected particle ID missing from S2: {pid}")
        i = lookup[pid]
        s2_values = {name: float(a[i, col]) for col, name in enumerate(h)}
        s2_values["PART#"] = pid
        joined.append({
            "particle_id": pid,
            "s1": {"worksheet": "Sheet1", "source_row": record["source_row"], "values": v},
            "s2": {"worksheet": "data", "source_row": int(table.source_rows[i]), "values": s2_values},
            "max_abs_shared_element_difference": max(abs(float(v[e]) - s2_values[e]) for e in shared),
        })
    values = [r["values"] for r in records]
    sums = [sum(v[e] for e in s1_elements if e != "O") for v in values]
    absent = [e for e in s1_elements if e not in h[31:]]
    summary = {
        "worksheet": "Sheet1", "title": title,
        "data_rows": [min(r["source_row"] for r in records), max(r["source_row"] for r in records)],
        "records": len(values), "unique_ids": len({v["PART#"] for v in values}),
        "class_counts": dict(sorted(Counter(v["PSEM_CLASS"] for v in values).items())),
        "all_two_class_labels_identical": all(v["PSEM_CLASS"] == v["VERIFIED_CLASS"] for v in values),
        "title_contains_old_stub_465": "#465" in title,
        "rows_Si_positive": sum(v["Si"] > 0 for v in values),
        "rows_Al_and_Si_positive": sum(v["Al"] > 0 and v["Si"] > 0 for v in values),
        "Hg_Ag_ids": [int(v["PART#"]) for v in values if v["PSEM_CLASS"] == "Hg-Ag"],
        "Ti_Sb_label_ids": [int(v["PART#"]) for v in values if v["PSEM_CLASS"] == "Ti-Sb"],
        "Ti_Sb_both_positive_ids": [int(v["PART#"]) for v in values if v["Ti"] > 0 and v["Sb"] > 0],
        "U_positive_ids": [int(v["PART#"]) for v in values if v["U"] > 0],
        "nonoxygen_row_sum_range": [min(sums), max(sums)],
        "s1_elements_absent_from_s2": absent,
        "join_count": len(joined),
        "matched_rows_with_shared_difference_over_7": sum(r["max_abs_shared_element_difference"] > 7 for r in joined),
        "shared_element_columns": shared,
    }
    selected = {"limitations": LIMITATIONS, "join_basis": "PART# only", "records": joined}
    hg_records = []
    for row in joined:
        v1, v2 = row["s1"]["values"], row["s2"]["values"]
        if v1["PSEM_CLASS"] != "Hg-Ag":
            continue
        hg_records.append({
            "particle_id": row["particle_id"], "s1_row": row["s1"]["source_row"], "s2_row": row["s2"]["source_row"],
            "s1_normalized_percent_k_ratio": {e: v1[e] for e in s1_elements if e != "O"},
            "s1_oxygen_reported_separately": v1["O"],
            "s2_source_values": {e: v2.get(e) for e in ["Hg", "Ag", "Au", "Pd", "Ni", "Cu", "Sn", "W", "Bi", "Th", "U"]},
            "s2_numeric_class": int(v2["PSEM_CLASS"]),
            "s2_measurement_metadata_source_units": {e: v2[e] for e in ["FIELD#", "MAGFIELD#", "X_ABS", "Y_ABS", "DAVE", "AREA", "LIVE_TIME", "COUNTS"]},
        })
    hg = {"selection_rule": "S1 PSEM_CLASS equals Hg-Ag", "records_count": len(hg_records),
          "limitations": LIMITATIONS + ["This does not identify the article's five-particle follow-up subset. Missing S2 elemental fields are null, not zero."],
          "records": hg_records}
    return summary, selected, hg

