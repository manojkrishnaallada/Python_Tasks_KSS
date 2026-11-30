# =====================================================================
#
#     ___    _    __  __  ___      ___   _  _
#    / __|  /_\  |  \/  || __|    / _ \ | \| |
#   | (_ | / _ \ | |\/| || _|    | (_) || .` |
#    \___|/_/ \_\|_|  |_||___|    \___/ |_|\_|
#
#   ==============  DECODING IGN GAME REVIEW SCORES  ==============
#
#   PROJECT NAME : GAME ON - Decoding IGN Game Review Scores
#   DATASET      : ign.csv  (18,625 game reviews: title, platform, score,
#                            genre, editors_choice, release year/month/day)
#   TOOLS USED   : Pandas (data), NumPy (maths), Matplotlib (graphs)
#
#   STORY: IGN is a gaming website that reviews video games and gives each
#          game a score from 0 to 10. In this project we clean the review
#          data, find the best platforms and genres, watch how scores change
#          over the years, and finally check:
#          "Do Editor's Choice games really get the highest scores?"
#
#            _____________________
#           /  ___________________ \
#          |  |   P L A Y   !   | |
#          |  |_________________| |
#          |   (+)         (A)(B) |
#          |__/_________________\_|
#
#   HOW TO RUN : keep this main.py and ign.csv in the same folder, then
#                run main.py (IDLE: F5, or terminal: python main.py)
#   NOTE       : All graphs are saved automatically inside a folder called
#                "graphs" (created by the program)
#
# =====================================================================


# =====================================================================
# IMPORTS  (everything the project needs, with the reason for each)
# =====================================================================
import os                          # to build file paths and create the "graphs" folder
import pandas as pd                # to load the CSV and work with tables (DataFrame)
import numpy as np                 # for maths: np.diff, np.where, np.corrcoef
import matplotlib.pyplot as plt    # to draw and save the graphs


# =====================================================================
# SETTINGS  (change them here only, nowhere else)
# =====================================================================
# __file__ is the location of this main.py. Building every path from it means
# the program always finds ign.csv and saves graphs next to main.py,
# no matter from which folder you start it.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(BASE_DIR, "ign.csv")          # dataset file
GRAPH_FOLDER = os.path.join(BASE_DIR, "graphs")       # folder for saved graphs

# A year with very few reviews gives an unreliable average score.
# Years with fewer than this many reviews are left out of the YEAR-wise graphs.
MIN_REVIEWS = 10

# Create the graphs folder. exist_ok=True means "no error if it already exists"
os.makedirs(GRAPH_FOLDER, exist_ok=True)

# Show all columns when printing tables (otherwise pandas hides the middle ones)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)


# =====================================================================
# SCENARIO 1 : Data Loading & Preprocessing
# =====================================================================

"""You are given the ign.csv dataset containing game reviews. 
Tasks: 
1. Load the dataset using Pandas. 
2. Display: 
○ First 5 rows (head()) 
○ Last 5 rows (tail()) 
○ Shape of dataset 
3. Remove the unnecessary column: 
○ "Unnamed: 0" (index column) 
4. Check for missing values in: 
○ score, genre, platform 
5. Handle missing values: 
○ Fill numeric column score with mean 
○ Fill categorical column genre with mode 
6. Ensure correct data types: 
○ score → float 
○ release_year, release_month, release_day → integer"""

print("\n" + "=" * 60)
print("SCENARIO 1 : Data Loading & Preprocessing")
print("=" * 60)

# 1. Load the dataset using Pandas
df = pd.read_csv(CSV_FILE)

# 2. Display first 5 rows, last 5 rows and the shape (rows, columns)
print("\nFirst 5 rows:")
print(df.head())                          # head() = first 5 rows

print("\nLast 5 rows:")
print(df.tail())                          # tail() = last 5 rows

print("\nShape of dataset (rows, columns):", df.shape)

# 3. Remove the unnecessary index column "Unnamed: 0"
# It is only a copy of the row number (0, 1, 2 ...), so it adds no information.
df = df.drop(columns=["Unnamed: 0"])
print("Shape after removing 'Unnamed: 0':", df.shape)

