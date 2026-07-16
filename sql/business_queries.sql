-- Voice-of-Customer — quantitative business queries (DuckDB dialect).
-- Cleaning + NLP are done in Python (text work is Python-native); these SQL queries
-- cover the quantitative cuts a stakeholder would ask for, run on the scored output.
-- Run:  duckdb < sql/business_queries.sql

CREATE OR REPLACE TABLE reviews AS
    SELECT * FROM read_csv_auto('data/processed/reviews_scored.csv');
CREATE OR REPLACE TABLE aspects AS
    SELECT * FROM read_csv_auto('data/processed/aspect_summary.csv');

-- Q1. Rating & sentiment by product (which products drag the brand down?).
SELECT
    product_id,
    COUNT(*)                          AS reviews,
    ROUND(AVG(rating), 2)             AS avg_rating,
    ROUND(AVG(sentiment), 3)          AS avg_sentiment,
    ROUND(100.0 * AVG(CASE WHEN rating <= 2 THEN 1 ELSE 0 END), 1) AS pct_detractors
FROM reviews
GROUP BY product_id
HAVING COUNT(*) >= 20          -- ignore thin products
ORDER BY avg_rating ASC;

-- Q2. Fix-first ranking: aspects sorted by how negatively they're discussed.
SELECT
    aspect,
    pct_of_reviews,
    avg_aspect_sentiment,
    negativity_rate,
    pct_in_negative_reviews
FROM aspects
ORDER BY negativity_rate DESC;

-- Q3. Does verified-purchase status change the rating? (data-quality sanity check)
SELECT
    is_verified,
    COUNT(*)               AS reviews,
    ROUND(AVG(rating), 2)  AS avg_rating
FROM reviews
GROUP BY is_verified;

-- Q4. Rating trend over time (are recent products doing better or worse?).
SELECT
    date_trunc('year', CAST(review_date AS DATE)) AS review_year,
    COUNT(*)               AS reviews,
    ROUND(AVG(rating), 2)  AS avg_rating
FROM reviews
WHERE review_date IS NOT NULL
GROUP BY 1
ORDER BY 1;
