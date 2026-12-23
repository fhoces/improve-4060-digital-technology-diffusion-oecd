"""Step 2. The equation of Box 4.3 (PDF page 39), one country and one technology at a time.

log(turnover per person) = b0 + b1 technology use + size class + age class + sector dummies + year dummies + e
Weighted least squares with the survey weights (none for Canada, Germany and Korea). Robust standard errors with Stata's
small-sample factor n/(n-k), the default of "regress, robust"; p-values from the t distribution with n-k degrees of freedom.
"""
import argparse
import numpy as np
import pandas as pd
from scipy import stats
from common import AGE, COUNTRIES, ORDER, SIZE, TECHS, read, stars, write

ROWS = [("tech", None), ("Age class: 6-10", "6-10"), ("Age class: >10", ">10"),
        ("Size class: 20-49", "20-49"), ("Size class: 50-249", "50-249"), ("Size class: 250+", "250+")]


def design(d, tech, country):
    cfg = COUNTRIES[country]
    cols = {tech: d[tech].astype(float)}
    if cfg["age"]:
        for c in AGE[1:]:                                 # reference: younger than 6
            if (d["age_class"] == c).any():
                cols[f"age {c}"] = (d["age_class"] == c).astype(float)
    for c in (["<10"] if (d["size_class"] == "<10").any() else []) + SIZE[1:]:   # reference: 10 to 19 persons
        if (d["size_class"] == c).any():
            cols[f"size {c}"] = (d["size_class"] == c).astype(float)
    fe = cfg["sector_fe"] if tech == "ai" else cfg.get("sector_fe_other", cfg["sector_fe"])   # Israel: A38 for AI only
    sector = d["sector2"] if fe == "nace2" else d["a38"]
    for name, s in (("sector", sector), ("year", d["year"])):                    # one group is the reference
        for g in sorted(s.unique())[1:]:
            cols[f"{name} {g}"] = (s == g).astype(float)
    X = pd.DataFrame(cols, index=d.index)
    X.insert(0, "const", 1.0)
    return X


def wls(y, X, w):
    """Weighted least squares; robust (sandwich) variance times n/(n-k)."""
    n = len(y)
    s = np.sqrt(w)
    A, b = X * s[:, None], y * s
    k = np.linalg.matrix_rank(A)
    if k < A.shape[1]:
        raise SystemExit("two controls are collinear in this sample; the table cannot be estimated as written")
    inv = np.linalg.inv(A.T @ A)
    beta = inv @ (A.T @ b)
    e = y - X @ beta
    score = X * (w * e)[:, None]
    V = inv @ (score.T @ score) @ inv * n / (n - k)
    ybar = np.average(y, weights=w)
    r2 = 1 - np.sum(w * e**2) / np.sum(w * (y - ybar)**2)
    return beta, np.sqrt(np.diag(V)), n, k, r2


def regress(d, tech, country):
    d = d[d[tech].notna()]
    if d[tech].nunique() < 2:
        raise SystemExit(f"{tech}: all firms give the same answer")
    X = design(d, tech, country)
    beta, se, n, k, r2 = wls(d["log_prod"].to_numpy(float), X.to_numpy(), d["w"].to_numpy(float))
    at = {c: i for i, c in enumerate(X.columns)}
    out = []
    for label, cls in ROWS:
        name = tech if label == "tech" else label.split(" class")[0].lower() + " " + cls
        if name in at:
            i = at[name]
            p = 2 * stats.t.sf(abs(beta[i] / se[i]), n - k)
            out.append((country, tech, TECHS[tech] if label == "tech" else label, beta[i], se[i], p, stars(p), n, r2))
    return pd.DataFrame(out, columns=["country", "tech", "row", "coef", "se", "p", "stars", "n", "r2"])


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--country", required=True, choices=ORDER)
    a.add_argument("--data", required=True)
    a.add_argument("--tech", choices=list(TECHS), default="ai")
    a.add_argument("--out", required=True)
    o = a.parse_args()
    d, m = read(o.data)
    if o.tech in d.columns:
        print(f"left out, no answer on {o.tech}: {int(d[o.tech].isna().sum())} of {len(d)}")
    write(regress(d, o.tech, o.country), o.out, m)
