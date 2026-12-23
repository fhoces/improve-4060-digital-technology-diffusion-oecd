# AI use and firm productivity in 14 countries: code written from the paper

Study: Flavio Calvino, Hélder Costa and Daniel Haerle, "Digital Technology Diffusion in the Age of AI: Cross-Country Evidence from
Microdata", OECD Science, Technology and Industry Working Papers 2026/01, https://doi.org/10.1787/ebc2debe-en (CC BY 4.0).

National experts ran the authors' Stata program on confidential firm surveys. Neither the program nor any data are published. This
folder holds Python code, written from the paper, for its productivity regressions (Box 4.3, Tables A C.11 to A C.15, Figure 4.12).
The authors' program was not seen. The code has run only on made-up files. What was improved and how it was checked: [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

| file | what it does |
|---|---|
| code/countries.json | per country: years, weighted or not, sector detail, age known or not, as the paper states |
| code/01_prepare.py | one survey file to a clean file: deflation, weights, productivity, size and age classes, sample |
| code/02_regress.py | the regression for one country and one technology |
| code/03_table.py | all countries: the table, the grid of Figure 4.12, the range in the text |
| code/read_printed.py | reads the five printed tables from the PDF and tests the last step on them |
| code/common.py | names, classes, sector groups |
| test/run_test.py, test/second.R | tests on made-up files; a second calculation in R; deliberate errors |
| out/layout.md | the input columns, and the names of Korea's items |
| out/choices.tsv | every choice the paper does not settle |
| out/checks_printed.txt | the check on the authors' printed tables (read_printed.py also writes the tables to out/printed_tables.csv; not copied here) |
| inputs/SOURCES.tsv | addresses of the files that were read |

## How to run

Python 3 with numpy, pandas and scipy; PyMuPDF for read_printed.py; R (base packages) for the tests.

```
python3 code/01_prepare.py --country FRA --survey fra.csv [--deflators f.csv] [--register r.csv] --out fra_clean.csv
mkdir -p results
python3 code/02_regress.py --country FRA --data fra_clean.csv --tech ai --out results/fra_ai.csv
python3 code/03_table.py --results results --out table.md
python3 code/read_printed.py --pdf paper.pdf --csv out/printed_tables.csv --out out/checks_printed.txt
python3 test/run_test.py
```

Technologies: ai, bigdata, iot, robotics, printing3d. Switches of step 1: --age-missing drop, --small, --trim-top5.

## Data

Each country's statistical office or survey holder grants access to its own survey (Annexes A and B of the paper; France through CASD).
Korea's Survey of Business Activities is offered as a free public-use file at https://mdis.mods.go.kr, with an account. Its files
were not opened, so their content is not known.
