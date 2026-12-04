import re
from collections import Counter

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Customer Satisfaction Analysis", page_icon="📊", layout="wide")

st.title("📊 Customer Satisfaction Analysis")
st.write("Explore customer ratings, feedback, common concerns, and business insights.")

REQUIRED_COLUMNS = {"Customer_ID", "Date", "Category", "Rating", "Feedback", "Recommend"}

@st.cache_data
def load_sample_data():
    return pd.read_csv("customer_feedback.csv")

uploaded_file = st.sidebar.file_uploader("Upload customer feedback CSV", type=["csv"])

try:
    data = pd.read_csv(uploaded_file) if uploaded_file else load_sample_data()
except Exception as error:
    st.error(f"Could not read the CSV file: {error}")
    st.stop()

missing = REQUIRED_COLUMNS - set(data.columns)
if missing:
    st.error("Your CSV is missing these required columns: " + ", ".join(sorted(missing)))
    st.info("Use the included customer_feedback.csv as a template.")
    st.stop()

data = data.copy()
data["Rating"] = pd.to_numeric(data["Rating"], errors="coerce")
data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
data["Feedback"] = data["Feedback"].fillna("").astype(str)
data["Category"] = data["Category"].fillna("Uncategorized").astype(str)
data["Recommend"] = data["Recommend"].fillna("Unknown").astype(str)
data = data.dropna(subset=["Rating"])
data = data[data["Rating"].between(1, 5)]

if data.empty:
    st.warning("No valid customer ratings (1 to 5) were found in this file.")
    st.stop()

st.sidebar.header("Filters")
category_options = sorted(data["Category"].unique().tolist())
selected_categories = st.sidebar.multiselect("Select category", category_options, default=category_options)
filtered = data[data["Category"].isin(selected_categories)]

if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

total = len(filtered)
average = filtered["Rating"].mean()
positive = (filtered["Rating"] >= 4).sum()
negative = (filtered["Rating"] <= 2).sum()
satisfaction = positive / total * 100

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total responses", f"{total:,}")
c2.metric("Average rating", f"{average:.2f} / 5")
c3.metric("Satisfied customers", f"{satisfaction:.1f}%")
c4.metric("Low ratings (1–2)", f"{negative:,}")

st.divider()
left, right = st.columns(2)

with left:
    st.subheader("Rating distribution")
    rating_counts = (filtered["Rating"].value_counts().reindex([1,2,3,4,5], fill_value=0)
                     .rename_axis("Rating").reset_index(name="Responses"))
    fig = px.bar(rating_counts, x="Rating", y="Responses", text="Responses",
                 color="Rating", title="Number of responses by rating")
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Satisfaction overview")
    sentiment_counts = pd.Series({
        "Satisfied (4–5)": positive,
        "Neutral (3)": int((filtered["Rating"] == 3).sum()),
        "Dissatisfied (1–2)": negative
    }).reset_index()
    sentiment_counts.columns = ["Customer group", "Responses"]
    fig = px.pie(sentiment_counts, names="Customer group", values="Responses",
                 hole=0.45, title="Customer satisfaction groups")
    st.plotly_chart(fig, use_container_width=True)

st.divider()
left, right = st.columns(2)

with left:
    st.subheader("Average rating by category")
    category_ratings = filtered.groupby("Category", as_index=False)["Rating"].mean()
    category_ratings = category_ratings.sort_values("Rating", ascending=True)
    fig = px.bar(category_ratings, x="Rating", y="Category", orientation="h",
                 range_x=[0,5], text_auto=".2f", title="Which areas perform best?")
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Customer recommendation")
    recommend_counts = filtered["Recommend"].value_counts().rename_axis("Recommendation").reset_index(name="Responses")
    fig = px.bar(recommend_counts, x="Recommendation", y="Responses", text="Responses",
                 title="Would customers recommend the service?")
    st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("Common customer concerns")
# Simple keyword scan: transparent and easy to explain; not a machine-learning sentiment model.
keywords = {
    "Delivery delays": ["delivery", "late", "delay", "arrived"],
    "Product quality": ["quality", "damaged", "product"],
    "Customer support": ["support", "service", "response", "issue"],
    "Website experience": ["website", "checkout", "confusing"],
    "Price / value": ["price", "expensive", "value", "cost"]
}
all_feedback = " ".join(filtered["Feedback"].str.lower().tolist())
concern_counts = {}
for label, terms in keywords.items():
    concern_counts[label] = sum(all_feedback.count(term) for term in terms)
concern_df = pd.DataFrame({"Concern": list(concern_counts.keys()), "Keyword mentions": list(concern_counts.values())})
concern_df = concern_df.sort_values("Keyword mentions", ascending=False)
fig = px.bar(concern_df, x="Keyword mentions", y="Concern", orientation="h",
             text="Keyword mentions", title="Frequently mentioned concern areas")
st.plotly_chart(fig, use_container_width=True)
st.caption("Concern counts are based on simple keyword matching in feedback text, not advanced sentiment analysis.")

st.subheader("Business insights")
best_category = category_ratings.sort_values("Rating", ascending=False).iloc[0]
worst_category = category_ratings.sort_values("Rating", ascending=True).iloc[0]
top_concern = concern_df.iloc[0]
insights = [
    f"The overall average rating is {average:.2f} out of 5.",
    f"{satisfaction:.1f}% of filtered responses gave a rating of 4 or 5.",
    f"{best_category['Category']} has the highest average rating ({best_category['Rating']:.2f}/5).",
    f"{worst_category['Category']} has the lowest average rating ({worst_category['Rating']:.2f}/5) and may need attention.",
    f"The most frequently detected concern is {top_concern['Concern']}."
]
for item in insights:
    st.write("• " + item)

st.subheader("Suggested actions")
if negative > 0:
    st.write("• Review low-rated feedback and contact dissatisfied customers where appropriate.")
if worst_category["Rating"] < 3.5:
    st.write(f"• Investigate processes in {worst_category['Category']} and create an improvement plan.")
if "Delivery delays" in concern_counts and concern_counts["Delivery delays"] > 0:
    st.write("• Track delivery timelines and send proactive delay notifications.")
st.write("• Continue monitoring ratings monthly to check whether improvements are working.")

st.divider()
st.subheader("Customer feedback records")
st.dataframe(filtered.sort_values("Date", ascending=False), use_container_width=True, hide_index=True)

csv_bytes = filtered.to_csv(index=False).encode("utf-8")
st.download_button("⬇️ Download filtered customer data", csv_bytes,
                   file_name="customer_feedback_filtered.csv", mime="text/csv")

st.caption("Note: The included dataset is sample/demo data. Replace it with genuine survey responses before making real business decisions.")
