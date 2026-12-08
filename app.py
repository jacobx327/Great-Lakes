import pandas as pd
import streamlit as st

st.set_page_config(page_title="Cleared for Departure?", layout="wide")

st.title("Cleared for Departure? Flight Delays out of ORD, DTW, MSP and CLE")
st.caption("INFO 450 | Team 02, Great Lakes | Harshitha Balasubramanian, Jacob Aldridge, Shayana Brown, Sulton Hakim")
st.write(
    "This app shows one year of departures (Aug 2025 to Jul 2026) from Chicago O'Hare, Detroit, "
    "Minneapolis-St. Paul and Cleveland. Use the filters on the left to compare airports, airlines and dates. "
    "On-time % and delay numbers use completed flights only. The cancellation rate uses all scheduled flights. "
    "The data is a sample of 60,000 flights."
)


@st.cache_data
def load_data():
    data = pd.read_csv("data/flights_clean.csv", parse_dates=["FlightDate"])
    data["YearMonth"] = data["FlightDate"].dt.to_period("M").astype(str)
    return data


df = load_data()

# ---------- filters (widgets) ----------
st.sidebar.header("Filters")

all_airports = sorted(df["Origin"].unique())
airports = st.sidebar.multiselect("Origin airport", all_airports, default=all_airports)

all_airlines = sorted(df["Airline"].dropna().unique())
airlines = st.sidebar.multiselect("Airline", all_airlines, default=all_airlines)

first_day = df["FlightDate"].min().date()
last_day = df["FlightDate"].max().date()
date_range = st.sidebar.slider("Date range", min_value=first_day, max_value=last_day, value=(first_day, last_day))

metric_choice = st.sidebar.selectbox("Metric for the monthly chart", ["On-time arrival %", "Average arrival delay (min)", "Cancellation rate %"])
group_choice = st.sidebar.selectbox("Compare by", ["Origin airport", "Airline", "Carrier type"])

# ---------- apply the filters ----------
keep = df["Origin"].isin(airports) & df["Airline"].isin(airlines)
keep = keep & (df["FlightDate"].dt.date >= date_range[0]) & (df["FlightDate"].dt.date <= date_range[1])
view = df[keep]

if len(view) == 0:
    st.warning("No flights match these filters. Pick at least one airport and one airline.")
    st.stop()

# completed flights only (for on-time % and delays)
done = view[(view["Cancelled"] == 0) & (view["Diverted"] == 0)].copy()
done["OnTime"] = 1 - done["ArrDel15"]

# ---------- headline numbers ----------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Scheduled flights", f"{len(view):,}")
if len(done) > 0:
    col2.metric("On-time arrival %", f"{done['OnTime'].mean() * 100:.1f}%")
    col4.metric("Mean arrival delay", f"{done['ArrDelay'].mean():.1f} min")
col3.metric("Cancellation rate", f"{view['Cancelled'].mean() * 100:.2f}%")

# ---------- summary table ----------
group_column = {"Origin airport": "Origin", "Airline": "Airline", "Carrier type": "CarrierType"}[group_choice]

table = pd.DataFrame()
table["Scheduled flights"] = view.groupby(group_column).size()
table["On-time arrival %"] = done.groupby(group_column)["OnTime"].mean() * 100
table["Cancellation rate %"] = view.groupby(group_column)["Cancelled"].mean() * 100
table["Mean arrival delay (min)"] = done.groupby(group_column)["ArrDelay"].mean()
table["Median arrival delay (min)"] = done.groupby(group_column)["ArrDelay"].median()
table = table.round(1).sort_values("On-time arrival %", ascending=False)

st.subheader("Summary table by " + group_choice.lower())
st.dataframe(table, width="stretch")
st.caption("Groups with few flights are noisy. Check the 'Scheduled flights' column.")

# ---------- charts ----------
left, right = st.columns(2)

with left:
    st.subheader("On-time arrival % by " + group_choice.lower())
    st.bar_chart(table["On-time arrival %"])

with right:
    st.subheader(metric_choice + " by month")
    if metric_choice == "On-time arrival %":
        monthly = done.groupby("YearMonth")["OnTime"].mean() * 100
    elif metric_choice == "Average arrival delay (min)":
        monthly = done.groupby("YearMonth")["ArrDelay"].mean()
    else:
        monthly = view.groupby("YearMonth")["Cancelled"].mean() * 100
    st.line_chart(monthly)

st.subheader("Average arrival delay by scheduled departure hour")
hourly = done.groupby("DepHour")["ArrDelay"].mean()
hour_counts = done.groupby("DepHour").size()
hourly = hourly[hour_counts >= 20]        # hide hours with very few flights
st.bar_chart(hourly)
st.caption("Hours with fewer than 20 flights in the current selection are hidden.")
