import streamlit as st
import pandas as pd

st.set_page_config(page_title="COVID Case Tracker", layout="wide")

st.title("COVID Case Tracker by Country")
st.write(
    "This app lets users compare COVID-19 confirmed case counts across countries. "
    "You can choose one or more countries and view either cumulative or daily counts."
)

url = "https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/csse_covid_19_data/csse_covid_19_time_series/time_series_covid19_confirmed_global.csv"

df = pd.read_csv(url)

# Keep only country and date columns
date_cols = df.columns[4:]
country_df = df.groupby("Country/Region")[date_cols].sum()

# Turn dates into rows
long_df = country_df.T
long_df.index = pd.to_datetime(long_df.index)
long_df.index.name = "Date"

# Sidebar controls
st.sidebar.header("Options")

countries = st.sidebar.multiselect(
    "Select one or more countries:",
    options=long_df.columns.tolist(),
    default=["US", "India"]
)

count_type = st.sidebar.radio(
    "Choose count type:",
    ["Cumulative", "Daily"]
)

min_date = long_df.index.min().date()
max_date = long_df.index.max().date()

start_date = st.sidebar.date_input(
    "Start date:",
    value=max(min_date, (long_df.index.max() - pd.Timedelta(days=180)).date()),
    min_value=min_date,
    max_value=max_date
)

end_date = st.sidebar.date_input(
    "End date:",
    value=max_date,
    min_value=min_date,
    max_value=max_date
)

if countries:
    selected_df = long_df[countries].copy()

    if count_type == "Daily":
        selected_df = selected_df.diff().fillna(0)
        selected_df[selected_df < 0] = 0

    if start_date > end_date:
        st.error("Start date must be earlier than or equal to end date.")
    else:
        chart_df = selected_df.loc[str(start_date):str(end_date)]

        st.subheader(f"{count_type} case chart")
        st.line_chart(chart_df)

        st.subheader("Latest values")
        latest_values = chart_df.iloc[-1]

        metric_cols = st.columns(len(countries))
        for i, country in enumerate(countries):
            metric_cols[i].metric(label=country, value=f"{int(latest_values[country]):,}")

        st.subheader(f"{count_type} case data")
        display_df = chart_df.tail(10).copy()
        display_df.index = display_df.index.strftime("%Y-%m-%d")
        st.dataframe(display_df.style.format("{:,.0f}"))

else:
    st.warning("Please select at least one country.")