# Input files

Page numbers are those printed on the pages of the paper (OECD Science, Technology and Industry Working Papers 2026/01).
One survey file per country, comma-separated, one line per firm and year.

| column | content | paper |
|---|---|---|
| firm_id | any identifier; a firm appears once per year | |
| year | the year the answer refers to (years used: Table A B.2; those for AI are copied in code/countries.json) | pages 69-70 |
| sector2 | 2-digit division, ISIC Rev. 4 or NACE Rev. 2, as a number. Israel's AI regression groups it to the 38 sectors of SNA A38; its other four keep 2 digits | page 63; notes of Tables A C.11 to A C.15 |
| employment | persons engaged | pages 39, 63 |
| turnover | money value of the year, national currency | pages 39, 63 |
| ai, bigdata, iot, robotics, printing3d | 1 uses it, 0 does not, empty when not asked or not answered; at least one of the five. For Japan, ai is the use of machine learning | pages 18, 40, 65-68 |
| weight | survey weight; not needed for Canada, Germany and Korea | note of Table A C.11 |
| birth_year or age | not needed for Germany, Estonia, Italy and the United Kingdom, which have no age rows | Table A C.11 |

Deflator file (optional): year, deflator, ppp, and sector2 when the deflator differs by sector. The paper names no series.

Register file (only for a weighted country with no weight column): year, a38 (group letters as in code/common.py), size_class
(10-19, 20-49, 50-249, 250+), n_firms.

## Korea: names in the statistics office's list of items

Source: the public list of items, https://www.data.go.kr/data/15163016/fileData.do, survey "기업활동조사" (Survey of Business Activities), years 2017 to 2019. Not tried on a file.

| column here | item in the list, 2019 | item in the list, 2017 and 2018 |
|---|---|---|
| sector2 | 주산업산업중분류코드 | 2018: 주산업산업중분류코드; 2017: 주산업산업분류코드 (level of detail not stated) |
| employment | 상용근로_남여합계종사자수 (regular employees); 임시일용근로_남여합계종사자수 (temporary) | 종사자수_상용(남+여); 종사자수_임시및일용근로자(남+여) |
| turnover | 경영실적_매출액영업수익 (turnover or operating revenue) | 경영실적_매출액영업수익 |
| ai | 4차산업혁명_개발활용_AI여부 (develops or uses AI) | 4차 산업혁명 개발활용분야_인공지능 |
| birth_year | 창설년도 | 창설년도 |

The list has a column "in use" (사용여부). It says yes for the 2019 items above and no for all items of 2017 and 2018, without saying
what that means. A second column gives a reason why an item cannot be provided (제공불가사유). For the year of founding in 2017 and 2018
it says that application documents are incomplete (신청서류미비), so the firm's age may be missing for those years. The download service itself offers the survey for 2017, 2018 and 2019 (its menu, read on 23 December 2026).
Whether its files hold these items is seen only after signing in. AI here is "develops or uses", and the paper does not say how its
Korean AI variable is built from the answers.