# 4. Check for missing values in score, genre and platform
print("\nMissing values (before):")
print(df[["score", "genre", "platform"]].isnull().sum())

# 5. Handle missing values
# score is numeric  -> fill with the MEAN (average)
df["score"] = df["score"].fillna(df["score"].mean())

# genre is text -> fill with the MODE (the most frequent value).
# mode() gives a list of the most common values, [0] takes the first one.
most_common_genre = df["genre"].mode()[0]
df["genre"] = df["genre"].fillna(most_common_genre)
print("\nMissing genres were filled with the mode:", most_common_genre)

print("\nMissing values (after):")
print(df[["score", "genre", "platform"]].isnull().sum())

# 6. Make sure the data types are correct
df["score"] = df["score"].astype(float)            # score -> float
for col in ["release_year", "release_month", "release_day"]:
    df[col] = df[col].astype(int)                  # dates -> integer
print("\nData types:")
print(df.dtypes)


# =====================================================================
# SCENARIO 2 : Line Graph (Score Trend) + Save
# =====================================================================

"""You want to analyze how game scores change over time. 
Tasks: 
1. Group data by release_year. 
2. Calculate average score per year using Pandas. 
3. Convert results into NumPy arrays. 
4. Plot a line graph: 
○ X-axis → release_year 
○ Y-axis → average score 
5. Add: 
○ Title: "Average Game Score Over Years" 
○ Axis labels 
6. Save the graph: plt.savefig("avg_score_trend.png")"""

print("\n" + "=" * 60)
print("SCENARIO 2 : Average Game Score Over Years (Line Graph)")
print("=" * 60)

# 1 & 2. Group by release_year and calculate the average score per year
yearly_avg = df.groupby("release_year")["score"].mean()
print(yearly_avg.round(2))

# DATA NOTE: count how many reviews each year has.
# The year 1970 has only ONE review (its date is 1970-01-01, which looks like a
# default date, not a real release). The question says to group by release_year,
# so we keep ALL years in the graph, but the 1970 value comes from a single
# review and should not be read as a real trend.
reviews_per_year = df.groupby("release_year")["score"].count()
few_reviews = list(reviews_per_year[reviews_per_year < MIN_REVIEWS].index)
print("\nYears with fewer than", MIN_REVIEWS, "reviews:", few_reviews)

# Years with enough reviews (used only for the insights at the end)
reliable_years = reviews_per_year[reviews_per_year >= MIN_REVIEWS].index

# 3. Convert the results into NumPy arrays
years = yearly_avg.index.to_numpy()        # array of years
avg_scores = yearly_avg.to_numpy()         # array of average scores

# 4 & 5. Plot the line graph with title and axis labels
plt.figure(figsize=(10, 5))
plt.plot(years, avg_scores, marker="o", color="darkblue")
plt.title("Average Game Score Over Years")
plt.xlabel("Release Year")
plt.ylabel("Average Score")
plt.xticks(years, rotation=90, fontsize=8)  # show every year as a whole number (no 1997.5)
plt.grid(True)
plt.tight_layout()

# 6. Save the graph (before plt.show, otherwise the saved image would be blank)
plt.savefig(os.path.join(GRAPH_FOLDER, "avg_score_trend.png"))
plt.show()
plt.close()

# Quick reading of the trend.
# We compare the first and last year that have enough reviews, because the 1970
# value is based on a single review.
first_year = reliable_years[0]
last_year = reliable_years[-1]
print(f"\nAverage score in {first_year}: {yearly_avg[first_year]:.2f}")
print(f"Average score in {last_year}: {yearly_avg[last_year]:.2f}")
if yearly_avg[last_year] > yearly_avg[first_year]:
    print(f"From {first_year} to {last_year} the average score has INCREASED.")
else:
    print(f"From {first_year} to {last_year} the average score has DECREASED.")
print("Note: 1970 (8.50) is a single review, so it is not a real trend.")


# =====================================================================
# SCENARIO 3 : Filtering + Bar Chart (Top Platforms) + Save
# =====================================================================

