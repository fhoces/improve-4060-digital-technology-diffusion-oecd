"""Step 3. The country results -> the table (layout of Table A C.11), the grid of Figure 4.12 and the range in the text."""
import argparse, glob
import pandas as pd
from common import MARK, ORDER, TECHS, read

SHOW = ["Age class: 6-10", "Age class: >10", "Size class: 20-49", "Size class: 50-249", "Size class: 250+"]


def table(r, tech):
    r = r[r["tech"] == tech]
    cs = [c for c in ORDER if c in set(r["country"])]
    get = {(x.country, x.row): x for x in r.itertuples()}
    lines = ["| Variables | " + " | ".join(cs) + " |", "|---" * (len(cs) + 1) + "|"]
    for row in [TECHS[tech]] + SHOW:
        x = [get.get((c, row)) for c in cs]
        lines.append(f"| {row} | " + " | ".join(f"{v.coef:.4f}{v.stars}" if v else "" for v in x) + " |")
        lines.append("| | " + " | ".join(f"({v.se:.4f})" if v else "" for v in x) + " |")
    first = [get[(c, TECHS[tech])] for c in cs]
    lines.append("| N | " + " | ".join(str(v.n) for v in first) + " |")
    lines.append("| R2 | " + " | ".join(f"{v.r2:.3f}" for v in first) + " |")
    return "\n".join(lines)


def grid(r):
    """Figure 4.12: sign and significance of the technology coefficient. '+***' positive, p < 0.01; '0' not significant."""
    t = r[r["row"] == r["tech"].map(TECHS)].copy()
    t["cell"] = [("+" if c > 0 else "-") + s if s else "0" for c, s in zip(t["coef"], t["stars"].fillna(""))]
    g = t.pivot(index="country", columns="tech", values="cell")
    return g.reindex(index=[c for c in ORDER if c in g.index], columns=[k for k in TECHS if k in g.columns]).fillna("")


def text_range(r, tech):
    """The sentence of the text: lowest and highest premium among the countries with a positive, significant coefficient.
    The paper's percentages are 100 times the coefficient; the exact change, 100*(exp(b)-1), is given beside it."""
    import math
    t = r[(r["tech"] == tech) & (r["row"] == TECHS[tech]) & (r["coef"] > 0) & (r["stars"].fillna("") != "")]
    if t.empty:
        return None
    lo, hi = t.loc[t["coef"].idxmin()], t.loc[t["coef"].idxmax()]
    return {"countries": len(t), "low": lo["country"], "low_pct": 100 * lo["coef"], "low_exact": 100 * (math.exp(lo["coef"]) - 1),
            "high": hi["country"], "high_pct": 100 * hi["coef"], "high_exact": 100 * (math.exp(hi["coef"]) - 1)}


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--results", required=True, help="folder with the files of step 2 (*.csv)")
    a.add_argument("--out", required=True)
    o = a.parse_args()
    got = [read(p) for p in sorted(glob.glob(o.results + "/*.csv"))]
    r, made_up = pd.concat([g[0] for g in got], ignore_index=True), any(g[1] for g in got)
    if r.duplicated(["country", "tech", "row"]).any():
        raise SystemExit("a country and technology appear twice in the results folder")
    with open(o.out, "w", encoding="utf-8") as f:
        if made_up:
            f.write(MARK + "\n\n")
        for t in [k for k in TECHS if k in set(r["tech"])]:
            f.write(f"## Baseline productivity regressions, {TECHS[t]}\n\n{table(r, t)}\n\n")
            s = text_range(r, t)
            if s:
                f.write(f"Premium in {s['countries']} countries, from {s['low_pct']:.1f} percent ({s['low']}) to {s['high_pct']:.1f} percent "
                        f"({s['high']}). As exact changes: {s['low_exact']:.1f} to {s['high_exact']:.1f} percent.\n\n")
        f.write("## Sign and significance\n\n```\n" + grid(r).to_string() + "\n```\n")
