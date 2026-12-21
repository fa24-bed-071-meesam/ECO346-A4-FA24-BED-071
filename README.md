# ECO346 Assignment 4 (Fall 2026, Section A): FA24-BED-071

Food insecurity across Pakistan's districts, PSLM 2019–20. A household is food insecure if `fies_raw >= 4`. Shares are weighted by `hhweight`, and households with missing `fies_raw` are left out.

## How to run

```bash
pip install -r requirements.txt
python code/assignment4.py
```

Run from the project root with an internet connection. All data are read directly from the course repository. Figures are saved in `figures/`, and numerical output in `results/`.

## Question 1: District shares and the join

Share = 100 × (sum of weights of food-insecure households) / (sum of weights of households with a valid FIES response).

- Households in the file: 19,556 (617 with missing `fies_raw`)
- Districts computed: 126
- **Map units receiving a value: 126** (of 133; the other 7 are not surveyed)
- **Districts with fewer than 50 households: 7**

| District | Households | Share (%) |
|---|---|---|
| Awaran | 46 | 58.8 |
| Duki | 37 | 19.0 |
| Gwadar | 49 | 2.1 |
| Kohlu | 44 | 2.3 |
| Lasbela | 43 | 5.5 |
| Shaheed Sikandar Abad | 37 | 13.5 |
| Sherani | 26 | 1.9 |

Household counts include households with missing `fies_raw`. The table of all 126 districts is at the end of this file.

## Question 2: Two classifications, two stories

![Quantile and Fisher–Jenks maps](figures/district_quantile_fisher_jenks.svg)

| Class | Quantile (%) | Districts | Fisher–Jenks (%) | Districts |
|---|---|---|---|---|
| 1 | 0.66 – 6.37 | 26 | 0.66 – 7.49 | 34 |
| 2 | 6.37 – 9.72 | 25 | 7.49 – 14.80 | 44 |
| 3 | 9.72 – 14.33 | 25 | 14.80 – 23.03 | 31 |
| 4 | 14.33 – 21.06 | 25 | 23.03 – 31.97 | 12 |
| 5 | 21.06 – 58.78 | 25 | 31.97 – 58.78 | 5 |

Upper limits belong to the lower class. Projection: Albers Equal-Area Conic (standard parallels 26°N and 35°N, centre 70°E).

**Answer**

<!--Q2-->
Quantiles put about 25 districts in every class, so the darkest class stretches from 21.06% to 58.78%. Fisher–Jenks groups similar values and reserves the darkest class for five districts above 31.97%. Consequently, 78 districts change class. I would publish Fisher–Jenks because it separates severe cases from moderately high ones, while still flagging small samples.
<!--END-->

## Question 3: Province against district

Provincial shares are calculated from household records, not by averaging district percentages. Islamabad is grouped with Punjab.

| Province | Share (%) | Lowest district (%) | Highest district (%) |
|---|---|---|---|
| Khyber Pakhtunkhwa | **9.0** | Khyber 0.7 | Tank 28.8 |
| Punjab (incl. Islamabad) | **12.7** | Gujrat 2.0 | Layyah 41.0 |
| Sindh | **13.8** | Mir Pur Khas 4.7 | Kashmore 32.0 |
| Balochistan | **20.9** | Sherani 1.9 | Awaran 58.8 |

![District and province maps](figures/province_vs_district.svg)

**Answer**

<!--Q3-->
The province map hides large differences within provinces. Averaging households across many districts allows low and high shares to offset each other. Punjab shows 12.7%, yet Layyah records 41.0%, more than three times as much. Balochistan shows 20.9%, but Qilla Saifullah records only 3.2% while Awaran reaches 58.8%.
<!--END-->

## Question 4: Focus district

N = 71, so k = ((71 − 1) mod 126) + 1 = 71. The 71st row of `pslm2019_district_codes.csv` is **Dadu** (code 302, Sindh).

| Item | Value |
|---|---|
| Weighted food-insecurity share | **25.3%** |
| Households | **104** (all with valid FIES) |
| Quantile class (1 = lowest) | **5** |
| Fisher–Jenks class (1 = lowest) | **4** |
| Approximate 95% confidence interval | 12.5% to 38.2% |

**Answer**

