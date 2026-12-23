# Improvement of "Digital Technology Diffusion in the Age of AI: Cross-Country Evidence from Microdata" (Calvino, Costa and Haerle)

OECD Science, Technology and Industry Working Papers 2026/01.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, for the regressions of firm productivity on AI use in 14 countries (Table A C.11), from a country's firm survey to the
range quoted in the text. It has not run on the surveys, which are confidential. Everything is in `improved/`. It holds none of the authors'
materials and no data.

## Where to get the original materials

- **The paper**: https://doi.org/10.1787/ebc2debe-en. The authors published no code and no data for it. Section 2 of the report lists the
  places searched.
- **The firm surveys**: confidential, held by the statistical office or survey institute of each country. Annexes A and B of the paper name them.
- **Korea's Survey of Business Activities**: a place to look. The statistics office offers a free public-use file at https://mdis.mods.go.kr,
  with an account. The files were not opened.

## Running

Python 3 with numpy, pandas and scipy, and R for the tests. From `improved/`:

    OMP_NUM_THREADS=1 python3 test/run_test.py     # made-up files, a few minutes
    python3 code/read_printed.py --pdf paper.pdf --csv out/printed_tables.csv --out out/checks_printed.txt   # needs the paper's PDF and PyMuPDF

The steps that need a country's survey are in `improved/README.md`. The input layout is in `improved/out/layout.md`.
