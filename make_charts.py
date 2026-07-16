"""
README charts for the Voice-of-Customer analysis. Static PNGs (GitHub renders inline).
dataviz method: form first, color last. Strengths vs pain points encoded by color;
Battery (the fix-first target) emphasized.

Run:  python make_charts.py  ->  viz/*.png
"""
import pandas as pd
import matplotlib.pyplot as plt

STRENGTH = "#1baf7a"   # aqua/green  — validated palette slot
PAIN     = "#eb6834"   # orange      — validated palette slot
EMPH     = "#c74a1a"   # darker orange for the single fix-first aspect
INK, INK2 = "#0b0b0b", "#52514e"

plt.rcParams.update({
    "figure.dpi": 140, "savefig.dpi": 140, "font.size": 11,
    "axes.edgecolor": "#d8d7d0", "axes.linewidth": 0.8,
    "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "savefig.bbox": "tight",
})

s = pd.read_csv("data/processed/aspect_summary.csv")
rv = pd.read_csv("data/processed/reviews_clean.csv")

# Pain = higher-negativity aspects; strengths = lower. Split at 15% negativity.
s["is_pain"] = s["negativity_rate"] >= 15
def color(row):
    if row["aspect"] == "Battery":
        return EMPH
    return PAIN if row["is_pain"] else STRENGTH

# --- Chart 1: Priority matrix — frequency vs negativity (the decision chart) ---
fig, ax = plt.subplots(figsize=(8.6, 5.2))
fig.subplots_adjust(bottom=0.15)
for _, r in s.iterrows():
    c = color(r)
    ax.scatter(r["negativity_rate"], r["pct_of_reviews"], s=260, color=c, alpha=0.85,
               edgecolor="white", linewidth=1.5, zorder=3)
    dy = 2.4 if r["aspect"] != "Sound Quality" else -3.6
    ax.annotate(r["aspect"], (r["negativity_rate"], r["pct_of_reviews"]),
                xytext=(0, dy), textcoords="offset points", ha="center",
                fontsize=9, color=INK,
                fontweight="bold" if r["aspect"] == "Battery" else "normal")
med_neg, med_freq = s["negativity_rate"].median(), s["pct_of_reviews"].median()
ax.axvline(med_neg, color="#e6e5df", lw=1, zorder=1)
ax.axhline(med_freq, color="#e6e5df", lw=1, zorder=1)
ax.text(s["negativity_rate"].max(), s["pct_of_reviews"].max()*1.02,
        "FIX FIRST\n(frequent + negative)", ha="right", va="top", fontsize=8.5,
        color=EMPH, fontweight="bold")
ax.set_xlabel("How negatively the aspect is discussed  (% of its sentences)", labelpad=8)
ax.set_ylabel("How often it comes up  (% of reviews)")
ax.set_title("What to fix first: Battery is both frequent AND negative\n"
             "Sound & Comfort are frequent strengths — market them", loc="left",
             fontsize=13, fontweight="bold", pad=12)
fig.text(0.02, 0.01, "1,021 Beats audio reviews · aspect-based sentiment (VADER). Source: Kaggle.",
         fontsize=8, color=INK2)
fig.savefig("viz/priority_matrix.png")
plt.close(fig)

# --- Chart 2: Aspect sentiment ranking (strength vs pain) ---
s2 = s.sort_values("avg_aspect_sentiment")
fig, ax = plt.subplots(figsize=(8, 4.4))
fig.subplots_adjust(left=0.26, bottom=0.14)
ax.barh(s2["aspect"], s2["avg_aspect_sentiment"],
        color=[color(r) for _, r in s2.iterrows()], height=0.66)
for _, r in s2.iterrows():
    ax.text(r["avg_aspect_sentiment"] + 0.006, r["aspect"], f"{r['avg_aspect_sentiment']:.2f}",
            va="center", fontsize=9, color=INK2)
ax.set_xlim(0, 0.46)
ax.set_xlabel("Average aspect sentiment  (VADER compound, sentence-level)", labelpad=8)
ax.set_title("Sound & Comfort delight; Connectivity, Build & Battery lag",
             loc="left", fontsize=13, fontweight="bold", pad=12)
fig.text(0.02, 0.01, "Green = strength · Orange = pain point. Source: Kaggle Beats reviews.",
         fontsize=8, color=INK2)
fig.savefig("viz/aspect_sentiment_ranking.png")
plt.close(fig)

# --- Chart 3: Rating distribution (context — the skew we work around) ---
fig, ax = plt.subplots(figsize=(7.5, 3.6))
fig.subplots_adjust(bottom=0.18)
counts = rv["rating"].value_counts().sort_index()
bar_colors = [PAIN if r <= 2 else ("#c9c8c2" if r == 3 else STRENGTH) for r in counts.index]
ax.bar(counts.index, counts.values, color=bar_colors, width=0.7)
for x, y in zip(counts.index, counts.values):
    ax.text(x, y + 6, str(y), ha="center", fontsize=9, color=INK2)
ax.set_xlabel("Star rating", labelpad=6)
ax.set_ylabel("Reviews")
ax.set_title("Ratings skew positive — so we study the 217 detractors (1–3★),\nnot just the 4.15★ average",
             loc="left", fontsize=12.5, fontweight="bold", pad=10)
fig.savefig("viz/rating_distribution.png")
plt.close(fig)

print("Saved: priority_matrix.png, aspect_sentiment_ranking.png, rating_distribution.png")