<!--Q4-->
Dadu has 104 households, above the 50-household flag, so it can be coloured, but cautiously. Its estimate is 25.3%, with an approximate 95% interval of 12.5% to 38.2%. That range crosses several map classes. Readers should know that its point estimate exceeds the overall 12.9%, but the interval includes that figure, leaving class and rank uncertain.
<!--END-->

## Question 5: Critique and redesign

Three weaknesses of the quantile map:

1. **Sample sizes and uncertainty (most serious).** District samples range from 26 to 706 households, yet every colour looks equally certain. A marker for samples under 50 does not show how wide any interval is.
2. **Classification.** The top class covers 21.06% to 58.78%. At the other end, Hafizabad (6.37%) and Abbottabad (6.40%) receive different colours despite almost identical shares.
3. **Area dominates attention.** Large, mostly Balochistan districts stand out, while small urban districts such as those in Karachi are hard to see. Land area says nothing about the number of households.

![Ranked dot plot with confidence intervals](figures/redesigned_figure.svg)

**Explanation**

<!--Q5-->
The ranked dot plot shows what colours hide: each district's estimate, sample size and approximate uncertainty. Readers can compare exact positions and see that many neighbouring ranks have heavily overlapping intervals. Small samples appear as open diamonds, while wide lines also expose imprecision in some larger samples. For example, Dadu ranks sixteenth, but its interval shows that this position is not secure. The redesign gives up geography. Readers can no longer see spatial clusters, neighbouring districts or unsurveyed territories, and the long list takes more effort to scan than a map.
<!--END-->

### Note on the confidence intervals

The intervals are estimate ± 1.96 standard errors, clipped at 0 and 100. Standard errors use Taylor linearisation, with PSUs as clusters and urban/rural areas within each district as strata. They are approximations: 12 of 231 strata have one PSU and add no variance, which can make some intervals too narrow.

## Data

PBS, PSLM 2019–20 household teaching subset; district boundaries from OCHA/WFP COD-AB (2022), CC BY-IGO; both from the course repository `rafi-amiruddin/DVTE`.

## All 126 districts

<details>
<summary>Show district table</summary>

