"""Shared pieces for the productivity regressions of "Digital Technology Diffusion in the Age of AI" (OECD, 2026/01).

Written from the paper. The authors' own program (Stata, "Digital Diffuse") is not published and was not seen.
"""
import json, os
import numpy as np
import pandas as pd

TECHS = {"ai": "AI", "bigdata": "Big data", "iot": "IoT", "robotics": "Robotics", "printing3d": "3D printing"}
COUNTRIES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "countries.json")))
ORDER = [c for c in COUNTRIES if not c.startswith("_")]
MARK = "MADE UP, FOR EXECUTION ONLY"

SIZE = ["10-19", "20-49", "50-249", "250+"]          # Annex A; "<10" is left out by default
AGE = ["<6", "6-10", ">10", "missing"]               # Annex A: four classes, the last for missing age

# SNA/ISIC A38 groups of the 2-digit divisions of ISIC Rev. 4 (= NACE Rev. 2 at this level).
_A38 = {"A": (1, 3), "B": (5, 9), "CA": (10, 12), "CB": (13, 15), "CC": (16, 18), "CD": (19, 19), "CE": (20, 20),
        "CF": (21, 21), "CG": (22, 23), "CH": (24, 25), "CI": (26, 26), "CJ": (27, 27), "CK": (28, 28), "CL": (29, 30),
        "CM": (31, 33), "D": (35, 35), "E": (36, 39), "F": (41, 43), "G": (45, 47), "H": (49, 53), "I": (55, 56),
        "JA": (58, 60), "JB": (61, 61), "JC": (62, 63), "K": (64, 66), "L": (68, 68), "MA": (69, 71), "MB": (72, 72),
        "MC": (73, 75), "N": (77, 82), "O": (84, 84), "P": (85, 85), "QA": (86, 86), "QB": (87, 88), "R": (90, 93),
        "S": (94, 96), "T": (97, 98), "U": (99, 99)}
A38 = {d: k for k, (a, b) in _A38.items() for d in range(a, b + 1)}


def read(path):
    """Read a CSV. Returns the table and whether its first line marks it as made up."""
    with open(path, encoding="utf-8") as f:
        made_up = f.readline().startswith("MADE UP")
    return pd.read_csv(path, skiprows=1 if made_up else 0), made_up


def write(df, path, made_up):
    with open(path, "w", encoding="utf-8", newline="") as f:
        if made_up:
            f.write(MARK + "\n")
        df.to_csv(f, index=False)


def need(df, cols, what):
    miss = [c for c in cols if c not in df.columns]
    if miss:
        raise SystemExit(f"{what}: missing columns {miss}")


def stars(p):
    """Note of Table A C.11: *** p < 0.01, ** p < 0.05, * p < 0.1."""
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""


def classes(x, edges, labels):
    return pd.cut(x, [-np.inf] + edges + [np.inf], right=False, labels=labels).astype(object)
