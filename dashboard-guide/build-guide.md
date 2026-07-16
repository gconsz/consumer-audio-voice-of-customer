# Power BI Dashboard — Build Guide (Voice of the Customer)

Rebuild the Beats VoC dashboard in Power BI Desktop (free). The goal: put the **quantitative
signal next to the qualitative evidence** — numbers a manager trusts, quotes that make them care.

**Data source:** `data/processed/reviews_scored.csv` (cleaned + sentiment-scored) and
`data/processed/aspect_summary.csv` (aspect roll-up).

---

## 1. Load the data
1. **Home ▸ Get data ▸ Text/CSV** → load `reviews_scored.csv` **and** `aspect_summary.csv`.
2. In Power Query, confirm types: `rating`, `helpful_count` = Whole number; `sentiment`,
   `asp_*` = Decimal; `is_verified` = True/False; `review_date` = Date; text columns = Text.
3. **Close & Apply.** (No relationship needed — the two tables power different visuals.)

## 2. Measures (DAX)
```dax
Total Reviews = COUNTROWS(reviews_scored)

Avg Rating = AVERAGE(reviews_scored[rating])

Avg Sentiment = AVERAGE(reviews_scored[sentiment])

Detractor Rate =
DIVIDE(
    CALCULATE(COUNTROWS(reviews_scored), reviews_scored[rating] <= 2),
    [Total Reviews], 0)

-- % of reviews that are 5-star (promoters)
Promoter Rate =
DIVIDE(
    CALCULATE(COUNTROWS(reviews_scored), reviews_scored[rating] = 5),
    [Total Reviews], 0)
```

## 3. Build the page (top → bottom)
1. **KPI cards:** `Total Reviews`, `Avg Rating`, `Detractor Rate`, `Avg Sentiment`.
   Page title: **"Beats Audio — Voice of the Customer."**
2. **Priority matrix (the hero) — Scatter chart** from `aspect_summary`:
   X = `negativity_rate`, Y = `pct_of_reviews`, Legend/Details = `aspect`,
   Size = `pct_in_negative_reviews`. Add average lines (Analytics pane) on both axes to create the
   "fix-first" quadrant. Title it *"Fix first = frequent + negative."*
3. **Aspect sentiment bar** from `aspect_summary`: Axis = `aspect`, Value = `avg_aspect_sentiment`,
   sorted ascending. Conditional-format bars: green above 0.30, orange below (Format ▸ Data colors ▸
   fx). Matches the README.
4. **Rating distribution — Column chart:** Axis = `rating`, Value = `Total Reviews`.
5. **Voice-of-Customer quotes — Table:** from `reviews_scored`, filter `rating <= 2`, columns =
   `title`, `review_text`, `rating`, `sentiment`. This is the qualitative payoff — real detractor
   quotes beside the numbers. Add a slicer so a manager can filter to Battery complaints
   (`asp_Battery` < -0.2).
6. **Slicers:** `product_id`, `review_date` (range), and a numeric slicer on `asp_Battery`.

## 4. Polish
- Titles state the insight, not the metric name.
- Two accent colors only: green (strength) / orange (pain). Everything else gray.
- Text box footer: *"Sentiment via VADER; aspect scores at sentence level. Keyword matching —
  quotes hand-validated. Source: Kaggle."*

## 5. Export for the portfolio
- Screenshot the page → save as `viz/dashboard_preview.png` (it will top the README).
- Optionally **Publish** to Power BI Service and link the report.

---
### Tableau alternative
Same layout in Tableau: the quotes table becomes a text table filtered to low ratings; use a
**FIXED LOD** if you want per-product aspect rollups independent of filters. Calculated field for the
fix-first flag: `IF [negativity_rate] >= 15 AND [pct_of_reviews] >= 35 THEN "Fix first" END`.
See `.claude/skills/data-analyst-project/references/tableau-cheatsheet.md`.