| Code | District | Households | Valid FIES | Share (%) | Quantile class | Fisher–Jenks class |
|---|---|---|---|---|---|---|
| 101 | Abbottabad | 122 | 121 | 6.40 | 2 | 1 |
| 102 | Bajur | 107 | 107 | 8.60 | 2 | 2 |
| 103 | Bannu | 95 | 92 | 7.49 | 2 | 1 |
| 104 | Batagram | 72 | 70 | 17.59 | 4 | 3 |
| 105 | Bunair | 78 | 72 | 7.11 | 2 | 1 |
| 106 | Charsada | 157 | 152 | 11.04 | 3 | 2 |
| 107 | Chitral | 79 | 79 | 6.02 | 1 | 1 |
| 108 | D. I. Khan | 145 | 140 | 8.65 | 2 | 2 |
| 109 | Hangu | 87 | 85 | 2.24 | 1 | 1 |
| 110 | Haripur | 132 | 131 | 8.73 | 2 | 2 |
| 111 | Karak | 100 | 93 | 8.71 | 2 | 2 |
| 112 | Khyber | 122 | 122 | 0.66 | 1 | 1 |
| 113 | Kohat | 91 | 91 | 15.38 | 4 | 3 |
| 114 | Kohistan | 147 | 138 | 16.03 | 4 | 3 |
| 115 | Kurram | 65 | 65 | 3.23 | 1 | 1 |
| 116 | Lakki Marwat | 73 | 69 | 6.10 | 1 | 1 |
| 117 | Lower Dir | 170 | 168 | 20.36 | 4 | 3 |
| 118 | Malakand | 82 | 82 | 5.56 | 1 | 1 |
| 119 | Mansehra | 144 | 143 | 2.14 | 1 | 1 |
| 120 | Mardan | 176 | 172 | 10.44 | 3 | 2 |
| 121 | Mohmand | 61 | 58 | 17.16 | 4 | 3 |
| 122 | North Waziristan | 74 | 73 | 4.26 | 1 | 1 |
| 123 | Nowshera | 143 | 129 | 8.31 | 2 | 2 |
| 124 | Orakzai | 52 | 50 | 1.01 | 1 | 1 |
| 125 | Peshawar | 308 | 301 | 6.77 | 2 | 1 |
| 126 | Shangla | 58 | 58 | 1.64 | 1 | 1 |
| 127 | South Waziristan | 65 | 64 | 21.06 | 4 | 3 |
| 128 | Swabi | 158 | 153 | 3.91 | 1 | 1 |
| 129 | Swat | 132 | 131 | 11.79 | 3 | 2 |
| 130 | Tank | 55 | 54 | 28.79 | 5 | 4 |
| 131 | Tor Garh | 53 | 50 | 12.36 | 3 | 2 |
| 132 | Upper Dir | 155 | 154 | 11.72 | 3 | 2 |
| 201 | Attock | 209 | 207 | 2.73 | 1 | 1 |
| 202 | Bahawalnagar | 296 | 292 | 22.76 | 5 | 3 |
| 203 | Bahawalpur | 390 | 387 | 13.50 | 3 | 2 |
| 204 | Bhakhar | 192 | 186 | 11.60 | 3 | 2 |
| 205 | Chakwal | 177 | 173 | 8.65 | 2 | 2 |
| 206 | Chiniot | 158 | 158 | 12.37 | 3 | 2 |
| 207 | D. G. Khan | 190 | 188 | 20.61 | 4 | 3 |
| 208 | Faisalabad | 597 | 589 | 7.21 | 2 | 1 |
| 209 | Gujranwala | 368 | 351 | 9.72 | 2 | 2 |
| 210 | Gujrat | 255 | 243 | 2.01 | 1 | 1 |
| 211 | Hafizabad | 153 | 150 | 6.37 | 1 | 1 |
| 212 | Islamabad | 165 | 162 | 6.55 | 2 | 1 |
| 213 | Jehlum | 158 | 155 | 10.34 | 3 | 2 |
| 214 | Jhang | 261 | 254 | 21.62 | 5 | 3 |
| 215 | Kasur | 322 | 312 | 27.63 | 5 | 4 |
| 216 | Khanewal | 267 | 263 | 22.21 | 5 | 3 |
| 217 | Khushab | 161 | 156 | 7.89 | 2 | 2 |
| 218 | Lahore | 706 | 638 | 13.80 | 3 | 2 |
| 219 | Layyah | 80 | 80 | 41.04 | 5 | 5 |
| 220 | Lodhran | 161 | 151 | 21.73 | 5 | 3 |
| 221 | Mandi Bahauddin | 142 | 138 | 9.33 | 2 | 2 |
| 222 | Mianwali | 174 | 168 | 7.40 | 2 | 1 |
| 223 | Multan | 418 | 413 | 10.39 | 3 | 2 |
| 224 | Muzaffar Garh | 384 | 377 | 20.85 | 4 | 3 |
| 225 | Nankana Sahib | 141 | 129 | 14.48 | 4 | 2 |
| 226 | Narowal | 188 | 186 | 13.66 | 3 | 2 |
| 227 | Okara | 184 | 181 | 2.25 | 1 | 1 |
| 228 | Pakpattan | 202 | 193 | 2.18 | 1 | 1 |
| 229 | Rahim Yar Khan | 299 | 295 | 14.12 | 3 | 2 |
| 230 | Rajanpur | 160 | 159 | 14.33 | 3 | 2 |
| 231 | Rawalpindi | 530 | 522 | 8.23 | 2 | 2 |
| 232 | Sahiwal | 249 | 239 | 2.94 | 1 | 1 |
| 233 | Sargodha | 336 | 332 | 12.77 | 3 | 2 |
| 234 | Sheikhupura | 316 | 309 | 11.38 | 3 | 2 |
| 235 | Sialkot | 216 | 215 | 9.67 | 2 | 2 |
| 236 | T.T. Singh | 198 | 195 | 13.75 | 3 | 2 |
| 237 | Vehari | 194 | 192 | 8.10 | 2 | 2 |
| 301 | Badin | 160 | 152 | 21.39 | 5 | 3 |
| 302 | Dadu | 104 | 104 | 25.33 | 5 | 4 |
| 303 | Ghotki | 178 | 176 | 12.57 | 3 | 2 |
| 304 | Hyderabad | 232 | 213 | 14.31 | 3 | 2 |
| 305 | Jacobabad | 122 | 112 | 9.30 | 2 | 2 |
| 306 | Jamshoro | 85 | 82 | 28.05 | 5 | 4 |
| 307 | Karachi Central | 321 | 303 | 9.53 | 2 | 2 |
| 308 | Karachi East | 281 | 261 | 6.87 | 2 | 1 |
| 309 | Karachi Malir | 153 | 141 | 6.02 | 1 | 1 |
| 310 | Karachi South | 211 | 202 | 5.32 | 1 | 1 |
| 311 | Karachi West | 261 | 240 | 8.85 | 2 | 2 |
| 312 | Kashmore | 91 | 91 | 31.97 | 5 | 4 |
| 313 | Khairpur | 232 | 231 | 29.86 | 5 | 4 |
| 314 | Korangi | 164 | 156 | 5.79 | 1 | 1 |
| 315 | Larkana | 166 | 165 | 17.66 | 4 | 3 |
| 316 | Matiari | 80 | 75 | 20.36 | 4 | 3 |
| 317 | Mir Pur Khas | 162 | 128 | 4.73 | 1 | 1 |
| 318 | Nowshero Feroze | 136 | 135 | 8.25 | 2 | 2 |
| 319 | Sanghar | 165 | 159 | 12.30 | 3 | 2 |
| 320 | Shahdadkot | 127 | 123 | 27.59 | 5 | 4 |
| 321 | Shaheed Banazir Abad | 165 | 162 | 16.86 | 4 | 3 |
| 322 | Shikarpur | 118 | 116 | 21.32 | 5 | 3 |
| 323 | Sujawal | 94 | 94 | 16.01 | 4 | 3 |
| 324 | Sukkur | 134 | 132 | 14.80 | 4 | 2 |
| 325 | Tando Allah Yar | 88 | 86 | 18.88 | 4 | 3 |
| 326 | Tando Muhammad Khan | 103 | 101 | 18.05 | 4 | 3 |
| 327 | Tharparkar | 131 | 122 | 11.28 | 3 | 2 |
| 328 | Thatta | 120 | 107 | 18.39 | 4 | 3 |
| 329 | Umer Kot | 94 | 86 | 15.90 | 4 | 3 |
| 401 | Awaran | 46 | 45 | 58.78 | 5 | 5 |
| 402 | Barkhan | 64 | 64 | 49.86 | 5 | 5 |
| 404 | Dera Bugti | 69 | 69 | 31.86 | 5 | 4 |
| 405 | Duki | 37 | 37 | 18.95 | 4 | 3 |
| 406 | Gwadar | 49 | 47 | 2.15 | 1 | 1 |
| 407 | Harnai | 55 | 53 | 10.03 | 3 | 2 |
| 408 | Jaffarabad | 79 | 79 | 41.10 | 5 | 5 |
| 410 | Kachhi/ Bolan | 64 | 64 | 23.87 | 5 | 4 |
| 411 | Kalat | 80 | 78 | 23.03 | 5 | 3 |
| 412 | Kech/Turbat | 89 | 87 | 10.87 | 3 | 2 |
| 413 | Kharan | 71 | 61 | 15.33 | 4 | 3 |
| 414 | Khuzdar | 96 | 95 | 27.09 | 5 | 4 |
| 415 | Kohlu | 44 | 41 | 2.34 | 1 | 1 |
| 416 | Lasbela | 43 | 43 | 5.47 | 1 | 1 |
| 417 | Loralai | 67 | 66 | 20.99 | 4 | 3 |
| 418 | Mastung | 62 | 62 | 18.95 | 4 | 3 |
| 420 | Nasirabad/ Tamboo | 79 | 73 | 37.66 | 5 | 5 |
| 421 | Nushki | 52 | 51 | 17.08 | 4 | 3 |
| 423 | Pishin | 130 | 128 | 20.97 | 4 | 3 |
| 424 | Qilla Abdullah | 71 | 69 | 26.73 | 5 | 4 |
| 425 | Qilla Saifullah | 62 | 62 | 3.17 | 1 | 1 |
| 426 | Quetta | 189 | 183 | 21.27 | 5 | 3 |
| 427 | Shaheed Sikandar Abad | 37 | 37 | 13.49 | 3 | 2 |
| 428 | Sherani | 26 | 26 | 1.87 | 1 | 1 |
| 429 | Sibbi | 76 | 76 | 16.42 | 4 | 3 |
| 430 | Sohbatpur | 50 | 50 | 26.82 | 5 | 4 |
| 431 | Washuk | 67 | 66 | 13.17 | 3 | 2 |
| 433 | Ziarat | 69 | 67 | 8.65 | 2 | 2 |

</details>