"""You want to compare top platforms. 
Tasks: 
1. Filter dataset where: 
○ score > 7 
2. Count number of high-rated games per platform. 
3. Select top 10 platforms using Pandas. 
4. Convert data into NumPy arrays. 
5. Plot a bar chart: 
○ X-axis → platform 
○ Y-axis → count of games 
6. Rotate x-axis labels for readability. 
Save the graph: plt.savefig("top_platforms_bar.png")"""

print("\n" + "=" * 60)
print("SCENARIO 3 : Top 10 Platforms for High-Rated Games (Bar Chart)")
print("=" * 60)

# 1. Filter the dataset where score > 7 (high-rated games)
high_rated = df[df["score"] > 7]
print("High-rated games (score > 7):", len(high_rated))

# 2. Count the number of high-rated games per platform
# value_counts() counts each platform and sorts from biggest to smallest
platform_counts = high_rated["platform"].value_counts()

# 3. Select the top 10 platforms (the first 10 of the sorted list)
top_platforms = platform_counts.head(10)
print(top_platforms)

# 4. Convert data into NumPy arrays
platform_names = top_platforms.index.to_numpy()
platform_values = top_platforms.to_numpy()

# 5. Bar chart: X = platform, Y = count of games
plt.figure(figsize=(10, 6))
plt.bar(platform_names, platform_values, color="steelblue")
plt.title("Top 10 Platforms by Number of High-Rated Games (Score > 7)")
plt.xlabel("Platform")
plt.ylabel("Number of Games")

# 6. Rotate the X-axis labels so that long names do not overlap
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig(os.path.join(GRAPH_FOLDER, "top_platforms_bar.png"))
plt.show()
plt.close()

print(f"\nPlatform with the most high-rated games: {platform_names[0]} ({platform_values[0]})")


# =====================================================================
# SCENARIO 4 : Aggregation + Pie Chart (Genre Distribution) + Save
# =====================================================================

"""You want to analyze genre distribution. 
Tasks: 
1. Count the number of games per genre. 
2. Select top 5 genres using Pandas. 
3. Prepare labels and values. 
4. Plot a pie chart: 
○ Labels → genre 
○ Values → count 
5. Add percentage labels (autopct). 
Save the graph: plt.savefig("genre_distribution.png")"""

print("\n" + "=" * 60)
print("SCENARIO 4 : Top 5 Genres (Pie Chart)")
print("=" * 60)

# 1 & 2. Count the games per genre and keep the top 5
top_genres = df["genre"].value_counts().head(5)
print(top_genres)

# 3. Prepare labels (genre names) and values (counts)
genre_labels = top_genres.index.to_numpy()
genre_values = top_genres.to_numpy()

# 4 & 5. Pie chart; autopct="%1.1f%%" writes the percentage on every slice
plt.figure(figsize=(7, 7))
plt.pie(genre_values, labels=genre_labels, autopct="%1.1f%%", startangle=90)
plt.title("Top 5 Game Genres")

plt.savefig(os.path.join(GRAPH_FOLDER, "genre_distribution.png"))
plt.show()
plt.close()

print(f"\nMost common genre: {genre_labels[0]}")


# =====================================================================
# SCENARIO 5 : Advanced Analysis + Multiple Graphs
# =====================================================================

"""You are asked to perform a detailed analysis of review patterns. 
Part 1: Feature Engineering 
1. Create a new column: 
○ score_category: 
■ score >= 9 → "Excellent" 
■ 7 <= score < 9 → "Good" 
■ < 7 → "Average" 
2. Convert editors_choice: 
○ Y → 1, N → 0 

Part 2: NumPy Analysis 
3. Use NumPy to: 
○ Calculate yearly score growth using np.diff() on average yearly scores 

Part 3: Visualizations 
Line Graph 
4. Plot trend of: 
○ Average score per release_year 

Stacked Bar Chart 
5. Show count of: 
○ score_category per release_year 

Histogram 
6. Plot distribution of: 
○ score 

Part 4: Save All Graphs 
plt.savefig("score_trend.png") 
plt.savefig("score_category_stacked.png") 
plt.savefig("score_distribution.png") 

Part 5: Insights 
Identify: 
● Which years had highest scores 
● Whether high scores increased over time 
● If editors_choice correlates with high scores"""

