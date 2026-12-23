"""Tests on made-up files. Prints and writes only "passed" or "failed": no number from a made-up file is reported.

python3 test/run_test.py            all tests, then deliberate errors planted in copies of the code (about two minutes)
Needs Python 3 (numpy, pandas, scipy) and R (base packages only).
"""
import os, shutil, subprocess, sys, tempfile, importlib
import numpy as np
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(os.path.dirname(HERE), "code")
sys.path.insert(0, CODE)
sys.dont_write_bytecode = True
import common
from common import COUNTRIES, MARK, ORDER
prep, reg, tab = (importlib.import_module(m) for m in ("01_prepare", "02_regress", "03_table"))
EFFECT = 0.15                                                 # planted in every made-up file
RES = []


def check(name, ok):
    RES.append((name, bool(ok)))
    print(("passed" if ok else "FAILED") + "  " + name, flush=True)


def survey(country, seed, n=2500):
    """A made-up survey with the awkward cases: small firms, zero turnover, missing answers, odd ages."""
    r = np.random.default_rng(seed)
    cfg = COUNTRIES[country]
    parts = []
    for y in cfg["ai_years"]:
        sec = r.choice([10, 11, 14, 25, 26, 28, 41, 46, 47, 49, 55, 62, 63, 70, 71, 77], n)
        emp = np.floor(np.exp(r.normal(3.6, 1.1, n))).clip(1)
        age = r.integers(0, 40, n).astype(float)
        ai = (r.random(n) < 0.04 + 0.03 * np.log(emp) + 0.10 * np.isin(sec, [62, 63])).astype(float)
        w = np.exp(3 - 0.4 * np.log(emp) + r.normal(0, 0.4, n))
        prod = (4 + EFFECT * ai + 0.02 * (sec % 7) + 0.1 * (emp >= 20) + 0.1 * (emp >= 50) + 0.1 * (emp >= 250) + 0.1 * (age >= 6)
                + 0.1 * (age >= 11) + 0.05 * (y - 2016) + r.normal(0, 0.5, n) * (1 + 0.5 * ai))
        d = pd.DataFrame({"firm_id": np.arange(n), "year": y, "sector2": sec, "employment": emp, "turnover": np.exp(prod) * emp,
                          "ai": ai, "weight": w, "birth_year": y - age})
        for col, share in (("turnover", .02), ("employment", .01), ("ai", .03), ("birth_year", .05)):
            d.loc[r.random(n) < share, col] = np.nan
        d.loc[r.random(n) < 0.01, "turnover"] = 0
        d.loc[r.random(n) < 0.005, "birth_year"] = y + 1
        parts.append(d)
    d = pd.concat(parts, ignore_index=True)
    f = pd.DataFrame({"year": cfg["ai_years"], "deflator": [1 + 0.03 * i for i in range(len(cfg["ai_years"]))], "ppp": 0.8})
    return d, f


def put(df, path):
    with open(path, "w") as h:
        h.write(MARK + "\n"); df.to_csv(h, index=False)


def run(code, *a):
    return subprocess.run([sys.executable, "-B", *a], cwd=code, capture_output=True, text=True)


def chain(code, tmp, countries):
    """Steps 1 to 3 by command line. Returns the results per country, or None when a script stops."""
    out = os.path.join(tmp, "results"); shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    for c in countries:
        a = run(code, "01_prepare.py", "--country", c, "--survey", f"{tmp}/{c}.csv", "--deflators", f"{tmp}/{c}_f.csv", "--out", f"{tmp}/{c}_clean.csv")
        b = run(code, "02_regress.py", "--country", c, "--data", f"{tmp}/{c}_clean.csv", "--out", f"{out}/{c}.csv")
        if a.returncode or b.returncode:
            return None
    t = run(code, "03_table.py", "--results", out, "--out", f"{tmp}/table.md")
    return None if t.returncode else {c: common.read(f"{out}/{c}.csv") for c in countries}


