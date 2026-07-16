# Voice of the Customer — What Drives Satisfaction in Beats Audio

> Mining **1,021 Amazon reviews** of Beats headphones, earbuds, and speakers to find which product
> attributes drive satisfaction — and which one the brand should fix first.

![What to fix first](viz/priority_matrix.png)

## Business Problem
Customer reviews contain the *why* behind a star rating, but that signal is locked in free text. A
brand team needs to know **which product attributes to promote and which to fix** to lift
satisfaction — the exact question I work on at my Beats by Dre data & brand-strategy externship.

**The key question:** *Which attributes drive 5-star vs 1-star reviews for Beats audio products, and
which one should we fix first?*

## Strategic Impact (the "so what")
- **Market the strengths.** **Sound Quality** (mentioned in 68% of reviews, lowest negativity at
  11.8%) and **Comfort & Fit** are validated strengths — lead brand messaging with them.
- **Fix Battery first.** **Battery** is the only attribute that is both *frequent* (38% of reviews)
  and *negative* (20% negativity rate, present in **35% of all 1–2★ reviews**). Recurring theme:
  uneven charging and a single earbud draining. Prioritize it over lower-frequency issues.
- **Then durability.** **Build Quality** has the highest negativity rate (21.5%) but is niche (13%
  of reviews) — a sharp, narrower fix (ear pads, materials).

## Data & License
- **Source:** [Kaggle — Amazon Headphone/Earphone/Earbuds Reviews](https://www.kaggle.com/datasets/mohdhasankhan/amazon-headphoneearphoneearbuds-reviews)
- **License:** Kaggle user-contributed dataset — used here for educational/portfolio purposes; credit to the uploader.
- **Grain / size:** 1,021 reviews across 16 Beats audio products · 2019–2024 · 98.7% verified purchases.

## Assumptions & Limitations
- **Sentiment** scored with **VADER** (rule-based, explainable) — validated against star ratings
  (monotonic; correlation 0.43). Chosen over a black-box model so the method is defensible.
- **Aspect sentiment** is computed at the **sentence level**: for each aspect, only sentences
  containing its keywords are scored. `negativity_rate` = share of an aspect's sentences that are negative.
- **Keyword matching has false positives** (e.g., "my car's amplifier *died*" matched Battery). It's
  fast and transparent; published quotes are hand-validated. A transformer aspect model would be the
  next iteration.
- **No product-category split.** 7 of 16 products carried only a color attribute (no form-factor
  label), so an "earbuds vs headphones" cut would require guessing — deliberately not done.

## Analytical Pipeline (Ask → Prepare → Process → Analyze → Share → Act)
1. **Prepare** — pulled via the Kaggle API.
2. **Process** (`clean_reviews.py`) — regex-parsed run-together fields (`"Reviewed in the United
   States June 3, 2019"`, `"Color: BlackStyle: Powerbeats Pro"`), typed and de-duplicated, kept raw
   text for quotes plus a normalized column for analysis.
3. **Analyze** (`aspect_analysis.py`, `notebooks/analysis.ipynb`) — VADER sentiment, validation,
   sentence-level aspect scoring, and the text↔stars join.
4. **Share** — charts (below) + a Power BI build guide (`dashboard-guide/build-guide.md`).

## Key Findings
![Aspect sentiment ranking](viz/aspect_sentiment_ranking.png)

- **Sound & Comfort delight; Connectivity, Build & Battery lag** (aspect sentiment 0.40 → 0.19).
- **Whole-review sentiment isn't enough** — it correlates only 0.43 with stars because reviews mix
  praise and complaints. Aspect-level scoring is what separates strengths from pain points.
- **Battery is the fix-first target** — frequent *and* negative, in 35% of detractor reviews.

![Rating distribution](viz/rating_distribution.png)

## Repository Guide
| File | What it is |
|---|---|
| `clean_reviews.py` | Cleaning + text prep (regex parsing, normalization) |
| `aspect_analysis.py` | VADER sentiment + sentence-level aspect scoring |
| `notebooks/analysis.ipynb` | Documented analysis with validation & quotes |
| `sql/business_queries.sql` | Quantitative cuts (rating by product, trend, verified) |
| `make_charts.py` | Generates the README charts |
| `viz/` | Exported charts |
| `dashboard-guide/build-guide.md` | Power BI rebuild — KPIs, aspect matrix, quotes table + DAX |
| `data/processed/` | Cleaned + scored datasets |

## Tools
Python (pandas, **vaderSentiment**, scipy, matplotlib) · SQL (DuckDB) · Power BI

## How to reproduce
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install pandas scipy matplotlib duckdb vaderSentiment kaggle
kaggle datasets download mohdhasankhan/amazon-headphoneearphoneearbuds-reviews -p data/raw --unzip
python clean_reviews.py        # -> data/processed/reviews_clean.csv
python aspect_analysis.py      # -> aspect_summary.csv + reviews_scored.csv
python make_charts.py          # -> viz/*.png
```

---
*Combines quantitative rigor (rating analysis, statistical validation) with qualitative NLP
(aspect-based sentiment) to turn unstructured customer feedback into a prioritized brand decision.*