print("\n" + "=" * 60)
print("SCENARIO 5 : Advanced Analysis + Multiple Graphs")
print("=" * 60)

# ---------------------------------------------------------------
# PART 1 : Feature Engineering
# ---------------------------------------------------------------
# 1. score_category: score >= 9 -> Excellent, 7 <= score < 9 -> Good, below 7 -> Average
# np.where(condition, value_if_true, value_if_false) works on the whole column.
# Two np.where are nested: first check >= 9, otherwise check >= 7, otherwise Average.
df["score_category"] = np.where(df["score"] >= 9, "Excellent",
                       np.where(df["score"] >= 7, "Good", "Average"))
print("\nGames in each score category:")
print(df["score_category"].value_counts())

# 2. Convert editors_choice: Y -> 1 and N -> 0
df["editors_choice"] = df["editors_choice"].map({"Y": 1, "N": 0})

# ---------------------------------------------------------------
# PART 2 : NumPy Analysis - yearly score growth with np.diff
# ---------------------------------------------------------------
# np.diff gives (next value - current value). Applied on the average score of
# each year it tells how much the average score went up or down every year.
# avg_scores and years come from Scenario 2 (all years).
growth = np.diff(avg_scores)
growth_years = years[1:]                  # growth starts from the 2nd year

# The first change (1970 -> 1996) jumps over 26 years that have no data, so it is
# not a real "yearly" change. consecutive is True only when the next year is +1.
consecutive = np.diff(years) == 1

print("\nYearly score growth (change compared to the previous year):")
for y, g, ok in zip(growth_years, growth, consecutive):
    note = "" if ok else "   <- jump from the single 1970 review (not a yearly change)"
    print(f"  {y}: {g:+.3f}{note}")

# Biggest increase / decrease, looking only at real year-to-year changes
real_growth = growth[consecutive]
real_years = growth_years[consecutive]
best = real_growth.argmax()               # position of the biggest increase
worst = real_growth.argmin()              # position of the biggest decrease
print(f"\nBiggest yearly increase: {real_years[best]} ({real_growth[best]:+.3f})")
print(f"Biggest yearly decrease: {real_years[worst]} ({real_growth[worst]:+.3f})")

# ---------------------------------------------------------------
# PART 3 : Visualizations (each one is saved, as asked in Part 4)
# ---------------------------------------------------------------
# ---- 4. Line graph: trend of the average score per release_year ----
plt.figure(figsize=(10, 5))
plt.plot(years, avg_scores, marker="o", color="green")
plt.title("Trend of Average Score per Release Year")
plt.xlabel("Release Year")
plt.ylabel("Average Score")
plt.xticks(years, rotation=90, fontsize=8)  # show every year as a whole number (no 1997.5)
plt.grid(True)
plt.tight_layout()

plt.savefig(os.path.join(GRAPH_FOLDER, "score_trend.png"))
plt.show()
plt.close()

# ---- 5. Stacked bar chart: count of score_category per release_year ----
# crosstab counts how many games fall in each (year, category) pair.
category_counts = pd.crosstab(df["release_year"], df["score_category"])
category_counts = category_counts[["Average", "Good", "Excellent"]]   # fixed order

x_positions = np.arange(len(category_counts))        # one position per year
bottom_values = np.zeros(len(category_counts))       # where the next layer starts

plt.figure(figsize=(11, 6))
for category, color in zip(["Average", "Good", "Excellent"],
                           ["tab:orange", "tab:blue", "tab:green"]):
    plt.bar(x_positions, category_counts[category].to_numpy(),
            bottom=bottom_values, label=category, color=color)
    bottom_values = bottom_values + category_counts[category].to_numpy()  # next layer on top

plt.title("Score Categories per Release Year")
plt.xlabel("Release Year")
plt.ylabel("Number of Games")
plt.xticks(x_positions, category_counts.index.to_numpy(), rotation=45)
plt.legend()
plt.tight_layout()