def same(res, tmp):
    """Do the results equal the second calculation (coefficients, errors, N and R2)?"""
    if res is None:
        return False
    for c, (r, _) in res.items():
        q = pd.read_csv(f"{tmp}/{c}_R.csv")
        if list(q["row"]) != list(r["row"]) or (q["n"] != r["n"]).any():
            return False
        if not all(np.allclose(q[x], r[x], rtol=1e-6, atol=1e-9) for x in ("coef", "se", "r2")):
            return False
    return True


def quiet(c, d, f=None, **k):
    return prep.prepare(d, c, f, log=lambda *_: None, **k)


def stops(fn):
    try:
        fn()
    except SystemExit:
        return True
    return False


tmp = tempfile.mkdtemp()
for i, c in enumerate(ORDER):
    d, f = survey(c, 100 + i)
    put(d, f"{tmp}/{c}.csv"); put(f, f"{tmp}/{c}_f.csv")
    q = subprocess.run(["Rscript", f"{HERE}/second.R", f"{tmp}/{c}.csv", f"{tmp}/{c}_f.csv", c, f"{tmp}/{c}_R.csv"], capture_output=True, text=True)
    if q.returncode:
        raise SystemExit("the second calculation stopped: " + q.stderr[-500:])

res = chain(CODE, tmp, ORDER)
check("the three scripts run to the end for the 14 countries", res is not None)
check("coefficients, robust errors, N and R2 equal a second calculation in R, for the 14 countries", same(res, tmp))
check("results and table keep the mark of a made-up input", all(m for _, m in res.values()) and open(f"{tmp}/table.md").read().startswith(MARK))
check("age rows only for the countries that have them in the paper's table",
      all((r["row"].str.startswith("Age").any()) == COUNTRIES[c]["age"] for c, (r, _) in res.items()))

d, f = survey("ISR", 21)
d = d.rename(columns={"ai": "robotics"})
put(d, f"{tmp}/x.csv"); put(f, f"{tmp}/x_f.csv")
subprocess.run(["Rscript", f"{HERE}/second.R", f"{tmp}/x.csv", f"{tmp}/x_f.csv", "ISR", f"{tmp}/x_R.csv", "robotics"], check=True, capture_output=True)
a, b = reg.regress(prep.prepare(d, "ISR", f, log=lambda *_: None), "robotics", "ISR"), pd.read_csv(f"{tmp}/x_R.csv")
check("Israel: 2-digit sectors for a technology other than AI, equal to the second calculation in R",
      all(np.allclose(a[v], b[v], rtol=1e-6, atol=1e-9) for v in ("coef", "se", "n", "r2")))

e = pd.DataFrame({"firm_id": range(9), "year": 2017, "sector2": 10, "employment": [9, 10, 19, 20, 49, 50, 249, 250, 30], "turnover": 1e3,
                  "ai": 0, "birth_year": [2010, 2017, 2012, 2011, 2007, 2006, 1990, np.nan, 2018]})
q = quiet("KOR", e)
check("size and age classes change at the limits of Annex A",
      list(q["size_class"]) == ["10-19", "10-19", "20-49", "20-49", "50-249", "50-249", "250+", "20-49"]
      and list(q["age_class"]) == ["<6", "<6", "6-10", "6-10", ">10", ">10", "missing", "missing"])
check("switches: small firms kept, firms with no age dropped", len(quiet("KOR", e, small=True)) == 9 and len(quiet("KOR", e, age_missing="drop")) == 6)

d, f = survey("FRA", 7)
base = reg.regress(quiet("FRA", d, f), "ai", "FRA")
none = reg.regress(quiet("FRA", d), "ai", "FRA")
check("a deflator by year only leaves every printed row unchanged", np.allclose(base["coef"], none["coef"]) and np.allclose(base["se"], none["se"]))
r = np.random.default_rng(1)
fs = pd.DataFrame([(y, s, r.uniform(.8, 1.3), 1.0) for y in (2020, 2022) for s in d["sector2"].unique()], columns=["year", "sector2", "deflator", "ppp"])
check("a deflator by sector and year does change it", not np.allclose(base["coef"], reg.regress(quiet("FRA", d, fs), "ai", "FRA")["coef"], atol=1e-7))
check("a country unweighted in the paper ignores a weight column",
      quiet("KOR", survey("KOR", 3)[0])["w"].eq(1).all())

