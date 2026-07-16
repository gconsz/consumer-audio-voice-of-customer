"""
Clean the Beats audio reviews dataset for Voice-of-Customer analysis.

Two kinds of cleaning here: normal tabular tidying AND light text prep. We keep the
RAW review text (for readable quotes later) and add a normalized column for analysis.
Every decision is documented so it can be defended.

Run:  python clean_reviews.py
In:   data/raw/Reviews.csv
Out:  data/processed/reviews_clean.csv
"""
import re
import pandas as pd

RAW = "data/raw/Reviews.csv"
OUT = "data/processed/reviews_clean.csv"

df = pd.read_csv(RAW, dtype=str)
n_start = len(df)

# 1. Ratings and simple types.
df["rating"] = pd.to_numeric(df["rating"], errors="coerce").astype("Int64")
df["helpful_count"] = pd.to_numeric(df["helpful_count"], errors="coerce").fillna(0).astype(int)
df["is_verified"] = df["is_verified"].str.upper().eq("TRUE")

# 2. Clean the title: strip the redundant "5.0 out of 5 stars " prefix so it holds
#    the customer's actual headline, not a copy of the rating.
df["title"] = (df["title"].str.replace(r"^\s*\d(?:\.\d)?\s*out of 5 stars\s*", "",
               regex=True).str.strip())

# 3. Parse the timestamp: "Reviewed in the United States June 3, 2019"
#    -> country + a real date. Regex is the robust tool for this, not string slicing.
ts = df["timestamp"].str.extract(r"Reviewed in (?:the\s+)?(?P<country>.+?)\s+on?\s*"
                                 r"(?P<date>[A-Z][a-z]+ \d{1,2}, \d{4})")
# fall back for the "...United States June 3, 2019" form (no 'on')
ts2 = df["timestamp"].str.extract(r"Reviewed in (?:the\s+)?(?P<country>.+?)\s+"
                                  r"(?P<date>[A-Z][a-z]+ \d{1,2}, \d{4})")
df["country"] = ts["country"].fillna(ts2["country"])
df["review_date"] = pd.to_datetime(ts["date"].fillna(ts2["date"]),
                                   format="%B %d, %Y", errors="coerce")

# 4. Split the run-together product_attributes:
#    "Color: BlackStyle: Powerbeats ProSet: Without AppleCare+"
attr = df["product_attributes"].fillna("")
df["color"] = attr.str.extract(r"Color:\s*(.*?)(?:Style:|Set:|Pattern:|$)")[0].str.strip()
df["style"] = attr.str.extract(r"Style:\s*(.*?)(?:Set:|Pattern:|Color:|$)")[0].str.strip()

# 5. NOTE ON product_category: we deliberately do NOT derive a form-factor category.
#    7 of the 16 products carry only a Color attribute (no Style/form label), so any
#    "Earbuds vs Headphones vs Speaker" split would require guessing. We refuse to
#    fabricate labels the data doesn't support; analysis is at the review and
#    product_id level instead. This limitation is documented in the README.

# 6. Review text: prefer the body; fall back to the title if the body is empty
#    (2 reviews have no content). Flag which rows had no body.
df["has_body"] = df["content"].notna()
df["review_text"] = df["content"].fillna(df["title"]).fillna("")

# 7. Normalized text for analysis (KEEP review_text raw for quotes). Lowercased,
#    URLs/punctuation stripped, whitespace collapsed. We do NOT remove stopwords here
#    — the aspect keyword-matching in Phase 4 needs natural phrases intact.
def normalize(text: str) -> str:
    t = text.lower()
    t = re.sub(r"http\S+", " ", t)
    t = re.sub(r"[^a-z0-9\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()
df["clean_text"] = df["review_text"].apply(normalize)
df["word_count"] = df["clean_text"].str.split().str.len()

# 8. Sentiment bucket from the star rating (the ground-truth label for later checks).
df["sentiment_bucket"] = pd.cut(df["rating"], bins=[0, 2, 3, 5],
                                labels=["Negative (1-2)", "Neutral (3)", "Positive (4-5)"])

# 9. De-duplicate on the primary key (review_id).
before = len(df)
df = df.drop_duplicates(subset=["review_id"])
dupes = before - len(df)

# 10. Drop rows with no rating (can't be analyzed) — documented.
no_rating = df["rating"].isna().sum()
df = df[df["rating"].notna()]

keep = ["review_id", "product_id", "style", "color", "rating",
        "sentiment_bucket", "is_verified", "helpful_count", "country", "review_date",
        "title", "review_text", "clean_text", "word_count", "has_body"]
df[keep].to_csv(OUT, index=False)

print(f"Rows in:              {n_start}")
print(f"Duplicates removed:   {dupes}")
print(f"Dropped (no rating):  {no_rating}")
print(f"Rows out:             {len(df)}")
print(f"Products:             {df['product_id'].nunique()}")
print(f"Date range:           {df['review_date'].min():%Y-%m-%d} to {df['review_date'].max():%Y-%m-%d}")
print(f"Parsed dates OK:      {df['review_date'].notna().mean():.1%}")
print(f"Empty review bodies:  {(~df['has_body']).sum()} (fell back to title)")
print(f"Sentiment split:\n{df['sentiment_bucket'].value_counts().to_string()}")
print(f"Saved -> {OUT}")