plt.savefig(os.path.join(GRAPH_FOLDER, "score_category_stacked.png"))
plt.show()
plt.close()

# ---- 6. Histogram: distribution of score ----
plt.figure(figsize=(9, 5))
plt.hist(df["score"], bins=20, color="mediumpurple", edgecolor="black")
plt.axvline(df["score"].mean(), color="red", linestyle="--", label="Mean")
plt.axvline(df["score"].median(), color="black", linestyle=":", label="Median")
plt.title("Distribution of Review Scores")
plt.xlabel("Score")
plt.ylabel("Number of Games")
plt.legend()
plt.tight_layout()

plt.savefig(os.path.join(GRAPH_FOLDER, "score_distribution.png"))
plt.show()
plt.close()

# ---------------------------------------------------------------
# PART 5 : Insights
# ---------------------------------------------------------------
print("\n" + "-" * 60)
print("INSIGHTS")
print("-" * 60)

# Insight 1: Which years had the highest scores?
print("\n1) Years with the highest average score (all years):")
top_years = yearly_avg.sort_values(ascending=False).head(3)
for y, s in top_years.items():
    print(f"   {y}: {s:.2f}  ({reviews_per_year[y]} reviews)")
print(f"   Years with at least {MIN_REVIEWS} reviews only:")
top_years_reliable = yearly_avg[yearly_avg.index.isin(reliable_years)].sort_values(ascending=False).head(3)
for y, s in top_years_reliable.items():
    print(f"   {y}: {s:.2f}  ({reviews_per_year[y]} reviews)")
print("   Note: 1970 is a single review, so it is not a reliable top year.")

# Insight 2: Did high scores increase over time?
# Share (%) of "Excellent" games in each year, then compare the first 5 years
# with the last 5 years. Only years with enough reviews are used here.
reliable_counts = category_counts[category_counts.index.isin(reliable_years)]
excellent_share = reliable_counts["Excellent"] / reliable_counts.sum(axis=1) * 100
first5 = excellent_share.iloc[:5].mean()
last5 = excellent_share.iloc[-5:].mean()
print("\n2) Share of 'Excellent' games (score >= 9):")
print(f"   First 5 years ({excellent_share.index[0]}-{excellent_share.index[4]}): {first5:.1f}%")
print(f"   Last 5 years  ({excellent_share.index[-5]}-{excellent_share.index[-1]}): {last5:.1f}%")
print(f"   Lowest share in {excellent_share.idxmin()} ({excellent_share.min():.1f}%), "
      f"highest in {excellent_share.idxmax()} ({excellent_share.max():.1f}%)")
if last5 > first5:
    print("   -> Yes, high scores increased over time (with a dip in the middle years).")
else:
    print("   -> No, high scores did not increase over time.")

# Insight 3: Does editors_choice go with high scores?
avg_by_choice = df.groupby("editors_choice")["score"].mean()
correlation = np.corrcoef(df["editors_choice"], df["score"])[0, 1]   # -1 to +1
lowest_choice_score = df[df["editors_choice"] == 1]["score"].min()
print("\n3) Editor's Choice vs score:")
print(f"   Average score of normal games      : {avg_by_choice[0]:.2f}")
print(f"   Average score of Editor's Choice   : {avg_by_choice[1]:.2f}")
print(f"   Lowest score of an Editor's Choice : {lowest_choice_score}")
print(f"   Correlation (editors_choice, score): {correlation:.2f}")
if correlation > 0.3:
    print("   -> Yes, Editor's Choice is positively correlated with high scores.")
else:
    print("   -> No strong correlation between Editor's Choice and score.")

# Extra insight: shape of the score distribution
print("\n4) Score distribution: mean =", round(df["score"].mean(), 2),
      ", median =", round(df["score"].median(), 2))
if df["score"].median() > df["score"].mean():
    print("   -> Median is higher than mean: most games score well (6-8) "
          "and a few very low scores pull the average down.")

# =====================================================================
#   END OF PROJECT - GAME ON
#   All 5 scenarios done. Check the "graphs" folder for the 6 saved images.
# =====================================================================