cells = quiet("FRA", d.assign(turnover=1.0)).groupby(["year", "a38", "size_class"]).size().rename("k").reset_index()
reg_file = cells.assign(n_firms=cells["k"] * 3 + 5).drop(columns="k")
x = quiet("FRA", d.assign(turnover=1.0).drop(columns="weight"), register=reg_file)
tot = x.groupby(["year", "a38", "size_class"])["w"].sum().reset_index().merge(reg_file)
check("weights from a register add up to the register's count in each cell", len(tot) == len(reg_file) and np.allclose(tot["w"], tot["n_firms"]))

bad = {"no weight and no register": d.drop(columns="weight"), "a firm twice in one year": pd.concat([d, d.iloc[:1]]),
       "an answer that is not 0 or 1": d.assign(ai=2), "a sector that does not exist": d.assign(sector2=4), "no turnover column": d.drop(columns="turnover")}
check("wrong inputs stop with a message (" + "; ".join(bad) + ")", all(stops(lambda b=b: quiet("FRA", b)) for b in bad.values()))
check("a year with no deflator stops with a message", stops(lambda: quiet("FRA", d, f.iloc[:1])))

hit = 0
for s in range(300):
    b = reg.regress(quiet("BEL", survey("BEL", 5000 + s, 800)[0]), "ai", "BEL").iloc[0]
    hit += abs(b["coef"] - EFFECT) < 1.96 * b["se"]
check("the planted effect lies in the 95 percent interval about as often as it should, over 300 made-up surveys", 0.91 <= hit / 300 <= 0.98)

ERRORS = [("weights ignored", "01_prepare.py", 'd["w"] = d["weight"].astype(float)', 'd["w"] = 1.0'),
          ("size limit off by one", "01_prepare.py", "[10, 20, 50, 250]", "[10, 21, 50, 250]"),
          ("age limit off by one", "01_prepare.py", "[6, 11]", "[6, 10]"),
          ("firms with no age dropped", "01_prepare.py", 'if age_missing == "category"', 'if age_missing != "category"'),
          ("small firms kept", "01_prepare.py", "if not small:", "if small:"),
          ("logarithm to base 10", "01_prepare.py", "np.log(d[", "np.log10(d["),
          ("year dummies left out", "02_regress.py", '("sector", sector), ("year", d["year"])', '("sector", sector),'),
          ("Israel with the finer sectors", "02_regress.py", 'fe == "nace2"', "True"),
          ("errors not robust", "02_regress.py", "V = inv @ (score.T @ score) @ inv * n / (n - k)", "V = inv * np.sum(w * e**2) / (n - k)"),
          ("small-sample factor left out", "02_regress.py", " * n / (n - k)", ""),
          ("R2 without the weights", "02_regress.py", "np.average(y, weights=w)", "np.average(y)")]
caught = []
for name, file, old, new in ERRORS:
    bdir = tempfile.mkdtemp()
    copy = shutil.copytree(CODE, os.path.join(bdir, "code"))
    src = open(f"{copy}/{file}").read()
    if src.count(old) != 1:
        raise SystemExit(f"deliberate error '{name}': the text to change is found {src.count(old)} times")
    open(f"{copy}/{file}", "w").write(src.replace(old, new))
    caught.append(not same(chain(copy, tmp, ["BEL", "ISR", "KOR"]), tmp))
    print(("caught" if caught[-1] else "NOT CAUGHT") + "  " + name, flush=True)
    shutil.rmtree(bdir)
check(f"deliberate errors planted in copies of the code are caught ({len(ERRORS)}: " + "; ".join(x[0] for x in ERRORS) + ")", all(caught))
shutil.rmtree(tmp)

with open(f"{HERE}/RESULT.txt", "w") as h:
    h.write("Tests on made-up files. No number from them is reported.\n\n" + "".join(("passed  " if ok else "FAILED  ") + n + "\n" for n, ok in RES))
sys.exit(0 if all(ok for _, ok in RES) else 1)
