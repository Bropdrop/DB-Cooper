"""Audit selected-particle records and perform an explicitly ID-only S2 join."""
from collections import Counter
import json
from pathlib import Path

import numpy as np
import openpyxl

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "analysis"


def main():
    path = ROOT / "sources" / "JFO-71-2439-s002.xlsx"
    w = openpyxl.load_workbook(path,read_only=True,data_only=False)
    s = w["Sheet1"]
    header = list(next(s.iter_rows(min_row=3,max_row=3,values_only=True)))
    records = []
    for row_number,row in enumerate(s.iter_rows(min_row=4,values_only=True),4):
        if row[0] is not None:
            rec = dict(zip(header,row))
            rec["excel_row"] = row_number
            records.append(rec)
    title=s["A1"].value
    w.close()
    cache = np.load(OUT/"s2_readonly_cache.npz")
    a = cache["data"]
    h2 = cache["headers"].tolist()
    ix = {k:i for i,k in enumerate(h2)}
    lookup = {int(row[ix["PART#"]]):i for i,row in enumerate(a)}
    join = []
    common = [x for x in header[4:] if x in h2[31:]]
    examples = {2112,3064,58605,8530,13433,92109}
    for r in records:
        pid = int(r["PART#"])
        if pid not in lookup:
            join.append({"PART#":pid,"matched":False})
            continue
        i=lookup[pid]
        shared_deltas={x:float(r[x]-a[i,ix[x]]) for x in common}
        j={"PART#":pid,"matched":True,"s1_row":r["excel_row"],"s2_row":int(cache["source_rows"][i]),"s1_label":r["PSEM_CLASS"],"s2_numeric_class":int(a[i,ix["PSEM_CLASS"]]),"max_abs_shared_difference":max(abs(x) for x in shared_deltas.values())}
        if pid in examples:
            j["selected_values_s1"]={x:r[x] for x in ["O","Al","Si","Ti","Ni","Cu","Pd","Ag","Sn","Sb","Ba","W","Au","Hg","Bi","Th","U"]}
            j["selected_values_s2"]={x:float(a[i,ix[x]]) if x in ix else None for x in j["selected_values_s1"]}
        join.append(j)
    normalized_sums=[sum(float(r[x]) for x in header[4:]) for r in records]
    result={
        "source_file":path.name,"sheet":"Sheet1","data_rows":[4,64],
        "records":len(records),"unique_ids":len({r["PART#"] for r in records}),
        "title_contains_old_stub_465":"#465" in title,
        "unit_statement":"Normalized percent k-ratio for F through U; oxygen is reported separately. Do not reinterpret as atomic or fully corrected mass percent.",
        "element_columns":header[3:],
        "class_counts":dict(Counter(r["PSEM_CLASS"] for r in records)),
        "all_two_class_labels_identical":all(r["PSEM_CLASS"]==r["VERIFIED_CLASS"] for r in records),
        "rows_Si_positive":sum(r["Si"]>0 for r in records),
        "rows_Al_and_Si_positive":sum(r["Al"]>0 and r["Si"]>0 for r in records),
        "Hg_Ag_ids":[r["PART#"] for r in records if r["PSEM_CLASS"]=="Hg-Ag"],
        "Ti_Sb_label_ids":[r["PART#"] for r in records if r["PSEM_CLASS"]=="Ti-Sb"],
        "Ti_Sb_both_positive_ids":[r["PART#"] for r in records if r["Ti"]>0 and r["Sb"]>0],
        "U_positive_ids":[r["PART#"] for r in records if r["U"]>0],
        "nonoxygen_row_sum_range":[min(normalized_sums),max(normalized_sums)],
        "join_warning":"Identifier match only; not independent proof of specimen identity, measurement equivalence, or processing history.",
        "join_count":sum(x["matched"] for x in join),
        "matched_rows_with_shared_difference_over_7":sum(x.get("max_abs_shared_difference",0)>7 for x in join),
        "joins":join,
    }
    (OUT/"s1_audit.json").write_text(json.dumps(result,indent=2)+"\n")
    summary={k:v for k,v in result.items() if k not in ["joins","element_columns","class_counts"]}
    print(json.dumps(summary,indent=2))


if __name__ == "__main__":
    main()
