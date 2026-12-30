# Improvement report: AI use and firm productivity in 14 countries

| | |
|---|---|
| Study | Digital Technology Diffusion in the Age of AI: Cross-Country Evidence from Microdata |
| Authors | Flavio Calvino, Hélder Costa and Daniel Haerle, 2026 |
| Version used | OECD Science, Technology and Industry Working Papers 2026/01, https://doi.org/10.1787/ebc2debe-en |
| Census score before | 2 of 6: code and data not published; national experts ran the authors' Stata program on confidential firm surveys |
| Census score after | 3 of 6: code now exists, and it cannot run without the confidential surveys; mark "our code" |
| Date | 23 December 2026 |
| Done by | Claude Opus 5.6, under the census project's improvement protocol |
| Cost | 4.94 dollars at API list prices: 3.23 for the searches, the code and its checks and 1.71 for the second check and this repository |

## 1. Summary
The authors published neither their Stata program nor any data. This work adds Python code, written from the paper, for the regressions of firm productivity on AI use in 14 countries. The new score means that code exists which a data holder can run. No result of the paper has been reproduced.

## 2. What the authors published
The paper only. Places searched on 23 December 2026:
- DataCite, which covers Harvard Dataverse, openICPSR, Zenodo and Dryad: no candidate.
- GitHub, four repository searches and three account searches: no result.
- Zenodo, by the program's name: unrelated records only.
- Web search for the program's name with code and data: the paper's own pages, and slides on an earlier project.
- OSF: not asked on this date, since it refuses scripts. A title search on 22 December 2026 returned nothing.
- The publisher's page, opened in a browser on 22 December 2026: only the paper.

## 3. What was improved
- The code (`improved/code/`): from a country's firm survey to the coefficient on technology use, for AI and four other technologies. It then builds the table of all countries, the grid of Figure 4.12 and the range quoted in the text.
- The settings of each country (`improved/code/countries.json`): years, weights, sector detail and age, as the paper states them.
- The input layout (`improved/out/layout.md`) and the list of choices (`improved/out/choices.tsv`).
- A script that reads the paper's five printed tables from its PDF (`improved/code/read_printed.py`), to check the paper's numbers against each other.

## 4. How it was checked
First, by the agent that wrote the code:
- On the authors' printed numbers (`improved/out/checks_printed.txt`), last step only. The significance stars recomputed from coefficient and standard error equal the printed ones for all 328 coefficients of Tables A C.11 to A C.15. For AI, the range is 7.68 (France) to 30.98 (Belgium) in 10 countries; the text says 7.7 to 31, in ten countries. The ranges for big data, IoT and 3D printing also agree. The grid built from the tables agrees with Figure 4.12, compared by eye.
- For robotics, the text (page 41) gives a range from around 14 percent in Denmark to 21 percent in Italy. In Table A C.14 (page 79) the lowest significant coefficient is France's, 0.1289; Denmark's is 0.1345 and Italy's 0.2103.
- These checks use the authors' results. They show how the text follows from the tables, not that the tables follow from the data. They add nothing to the score.
- On made-up files (`improved/test/RESULT.txt`): 15 tests, all passed. Coefficients, robust errors, N and R2 equal a second calculation in R for 14 made-up countries. Eleven deliberate errors planted in copies of the code are all caught. No number from these files is reported.

A second agent, which did not write the code, checked it on the same day:
- It ran everything again and got the same files. It reread Box 4.3, Annex A and the table notes against the code.
- It read the 328 coefficients and their standard errors again from the paper's text with separate code. All are the same.
- It found one error and corrected it. For Israel, the 38 broad sectors belong to the AI regression only (note of Table A C.11, page 78). The notes of Tables A C.12 to A C.15 name 2-digit sectors with no exception. The code used the broad sectors for all five technologies. The AI regression did not change. The new test fails on the earlier code.

Not checked: any regression of the paper. That needs the surveys.

## 5. What it does not do
- It does not reproduce the 7.7 to 31 percent, or any other result.
- It is not the authors' program, and that program may differ in ways the paper does not say.
- It does not cover the adoption regressions, the extended regressions with human and technological capital, or the results on education.

## 6. Choices the paper does not state
Details are in `improved/out/choices.tsv`. The ones that can move a coefficient:
- Firms with no age are kept as a class of their own. The switch --age-missing drop leaves them out.
- Weights computed from a business register use cells of year, sector group and size class.
- No trimming of outliers in the baseline.
- No deflator series is named. A deflator by year only cannot change the printed rows. A deflator by sector and year can.

## 7. How to get the data
- Each national survey is held by its statistical office or survey institute, which decides on access. Annexes A and B of the paper name them. None was requested.
- Korea is a place to look. Its statistics office offers the Survey of Business Activities as a free public-use file for 2017 to 2019, the years used in the paper, at https://mdis.mods.go.kr. An account is needed. The files were not opened, and it is not known whether they hold every item the regression needs. The office's public list of items notes a problem with the year of founding for 2017 and 2018 (`improved/out/layout.md`).

The repository holds no data.

## 8. How to run it
Python 3 with numpy, pandas and scipy; PyMuPDF for the check on the printed tables; R for the tests. Tested with Python 3.11. From the folder `improved/`:

```
python3 code/01_prepare.py --country FRA --survey fra.csv --out fra_clean.csv
mkdir -p results
python3 code/02_regress.py --country FRA --data fra_clean.csv --tech ai --out results/fra_ai.csv
python3 code/03_table.py --results results --out table.md
python3 code/read_printed.py --pdf paper.pdf --csv out/printed_tables.csv --out out/checks_printed.txt
python3 test/run_test.py
```

The first four lines need a country's survey. The fifth needs the paper's PDF. The last needs neither.

## 9. Files
- `improved/code/`: the scripts. `improved/test/`: the tests and their result. `improved/out/`: the input layout, the choices and the check on the printed tables. `improved/inputs/SOURCES.tsv`: the addresses of the files that were read.
- Nothing of the authors is here: they published no code or data, and the paper is at the address above.
