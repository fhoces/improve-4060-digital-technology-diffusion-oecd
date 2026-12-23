"""Step 1. One country's firm survey -> a clean file for the regressions.

Order of the steps (Annex A, "Further description of the Digital Diffuse program"): money values deflated and put in a common
currency; weights computed when the survey has none and a business register is available; labour productivity = turnover
over persons engaged; size and age classes; firms with fewer than 10 persons left out.
"""
import argparse, sys
import numpy as np
import pandas as pd
from common import A38, AGE, COUNTRIES, ORDER, SIZE, TECHS, classes, need, read, write


def prepare(d, country, deflators=None, register=None, small=False, age_missing="category", trim_top5=False, log=print):
    cfg = COUNTRIES[country]
    need(d, ["firm_id", "year", "sector2", "employment", "turnover"], "survey file")
    techs = [t for t in TECHS if t in d.columns]
    if not techs:
        raise SystemExit(f"survey file: no technology column (one of {list(TECHS)})")
    d = d.copy()
    if d.duplicated(["firm_id", "year"]).any():
        raise SystemExit("survey file: a firm appears twice in one year")
    for t in techs:
        if not d[t].dropna().isin([0, 1]).all():
            raise SystemExit(f"{t}: must be 0, 1 or empty")
    log(f"firm-years read: {len(d)}")
    if "ai" in techs:
        got = sorted(int(y) for y in d.loc[d["ai"].notna(), "year"].unique())
        if got != cfg["ai_years"]:
            log(f"note: AI is observed in {got}; the paper used {cfg['ai_years']} for {country} (Table A B.2)")

    d["a38"] = d["sector2"].map(A38)
    bad = d["sector2"].notna() & d["a38"].isna()
    if bad.any():
        raise SystemExit(f"sector2: not a 2-digit division: {sorted(d.loc[bad, 'sector2'].unique())[:5]}")
    d["size_class"] = classes(d["employment"], [10, 20, 50, 250], ["<10"] + SIZE)

    # Deflation and purchasing power (Annex A). The paper names no series: the holder of the data supplies one.
    d["turnover_real"] = d["turnover"].astype(float)
    if deflators is not None:
        need(deflators, ["year", "deflator", "ppp"], "deflator file")
        keys = ["year"] + (["sector2"] if "sector2" in deflators.columns else [])
        if deflators.duplicated(keys).any():
            raise SystemExit("deflator file: a key appears twice")
        d = d.merge(deflators[keys + ["deflator", "ppp"]], on=keys, how="left", validate="many_to_one")
        if d[["deflator", "ppp"]].isna().any().any() or (d[["deflator", "ppp"]] <= 0).any().any():
            raise SystemExit("deflator file: a year (or sector) of the survey has no positive deflator or ppp")
        d["turnover_real"] = d["turnover"] / d["deflator"] / d["ppp"]
    else:
        log("note: no deflator file. A deflator by year only cannot move the AI coefficient: the year dummies take it up")

    # Firms with fewer than 10 persons engaged are left out (Annex A), as are firms with no employment figure.
    lost = {"no employment": int(d["size_class"].isna().sum())}
    d = d[d["size_class"].notna()]
    if not small:
        lost["fewer than 10 persons"] = int((d["size_class"] == "<10").sum())
        d = d[d["size_class"] != "<10"]
    lost["no sector"] = int(d["a38"].isna().sum())
    d = d[d["a38"].notna()].copy()

    # Weights: given; or register count over sampled firms, by year, A38 sector and size class; or none.
    if not cfg["weighted"]:
        d["w"] = 1.0
        log(f"{country}: unweighted (note of Table A C.11)")
    elif "weight" in d.columns:
        d["w"] = d["weight"].astype(float)
        lost["no positive weight"] = int((~(d["w"] > 0)).sum())
        d = d[d["w"] > 0].copy()
    elif register is not None:
        cell = ["year", "a38", "size_class"]
        need(register, cell + ["n_firms"], "register file")
        if register.duplicated(cell).any():
            raise SystemExit("register file: a cell appears twice")
        d["n_sample"] = d.groupby(cell)["firm_id"].transform("size")
        d = d.merge(register[cell + ["n_firms"]], on=cell, how="left", validate="many_to_one")
        if d["n_firms"].isna().any():
            raise SystemExit("register file: a cell of the survey has no count")
        d["w"] = d["n_firms"] / d["n_sample"]
        if (d["w"] < 1).any():
            log("note: a register cell holds fewer firms than the survey; its weight is below 1")
    else:
        raise SystemExit(f"{country} is weighted in the paper: give a weight column or a register file")

    # Age classes (Annex A), only for the countries with age rows in Table A C.11.
    if cfg["age"]:
        if "age" not in d.columns:
            need(d, ["birth_year"], "survey file (or a column age)")
            d["age"] = d["year"] - d["birth_year"]
        d.loc[d["age"] < 0, "age"] = np.nan
        d["age_class"] = classes(d["age"], [6, 11], AGE[:3])
        if age_missing == "category":
            d["age_class"] = d["age_class"].where(d["age"].notna(), "missing")
        else:
            lost["no age"] = int(d["age"].isna().sum())
            d = d[d["age"].notna()].copy()

    ok = d["turnover_real"] > 0
    lost["no positive turnover"] = int((~ok).sum())
    d = d[ok].copy()
    d["log_prod"] = np.log(d["turnover_real"] / d["employment"])
    if trim_top5:                                        # robustness check of Annex A, by year and A38 sector
        top = d.groupby(["year", "a38"])["log_prod"].transform(lambda x: x.quantile(0.95))
        lost["top 5 percent"] = int((d["log_prod"] > top).sum())
        d = d[d["log_prod"] <= top]
    for k, v in lost.items():
        log(f"left out, {k}: {v}")
    log(f"firm-years kept: {len(d)}")
    keep = ["firm_id", "year", "sector2", "a38", "size_class"] + (["age_class"] if cfg["age"] else []) + techs + ["w", "log_prod"]
    return d[keep]


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--country", required=True, choices=ORDER)
    a.add_argument("--survey", required=True)
    a.add_argument("--deflators")
    a.add_argument("--register")
    a.add_argument("--out", required=True)
    a.add_argument("--small", action="store_true", help="keep firms with fewer than 10 persons")
    a.add_argument("--age-missing", choices=["category", "drop"], default="category")
    a.add_argument("--trim-top5", action="store_true")
    o = a.parse_args()
    s, m = read(o.survey)
    f = [read(p) if p else (None, False) for p in (o.deflators, o.register)]
    r = prepare(s, o.country, f[0][0], f[1][0], o.small, o.age_missing, o.trim_top5)
    write(r, o.out, m or f[0][1] or f[1][1])
