"""
Aspect-based sentiment analysis for the Beats audio reviews.

The core move: for each product aspect (sound, battery, comfort...), find the review
sentences that mention it, score THOSE sentences with VADER, and join back to the star
rating. This tells us which aspect is actually costing satisfaction — the business answer.

Run:  python aspect_analysis.py   ->  data/processed/aspect_summary.csv
"""
import re
import pandas as pd
from scipy import stats
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

an = SentimentIntensityAnalyzer()
df = pd.read_csv("data/processed/reviews_clean.csv")

# Whole-review sentiment (for reference / dashboard).
df["sentiment"] = df["review_text"].fillna("").apply(lambda t: an.polarity_scores(t)["compound"])

# Aspect keyword sets. Kept distinct so "quality" ambiguity doesn't leak between
# Sound and Build. Matching is word-boundary on the raw text.
ASPECTS = {
    "Sound Quality":      ["sound", "audio", "bass", "treble", "clarity", "tinny", "muffled", "loud", "volume"],
    "Battery":            ["battery", "charge", "charging", "charged", "hours", "die", "died", "dying", "lasts", "last"],
    "Comfort & Fit":      ["comfort", "comfortable", "fit", "fits", "tips", "snug", "hurt", "hurts", "painful", "ear"],
    "Connectivity":       ["bluetooth", "connect", "connection", "pairing", "pair", "disconnect", "sync", "signal"],
    "Price & Value":      ["price", "value", "money", "worth", "expensive", "cheap", "cost", "overpriced", "pricey"],
    "Build Quality":      ["build", "durable", "durability", "broke", "broken", "cracked", "flimsy", "sturdy", "construction"],
    "Noise Cancellation": ["noise", "cancellation", "cancelling", "cancel", "anc", "ambient", "isolation"],
}

def sentences(text: str):
    return [s for s in re.split(r"[.!?]+", str(text)) if s.strip()]

def aspect_scores(text: str, pat):
    """Per-aspect sentence scores: returns list of VADER compounds for mentioning sentences."""
    return [an.polarity_scores(s)["compound"] for s in sentences(text) if pat.search(s)]

rows = []
for aspect, kws in ASPECTS.items():
    pat = re.compile(r"\b(" + "|".join(kws) + r")\b", re.I)
    per_review = df["review_text"].apply(lambda t: aspect_scores(t, pat))
    # review-level aspect sentiment = mean of its mentioning sentences (None if unmentioned)
    df[f"asp_{aspect}"] = per_review.apply(lambda xs: sum(xs) / len(xs) if xs else None)
    mentioned = df[f"asp_{aspect}"].notna()
    r_ment, r_not = df.loc[mentioned, "rating"], df.loc[~mentioned, "rating"]
    # negativity rate = share of ALL mentioning sentences that are negative (compound < -0.2)
    all_sents = [c for xs in per_review for c in xs]
    neg_rate = 100 * sum(c < -0.2 for c in all_sents) / len(all_sents) if all_sents else 0
    t, p = stats.ttest_ind(r_ment, r_not, equal_var=False)
    rows.append({
        "aspect": aspect,
        "mentions": int(mentioned.sum()),
        "pct_of_reviews": round(100 * mentioned.mean(), 1),
        "avg_rating_when_mentioned": round(r_ment.mean(), 2),
        "avg_aspect_sentiment": round(df.loc[mentioned, f"asp_{aspect}"].mean(), 3),
        "negativity_rate": round(neg_rate, 1),
        "pct_in_negative_reviews": round(
            100 * mentioned[df["sentiment_bucket"] == "Negative (1-2)"].mean(), 1),
        "t_stat": round(t, 2),
        "p_value": p,
    })

summary = pd.DataFrame(rows).sort_values("avg_aspect_sentiment")
pd.set_option("display.width", 160, "display.max_columns", 20)
print("=== Aspect-based sentiment summary (sorted worst sentiment first) ===")
print(summary.to_string(index=False))

# Save both the per-review aspect scores and the summary.
summary.to_csv("data/processed/aspect_summary.csv", index=False)
df.to_csv("data/processed/reviews_scored.csv", index=False)
print("\nSaved -> data/processed/aspect_summary.csv and reviews_scored.csv")
