"""Reads Tables A C.11 to A C.15 from the paper's PDF and passes them through step 3 (stars, grid, range).

This checks the last step only, on the authors' printed numbers. It says nothing on the regressions themselves.
"""
import argparse, re, sys, importlib
import fitz                                             # PyMuPDF
import pandas as pd
from scipy import stats
from common import ORDER, TECHS, stars
step3 = importlib.import_module("03_table")

TABLES = {"ai": ("11", "AI", 76), "bigdata": ("12", "Big data", 77), "iot": ("13", "IoT", 78),
          "robotics": ("14", "Robotics", 78), "printing3d": ("15", "3D printing", 79)}
# The text's statements, PDF pages 40 and 41: number of countries with a premium, lowest and highest, in percent.
TEXT = {"ai": (10, "FRA", 7.7, "BEL", 31), "bigdata": (None, "FRA", 5, "KOR", 28), "iot": (9, "NLD", 9, "KOR", 23),
        "robotics": (None, "DNK", 14, "ITA", 21), "printing3d": (2, "ITA", 8, "JPN", 20)}
NUM = re.compile(r"^\(?(-?\d+(?:\.\d+)?)\)?(\**)$")


def lines_of(doc, first):
    """Words of the table's page and the next, grouped into lines: (page, y, [(x centre, word), ...])."""
    out = []
    for p in (first, first + 1):
        rows = {}
        for x0, y0, x1, y1, w, *_ in doc[p].get_text("words"):
            yc = (y0 + y1) / 2
            key = next((k for k in rows if abs(k - yc) < 3), yc)
            rows.setdefault(key, []).append((x0, x1, w))
        out += [(p, y, sorted(rows[y])) for y in sorted(rows)]
    return out


def read_table(doc, tech):
    no, name, page = TABLES[tech]
    L = lines_of(doc, page)
    start = next(i for i, (_, _, w) in enumerate(L) if " ".join(x[2] for x in w).startswith(f"Table A C.{no}."))
    head = next(i for i in range(start, start + 4) if L[i][2][0][2] == "Variables")
    cols = [((a + b) / 2, w) for a, b, w in L[head][2] if w in ORDER]
    rows, last = {}, None
    for _, _, w in L[head + 1:]:
        txt = " ".join(x[2] for x in w)
        if txt.startswith("Note"):
            break
        vals = [(min(cols, key=lambda c: abs(c[0] - (a + b) / 2))[1], v) for a, b, v in w if a > cols[0][0] - 30 and NUM.match(v)]
        label = " ".join(v for a, b, v in w if a <= cols[0][0] - 30)
        if not vals or "OECD" in txt or "DIGITAL TECHNOLOGY" in txt:
            continue
        if vals[0][1].startswith("("):
            for c, v in vals:
                rows[last][c]["se"] = float(NUM.match(v).group(1))
        else:
            last = label
            rows[last] = {c: {"v": float(NUM.match(v).group(1)), "stars": NUM.match(v).group(2)} for c, v in vals}
    n = rows.pop("N")
    r2 = rows.pop("R2")
    out = [(c, tech, TECHS[tech] if i == 0 else lab, x["v"], x["se"], x["stars"], int(n[c]["v"]), r2[c]["v"])
           for i, (lab, cells) in enumerate(rows.items()) for c, x in cells.items()]
    return pd.DataFrame(out, columns=["country", "tech", "row", "coef", "se", "printed_stars", "n", "r2"])


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--pdf", required=True)
    a.add_argument("--csv", required=True)
    a.add_argument("--out", required=True)
    o = a.parse_args()
    doc = fitz.open(o.pdf)
    t = pd.concat([read_table(doc, k) for k in TABLES], ignore_index=True)
    t["p"] = 2 * stats.norm.sf((t["coef"] / t["se"]).abs())
    t["stars"] = t["p"].map(stars)
    def possible(x):                                   # stars allowed by the rounding of coefficient and error
        z = [max(abs(x.coef) + s * 5e-5, 0) / (x.se - s * 5e-5) for s in (-1, 1)]
        return {stars(2 * stats.norm.sf(v)) for v in z}
    t["agree"] = [x.stars == x.printed_stars for x in t.itertuples()]
    t["agree_with_rounding"] = [x.printed_stars in possible(x) for x in t.itertuples()]
    t.to_csv(o.csv, index=False)
    out = ["Checks on the authors' printed tables (Tables A C.11 to A C.15). They test the last step of the chain only.", ""]
    for k in TABLES:
        q = t[t["tech"] == k]
        f = q[q["row"] == TECHS[k]]
        out.append(f"{TECHS[k]}: {len(f)} countries, {len(q)} coefficients read; stars recomputed equal the printed ones in "
                   f"{int(q['agree'].sum())} of {len(q)} ({int(q['agree_with_rounding'].sum())} when rounding is allowed for)")
        for x in q[~q["agree"]].itertuples():
            out.append(f"  differs: {x.country}, {x.row}: {x.coef} ({x.se}), printed '{x.printed_stars}', recomputed '{x.stars}'"
                       + ("" if x.agree_with_rounding else ", beyond rounding"))
        q = q.assign(stars=q["printed_stars"])
        s, (cnt, lo, lov, hi, hiv) = step3.text_range(q, k), TEXT[k]
        ok = s["low"] == lo and s["high"] == hi and (cnt is None or cnt == s["countries"])
        out.append(f"  text: {lov} percent ({lo}) to {hiv} percent ({hi})" + (f", {cnt} countries" if cnt else "")
                   + f"; from the table: {s['low_pct']:.2f} ({s['low']}) to {s['high_pct']:.2f} ({s['high']}), {s['countries']} countries; "
                   + ("same countries" if ok else "DIFFERS"))
        out.append(f"  as exact changes, 100*(exp(b)-1): {s['low_exact']:.1f} to {s['high_exact']:.1f} percent")
    out += ["", "Grid of Figure 4.12 from the printed tables:", step3.grid(t.assign(stars=t["printed_stars"])).to_string()]
    open(o.out, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out))
