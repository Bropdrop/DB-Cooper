"""Read-only structural and numerical audit of the published Table S2.

No mineral, employer, person, or source attribution is performed.
Positive exported values are not assumed to be statistically detected signals.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
import time
import zipfile

from lxml import etree
import numpy as np

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "sources" / "JFO-71-2439-s001.xlsx"
OUT = ROOT / "analysis"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
ELEMENT_Z = {"F":9,"Na":11,"Mg":12,"Al":13,"Si":14,"P":15,"S":16,"Cl":17,"K":19,"Ca":20,"Ti":22,"V":23,"Cr":24,"Mn":25,"Fe":26,"Co":27,"Ni":28,"Cu":29,"Zn":30,"Sr":38,"Zr":40,"Ag":47,"Cd":48,"Sn":50,"Sb":51,"Ba":56,"Ce":58,"W":74,"Au":79,"Pb":82,"Bi":83,"Th":90,"U":92}


def col_index(address):
    n = 0
    for c in address:
        if not c.isalpha():
            break
        n = n * 26 + ord(c) - 64
    return n - 1


def read_source():
    start = time.monotonic()
    with zipfile.ZipFile(SOURCE) as z:
        ss = etree.fromstring(z.read("xl/sharedStrings.xml"))
        strings = ["".join(x.itertext()) for x in ss]
        arr = np.full((179977, 64), np.nan)
        physical_rows = np.zeros(179977, dtype=np.int64)
        headers = [None] * 64
        formula_count = 0
        n = 0
        with z.open("xl/worksheets/sheet1.xml") as stream:
            for _, row in etree.iterparse(stream, events=("end",), tag=NS+"row"):
                r = int(row.get("r"))
                if r >= 3:
                    values = {}
                    for cell in row:
                        idx = col_index(cell.get("r"))
                        v = cell.find(NS+"v")
                        if cell.find(NS+"f") is not None:
                            formula_count += 1
                        if v is None or v.text is None:
                            continue
                        val = strings[int(v.text)] if cell.get("t") == "s" else float(v.text)
                        values[idx] = val
                    if r == 3:
                        for idx, val in values.items():
                            headers[idx] = val
                    elif values:
                        if n >= len(arr):
                            raise ValueError("Data exceeds declared dimension")
                        for idx, val in values.items():
                            if not isinstance(val, float):
                                raise ValueError(f"Non-numeric data at row {r}, column {idx+1}")
                            arr[n, idx] = val
                        physical_rows[n] = r
                        n += 1
                        if n % 50000 == 0:
                            print(json.dumps({"rows_read":n,"elapsed_s":round(time.monotonic()-start,1)}),flush=True)
                row.clear()
                while row.getprevious() is not None:
                    del row.getparent()[0]
    return headers, arr[:n], physical_rows[:n], formula_count


def analyze(headers, a, rows, formula_count):
    idx = {name:i for i,name in enumerate(headers)}
    get = lambda name: a[:,idx[name]]
    elem = headers[31:]
    if set(elem) != set(ELEMENT_Z):
        raise ValueError("Unexpected elemental schema")
    ids = get("PART#").astype(np.int64)
    unique_ids, id_counts = np.unique(ids, return_counts=True)
    e = a[:,31:]
    sums = np.sum(e,axis=1)
    top = a[:,20:24].astype(np.int64)
    first_four_values = a[:,24:28]
    max_first4_error = 0.0
    unknown_codes = set()
    z_to_col = {v:idx[k] for k,v in ELEMENT_Z.items()}
    for k in range(4):
        for code in np.unique(top[:,k]):
            if code not in z_to_col:
                unknown_codes.add(int(code))
                continue
            mask = top[:,k] == code
            max_first4_error = max(max_first4_error,float(np.max(np.abs(a[mask,z_to_col[code]]-first_four_values[mask,k]))))
    def pair_info(x,y):
        z1,z2=ELEMENT_Z[x],ELEMENT_Z[y]
        first2 = (np.isin(top[:,:2], [z1,z2]).all(axis=1) & (top[:,0] != top[:,1]))
        first4 = (top==z1).any(axis=1) & (top==z2).any(axis=1)
        return {
            "both_in_first_two":int(first2.sum()),
            "both_in_first_four":int(first4.sum()),
            "both_above_threshold":{str(t):int(((get(x)>t)&(get(y)>t)).sum()) for t in [0,0.1,1,5,10,20]},
            "threshold_units":"source numerical values; not assumed atomic % or validated mass %",
        }
    result = {
        "scope":"Read-only export audit; no independently established chemical identities or suspect attribution",
        "worksheet":"data", "header_row":3, "observed_data_rows":len(a),
        "data_row_range":[int(rows.min()),int(rows.max())], "columns":headers,
        "formula_count":formula_count,
        "missing_numeric_cells":int(np.isnan(a).sum()),
        "element_columns":elem, "absent_selected_elements":["O","Br","Y","Pd","La","Nd","Hg"],
        "particle_ids":{"unique":len(unique_ids),"minimum":int(ids.min()),"maximum":int(ids.max()),"duplicates":unique_ids[id_counts>1].tolist(),"missing_within_min_max":np.setdiff1d(np.arange(ids.min(),ids.max()+1),unique_ids).tolist(),"strictly_increasing":bool(np.all(np.diff(ids)>0))},
        "duplicate_coordinate_pairs":len(a)-len(np.unique(a[:,[idx["X_ABS"],idx["Y_ABS"]]],axis=0)),
        "class_code_counts":{str(int(k)):int(v) for k,v in sorted(Counter(get("PSEM_CLASS")).items())},
        "element_row_sum":{"min":float(sums.min()),"max":float(sums.max()),"median":float(np.median(sums)),"rows_not_within_1e_8_of_100":int((np.abs(sums-100)>1e-8).sum()),"negative_element_cells":int((e<0).sum())},
        "first_four_max_abs_consistency_error":max_first4_error,
        "unknown_top_element_atomic_numbers":sorted(unknown_codes),
        "live_time_counts":{str(k):int(v) for k,v in sorted(Counter(get("LIVE_TIME")).items())},
        "counts_quantiles":dict(zip(["min","p01","p50","p99","max"],np.quantile(get("COUNTS"),[0,.01,.5,.99,1]).tolist())),
        "diameter_DAVE_quantiles_source_units":dict(zip(["min","p01","p50","p99","max"],np.quantile(get("DAVE"),[0,.01,.5,.99,1]).tolist())),
        "pairs":{f"{x}-{y}":pair_info(x,y) for x,y in [("Al","Si"),("Ti","Sb"),("W","Co")]},
        "single_element_nonzero_rows":{name:int((get(name)>0).sum()) for name in elem},
    }
    return result


def main():
    OUT.mkdir(exist_ok=True)
    headers,a,rows,formula_count = read_source()
    np.savez(OUT/"s2_readonly_cache.npz",headers=np.array(headers),data=a,source_rows=rows)
    result=analyze(headers,a,rows,formula_count)
    (OUT/"s2_audit.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2),flush=True)


if __name__ == "__main__":
    main()
